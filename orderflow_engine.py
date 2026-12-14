# -*- coding: utf-8 -*-
# === [TABLEAU_INDEX_ARCHITECTURE_DEBUT] ===
# FICHIER : orderflow_engine.py | Moteur Microstructure Order Flow BVMT (Lee-Ready 6 niveaux, WOBI pondere, detection icebergs/sweeps, heartbeat WAL)
# TOTAL   : 291 lignes | 7 definitions principales (Recherche rapide : Ctrl+F [IDX-])
# ----------------------------------------------------------------------------------------------------
# [IDX-001] L20    : _db_path()
# [IDX-002] L26    : init_tables_orderflow(conn)
# [IDX-003] L69    : evaluer_etat_flux(conn)
# [IDX-004] L120   : qualifier_tick_lee_ready_6n(prix, bid_ref, ask_ref, prix_prev, cmp_val, ...)
# [IDX-005] L165   : calculer_wobi_reglementaire(limites, s_bas, s_haut, d_bas, d_haut)
# [IDX-006] L216   : detecter_nature_et_alertes(prev_lims, curr_lims, dq, prix_exec, sens_lr, ...)
# [IDX-007] L273   : publier_heartbeat_flux(source_mode, statut_detail, raison_bascule)
# === [TABLEAU_INDEX_ARCHITECTURE_FIN] ===
import os, json, time, sqlite3
from datetime import datetime

POIDS_WOBI = (1.0, 0.7, 0.5, 0.3, 0.2)
HEARTBEAT_TIMEOUT_SEC = 15.0

def _db_path():
    base = os.path.dirname(os.path.abspath(__file__))
    hist = os.path.join(base, "Historique")
    os.makedirs(hist, exist_ok=True)
    return os.path.join(hist, "bvmt_live.db")

def init_tables_orderflow(conn):
    try:
        conn.execute("CREATE TABLE IF NOT EXISTS meta_session (cle TEXT PRIMARY KEY, valeur TEXT)")
    except Exception:
        return
    conn.execute("""
        CREATE TABLE IF NOT EXISTS orderflow_alertes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            seance_iso TEXT,
            heure TEXT,
            isin TEXT,
            valeur TEXT,
            type_alerte TEXT,
            nature_ordre TEXT,
            sens TEXT,
            prix REAL,
            qte REAL,
            nb_paliers INTEGER,
            wobi_pct REAL,
            microprice REAL,
            details_json TEXT
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS orderflow_metrics (
            isin TEXT PRIMARY KEY,
            valeur TEXT,
            heure TEXT,
            wobi_pct REAL,
            microprice REAL,
            cto REAL,
            vto REAL,
            qte_achat_reg REAL,
            qte_vente_reg REAL,
            nb_hors_seuil INTEGER,
            derniere_nature TEXT,
            derniere_regle_lr TEXT,
            derniere_alerte TEXT,
            updated_ts REAL
        )
    """)
    conn.execute("CREATE INDEX IF NOT EXISTS idx_of_alertes_isin ON orderflow_alertes(isin, id DESC)")

def evaluer_etat_flux(conn=None):
    """Retourne l etat courant du flux avec bascule et retour automatique FULL_SBE <-> FALLBACK_22COL."""
    own_conn = conn is None
    if own_conn:
        conn = sqlite3.connect(_db_path(), timeout=5.0)
    try:
        init_tables_orderflow(conn)
        now_ts = time.time()
        row_hb = conn.execute("SELECT valeur FROM meta_session WHERE cle='full_sbe_heartbeat'").fetchone()
        hb_ts = float(row_hb[0]) if row_hb and row_hb[0] else 0.0
        age_sec = round(now_ts - hb_ts, 2) if hb_ts > 0 else 9999.0
        full_actif = (hb_ts > 0 and age_sec <= HEARTBEAT_TIMEOUT_SEC)

        row_st = conn.execute("SELECT valeur FROM meta_session WHERE cle='flux_status_json'").fetchone()
        st_obj = json.loads(row_st[0]) if row_st and row_st[0] else {}

        if full_actif:
            return {
                "ok": True,
                "source_active": "FULL_SBE",
                "alerte_dev": False,
                "raison": "NOMINAL_580_CARNET_5L",
                "heartbeat_age_sec": age_sec,
                "heure": datetime.now().strftime("%H:%M:%S"),
                "detail": st_obj.get("detail", "Flux complet WebSocket/Bearer 5 limites actif")
            }
        else:
            raison = st_obj.get("raison_bascule") or ("SESSION_FULL_SBE_NON_OUVERTE" if hb_ts == 0 else f"HEARTBEAT_EXPIRE_{age_sec}s")
            return {
                "ok": True,
                "source_active": "FALLBACK_22COL",
                "alerte_dev": True,
                "raison": raison,
                "heartbeat_age_sec": age_sec,
                "heure": datetime.now().strftime("%H:%M:%S"),
                "detail": st_obj.get("detail", "Relais automatique sur flux public 22 colonnes (retour auto des disponibilite FULL_SBE)")
            }
    except Exception as e:
        return {
            "ok": False,
            "source_active": "FALLBACK_22COL",
            "alerte_dev": True,
            "raison": f"ERREUR_LECTURE_WAL: {e}",
            "heartbeat_age_sec": 9999.0,
            "heure": datetime.now().strftime("%H:%M:%S"),
            "detail": ""
        }
    finally:
        if own_conn:
            conn.close()

