
def _ch_log_exc(loc: str, err: Exception):
    import os as _os_e
    import sys as _sys_e
    _sys_e.stderr.write(f"[CH-ERR:{loc}] {type(err).__name__}: {err}\n")
    if _os_e.environ.get("CH_MODE_STATION", "CONSTRUCTION").strip().upper() == "CONSTRUCTION":
        raise

"""
frontal_services_server.py — Serveur 2 Spécialisé : RBAC, Administration, Préférences, Chat & Médias
Extrait d'app.py selon l'architecture modulaire Strangler Fig (Phase 3.2).
"""
import datetime
import json
import os
import re
import shutil
import sys
import threading
import time

FRONTEND_COMMANDS = frozenset({
    "whoami_role", "admin_list_users", "admin_create_special_user", "admin_set_role",
    "admin_infra_status", "admin_build_partitions", "admin_verify_user",
    "admin_toggle_ban", "admin_reset_password", "admin_revoke_sessions", "admin_delete_user",
    "save_user_preset", "delete_user_preset", "multi_agg",
    "chat_upload_media", "chat_get_media", "chat_edit", "chat_delete",
    "chat_list", "chat_set_pseudo", "chat_post",
    "comm_init_state", "comm_save_profile", "comm_create_channel", "comm_join_channel",
    "comm_raise_hand", "comm_stage_control", "comm_post_message", "comm_react_pin",
    "comm_webrtc_signal", "comm_poll_signals", "comm_schedule_slot", "comm_upload_media", "comm_list_media", "admin_gas_live_stats", "admin_gas_test_webhook"
})

