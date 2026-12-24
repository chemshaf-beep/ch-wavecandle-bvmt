import sys
# -*- coding: utf-8 -*-
"""
quant_data_server.py — Serveur 1 Spécialisé : Données Boursières, Calculs Quantitatifs & Référentiel Prédictif BVMT
Utilisé à l'identique par app_windows.py (local) et app.py (HF Space Frontal).
"""
import os, sys, json, time, sqlite3
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)
import config_adresses as ca

_CACHE_REF_PRED = {"ts": 0.0, "db": "", "payload": None}

def _pas_cotation_bvmt(prix, comp=""):
    if "DROIT" in str(comp or "").upper():
        return 0.01
    if prix < 10.0: return 0.01
    if prix < 50.0: return 0.02
    if prix < 100.0: return 0.05
    return 0.10

def _arrondir_pas(val, pas):
    return round(round(val / pas) * pas, 3)

def construire_referentiel_predictif(db_path=None, force=False):
    db_fp = db_path or os.path.join(BASE_DIR, ca.ADRESSES["DB_SQLITE_REL"].replace("/", os.sep))
    now_t = time.time()
    if not force and _CACHE_REF_PRED["payload"] is not None and _CACHE_REF_PRED["db"] == db_fp and (now_t - _CACHE_REF_PRED["ts"]) < 300:
        return _CACHE_REF_PRED["payload"]
    if not os.path.isfile(db_fp):
        return {"ok": False, "err": "Base SQLite introuvable", "items": []}

    uri = f"file:{db_fp.replace(chr(92), '/')}?mode=ro"
    con = sqlite3.connect(uri, uri=True, timeout=5.0)
    rows_m = con.execute("SELECT isin, compartiment, valeur, cours, cmp, payload_json FROM marche_580 ORDER BY seq_id ASC").fetchall()

    fond_map = {}
    try:
        for r in con.execute("SELECT isin, val_group, flottant, div_previsionnel, per, roe, pbk, div_yield, ost_date, ost_type, part_maj_pct, score_predictif FROM fondamentaux_predictifs_bvmt").fetchall():
            fond_map[str(r[0] or "").strip()] = {
                "val_group": int(r[1] or 0), "flottant": float(r[2] or 0.0), "div_prev": float(r[3] or 0.0),
                "per": float(r[4] or 0.0), "roe": float(r[5] or 0.0), "pbk": float(r[6] or 0.0),
                "div_yield": float(r[7] or 0.0), "ost_date": str(r[8] or ""), "ost_type": str(r[9] or ""),
                "part_maj": float(r[10] or 0.0), "score_fond": float(r[11] or 0.0)
            }
    except Exception as _e_ast:
        sys.stderr.write(f"[ERR:quant_data_server.py:L48] {_e_ast}\n")

    mom_map = {}
    try:
        for tk_s, var_s, imb_s in con.execute("SELECT valeur, AVG(variation), AVG(imbalance_carnet) FROM (SELECT valeur, variation, imbalance_carnet FROM synthese_cloture ORDER BY seance_iso DESC LIMIT 3000) GROUP BY UPPER(valeur)").fetchall():
            mom_map[str(tk_s or "").strip().upper()] = (round(float(var_s or 0.0), 3), round(float(imb_s or 0.0), 3))
    except Exception as _e_ast:
        sys.stderr.write(f"[ERR:quant_data_server.py:L55] {_e_ast}\n")

    qtes_map, blocs_map, dirs_map, freq_map = {}, {}, {}, {}
    try:
        last_s = con.execute("SELECT MAX(seance_iso) FROM ticks_live WHERE cours > 0 AND delta_qte > 0").fetchone()[0]
        if last_s:
            for tk_h, dq_h, st_h, nat_h in con.execute("SELECT valeur, delta_qte, statut, nature_operation FROM ticks_live WHERE seance_iso=? AND cours > 0 AND delta_qte > 0 ORDER BY idx ASC", (last_s,)).fetchall():
                ku = str(tk_h or "").strip().upper()
                if not ku: continue
                qv = int(max(1, round(float(dq_h or 1))))
                freq_map[ku] = freq_map.get(ku, 0) + 1
                if "Bloc" in str(nat_h or "") or qv >= 1000:
                    if len(blocs_map.get(ku, [])) < 12: blocs_map.setdefault(ku, []).append(qv)
                else:
                    if len(qtes_map.get(ku, [])) < 24: qtes_map.setdefault(ku, []).append(qv)
                if len(dirs_map.get(ku, [])) < 24:
                    dirs_map.setdefault(ku, []).append(1 if "ACH" in str(st_h or "").upper() else (-1 if "VEN" in str(st_h or "").upper() else 0))
    except Exception as _e_ast:
        sys.stderr.write(f"[ERR:quant_data_server.py:L73] {_e_ast}\n")
    con.close()

    items = []
    for isin, comp, val, cours, cmp_v, pj in rows_m:
        obj = json.loads(pj) if pj else {}
        ref_p = float(obj.get("Clôture préc.") or obj.get("Cours") or cours or 10.0)
        if ref_p <= 0: ref_p = 10.0
        comp_s = comp or "Négociation continue"
        fd = fond_map.get(str(isin or "").strip(), {})
        grp = int(fd.get("val_group") or 0)
        if grp <= 0:
            cu = comp_s.upper()
            grp = 81 if "INDICE" in cu else (32 if "DROIT" in cu else (21 if "OBLIGATION" in cu else (12 if "FIXING" in cu else 11)))
        pas = _pas_cotation_bvmt(ref_p, comp_s)
        sh = float(obj.get("S. Haut") or 0.0)
        sb = float(obj.get("S. Bas") or 0.0)
        if sh <= ref_p or sb <= 0 or sb >= ref_p:
            marge = 0.15 if grp == 32 else (0.10 if grp in (21, 41) else 0.0609)
            sh = max(ref_p + pas, _arrondir_pas(ref_p * (1.0 + marge), pas))
            sb = max(0.01, _arrondir_pas(ref_p * (1.0 - marge), pas))
        ku = str(val or "").strip().upper()
        mom5, imb5 = mom_map.get(ku, (0.0, 0.0))
        sc_f = float(fd.get("score_fond", 0.0))
        sc_tot = round(max(-1.0, min(1.0, 0.65 * sc_f + 0.35 * max(-1.0, min(1.0, mom5 / 3.0)))), 4)
        items.append({
            "isin": isin or "", "valeur": val, "libelle": obj.get("Libellé") or val,
            "comp": comp_s, "grp": grp, "ref": ref_p, "sh": sh, "sb": sb, "pas": pas,
            "sc_fond": sc_f, "sc_pred": sc_tot, "mom5": mom5, "imb5": imb5,
            "per": fd.get("per", 0.0), "roe": fd.get("roe", 0.0), "pbk": fd.get("pbk", 0.0),
            "dy": fd.get("div_yield", 0.0), "flot": fd.get("flottant", 0.0), "ost": fd.get("ost_date", ""),
            "poids": max(1, freq_map.get(ku, 1)),
            "qtes": qtes_map.get(ku, [50, 100, 150, 250, 500]),
            "blocs": blocs_map.get(ku, [1000, 1500, 2500]),
            "dirs": dirs_map.get(ku, [1, 1, 0, -1])
        })

    res = {"ok": True, "ts": datetime.now().isoformat(), "count": len(items), "items": items}
    _CACHE_REF_PRED.update({"ts": now_t, "db": db_fp, "payload": res})
    return res

if __name__ == "__main__":
    d = construire_referentiel_predictif(force=True)
    ab = next((x for x in d["items"] if x["valeur"] == "AMEN BANK"), None)
    print(f"[QUANT-SERVER-OK] {d['count']} valeurs | taille JSON={len(json.dumps(d))//1024} Ko | AMEN BANK={ab}")