def qualifier_tick_lee_ready_6n(prix, bid_ref, ask_ref, prix_prev, cmp_val, cv_val, prev_sens="NEUTRE", delta_qte=0.0, delta_vol=0.0):
    """Qualification unifiee Lee-Ready 6N + ATP multi-niveaux (delta_vol / delta_qte) + inertie de vague -> (sens, regle)."""
    try:
        px = float(prix or 0.0)
        dq = float(delta_qte or 0.0)
        dv = float(delta_vol or 0.0)
        px_exec = round(dv / dq, 3) if (dq > 0.0 and dv > 0.0) else px
        b1 = float(bid_ref or 0.0)
        a1 = float(ask_ref or 0.0)
        prev_p = float(prix_prev or 0.0)
        cv = float(cv_val or 0.0)
        cmp_v = float(cmp_val or 0.0)
        ancien = str(prev_sens or "NEUTRE").strip().upper()
        if ancien not in ("ACHAT", "VENTE"):
            ancien = "NEUTRE"

        sens = "NEUTRE"
        regle = "LR_NEUTRE"
        if a1 > 0.0 and px_exec > a1:
            sens, regle = "ACHAT", "ATP_MULTI_ASK"
        elif b1 > 0.0 and px_exec < b1:
            sens, regle = "VENTE", "ATP_MULTI_BID"
        elif a1 > 0.0 and px_exec >= a1:
            sens, regle = "ACHAT", "N1_ASK"
        elif b1 > 0.0 and px_exec <= b1:
            sens, regle = "VENTE", "N1_BID"
        else:
            ref_t1 = prev_p if prev_p > 0.0 else (cmp_v if cmp_v > 0.0 else cv)
            if ref_t1 > 0.0:
                if px_exec > ref_t1:
                    sens, regle = "ACHAT", "TICK_UP"
                elif px_exec < ref_t1:
                    sens, regle = "VENTE", "TICK_DOWN"
                elif ancien in ("ACHAT", "VENTE"):
                    sens, regle = ancien, "INERTIE_VAGUE"
            elif cv > 0.0 and px_exec != cv:
                sens = "ACHAT" if px_exec > cv else "VENTE"
                regle = "REF_CV"

        if sens == "NEUTRE" and ancien in ("ACHAT", "VENTE"):
            sens, regle = ancien, "INERTIE_VAGUE"
        return sens, regle
    except Exception:
        return "NEUTRE", "ERR_FALLBACK"

def calculer_wobi_reglementaire(limites, s_bas, s_haut, d_bas=0.0, d_haut=0.0):
    """Calcule le WOBI pondere [1.0, 0.7, 0.5, 0.3, 0.2] et le Microprice
    en excluant strictement les ordres hors fourchette reglementaire BVMT."""
    borne_min = max(x for x in (s_bas, d_bas, 0.001) if x > 0) if (s_bas > 0 or d_bas > 0) else 0.0
    candidats_max = [x for x in (s_haut, d_haut) if x > 0]
    borne_max = min(candidats_max) if candidats_max else 999999.0

    score_a, score_v = 0.0, 0.0
    qte_a_reg, qte_v_reg = 0.0, 0.0
    nb_hors = 0
    bid1_p, bid1_q, ask1_p, ask1_q = 0.0, 0.0, 0.0, 0.0

    for l in limites:
        sens = str(l.get("sens", "")).upper()
        rang = int(l.get("rang") or 0)
        prix = float(l.get("prix") or 0.0)
        qte = float(l.get("qte") or 0.0)
        if rang < 1 or rang > 5 or qte <= 0:
            continue
        if prix > 0 and (prix < borne_min - 1e-6 or prix > borne_max + 1e-6):
            nb_hors += 1
            continue
        w = POIDS_WOBI[rang - 1]
        if sens == "A":
            score_a += qte * w
            qte_a_reg += qte
            if rang == 1 and prix > 0:
                bid1_p, bid1_q = prix, qte
        elif sens == "V":
            score_v += qte * w
            qte_v_reg += qte
            if rang == 1 and prix > 0:
                ask1_p, ask1_q = prix, qte

    tot_w = score_a + score_v
    wobi_pct = round(((score_a - score_v) / tot_w) * 100.0, 2) if tot_w > 0 else 0.0
    if bid1_p > 0 and ask1_p > 0 and (bid1_q + ask1_q) > 0:
        microprice = round((bid1_p * ask1_q + ask1_p * bid1_q) / (bid1_q + ask1_q), 3)
    else:
        microprice = round(bid1_p or ask1_p or 0.0, 3)

    return {
        "wobi_pct": wobi_pct,
        "microprice": microprice,
        "qte_achat_reg": qte_a_reg,
        "qte_vente_reg": qte_v_reg,
        "nb_hors_seuil": nb_hors,
        "borne_min": borne_min,
        "borne_max": borne_max
    }