def executer_service_frontal(cmd: str, b: dict, tk: str, handler_self, host_globals: dict):
    """Execute les commandes RBAC, Admin, Chat et Medias en s'appuyant sur le contexte d'app.py."""
    if cmd not in FRONTEND_COMMANDS:
        return None
    # Injecter les dependances partagees du serveur hote (locks, helpers DB/Neon/Auth)
    for _k, _v in host_globals.items():
        if not _k.startswith("__") and _k not in globals():
            globals()[_k] = _v
    self = handler_self
    def _revoquer_tokens_email(target_em: str) -> int:
        t_low = str(target_em or "").strip().lower()
        to_del = [k_t for k_t, v_t in list(_TOKENS_ACTIFS.items()) if (str(v_t.get("email") if isinstance(v_t, dict) else v_t).strip().lower() == t_low)]
        for k_t in to_del:
            _TOKENS_ACTIFS.pop(k_t, None)
        if to_del and "_sauver_tokens_disque" in globals():
            _sauver_tokens_disque(_TOKENS_ACTIFS)
        return len(to_del)

    if cmd in ("admin_gas_live_stats", "admin_gas_test_webhook"):
        from gas_email_audit import lire_stats_et_journal_gas
        if cmd == "admin_gas_test_webhook":
            ok_t, err_t = _envoyer_code_mail(str(b.get("email") or "test@ch-wavecandle.tn"), "000000", "Test Admin GAS", "PING_TEST")
            return {"ok": ok_t, "msg": "Répondeur GAS opérationnel" if ok_t else err_t, "stats": lire_stats_et_journal_gas(60)}
        return lire_stats_et_journal_gas(60)

    if cmd.startswith("comm_"):
        from comm_live_server import executer_commande_comm
        _tk_map = host_globals.get("_TOKENS_ACTIFS") or globals().get("_TOKENS_ACTIFS") or {}
        u_info = _tk_map.get(tk) if isinstance(_tk_map, dict) else {}
        _res_fn = host_globals.get("_resolve_email_from_token") or globals().get("_resolve_email_from_token")
        _em_tk = _res_fn(tk) if (tk and callable(_res_fn)) else ""
        _dev = str(b.get("device_id") or "")[:12]
        u_em = (_em_tk or (u_info.get("email") if isinstance(u_info, dict) else str(u_info or "")) or str(b.get("email") or "")).strip().lower()
        if not u_em:
            u_em = f"membre_{_dev or 'web'}@ch-wavecandle.tn"
        u_ps = (u_info.get("pseudo") or u_info.get("nom") if isinstance(u_info, dict) else "") or str(b.get("pseudo") or u_em.split("@")[0])
        _adm_fn = host_globals.get("_est_admin") or globals().get("_est_admin")
        is_adm = bool((callable(_adm_fn) and tk and _adm_fn(tk)) or (isinstance(u_info, dict) and str(u_info.get("role","")).upper() in ("ADMIN", "SUPERADMIN")))
        return executer_commande_comm(cmd, b, u_em, u_ps, is_adm)

    if cmd in ("simu_save_analyse", "simu_list_analyses", "simu_delete_analyse"):
        import storage_engine as _se_fss
        _auth_fn = host_globals.get("_auth_get_user")
        _u_obj = _auth_fn(tk) if callable(_auth_fn) else None
        _email_u = str((_u_obj or {}).get("email") or b.get("email") or "public@ch-wavecandle.tn").strip().lower()
        try:
            _con_ma = _se_fss.get_pg_conn()
            with _con_ma.cursor() as _cur_ma:
                _cur_ma.execute("CREATE TABLE IF NOT EXISTS mes_analyses (id SERIAL PRIMARY KEY, email TEXT NOT NULL, valeur TEXT NOT NULL, nom_analyse TEXT NOT NULL, payload_json TEXT NOT NULL, updated_at TIMESTAMPTZ DEFAULT NOW())")
                if cmd == "simu_save_analyse":
                    _val_a = str(b.get("valeur") or "AMEN BANK").strip().upper()
                    _nom_a = str(b.get("nom_analyse") or f"Analyse {_val_a}").strip()[:120]
                    _pay_a = json.dumps(b.get("analyse") or {}, ensure_ascii=False)
                    _cur_ma.execute("INSERT INTO mes_analyses (email, valeur, nom_analyse, payload_json, updated_at) VALUES (%s, %s, %s, %s, NOW()) RETURNING id", (_email_u, _val_a, _nom_a, _pay_a))
                    _new_id = (_cur_ma.fetchone() or [0])[0]
                    return json.dumps({"ok": True, "id": int(_new_id), "email": _email_u}, ensure_ascii=False)
                if cmd == "simu_list_analyses":
                    _cur_ma.execute("SELECT id, valeur, nom_analyse, payload_json, updated_at::text FROM mes_analyses WHERE email = %s ORDER BY updated_at DESC LIMIT 30", (_email_u,))
                    _rows_ma = [{"id": int(r[0]), "valeur": r[1], "nom_analyse": r[2], "payload_json": r[3], "updated_at": r[4]} for r in (_cur_ma.fetchall() or [])]
                    return json.dumps({"ok": True, "items": _rows_ma}, ensure_ascii=False)
                if cmd == "simu_delete_analyse":
                    _del_id = int(b.get("id") or 0)
                    _cur_ma.execute("DELETE FROM mes_analyses WHERE id = %s AND email = %s", (_del_id, _email_u))
                    return json.dumps({"ok": True, "deleted": _del_id}, ensure_ascii=False)
        except Exception as _e_ma:
            sys.stderr.write(f"[ERR:frontal_services_server.py:mes_analyses] {_e_ma}" + chr(10))
            return json.dumps({"ok": False, "err": str(_e_ma)}, ensure_ascii=False)
    if cmd == "serveurs_status":
        _fn_ss = host_globals.get("_collecter_statut_serveurs_lifecycle")
        return json.dumps(_fn_ss() if callable(_fn_ss) else {"ok": False}, ensure_ascii=False)
    if cmd == "dev_audit":
        _fn_da = host_globals.get("_executer_audit_station_dev")
        return json.dumps(_fn_da() if callable(_fn_da) else {"ok": False}, ensure_ascii=False)
    if cmd == "dev_repair":
        _fn_dr = host_globals.get("_reparer_rubrique_station_dev")
        return json.dumps(_fn_dr(json.dumps(b)) if callable(_fn_dr) else {"ok": False}, ensure_ascii=False)
    if cmd == "mobile_capture":
        _fn_mc = host_globals.get("_enregistrer_capture_mobile_et_push")
        return _fn_mc(b) if callable(_fn_mc) else json.dumps({"ok": False})
    if cmd == "admin_infra_status":
        if not _est_admin(tk):
            return json.dumps({"status": 403, "ok": False, "err": "Accès réservé à l'Administrateur."})
        db_u = _charger_users()
        tot_u = len(db_u)
        ver_u = sum(1 for v in db_u.values() if v.get("verified"))
        ban_u = sum(1 for v in db_u.values() if v.get("banned"))
        pub_u = sum(1 for v in db_u.values() if not v.get("created_by_admin"))
        man_fp = os.path.join(_BASE_DIR, "Historique", "partitions", "manifest_partitions.json")
        part_info = {"exists": False}
        if os.path.isfile(man_fp):
            try:
                with open(man_fp, "r", encoding="utf-8") as f_m:
                    mj = json.load(f_m)
                tiers = mj.get("tiers", {})
                h_t = tiers.get("HOT", {})
                w_t = tiers.get("WARM", {})
                part_info = {
                    "exists": True,
                    "generated_at": mj.get("generated_at", ""),
                    "hot_iso": h_t.get("seance_iso", ""),
                    "hot_kb": round(float(h_t.get("gzip_total_bytes", 0)) / 1024.0, 1),
                    "warm_mb": round(float(w_t.get("gzip_total_bytes", 0)) / (1024.0 * 1024.0), 2),
                    "warm_parts": len(w_t.get("parts", [])),
                }
            except Exception as _e_m:
                ch_gerer_erreur("frontal_services_server.py:manifest", _e_m)
        db_fp = os.path.join(_BASE_DIR, "Historique", "bvmt_live.db")
        db_mb = round(os.path.getsize(db_fp) / (1024.0 * 1024.0), 2) if os.path.isfile(db_fp) else 0.0
        return json.dumps({
            "status": 200, "ok": True,
            "users_stats": {"total": tot_u, "verified": ver_u, "banned": ban_u, "public_email": pub_u, "special": tot_u - pub_u},
            "partitions": part_info,
            "sqlite_mb": db_mb,
            "neon_configured": bool(os.environ.get("DATABASE_URL") or os.environ.get("NEON_DATABASE_URL"))
        }, ensure_ascii=False)

    if cmd == "admin_build_partitions":
        if not _est_admin(tk):
            return json.dumps({"status": 403, "ok": False, "err": "Accès réservé à l'Administrateur."})
        try:
            import storage_partition_manager as spm
            res_p = spm.generer_manifeste_global(DATE_JOUR_STR)
            return json.dumps({"status": 200, "ok": True, "msg": "Partitions Cold/Warm/Hot (<=8 Mo + SHA-256) générées.", "manifest": res_p}, ensure_ascii=False)
        except Exception as _e_p:
            ch_gerer_erreur("frontal_services_server.py:build_partitions", _e_p)
            return json.dumps({"status": 500, "ok": False, "err": str(_e_p)})

    if cmd == "admin_verify_user":
        if not _est_admin(tk):
            return json.dumps({"status": 403, "ok": False, "err": "Accès réservé à l'Administrateur."})
        em_t = str(b.get("email") or "").strip().lower()
        db_u = _charger_users()
        if em_t not in db_u:
            return json.dumps({"status": 404, "ok": False, "err": "Utilisateur introuvable."})
        db_u[em_t]["verified"] = True
        _sauver_users(db_u)
        return json.dumps({"status": 200, "ok": True, "msg": f"Compte {em_t} validé manuellement."})

    if cmd == "admin_toggle_ban":
        if not _est_admin(tk):
            return json.dumps({"status": 403, "ok": False, "err": "Accès réservé à l'Administrateur."})
        em_t = str(b.get("email") or "").strip().lower()
        em_me = str(_resolve_email_from_token(tk) or "").strip().lower()
        if em_t == em_me:
            return json.dumps({"status": 400, "ok": False, "err": "Impossible de suspendre votre propre compte Administrateur."})
        db_u = _charger_users()
        if em_t not in db_u:
            return json.dumps({"status": 404, "ok": False, "err": "Utilisateur introuvable."})
        nouv_ban = not bool(db_u[em_t].get("banned"))
        db_u[em_t]["banned"] = nouv_ban
        _sauver_users(db_u)
        nb_rev = _revoquer_tokens_email(em_t) if nouv_ban else 0
        etat_lbl = f"suspendu ({nb_rev} session révoquée)" if nouv_ban else "réactivé"
        return json.dumps({"status": 200, "ok": True, "msg": f"Compte {em_t} {etat_lbl}."})

    if cmd == "admin_reset_password":
        if not _est_admin(tk):
            return json.dumps({"status": 403, "ok": False, "err": "Accès réservé à l'Administrateur."})
        em_t = str(b.get("email") or "").strip().lower()
        new_p = str(b.get("pass") or "")
        if len(new_p) < 8:
            return json.dumps({"status": 400, "ok": False, "err": "Mot de passe >= 8 caractères requis."})
        db_u = _charger_users()
        if em_t not in db_u:
            return json.dumps({"status": 404, "ok": False, "err": "Utilisateur introuvable."})
        db_u[em_t]["hash"] = _hash_pwd(em_t, new_p)
        db_u[em_t]["verified"] = True
        _sauver_users(db_u)
        _revoquer_tokens_email(em_t)
        return json.dumps({"status": 200, "ok": True, "msg": f"Mot de passe réinitialisé et sessions révoquées pour {em_t}."})

    if cmd == "admin_revoke_sessions":
        if not _est_admin(tk):
            return json.dumps({"status": 403, "ok": False, "err": "Accès réservé à l'Administrateur."})
        em_t = str(b.get("email") or "").strip().lower()
        nb_rev = _revoquer_tokens_email(em_t)
        return json.dumps({"status": 200, "ok": True, "msg": f"{nb_rev} session(s) active(s) déconnectée(s) pour {em_t}."})

    if cmd == "admin_delete_user":
        if not _est_admin(tk):
            return json.dumps({"status": 403, "ok": False, "err": "Accès réservé à l'Administrateur."})
        em_t = str(b.get("email") or "").strip().lower()
        em_me = str(_resolve_email_from_token(tk) or "").strip().lower()
        if em_t == em_me:
            return json.dumps({"status": 400, "ok": False, "err": "Impossible de supprimer votre propre compte connecté."})
        db_u = _charger_users()
        if em_t not in db_u:
            return json.dumps({"status": 404, "ok": False, "err": "Utilisateur introuvable."})
        if _get_user_role(em_t) == "admin":
            nb_admins = sum(1 for k_a in db_u if _get_user_role(k_a) == "admin")
            if nb_admins <= 1:
                return json.dumps({"status": 400, "ok": False, "err": "Impossible de supprimer le dernier Administrateur."})
        del db_u[em_t]
        _sauver_users(db_u)
        _revoquer_tokens_email(em_t)
        return json.dumps({"status": 200, "ok": True, "msg": f"Compte {em_t} supprimé définitivement."})

    if cmd == "whoami_role":
        em_w = _resolve_email_from_token(tk)
        return json.dumps({"status": 200, "ok": True, "email": em_w, "role": _get_user_role(em_w)})
    if cmd == "admin_list_users":
        if not _est_admin(tk):
            return json.dumps({"status": 403, "ok": False, "err": "Accès réservé à l'Administrateur."})
        db_u = _charger_users()
        liste_u = [
            {
                "email": em_k,
                "nom": inf_u.get("nom") or em_k,
                "role": _get_user_role(em_k),
                "verified": bool(inf_u.get("verified")),
                "banned": bool(inf_u.get("banned")),
                "online": any(str(v_em or "").strip().lower() == em_k for v_em in _TOKENS_ACTIFS.values()),
                "created_by_admin": bool(inf_u.get("created_by_admin")),
                "date": inf_u.get("date") or "",
                "last_login": inf_u.get("last_login") or "-"
            }
            for em_k, inf_u in db_u.items()
        ]
        return json.dumps({"status": 200, "ok": True, "users": liste_u}, ensure_ascii=False)
    if cmd == "admin_create_special_user":
        if not _est_admin(tk):
            return json.dumps({"status": 403, "ok": False, "err": "Accès réservé à l'Administrateur."})
        em_new = str(b.get("email") or "").strip().lower()
        nom_new = str(b.get("nom") or "").strip() or em_new
        pwd_new = str(b.get("pass") or "")
        role_new = str(b.get("role") or "developer").strip().lower()
        if role_new not in ("developer", "admin", "user"):
            return json.dumps({"status": 400, "ok": False, "err": "Rôle invalide (developer, admin, user)."})
        if "@" not in em_new or len(pwd_new) < 8:
            return json.dumps({"status": 400, "ok": False, "err": "E-mail valide et mot de passe >= 8 caractères requis."})
        db_u = _charger_users()
        db_u[em_new] = {
            "nom": nom_new,
            "hash": _hash_pwd(em_new, pwd_new),
            "verified": True,
            "role": role_new,
            "created_by_admin": True,
            "date": datetime.datetime.now().strftime("%d/%m/%Y %H:%M")
        }
        _sauver_users(db_u)
        return json.dumps({"status": 200, "ok": True, "msg": f"Compte spécial {em_new} ({role_new}) créé."})
    if cmd == "admin_set_role":
        if not _est_admin(tk):
            return json.dumps({"status": 403, "ok": False, "err": "Accès réservé à l'Administrateur."})
        em_tgt = str(b.get("email") or "").strip().lower()
        role_tgt = str(b.get("role") or "").strip().lower()
        if role_tgt not in ("user", "developer", "admin"):
            return json.dumps({"status": 400, "ok": False, "err": "Rôle invalide."})
        db_u = _charger_users()
        if em_tgt not in db_u:
            return json.dumps({"status": 404, "ok": False, "err": "Utilisateur introuvable."})
        db_u[em_tgt]["role"] = role_tgt
        _sauver_users(db_u)
        return json.dumps({"status": 200, "ok": True, "msg": f"Rôle de {em_tgt} mis à jour : {role_tgt}."})
    if str(b.get("path", "")).endswith("DonneesSource.txt"):
        for d_ds in _get_live_dirs():
            fp_ds = os.path.join(d_ds, "DonneesSource.txt")
            if os.path.isfile(fp_ds):
                with open(fp_ds, "r", encoding="utf-8", errors="replace") as f:
                    return json.dumps({"status": 200, "text": f.read()})
        h_fallback = str(globals().get("HEURE_CENTRALE_BVMT") or ("15:00:00" if EST_ARCHIVE_FINALE_ENGAGEE else "15:00:00"))
        return json.dumps({"status": 200, "text": "SbeMarket SheetValeur;Heure\nCONFIG_SYSTEM;" + h_fallback})
    if cmd in ("save_user_preset", "list_user_presets", "delete_user_preset"):
        u_info = _TOKENS_ACTIFS.get(tk)
        u_login = str((u_info.get("login") or u_info.get("user") or u_info.get("username") or tk[:12]) if isinstance(u_info, dict) else str(u_info or tk[:12])).strip()
        safe_u = "".join(c for c in u_login if c.isalnum() or c in ("_", "-", ".")) or "user"
        p_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "user_presets")
        os.makedirs(p_dir, exist_ok=True)
        fp_u = os.path.join(p_dir, f"presets_{safe_u}.json")
        if not os.path.isfile(fp_u):
            tk_g, repo_g = _hf_data_cfg()
            if tk_g and repo_g:
                try:
                    from huggingface_hub import hf_hub_download
                    dl_p = hf_hub_download(repo_id=repo_g, filename=f"user_presets/presets_{safe_u}.json", repo_type="dataset", token=tk_g)
                    shutil.copyfile(dl_p, fp_u)
                except Exception as _ch_err:
                    ch_gerer_erreur("app.py:L4880", _ch_err)
        presets = []
        if os.path.isfile(fp_u):
            try:
                with open(fp_u, "r", encoding="utf-8") as rf:
                    presets = json.load(rf)
            except Exception as _ch_e_309:
                _ch_log_exc("frontal_services_server.py:L309", _ch_e_309)
                presets = []
        if cmd == "save_user_preset":
            item = b.get("preset") or {}
            pid = str(item.get("id") or f"pr_{int(time.time()*1000)}")
            item["id"] = pid
            item["updated_at"] = time.strftime("%d/%m/%Y %H:%M")
            presets = [x for x in presets if str(x.get("id")) != pid]
            presets.insert(0, item)
            with open(fp_u, "w", encoding="utf-8") as wf:
                json.dump(presets[:100], wf, ensure_ascii=False, indent=2)
            _push_fichier_gh(f"user_presets/presets_{safe_u}.json", fp_u, f"Preset prive {safe_u}")
            return json.dumps({"status": 200, "presets": presets})
        if cmd == "delete_user_preset":
            pid = str(b.get("preset_id") or "")
            presets = [x for x in presets if str(x.get("id")) != pid]
            with open(fp_u, "w", encoding="utf-8") as wf:
                json.dump(presets, wf, ensure_ascii=False, indent=2)
            _push_fichier_gh(f"user_presets/presets_{safe_u}.json", fp_u, f"Suppression preset {safe_u}")
            return json.dumps({"status": 200, "presets": presets})
        return json.dumps({"status": 200, "presets": presets})

    if cmd == "multi_agg":
        return json.dumps({"status": 200, "bougies": _calculer_multi_rapide(str(b.get("ticker", "")))})
    if cmd == "chat_upload_media":
        raw_url = str(b.get("data_url", "")).strip()
        if not raw_url or len(raw_url) > 4_200_000:
            return json.dumps({"status": 400, "err": "Fichier trop volumineux (max 3 Mo)"})
        head_low = raw_url[:80].lower()
        b64_data = raw_url.split(",", 1)[1] if "," in raw_url else raw_url
        if "audio/webm" in head_low: ext = "audio.webm"
        elif "audio/ogg" in head_low: ext = "ogg"
        elif "audio/mpeg" in head_low or "audio/mp3" in head_low: ext = "mp3"
        elif "video/mp4" in head_low: ext = "mp4"
        elif "video/webm" in head_low: ext = "video.webm"
        elif "jpeg" in head_low or "jpg" in head_low: ext = "jpg"
        else: ext = "png"
        media_id = f"media_{int(time.time() * 1000)}_{os.urandom(3).hex()}.{ext}"
        fp_m = os.path.join(_CHAT_MEDIA_DIR, media_id)
        with open(fp_m, "wb") as fm:
            fm.write(base64.b64decode(b64_data))
        # Audio/Video stockes sur HF Dataset (0 impact quota GitHub/Neon)
        if ext.endswith(("webm", "ogg", "mp3", "mp4")):
            tk_g, repo_g = _hf_data_cfg()
            if tk_g and repo_g:
                try:
                    from huggingface_hub import HfApi
                    HfApi().upload_file(path_or_fileobj=fp_m, path_in_repo=f"chat_media/{media_id}", repo_id=repo_g, repo_type="dataset", token=tk_g, commit_message=f"Media AV {media_id}")
                except Exception as _e_av:
                    ch_gerer_erreur("frontal_services_server.py:upload_av", _e_av)
        else:
            _push_fichier_gh(f"chat_media/{media_id}", fp_m, f"Media forum {media_id}")
        return json.dumps({"status": 200, "media_id": media_id})

    if cmd == "chat_get_media":
        mid = os.path.basename(str(b.get("media_id", "")).strip())
        force_dl = bool(b.get("force", False))
        fp_m = os.path.join(_CHAT_MEDIA_DIR, mid)
        if force_dl or not os.path.isfile(fp_m):
            tk_g, repo_g = _hf_data_cfg()
            if tk_g and repo_g and mid:
                try:
                    from huggingface_hub import hf_hub_download
                    dl_m = hf_hub_download(repo_id=repo_g, filename=f"chat_media/{mid}", repo_type="dataset", token=tk_g)
                    shutil.copyfile(dl_m, fp_m)
                except Exception as _ch_err:
                    ch_gerer_erreur("app.py:L4936", _ch_err)
        if os.path.isfile(fp_m):
            mime = "audio/webm" if mid.endswith(".audio.webm") else ("video/webm" if mid.endswith(".video.webm") or mid.endswith(".webm") else ("video/mp4" if mid.endswith(".mp4") else ("audio/ogg" if mid.endswith(".ogg") else ("audio/mpeg" if mid.endswith(".mp3") else ("application/pdf" if mid.endswith(".pdf") else ("text/csv" if mid.endswith(".csv") else ("application/vnd.openxmlformats-officedocument.spreadsheetml.sheet" if mid.endswith(".xlsx") else ("image/jpeg" if mid.endswith(".jpg") else "image/png"))))))))
            with open(fp_m, "rb") as rf:
                b64_out = base64.b64encode(rf.read()).decode("ascii")
            xlsx_rows = _lire_xlsx_table(fp_m) if mid.endswith(".xlsx") else None
            pdf_th = _generer_miniature_pdf_b64(mid) if mid.endswith(".pdf") else None
            pdf_pages = []
            if mid.endswith(".pdf"):
                try:
                    try:
                        import pymupdf as _mupdf
                    except Exception as _ch_e_387:
                        _ch_log_exc("frontal_services_server.py:L387", _ch_e_387)
                        import fitz as _mupdf
                    _doc_p = _mupdf.open(fp_m)
                    for _pno in range(min(len(_doc_p), 30)):
                        _pg = _doc_p.load_page(_pno)
                        _zm = min(1.8, 900.0 / max(1.0, _pg.rect.width))
                        _px = _pg.get_pixmap(matrix=_mupdf.Matrix(_zm, _zm), clip=_pg.rect, alpha=False)
                        pdf_pages.append("data:image/png;base64," + base64.b64encode(_px.tobytes("png")).decode("ascii"))
                    _doc_p.close()
                except Exception as _ep:
                    print("[!] Erreur rendu pages PDF:", _ep)
            return json.dumps({"status": 200, "data_url": f"data:{mime};base64,{b64_out}", "rows": xlsx_rows, "pdf_thumb": pdf_th, "pages": pdf_pages})
        return json.dumps({"status": 404, "err": "Média introuvable"})

    if cmd == "chat_edit":
        msg_id = str(b.get("id", "")).strip()
        nouv_txt = str(b.get("text", "")).strip()
        nouv_sent = str(b.get("sentiment", "")).strip().upper()
        req_email = _email_depuis_token(tk)
        if not msg_id or not nouv_txt or len(nouv_txt) > 1500:
            return json.dumps({"status": 400, "err": "Texte invalide"})
        with _CHAT_LOCK:
            msgs = _charger_messages_chat()
            trouve = False
            for m in msgs:
                if str(m.get("id")) == msg_id:
                    owner = str(m.get("owner_email") or "").strip().lower()
                    if owner and req_email != owner and req_email not in _ADMIN_EMAILS:
                        return json.dumps({"status": 403, "err": "Non autorisé à modifier ce message"})
                    m["text"] = nouv_txt
                    if nouv_sent in ("HAUSSIER", "BAISSIER", "NEUTRE"):
                        m["sentiment"] = nouv_sent
                    m["edited"] = datetime.datetime.now().strftime("%d/%m %H:%M")
                    trouve = True
                    break
            if not trouve:
                return json.dumps({"status": 404, "err": "Message introuvable"})
            _sauver_messages_chat(msgs)
            try:
                _bus_c = globals().setdefault('_CH_LIVE_BUS', {'seq': 0, 'events': [], 'cond': threading.Condition()})
                with _bus_c['cond']:
                    _bus_c['seq'] += 1
                    _bus_c['events'].append({'seq': _bus_c['seq'], 'type': 'chat_msg', 'json': json.dumps({'salon': m.get('salon', 'general'), 'id': msg_id}, ensure_ascii=False)})
                    if len(_bus_c['events']) > 400: del _bus_c['events'][:-300]
                    _bus_c['cond'].notify_all()
            except Exception as _ch_err:
                ch_gerer_erreur("app.py:L4994", _ch_err)
        return json.dumps({"status": 200})

    if cmd == "chat_delete":
        msg_id = str(b.get("id", "")).strip()
        req_email = _email_depuis_token(tk)
        with _CHAT_LOCK:
            msgs = _charger_messages_chat()
            nouv_msgs = []
            supprime = False
            for m in msgs:
                if str(m.get("id")) == msg_id:
                    owner = str(m.get("owner_email") or "").strip().lower()
                    if owner and req_email != owner and req_email not in _ADMIN_EMAILS:
                        return json.dumps({"status": 403, "err": "Suppression refusée"})
                    supprime = True
                    continue
                nouv_msgs.append(m)
            if not supprime:
                return json.dumps({"status": 404, "err": "Message introuvable"})
            _sauver_messages_chat(nouv_msgs)
        return json.dumps({"status": 200})

    if cmd == "chat_list":
        salon = str(b.get("salon", "GENERAL")).strip().upper()
        limit = min(500, max(40, int(b.get("limit", 40))))
        req_email = _email_depuis_token(tk)
        is_admin = req_email in _ADMIN_EMAILS
        all_salon = [m for m in _charger_messages_chat() if m.get("salon", "GENERAL") == salon]
        out_msgs = []
        for m in all_salon[-limit:]:
            mc = dict(m)
            owner = str(mc.pop("owner_email", "") or "").strip().lower()
            mc["can_manage"] = bool(is_admin or (owner and owner == req_email))
            if mc.get("media_id") and mc["media_id"].endswith(".pdf"): mc["has_pdf_thumb"] = True; mc["pdf_thumb"] = _generer_miniature_pdf_b64(mc["media_id"])
            if not mc.get("preview_rows") and mc.get("media_id") and (mc["media_id"].endswith(".csv") or mc["media_id"].endswith(".xlsx")):
                mc["preview_rows"] = _extraire_mini_apercu(mc["media_id"])
            out_msgs.append(mc)
        tk_s, repo_s = _hf_data_cfg()
        return json.dumps({
            "status": 200,
            "messages": out_msgs,
            "total": len(all_salon),
            "is_admin": is_admin,
            "sync_info": f"{repo_s or 'NON_CONFIG'} ({globals().get('_LAST_GH_SYNC_STATUS', 'PostgreSQL Neon OK')})"
        })
    if cmd == "chat_set_pseudo":
        nouv_pseudo = re.sub(r"[^a-zA-Z0-9_\-\.]", "", str(b.get("pseudo", "")).strip())[:24]
        if len(nouv_pseudo) < 3:
            return json.dumps({"status": 400, "err": "Pseudo trop court (3 à 24 caractères)"})
        user_info = _TOKENS_ACTIFS.get(tk)
        email_u = user_info.get("email", "") if isinstance(user_info, dict) else (user_info if isinstance(user_info, str) else "")
        if isinstance(user_info, dict):
            user_info["pseudo"] = nouv_pseudo
            user_info["nom"] = nouv_pseudo
        if email_u and "_charger_users_db" in globals() and "_sauver_users_db" in globals():
            try:
                db_u = _charger_users()
                if email_u in db_u and isinstance(db_u[email_u], dict):
                    db_u[email_u]["pseudo"] = nouv_pseudo
                    _sauver_users(db_u)
            except Exception as _ch_err:
                ch_gerer_erreur("app.py:L5055", _ch_err)
        return json.dumps({"status": 200, "pseudo": nouv_pseudo})

    if cmd == "chat_post":
        _flood_map = globals().setdefault("_CH_CHAT_FLOOD_TS", {})
        _flood_key = str(tk or getattr(self, "client_address", ["anon"])[0] or "anon")
        _now_f = time.time()
        if (_now_f - float(_flood_map.get(_flood_key, 0.0))) < 1.5:
            return json.dumps({"status": 429, "err": "Veuillez patienter 1.5s entre deux messages."})
        _flood_map[_flood_key] = _now_f
        texte = str(b.get("text", "")).strip()
        if not texte or len(texte) > 1000:
            return json.dumps({"status": 400, "err": "Message vide ou trop long (max 1000 caractères)"})
        salon = str(b.get("salon", "GENERAL")).strip().upper()
        sentiment = str(b.get("sentiment", "NEUTRE")).strip().upper()
        quote = str(b.get("quote", "")).strip()[:160]
        ticker_tag = str(b.get("ticker_tag", "")).strip()[:80]
        user_info = _TOKENS_ACTIFS.get(tk)
        auteur = str(b.get("pseudo_client", "")).strip()[:24]
        email_u = ""
        if isinstance(user_info, dict):
            email_u = str(user_info.get("email") or "").strip()
            auteur = str(user_info.get("pseudo") or user_info.get("nom") or user_info.get("username") or auteur).strip()
        elif isinstance(user_info, str):
            email_u = user_info.strip()
        if not auteur and email_u and "_charger_users_db" in globals():
            try:
                db_u = _charger_users()
                rec = db_u.get(email_u) or {}
                auteur = str(rec.get("pseudo") or rec.get("nom") or "").strip()
            except Exception as _ch_err:
                ch_gerer_erreur("app.py:L5086", _ch_err)
        if not auteur or len(auteur) < 2:
            auteur = email_u.partition("@")[0] if "@" in email_u else (email_u or "Membre")
        with _CHAT_LOCK:
            msgs = _charger_messages_chat()
            nouv = {
                "id": str(int(time.time() * 1000)),
                "auteur": auteur,
                "salon": salon,
                "sentiment": sentiment,
                "quote": quote,
                "ticker_tag": ticker_tag,
                "owner_email": _email_depuis_token(tk), "media_name": str(b.get("media_name", "")).strip()[:80], "media_id": (_mid_new := _enregistrer_media_direct(b.get("media_data_url", ""), str(b.get("media_name", ""))) or str(b.get("media_id", "")).strip()[:80]), "preview_rows": (None if _mid_new.endswith(".pdf") else _extraire_mini_apercu(_mid_new)),
                "text": texte,
                "heure": datetime.datetime.now().strftime("%d/%m %H:%M")
            }
            msgs.append(nouv)
            _sauver_messages_chat(msgs)
        return json.dumps({"status": 200, "message": nouv})

    return None
