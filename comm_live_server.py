import base64
import json
import os
import time
import uuid
from datetime import datetime, timezone

import config_adresses as ca
import storage_engine as se
from config_adresses import ch_gerer_erreur

_TABLES_READY = False
_BOOT_PURGED = False
BUDGET_JOUR_SFU_GO = 33.3
CONSO_AUDITEUR_GO_H = 0.158

def _ensure_tables():
    global _TABLES_READY
    if not _TABLES_READY:
        se.init_comm_live_tables_neon()
        _TABLES_READY = True

def _notify_event(cur, payload: dict):
    try:
        msg = json.dumps(payload, ensure_ascii=False)[:7500]
        cur.execute("SELECT pg_notify('ch_comm_events', %s)", (msg,))
    except Exception as _en:
        ch_gerer_erreur("comm_live_server.py:_notify_event", _en)

def calculer_disponibilite_plateforme(cur=None) -> dict:
    close_after = cur is None
    if close_after:
        cur = se.get_pg_conn().cursor()
    try:
        cur.execute("SELECT COALESCE(SUM((duree_min/60.0)*GREATEST(1,auditeurs_estimes)*%s),0.0), COUNT(*) FILTER (WHERE statut='EN_COURS') FROM ch_room_scheduler WHERE date_debut_utc >= date_trunc('day', NOW() AT TIME ZONE 'UTC') AND statut IN ('PLANIFIE','EN_COURS','TERMINE')", (CONSO_AUDITEUR_GO_H,))
        conso_go, actives = cur.fetchone() or (0.0, 0)
        pct = min(100.0, round((float(conso_go or 0.0) / BUDGET_JOUR_SFU_GO) * 100.0, 1))
        if pct < 70.0: palier, dmax, pmax, msg = "NORMAL", 90, 6, "Accès libre • Optimum : P=3 présentateurs."
        elif pct < 90.0: palier, dmax, pmax, msg = "PARTAGE_EQUITABLE", 45, 2, "Tension (>70%) : 45 min max & P<=2."
        elif pct < 98.0: palier, dmax, pmax, msg = "ECO_AUDIO_GRAPHIQUE", 30, 1, "Mode Éco (>90%) : Audio + Graphique."
        else: palier, dmax, pmax, msg = "P2P_ILLIMITE_SEUL", 120, 4, "Quota SFU atteint : P2P (<=4) illimité."
        return {"ok": True, "p2p_max_4": "ILLIMITE", "sfu_occupation_pct": pct, "sfu_libre_pct": round(100.0 - pct, 1), "salles_sfu_actives": int(actives or 0), "palier": palier, "duree_max_min": dmax, "plafond_presentateurs": pmax, "conseil": msg}
    finally:
        if close_after: cur.connection.close()

def _upload_media_binaire(media_id: str, filename: str, raw_bytes: bytes, content_type: str) -> tuple:
    r2_ep, r2_ak, r2_sk = (os.environ.get("R2_ENDPOINT") or "").strip(), (os.environ.get("R2_ACCESS_KEY_ID") or "").strip(), (os.environ.get("R2_SECRET_ACCESS_KEY") or "").strip()
    if r2_ep and r2_ak and r2_sk:
        try:
            import boto3
            s3 = boto3.client("s3", endpoint_url=r2_ep, aws_access_key_id=r2_ak, aws_secret_access_key=r2_sk)
            key = f"chat_media/{media_id}_{filename}"
            s3.put_object(Bucket=(os.environ.get("R2_BUCKET") or "ch-wavecandle-media").strip(), Key=key, Body=raw_bytes, ContentType=content_type)
            pub = (os.environ.get("R2_PUBLIC_URL") or "").strip().rstrip("/")
            return ("R2", f"{pub}/{key}" if pub else f"r2://ch-wavecandle-media/{key}")
        except Exception as _er2:
            ch_gerer_erreur("comm_live_server.py:r2_fallback_hf", _er2)
    _, hf_tok = ca.charger_tokens()
    rel = f"chat_media/{media_id}_{filename}"
    ca.HfApi(token=hf_tok).upload_file(path_or_fileobj=raw_bytes, path_in_repo=rel, repo_id=ca.ADRESSES.get("HF_DATASET_DATA", "HafDev/ch-wavecandle-data"), repo_type="dataset", commit_message=f"media(salon): {rel}")
    return ("HF_DATASET", rel)