def detecter_nature_et_alertes(prev_lims, curr_lims, dq, prix_exec, sens_lr, etat_cot, heure_str):
    """Detecte ATP, OUV, ICEBERG, SPOOFING et VIDE_LIQUIDITE par comparaison avant/apres carnet."""
    alertes = []
    nature = "LIM"
    etat_u = str(etat_cot or "").strip().upper()
    if etat_u in ("2", "3", "P", "PRE", "PREOUV", "RESERVE", "R"):
        nature = "OUV"

    prev_a = {int(x["rang"]): x for x in prev_lims if x.get("sens") == "A"}
    prev_v = {int(x["rang"]): x for x in prev_lims if x.get("sens") == "V"}
    curr_a = {int(x["rang"]): x for x in curr_lims if x.get("sens") == "A"}
    curr_v = {int(x["rang"]): x for x in curr_lims if x.get("sens") == "V"}

    if dq > 0:
        cible_prev = prev_v if sens_lr == "ACHAT" else prev_a
        cible_curr = curr_v if sens_lr == "ACHAT" else curr_a
        paliers_touches = 0
        for r in range(1, 6):
            p_r = cible_prev.get(r)
            if not p_r or float(p_r.get("prix") or 0) <= 0:
                continue
            px_r = float(p_r["prix"])
            if (sens_lr == "ACHAT" and prix_exec >= px_r - 1e-6) or (sens_lr == "VENTE" and prix_exec <= px_r + 1e-6):
                paliers_touches += 1
        if paliers_touches >= 2:
            nature = "ATP"
            alertes.append(("SWEEP_ATP", "ATP", sens_lr, paliers_touches, f"Balayage {paliers_touches} paliers ({dq:.0f} titres @ {prix_exec:.3f})"))

        r1_p = cible_prev.get(1)
        r1_c = cible_curr.get(1)
        if r1_p and r1_c:
            q1_av = float(r1_p.get("qte") or 0)
            px1_av = float(r1_p.get("prix") or 0)
            px1_ap = float(r1_c.get("prix") or 0)
            q1_ap = float(r1_c.get("qte") or 0)
            if px1_av > 0 and abs(px1_av - px1_ap) < 1e-6 and dq > q1_av and q1_ap > 0:
                nature = "ICEBERG"
                alertes.append(("ABSORPTION_ICEBERG", "ICEBERG", sens_lr, 1, f"Rechargement cache @ {px1_av:.3f} (exec {dq:.0f} > aff {q1_av:.0f})"))

    if dq == 0:
        for side_lbl, p_map, c_map in (("ACHAT", prev_a, curr_a), ("VENTE", prev_v, curr_v)):
            p1, c1 = p_map.get(1), c_map.get(1)
            if p1:
                q_av = float(p1.get("qte") or 0)
                q_ap = float(c1.get("qte") or 0) if c1 and abs(float(c1.get("prix") or 0) - float(p1.get("prix") or 0)) < 1e-6 else 0.0
                if q_av >= 1000 and (q_av - q_ap) >= q_av * 0.75:
                    alertes.append(("RETRAIT_SPOOFING", "ANNUL", side_lbl, 1, f"Retrait {q_av - q_ap:.0f} titres {side_lbl} @ {float(p1.get('prix') or 0):.3f} sans execution"))

    for side_lbl, c_map in (("ACHAT", curr_a), ("VENTE", curr_v)):
        r1, r2 = c_map.get(1), c_map.get(2)
        if r1 and r2:
            p1, p2 = float(r1.get("prix") or 0), float(r2.get("prix") or 0)
            if p1 > 0 and p2 > 0 and abs(p1 - p2) / p1 >= 0.015:
                alertes.append(("VIDE_LIQUIDITE", "GAP", side_lbl, 2, f"Ecart carnet {side_lbl}: {p1:.3f} -> {p2:.3f}"))

    return nature, alertes

def publier_heartbeat_flux(source_mode, statut_detail, raison_bascule=""):
    try:
        conn = sqlite3.connect(_db_path(), timeout=5.0)
        init_tables_orderflow(conn)
        now_ts = time.time()
        if source_mode == "FULL_SBE":
            conn.execute("INSERT OR REPLACE INTO meta_session VALUES ('full_sbe_heartbeat', ?)", (f"{now_ts:.3f}",))
        payload = {
            "source": source_mode,
            "raison_bascule": raison_bascule,
            "ts": now_ts,
            "heure": datetime.now().strftime("%H:%M:%S"),
            "detail": statut_detail
        }
        conn.execute("INSERT OR REPLACE INTO meta_session VALUES ('flux_status_json', ?)", (json.dumps(payload, ensure_ascii=False),))
        conn.commit()
        conn.close()
    except Exception:
        pass