def executer_commande_comm(cmd: str, b: dict, user_email: str, user_pseudo: str, is_admin: bool = False) -> dict:
    _ensure_tables()
    em, ps = str(user_email or "invite@ch-wavecandle.tn").strip().lower(), str(user_pseudo or "Trader").strip()[:40]
    conn = se.get_pg_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM webrtc_signals WHERE created_at < NOW() - INTERVAL '25 seconds'")

            global _BOOT_PURGED
            if not _BOOT_PURGED:
                cur.execute("DELETE FROM ch_channel_members")
                cur.execute("DELETE FROM webrtc_signals")
                cur.execute("UPDATE ch_channels SET is_live=FALSE")
                _BOOT_PURGED = True
            if cmd == "comm_init_state":
                cid = str(b.get("channel_id") or "general-bvmt").strip()
                cur.execute("DELETE FROM ch_channel_members WHERE last_seen_at < NOW() - INTERVAL '15 seconds'")
                if b.get("reset_boot"):
                    cur.execute("DELETE FROM webrtc_signals WHERE sender_email=%s OR target_email=%s", (em, em))
                    cur.execute("INSERT INTO ch_channel_members (channel_id, user_email, role_salon, last_seen_at) VALUES (%s,%s,'AUDIENCE',NOW()) ON CONFLICT (channel_id, user_email) DO UPDATE SET role_salon='AUDIENCE', hand_raised=FALSE, last_seen_at=NOW()", (cid, em))
                else:
                    _kl = bool(b.get("keep_live"))
                    cur.execute("INSERT INTO ch_channel_members (channel_id, user_email, role_salon, last_seen_at) VALUES (%s,%s,%s,NOW()) ON CONFLICT (channel_id, user_email) DO UPDATE SET role_salon=CASE WHEN %s AND ch_channel_members.role_salon='AUDIENCE' THEN 'SPEAKER' ELSE ch_channel_members.role_salon END, last_seen_at=NOW()", (cid, em, "SPEAKER" if _kl else "AUDIENCE", _kl))
                cur.execute("INSERT INTO ch_profiles (user_email, pseudo, statut_presence, updated_at) VALUES (%s,%s,'EN_SEANCE',NOW()) ON CONFLICT (user_email) DO UPDATE SET statut_presence='EN_SEANCE', updated_at=NOW()", (em, ps))
                cur.execute("SELECT channel_id, nom, type_canal, description, owner_email, max_presentateurs, is_live FROM ch_channels ORDER BY created_at ASC")
                chans = [{"channel_id": r[0], "nom": r[1], "type_canal": r[2], "description": r[3], "owner_email": r[4], "max_presentateurs": r[5], "is_live": r[6]} for r in cur.fetchall()]
                cur.execute("SELECT m.user_email, m.role_salon, m.hand_raised, m.muted_by_mod, COALESCE(p.pseudo,m.user_email), COALESCE(p.avatar_webp_b64,''), COALESCE(p.specialite,'Trader BVMT') FROM ch_channel_members m LEFT JOIN ch_profiles p ON p.user_email=m.user_email WHERE m.channel_id=%s ORDER BY (CASE m.role_salon WHEN 'OWNER' THEN 1 WHEN 'MODERATOR' THEN 2 WHEN 'SPEAKER' THEN 3 ELSE 4 END), m.hand_raised DESC, m.hand_raised_at ASC NULLS LAST", (cid,))
                mems = [{"email": r[0], "role": r[1], "hand_raised": r[2], "muted": r[3], "pseudo": r[4], "avatar": r[5], "specialite": r[6]} for r in cur.fetchall()]
                cur.execute("SELECT msg_id, channel_id, parent_msg_id, author_email, author_pseudo, contenu, ticker_ref, media_id, reactions_json, is_pinned, created_at FROM ch_messages_v2 WHERE channel_id=%s ORDER BY created_at DESC LIMIT 80", (cid,))
                msgs = list(reversed([{"msg_id": r[0], "channel_id": r[1], "parent_msg_id": r[2], "author_email": r[3], "author_pseudo": r[4], "contenu": r[5], "ticker_ref": r[6], "media_id": r[7], "reactions": json.loads(r[8] or "{}"), "is_pinned": r[9], "created_at": str(r[10])} for r in cur.fetchall()]))
                cur.execute("SELECT slot_id, channel_id, organisateur_pseudo, titre_seminaire, date_debut_utc, duree_min, max_presentateurs, mode_allocation, auditeurs_estimes, statut FROM ch_room_scheduler WHERE date_debut_utc >= NOW() - INTERVAL '2 hours' ORDER BY date_debut_utc ASC LIMIT 25")
                agenda = [{"slot_id": r[0], "channel_id": r[1], "organisateur": r[2], "titre": r[3], "debut_utc": str(r[4]), "duree_min": r[5], "max_presentateurs": r[6], "mode": r[7], "auditeurs": r[8], "statut": r[9]} for r in cur.fetchall()]
                dispo = calculer_disponibilite_plateforme(cur)
                conn.commit()
                return {"ok": True, "me": {"email": em, "pseudo": ps, "is_admin": is_admin}, "channels": chans, "members": mems, "messages": msgs, "agenda": agenda, "disponibilite": dispo}

            if cmd == "comm_save_profile":
                nps, av = str(b.get("pseudo") or ps).strip()[:40], str(b.get("avatar_webp_b64") or "").strip()
                if len(av) > 28000: return {"ok": False, "error": "Photo > 20 Ko"}
                cur.execute("INSERT INTO ch_profiles (user_email, pseudo, avatar_webp_b64, specialite, statut_presence, updated_at) VALUES (%s,%s,%s,%s,%s,NOW()) ON CONFLICT (user_email) DO UPDATE SET pseudo=EXCLUDED.pseudo, avatar_webp_b64=CASE WHEN EXCLUDED.avatar_webp_b64<>'' THEN EXCLUDED.avatar_webp_b64 ELSE ch_profiles.avatar_webp_b64 END, specialite=EXCLUDED.specialite, statut_presence=EXCLUDED.statut_presence, updated_at=NOW()", (em, nps, av, str(b.get("specialite") or "Trader BVMT")[:50], str(b.get("statut_presence") or "EN_SEANCE")[:24]))
                _notify_event(cur, {"type": "PROFILE_UPDATED", "email": em})
                conn.commit()
                return {"ok": True, "pseudo": nps}

            if cmd == "comm_create_channel":
                nom = str(b.get("nom") or "").strip()[:60]
                if not nom: return {"ok": False, "error": "Nom requis"}
                dispo = calculer_disponibilite_plateforme(cur)
                eff_p = min(max(1, min(6, int(b.get("max_presentateurs") or 3))), int(dispo["plafond_presentateurs"]))
                cid = f"room_{uuid.uuid4().hex[:10]}"
                cur.execute("INSERT INTO ch_channels (channel_id, nom, type_canal, description, owner_email, max_presentateurs, is_live) VALUES (%s,%s,%s,%s,%s,%s,%s)", (cid, nom, str(b.get("type_canal") or "PRIVE").upper()[:16], str(b.get("description") or "")[:200], em, eff_p, bool(b.get("is_live", False))))
                cur.execute("INSERT INTO ch_channel_members (channel_id, user_email, role_salon, last_seen_at) VALUES (%s,%s,'OWNER',NOW()) ON CONFLICT DO NOTHING", (cid, em))
                _notify_event(cur, {"type": "CHANNEL_CREATED", "channel_id": cid})
                conn.commit()
                return {"ok": True, "channel_id": cid, "max_presentateurs_effectif": eff_p}

            if cmd == "comm_join_channel":
                cid = str(b.get("channel_id") or "general-bvmt").strip()
                cur.execute("SELECT owner_email FROM ch_channels WHERE channel_id=%s", (cid,))
                ro = cur.fetchone()
                rdef = "OWNER" if (ro and ro[0] == em) or is_admin else "AUDIENCE"
                cur.execute("INSERT INTO ch_channel_members (channel_id, user_email, role_salon, last_seen_at) VALUES (%s,%s,%s,NOW()) ON CONFLICT (channel_id, user_email) DO UPDATE SET last_seen_at=NOW()", (cid, em, rdef))
                if b.get("set_live"):
                    cur.execute("UPDATE ch_channel_members SET role_salon=CASE WHEN role_salon='OWNER' THEN 'OWNER' ELSE 'SPEAKER' END, last_seen_at=NOW() WHERE channel_id=%s AND user_email=%s", (cid, em))
                    cur.execute("UPDATE ch_channels SET is_live=TRUE WHERE channel_id=%s", (cid,))
                _notify_event(cur, {"type": "MEMBER_JOINED", "channel_id": cid, "email": em})
                conn.commit()
                return {"ok": True, "channel_id": cid, "role": rdef}

            if cmd == "comm_raise_hand":
                cid, raised = str(b.get("channel_id") or "").strip(), bool(b.get("hand_raised", True))
                cur.execute("UPDATE ch_channel_members SET hand_raised=%s, hand_raised_at=CASE WHEN %s THEN NOW() ELSE NULL END, last_seen_at=NOW() WHERE channel_id=%s AND user_email=%s", (raised, raised, cid, em))
                _notify_event(cur, {"type": "HAND_RAISED", "channel_id": cid, "email": em, "hand_raised": raised})
                conn.commit()
                return {"ok": True, "hand_raised": raised}

            if cmd == "comm_stage_control":
                cid, tgt, act = str(b.get("channel_id") or "").strip(), str(b.get("target_email") or "").strip().lower(), str(b.get("action") or "").strip().upper()
                cur.execute("SELECT owner_email, max_presentateurs FROM ch_channels WHERE channel_id=%s", (cid,))
                rc = cur.fetchone()
                if not rc: return {"ok": False, "error": "Salle introuvable"}
                if not (is_admin or rc[0] == em or tgt == em): return {"ok": False, "error": "Non autorisé"}
                if act == "PROMOTE_STAGE":
                    cur.execute("SELECT COUNT(*) FROM ch_channel_members WHERE channel_id=%s AND role_salon IN ('OWNER','SPEAKER')", (cid,))
                    if int((cur.fetchone() or [0])[0] or 0) >= int(rc[1] or 3): return {"ok": False, "error": "Scène complète"}
                    cur.execute("UPDATE ch_channel_members SET role_salon='SPEAKER', hand_raised=FALSE, hand_raised_at=NULL, muted_by_mod=FALSE WHERE channel_id=%s AND user_email=%s", (cid, tgt))
                elif act == "DEMOTE_AUDIENCE":
                    cur.execute("UPDATE ch_channel_members SET role_salon='AUDIENCE', hand_raised=FALSE, hand_raised_at=NULL, last_seen_at=NOW() WHERE channel_id=%s AND user_email=%s", (cid, tgt))
                elif act == "LEAVE_STAGE":
                    cur.execute("DELETE FROM ch_channel_members WHERE channel_id=%s AND user_email=%s", (cid, tgt or em))
                elif act == "MUTE_USER":
                    cur.execute("UPDATE ch_channel_members SET muted_by_mod=TRUE WHERE channel_id=%s AND user_email=%s", (cid, tgt))
                elif act == "SET_MAX_PRESENTATEURS":
                    cur.execute("UPDATE ch_channels SET max_presentateurs=%s WHERE channel_id=%s", (max(1, min(6, int(b.get("max_presentateurs") or 3))), cid))
                _notify_event(cur, {"type": "STAGE_UPDATED", "channel_id": cid, "action": act, "target_email": tgt})
                conn.commit()
                return {"ok": True, "action": act}

            if cmd == "comm_post_message":
                cid, txt = str(b.get("channel_id") or "general-bvmt").strip(), str(b.get("contenu") or "").strip()[:4000]
                if not txt and not b.get("media_id"): return {"ok": False, "error": "Message vide"}
                mid = f"msg_{int(time.time()*1000)}_{uuid.uuid4().hex[:6]}"
                cur.execute("INSERT INTO ch_messages_v2 (msg_id, channel_id, parent_msg_id, author_email, author_pseudo, contenu, ticker_ref, media_id) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)", (mid, cid, str(b.get("parent_msg_id") or "")[:80], em, ps, txt, str(b.get("ticker_ref") or "").upper()[:32], str(b.get("media_id") or "")[:80]))
                _notify_event(cur, {"type": "NEW_MESSAGE", "channel_id": cid, "msg_id": mid})
                conn.commit()
                return {"ok": True, "msg_id": mid}

            if cmd == "comm_react_pin":
                mid = str(b.get("msg_id") or "").strip()
                cur.execute("SELECT channel_id, reactions_json, is_pinned FROM ch_messages_v2 WHERE msg_id=%s", (mid,))
                rm = cur.fetchone()
                if not rm: return {"ok": False, "error": "Introuvable"}
                reacts, emo = json.loads(rm[1] or "{}"), str(b.get("emoji") or "").strip()[:8]
                if emo:
                    arr = set(reacts.get(emo) or [])
                    arr.remove(em) if em in arr else arr.add(em)
                    reacts[emo] = sorted(arr)
                    cur.execute("UPDATE ch_messages_v2 SET reactions_json=%s WHERE msg_id=%s", (json.dumps(reacts, ensure_ascii=False), mid))
                if b.get("toggle_pin") and is_admin: cur.execute("UPDATE ch_messages_v2 SET is_pinned=%s WHERE msg_id=%s", (not bool(rm[2]), mid))
                _notify_event(cur, {"type": "MSG_UPDATED", "channel_id": rm[0], "msg_id": mid})
                conn.commit()
                return {"ok": True, "reactions": reacts}

            if cmd == "comm_webrtc_signal":
                cid, tgt, styp = str(b.get("channel_id") or "").strip(), str(b.get("target_email") or "*").strip().lower(), str(b.get("signal_type") or "").strip().upper()
                cur.execute("INSERT INTO webrtc_signals (channel_id, sender_email, target_email, signal_type, payload_json) VALUES (%s,%s,%s,%s,%s) RETURNING id", (cid, em, tgt, styp, json.dumps(b.get("payload") or {}, ensure_ascii=False)))
                sid = int((cur.fetchone() or [0])[0])
                _notify_event(cur, {"type": "WEBRTC_SIGNAL", "id": sid, "channel_id": cid, "sender": em, "target": tgt, "signal_type": styp})
                conn.commit()
                return {"ok": True, "signal_id": sid}

            if cmd == "comm_poll_signals":
                cid, lid = str(b.get("channel_id") or "").strip(), int(b.get("last_signal_id") or 0)
                import time as _t_poll
                sigs = []
                for _i_p in range(14):
                    cur.execute("SELECT id, sender_email, target_email, signal_type, payload_json FROM webrtc_signals WHERE channel_id=%s AND id>%s AND sender_email<>%s AND (target_email='*' OR target_email=%s) ORDER BY (CASE signal_type WHEN 'SPY_TELEMETRY' THEN 2 ELSE 1 END), id ASC LIMIT 50", (cid, lid, em, em))
                    sigs = [{"id": r[0], "sender": r[1], "target": r[2], "signal_type": r[3], "payload": json.loads(r[4] or "{}")} for r in cur.fetchall()]
                    if sigs or _i_p == 13:
                        break
                    conn.commit()
                    _t_poll.sleep(0.15)
                conn.commit()
                return {"ok": True, "signals": sigs}

            if cmd == "comm_schedule_slot":
                cid, dispo = str(b.get("channel_id") or "formation-station").strip(), calculer_disponibilite_plateforme(cur)
                aud = max(2, min(150, int(b.get("auditeurs_estimes") or 15)))
                dur = max(15, min(int(dispo["duree_max_min"]), int(b.get("duree_min") or 45)))
                pr = max(1, min(int(dispo["plafond_presentateurs"]), int(b.get("max_presentateurs") or 3)))
                mode = "P2P_ILLIMITE" if aud <= 4 and pr <= 4 else f"SFU_{dispo['palier']}"
                sid = f"slot_{uuid.uuid4().hex[:10]}"
                cur.execute("INSERT INTO ch_room_scheduler (slot_id, channel_id, organisateur_email, organisateur_pseudo, titre_seminaire, date_debut_utc, duree_min, max_presentateurs, mode_allocation, auditeurs_estimes, statut) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,'PLANIFIE')", (sid, cid, em, ps, str(b.get("titre_seminaire") or "Séminaire BVMT")[:100], str(b.get("date_debut_utc") or datetime.now(timezone.utc).isoformat()), dur, pr, mode, aud))
                conn.commit()
                return {"ok": True, "slot_id": sid, "duree_accordee_min": dur, "presentateurs_accordes": pr, "mode_allocation": mode}

            if cmd == "comm_upload_media":
                b64 = str(b.get("data_b64") or "").split(",")[-1].strip()
                raw = base64.b64decode(b64)
                if len(raw) > 18 * 1024 * 1024: return {"ok": False, "error": "Média > 18 Mo"}
                fname = "".join(c if c.isalnum() or c in ("_", "-", ".") else "_" for c in str(b.get("filename") or "capsule.webm"))[:60]
                ctype = str(b.get("content_type") or "video/webm").strip()
                med_id = f"med_{int(time.time()*1000)}_{uuid.uuid4().hex[:6]}"
                prov, ref = _upload_media_binaire(med_id, fname, raw, ctype)
                cur.execute("INSERT INTO ch_media_catalog (media_id, channel_id, author_email, author_pseudo, titre, type_media, ticker_ref, duree_sec, taille_ko, thumb_b64, storage_provider, storage_ref) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)", (med_id, str(b.get("channel_id") or "general-bvmt"), em, ps, str(b.get("titre") or fname)[:100], str(b.get("type_media") or "VIDEO_CAM").upper(), str(b.get("ticker_ref") or "").upper()[:32], int(b.get("duree_sec") or 0), max(1, len(raw)//1024), str(b.get("thumb_b64") or "")[:24000], prov, ref))
                conn.commit()
                return {"ok": True, "media_id": med_id, "provider": prov}

            if cmd == "comm_list_media":
                tk_f = str(b.get("ticker_ref") or "").strip().upper()
                sql = "SELECT media_id, channel_id, author_pseudo, titre, type_media, ticker_ref, duree_sec, taille_ko, thumb_b64, storage_provider, is_pinned, created_at FROM ch_media_catalog " + ("WHERE ticker_ref=%s " if tk_f else "") + "ORDER BY is_pinned DESC, created_at DESC LIMIT 60"
                cur.execute(sql, (tk_f,) if tk_f else ())
                items = [{"media_id": r[0], "channel_id": r[1], "author_pseudo": r[2], "titre": r[3], "type_media": r[4], "ticker_ref": r[5], "duree_sec": r[6], "taille_ko": r[7], "thumb_b64": r[8], "provider": r[9], "is_pinned": r[10], "created_at": str(r[11])} for r in cur.fetchall()]
                conn.commit()
                return {"ok": True, "items": items}

            return {"ok": False, "error": f"Commande inconnue : {cmd}"}
    except Exception as _ex_cm:
        ch_gerer_erreur(f"comm_live_server.py:{cmd}", _ex_cm)
        return {"ok": False, "error": str(_ex_cm)}
    finally:
        conn.close()
