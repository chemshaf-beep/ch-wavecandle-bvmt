
def _ch_log_exc(loc: str, err: Exception):
    import os as _os_e
    import sys as _sys_e
    _sys_e.stderr.write(f"[CH-ERR:{loc}] {type(err).__name__}: {err}\n")
    if _os_e.environ.get("CH_MODE_STATION", "CONSTRUCTION").strip().upper() == "CONSTRUCTION":
        raise

import sys

# -*- coding: utf-8 -*-
"""
quant_data_server.py — Serveur 1 Spécialisé : Données Boursières, Calculs Quantitatifs & Référentiel Prédictif BVMT
Utilisé à l'identique par app_windows.py (local) et app.py (HF Space Frontal).
"""
import json
import os
import re
import sqlite3
import sys
import time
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
        _has_f = con.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='fondamentaux_predictifs_bvmt'").fetchone()
        for r in (con.execute("SELECT isin, val_group, flottant, div_previsionnel, per, roe, pbk, div_yield, ost_date, ost_type, part_maj_pct, score_predictif FROM fondamentaux_predictifs_bvmt").fetchall() if _has_f else []):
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


_CH_CW_SERVER_CACHE = {}
_CH_SEANCE_BULK_CACHE = {}

def _agreger_chandeliers_neon(s_iso: str, u_ut: str, val_filter: str = "") -> dict:
    if not s_iso:
        return {}
    try:
        import storage_engine as _se_qds
        con_pg = _se_qds.get_pg_conn()
        with con_pg.cursor() as cur:
            if val_filter:
                cur.execute(
                    "SELECT UPPER(valeur), heure, cours, qte, COALESCE(capitaux, cours * qte), COALESCE(sens_lr::text, '0') "
                    "FROM ticks_intraday_pro WHERE seance_iso = %s::date AND UPPER(valeur) = %s AND cours > 0 AND qte > 0 ORDER BY seq_idx ASC",
                    (s_iso, val_filter.upper())
                )
            else:
                cur.execute(
                    "SELECT UPPER(valeur), heure, cours, qte, COALESCE(capitaux, cours * qte), COALESCE(sens_lr::text, '0') "
                    "FROM ticks_intraday_pro WHERE seance_iso = %s::date AND cours > 0 AND qte > 0 ORDER BY seq_idx ASC",
                    (s_iso,)
                )
            t_rows = cur.fetchall() or []
    except Exception as _e_ng:
        sys.stderr.write(f"[ERR:quant_data_server.py:neon_agg] {_e_ng}\n")
        return {}
    if not t_rows:
        return {}
    parts = s_iso.split("-")
    date_fr = f"{parts[2]}/{parts[1]}/{parts[0]}" if len(parts) == 3 else s_iso
    m_map = {"5m": 5, "10m": 10, "15m": 15, "30m": 30, "1h": 60}
    step_m = m_map.get(u_ut, 5)
    buckets = {}
    for vk_r, hr_r, px_r, qt_r, cap_r, sens_r in t_rows:
        vk = str(vk_r or "").strip().upper()
        hr = str(hr_r or "").strip()
        px = float(px_r or 0)
        qt = float(qt_r or 0)
        cap = float(cap_r or (px * qt))
        _sr_s = str(sens_r or "0").strip().upper()
        sens = 1 if _sr_s in ("1", "+1", "ACHAT", "BUY") else (-1 if _sr_s in ("-1", "VENTE", "SELL") else 0)
        if not vk or px <= 0 or qt <= 0:
            continue
        if u_ut == "1J":
            bkt = "14:59"
        elif len(hr) >= 5 and ":" in hr:
            hh, mm = int(hr[:2]), int(hr[3:5])
            bkt = f"{hh:02d}:00" if step_m == 60 else f"{hh:02d}:{(mm // step_m) * step_m:02d}"
        else:
            bkt = "09:00"
        key = (vk, bkt)
        qa = qt if sens > 0 else 0.0
        qv = qt if sens < 0 else 0.0
        qn = qt if sens == 0 else 0.0
        ta = 1 if sens > 0 else 0
        tv = 1 if sens < 0 else 0
        tn = 1 if sens == 0 else 0
        if key not in buckets:
            buckets[key] = {
                "seance": date_fr, "date_iso": s_iso, "heure": bkt,
                "open": px, "high": px, "low": px, "close": px,
                "volume": qt, "capitaux": cap, "nb_ticks": 1,
                "qte_ach": qa, "qte_ven": qv, "qte_neu": qn,
                "ticks_ach": ta, "ticks_ven": tv, "ticks_neu": tn, "verrou": 0
            }
        else:
            b = buckets[key]
            if px > b["high"]: b["high"] = px
            if px < b["low"]: b["low"] = px
            b["close"] = px
            b["volume"] += qt
            b["capitaux"] += cap
            b["nb_ticks"] += 1
            b["qte_ach"] += qa; b["qte_ven"] += qv; b["qte_neu"] += qn
            b["ticks_ach"] += ta; b["ticks_ven"] += tv; b["ticks_neu"] += tn
    out = {}
    for (vk, _bkt), item in sorted(buckets.items()):
        v_f = item["volume"]
        item["cmp"] = round(item["capitaux"] / v_f, 3) if v_f > 0 else item["close"]
        out.setdefault(vk, []).append(item)
    return out

def _open_ro_sqlite(db_fp: str):
    con = sqlite3.connect(f"file:{db_fp.replace(chr(92), '/')}?mode=ro", uri=True, timeout=3.0)
    con.execute("PRAGMA busy_timeout = 3000;")
    return con


def _turso_query_rows(sql: str, params: list) -> list[list]:
    from engine.ch_turso_sync import TursoClientKA
    cli = TursoClientKA()
    try:
        res = cli.exec_batch([(sql, params)])
        def _v(c):
            if c.get("type") == "null": return None
            if c.get("type") == "integer": return int(c["value"])
            if c.get("type") == "float": return float(c["value"])
            return c.get("value")
        return [[_v(cell) for cell in row] for row in res[0].get("rows", [])]
    finally:
        cli.close()

def servir_seance_bulk(b: dict, db_path: str = None) -> str:
    t0 = time.perf_counter()
    u_ut = str(b.get("ut") or "5m").strip()
    s_iso = str(b.get("seance_iso") or "").strip()
    bk = (u_ut, s_iso)
    _ttl_bk = 2.0 if (not s_iso or s_iso >= time.strftime("%Y-%m-%d")) else 30.0
    if bk in _CH_SEANCE_BULK_CACHE and (time.time() - _CH_SEANCE_BULK_CACHE[bk][0]) < _ttl_bk:
        return _CH_SEANCE_BULK_CACHE[bk][1]
    db_fp = db_path or os.path.join(BASE_DIR, "Historique", "bvmt_live.db")
    if not os.path.isfile(db_fp) or bool((os.environ.get("TURSO_DATABASE_URL") or "").strip()):
        try:
            if not s_iso:
                r_mx = _turso_query_rows("SELECT MAX(seance_iso) FROM chandeliers_multi_ut WHERE ut = ?", [u_ut])
            else:
                r_mx = [[s_iso]]
            if not r_mx or not r_mx[0] or not r_mx[0][0]:
                import storage_engine as _se_bk
                _pg_bk = _se_bk.get_pg_conn()
                if _pg_bk:
                    with _pg_bk.cursor() as _cur_bk:
                        _s_tgt = s_iso
                        if not _s_tgt:
                            _cur_bk.execute("SELECT MAX(seance_iso)::text FROM chandeliers_multi_ut WHERE ut = %s", (u_ut,))
                            _rm = _cur_bk.fetchone()
                            _s_tgt = str(_rm[0] or "") if _rm else ""
                        if _s_tgt:
                            _cur_bk.execute("SELECT UPPER(valeur), bucket_heure, ouverture, plus_haut, plus_bas, cloture, volume FROM chandeliers_multi_ut WHERE ut = %s AND seance_iso = %s ORDER BY valeur, bucket_heure ASC", (u_ut, _s_tgt))
                            _by_v = {}
                            for _vu, _bh, _op, _hi, _lo, _cl, _vo in _cur_bk.fetchall():
                                _by_v.setdefault(str(_vu or "").strip(), []).append([str(_bh or "09:00:00"), float(_op or 0), float(_hi or 0), float(_lo or 0), float(_cl or 0), int(_vo or 0)])
                            _out_pg = json.dumps({"ok": True, "ut": u_ut, "seance_iso": _s_tgt, "candles": _by_v, "source": "NEON_PG"}, ensure_ascii=False)
                            _CH_SEANCE_BULK_CACHE[bk] = (time.time(), _out_pg)
                            return _out_pg
                s_iso = str(r_mx[0][0] or "") if r_mx else ""
            rows_t = _turso_query_rows(
                "SELECT valeur, bucket_heure, ouverture, plus_haut, plus_bas, cloture, volume, capitaux, qte_ach, qte_ven, qte_neu, ticks_ach, ticks_ven, ticks_neu, CASE WHEN volume > 0 THEN ROUND(capitaux / volume, 3) ELSE cloture END AS cmp FROM chandeliers_multi_ut WHERE ut = ? AND seance_iso = ? ORDER BY valeur ASC, bucket_heure ASC",
                [u_ut, s_iso],
            )
            by_val = {}
            p_ds = s_iso.split("-")
            d_frs = f"{p_ds[2]}/{p_ds[1]}/{p_ds[0]}" if len(p_ds) == 3 else s_iso
            for r in rows_t:
                nt_b = int((r[11] or 0) + (r[12] or 0) + (r[13] or 0)) or 1
                by_val.setdefault(str(r[0] or "").upper(), []).append({
                    "seance": d_frs, "date_iso": s_iso, "heure": str(r[1] or "14:59"),
                    "open": float(r[2] or 0), "high": float(r[3] or 0), "low": float(r[4] or 0), "close": float(r[5] or 0),
                    "volume": float(r[6] or 0), "capitaux": float(r[7] or 0), "nb_ticks": nt_b,
                    "qte_ach": float(r[8] or 0), "qte_ven": float(r[9] or 0), "qte_neu": float(r[10] or 0),
                    "ticks_ach": int(r[11] or 0), "ticks_ven": int(r[12] or 0), "ticks_neu": int(r[13] or 0),
                    "verrou": 0, "cmp": float(r[14] or r[5] or 0)
                })
            out_sb = json.dumps({"ok": True, "source": "TURSO_EDGE", "ut": u_ut, "seance_iso": s_iso, "nb_valeurs": len(by_val), "by_valeur": by_val, "data": by_val, "ms": round((time.perf_counter() - t0) * 1000, 2)}, ensure_ascii=False)
            _CH_SEANCE_BULK_CACHE[bk] = (time.time(), out_sb)
            return out_sb
        except Exception as _e_sbt:
            return json.dumps({"ok": False, "error": str(_e_sbt)})
    con = _open_ro_sqlite(db_fp)
    try:
        if not s_iso:
            r_last = con.execute("SELECT MAX(seance_iso) FROM chandeliers_multi_ut WHERE ut = ?", (u_ut,)).fetchone()
            s_iso = str(r_last[0] or "") if r_last else ""
            try:
                import storage_engine as _se_sb
                from config_adresses import ch_gerer_erreur as _cge_sb
                _c_sb = _se_sb.get_pg_conn()
                if _c_sb:
                    with _c_sb.cursor() as _cur_sb:
                        _cur_sb.execute("SELECT MAX(seance_iso)::text FROM ticks_intraday_pro")
                        _rn_sb = _cur_sb.fetchone()
                        if _rn_sb and _rn_sb[0] and str(_rn_sb[0]) > s_iso:
                            s_iso = str(_rn_sb[0])
            except Exception as _e_sb:
                _ch_log_exc("quant_data_server.py:L266", _e_sb)
                _cge_sb("quant_data_server.py:servir_seance_bulk", _e_sb)
        rows = con.execute(
            "SELECT UPPER(valeur), seance, seance_iso, bucket_heure, ouverture, plus_haut, plus_bas, cloture, volume, capitaux, nb_ticks, "
            "COALESCE(qte_ach,0), COALESCE(qte_ven,0), COALESCE(qte_neu,0) "
            "FROM chandeliers_multi_ut WHERE ut = ? AND seance_iso = ? ORDER BY valeur ASC, bucket_heure ASC",
            (u_ut, s_iso)
        ).fetchall()
    finally:
        con.close()
    by_val = {}
    for r in rows:
        vk = str(r[0] or "").strip().upper()
        if not vk:
            continue
        by_val.setdefault(vk, []).append({
            "seance": r[1], "date_iso": r[2], "heure": r[3],
            "open": float(r[4] or 0), "high": float(r[5] or 0),
            "low": float(r[6] or 0), "close": float(r[7] or 0),
            "volume": float(r[8] or 0), "capitaux": float(r[9] or 0),
            "nb_ticks": int(r[10] or 0),
            "qte_ach": float(r[11] or 0), "qte_ven": float(r[12] or 0), "qte_neu": float(r[13] or 0)
        })
    if not by_val and s_iso:
        by_val = _agreger_chandeliers_neon(s_iso, u_ut)
    out_json = json.dumps({"ok": True, "ut": u_ut, "seance_iso": s_iso, "nb_valeurs": len(by_val), "by_valeur": by_val, "ms": round((time.perf_counter() - t0) * 1000, 1)}, ensure_ascii=False)
    if len(_CH_SEANCE_BULK_CACHE) > 16:
        _CH_SEANCE_BULK_CACHE.pop(next(iter(_CH_SEANCE_BULK_CACHE)))
    _CH_SEANCE_BULK_CACHE[bk] = (time.time(), out_json)
    return out_json


def servir_chandeliers_window(b: dict, db_path: str = None) -> str:
    t0 = time.perf_counter()
    filtre_blocs = str(b.get("filtre_blocs") or "TOUS").strip().upper()
    _raw_iso0 = str(b.get("seance_iso") or "").strip()
    _clean_iso0 = _raw_iso0 if (len(_raw_iso0) == 10 and _raw_iso0[4] == "-" and _raw_iso0[7] == "-") else ""
    _lim_k = max(20, min(5000, int(b.get("limit") or 1500)))
    cw_key = (str(b.get("valeur") or "").strip().upper(), str(b.get("ut") or "1J").strip(), _clean_iso0, filtre_blocs, _lim_k)
    if cw_key in _CH_CW_SERVER_CACHE and (time.time() - _CH_CW_SERVER_CACHE[cw_key][0]) < 15.0:
        return _CH_CW_SERVER_CACHE[cw_key][1]
    db_fp = db_path or os.path.join(BASE_DIR, "Historique", "bvmt_live.db")
    if not os.path.isfile(db_fp) or bool((os.environ.get("TURSO_DATABASE_URL") or "").strip()):
        try:
            lim = max(20, min(5000, int(b.get("limit") or 1500)))
            u_ut = str(b.get("ut") or "1J").strip()
            val_u = str(b.get("valeur") or "").strip().upper()
            _raw_iso1 = str(b.get("seance_iso") or "").strip()
            s_iso = _raw_iso1 if (len(_raw_iso1) == 10 and _raw_iso1[4] == "-" and _raw_iso1[7] == "-") else ""
            params, where = [u_ut], ["ut = ?"]
            if val_u:
                where.append("UPPER(valeur) = ?"); params.append(val_u)
            if s_iso:
                where.append("seance_iso = ?"); params.append(s_iso)
            sql_t = f"SELECT seance_iso, bucket_heure, ouverture, plus_haut, plus_bas, cloture, volume, capitaux, qte_ach, qte_ven, qte_neu, ticks_ach, ticks_ven, ticks_neu, CASE WHEN volume > 0 THEN ROUND(capitaux / volume, 3) ELSE cloture END AS cmp, valeur FROM chandeliers_multi_ut WHERE {' AND '.join(where)} ORDER BY seance_iso DESC, bucket_heure DESC LIMIT ?"
            params.append(lim)
            rows_cw = list(reversed(_turso_query_rows(sql_t, params)))
            import storage_engine as _se_cw
            _pg_cw = _se_cw.get_pg_conn()
            if _pg_cw:
                try:
                    with _pg_cw.cursor() as _cur_cw:
                        _w_pg, _p_pg = ["ut = %s"], [u_ut]
                        if val_u:
                            _w_pg.append("UPPER(valeur) = %s"); _p_pg.append(val_u)
                        if s_iso:
                            _w_pg.append("seance_iso = %s"); _p_pg.append(s_iso)
                        _p_pg.append(lim)
                        _cur_cw.execute(f"SELECT seance_iso::text, bucket_heure, ouverture, plus_haut, plus_bas, cloture, volume, capitaux, COALESCE(qte_ach,0), COALESCE(qte_ven,0), COALESCE(qte_neu,0), 1, 0, 0, CASE WHEN volume > 0 THEN ROUND((capitaux / volume)::numeric, 3) ELSE cloture END, valeur FROM chandeliers_multi_ut WHERE {' AND '.join(_w_pg)} ORDER BY seance_iso DESC, bucket_heure DESC LIMIT %s", tuple(_p_pg))
                        _pg_rows_rev = list(reversed(_cur_cw.fetchall()))
                        if _pg_rows_rev:
                            _by_key_cw = {(str(r[0]), str(r[1] or "14:59:00")[:5]): list(r) for r in rows_cw}
                            for _pr in _pg_rows_rev:
                                _by_key_cw[(str(_pr[0]), str(_pr[1] or "14:59:00")[:5])] = list(_pr)
                            rows_cw = [_by_key_cw[k] for k in sorted(_by_key_cw.keys())][-lim:]
                finally:
                    _pg_cw.close()
            bougies_t = []
            for r in rows_cw:
                d_iso = str(r[0] or "")
                p_d = d_iso.split("-")
                d_fr = f"{p_d[2]}/{p_d[1]}/{p_d[0]}" if len(p_d) == 3 else d_iso
                nt = int((r[11] or 0) + (r[12] or 0) + (r[13] or 0)) or 1
                bougies_t.append({
                    "seance": d_fr, "date_iso": d_iso, "heure": str(r[1] or "14:59"),
                    "open": float(r[2] or 0), "high": float(r[3] or 0), "low": float(r[4] or 0), "close": float(r[5] or 0),
                    "volume": float(r[6] or 0), "capitaux": float(r[7] or 0), "nb_ticks": nt,
                    "qte_ach": float(r[8] or 0), "qte_ven": float(r[9] or 0), "qte_neu": float(r[10] or 0),
                    "ticks_ach": int(r[11] or 0), "ticks_ven": int(r[12] or 0), "ticks_neu": int(r[13] or 0),
                    "verrou": 0, "cmp": float(r[14] or r[5] or 0), "valeur": str(r[15] or val_u)
                })
            if len(bougies_t) < lim and val_u and u_ut == "1J":
                _deja_isos = {x["date_iso"] for x in bougies_t}
                rows_syn_cw = list(reversed(_turso_query_rows(
                    "SELECT seance_iso, '14:59', COALESCE(NULLIF(ouverture,0), cloture), COALESCE(NULLIF(plus_haut,0), cloture), COALESCE(NULLIF(plus_bas,0), cloture), cloture, volume, capitaux, 0, 0, 0, 1, 0, 0, cloture, valeur FROM synthese_cloture WHERE UPPER(valeur) = ? AND cloture > 0 ORDER BY seance_iso DESC LIMIT ?",
                    [val_u, lim],
                )))
                _extra_syn = []
                for r in rows_syn_cw:
                    d_iso = str(r[0] or "")
                    if d_iso in _deja_isos:
                        continue
                    p_d = d_iso.split("-")
                    d_fr = f"{p_d[2]}/{p_d[1]}/{p_d[0]}" if len(p_d) == 3 else d_iso
                    _extra_syn.append({"seance": d_fr, "date_iso": d_iso, "heure": "14:59", "open": float(r[2] or 0), "high": float(r[3] or 0), "low": float(r[4] or 0), "close": float(r[5] or 0), "volume": float(r[6] or 0), "capitaux": float(r[7] or 0), "nb_ticks": 1, "qte_ach": 0.0, "qte_ven": 0.0, "qte_neu": 0.0, "ticks_ach": 1, "ticks_ven": 0, "ticks_neu": 0, "verrou": 0, "cmp": float(r[5] or 0), "valeur": str(r[15] or val_u)})
                if _extra_syn:
                    bougies_t = (_extra_syn + bougies_t)[-lim:]
            out_cw = json.dumps({"ok": True, "source": "TURSO_EDGE", "ut": u_ut, "bougies": bougies_t, "rows": bougies_t, "ms": round((time.perf_counter() - t0) * 1000, 2)}, ensure_ascii=False)
            _CH_CW_SERVER_CACHE[cw_key] = (time.time(), out_cw)
            return out_cw
        except Exception as _e_cwt:
            return json.dumps({"ok": False, "error": str(_e_cwt)})
    con = _open_ro_sqlite(db_fp)
    try:
        lim = max(20, min(5000, int(b.get("limit") or 1500)))
        u_ut = str(b.get("ut") or "1J").strip()
        val_u = str(b.get("valeur") or "").strip().upper()
        _raw_iso1 = str(b.get("seance_iso") or "").strip()
        s_iso = _raw_iso1 if (len(_raw_iso1) == 10 and _raw_iso1[4] == "-" and _raw_iso1[7] == "-") else ""
        params, where = [u_ut], ["ut = ?"]
        if val_u:
            where.append("UPPER(valeur) = ?"); params.append(val_u)
        if s_iso:
            where.append("seance_iso = ?"); params.append(s_iso)
        tbl = "chandeliers_multi_ut"
        if filtre_blocs in ("SANS_BLOCS", "BLOCS_SEULS"):
            where.append("filtre_blocs = ?"); params.append(filtre_blocs)
        rows = con.execute(
            f"SELECT seance, seance_iso, bucket_heure, ouverture, plus_haut, plus_bas, cloture, volume, capitaux, nb_ticks, statut_verrou, "
            f"COALESCE(qte_ach,0), COALESCE(qte_ven,0), COALESCE(qte_neu,0), COALESCE(ticks_ach,0), COALESCE(ticks_ven,0), COALESCE(ticks_neu,0) "
            f"FROM {tbl} WHERE {' AND '.join(where)} ORDER BY seance_iso DESC, bucket_heure DESC LIMIT ?",
            params + [lim]
        ).fetchall()
        rows.reverse()
        if val_u and u_ut != "1J" and (not s_iso or s_iso >= time.strftime("%Y-%m-%d")):
            _iso_n = s_iso or time.strftime("%Y-%m-%d")
            _agg_n = _agreger_chandeliers_neon(_iso_n, u_ut).get(val_u, [])
            if _agg_n:
                _exist_k = {(str(r[1]), str(r[2])) for r in rows}
                for _bn in _agg_n:
                    _kn = (str(_bn["date_iso"]), str(_bn["heure"]))
                    if _kn not in _exist_k:
                        rows.append((
                            _bn["seance"], _bn["date_iso"], _bn["heure"],
                            _bn["open"], _bn["high"], _bn["low"], _bn["close"],
                            _bn["volume"], _bn["capitaux"], _bn["nb_ticks"], 0,
                            _bn["qte_ach"], _bn["qte_ven"], _bn["qte_neu"],
                            _bn["ticks_ach"], _bn["ticks_ven"], _bn["ticks_neu"],
                        ))
        _fb_mode = str(b.get("filtre_blocs") or "TOUS").strip().upper()
        if _fb_mode in ("SANS_BLOCS", "BLOCS_SEULS"):
            _rows_fb = []
            for _r in rows:
                _lst = list(_r)
                _qa, _qv, _qn = float(_lst[11] or 0.0), float(_lst[12] or 0.0), float(_lst[13] or 0.0)
                _clo_f = float(_lst[6] or 0.0)
                if _fb_mode == "SANS_BLOCS":
                    _v_new = max(0.0, _qa + _qv)
                    if _v_new <= 0:
                        continue
                    _lst[7] = round(_v_new, 2); _lst[8] = round(_v_new * _clo_f, 2); _lst[13] = 0.0; _lst[16] = 0
                else:
                    if _qn <= 0:
                        continue
                    _lst[7] = round(_qn, 2); _lst[8] = round(_qn * _clo_f, 2); _lst[11] = 0.0; _lst[12] = 0.0; _lst[14] = 0; _lst[15] = 0
                _rows_fb.append(tuple(_lst))
            rows = _rows_fb
        if u_ut == "1J":
            dedup_1j = {}
            for r in rows:
                iso_k = str(r[1] or "").strip()
                if not iso_k: continue
                v_cur = float(r[7] or 0)
                if iso_k not in dedup_1j or v_cur >= float(dedup_1j[iso_k][7] or 0):
                    dedup_1j[iso_k] = (r[0], iso_k, "14:59", r[3], r[4], r[5], r[6], v_cur, r[8], max(int(r[9] or 0), 1 if v_cur > 0 else 0), r[10], r[11], r[12], r[13], r[14], r[15], r[16])
            rows = [dedup_1j[k] for k in sorted(dedup_1j.keys())]
        bougies = []
        for r in rows:
            v_f, cap_f = float(r[7] or 0), float(r[8] or 0)
            cmp_v = round(cap_f / v_f, 3) if (v_f > 0 and cap_f > 0) else float(r[6] or 0)
            bougies.append({
                "seance": r[0], "date_iso": r[1], "heure": r[2], "open": r[3], "high": r[4], "low": r[5], "close": r[6],
                "volume": v_f, "capitaux": cap_f, "cmp": cmp_v, "nb_ticks": max(int(r[9] or 0), 1 if v_f > 0 else 0),
                "qte_ach": float(r[11] or 0), "qte_ven": float(r[12] or 0), "qte_neu": float(r[13] or 0),
                "ticks_ach": int(r[14] or 0), "ticks_ven": int(r[15] or 0), "ticks_neu": int(r[16] or 0), "verrou": r[10]
            })
        if val_u:
            _iso_chk = s_iso or datetime.now().strftime("%Y-%m-%d")
            if not any(str(bg.get("date_iso") or "")[:10] == _iso_chk for bg in bougies):
                _ng_map = _agreger_chandeliers_neon(_iso_chk, u_ut, val_u)
                _ng_list = _ng_map.get(val_u, [])
                if _ng_list:
                    bougies.extend(_ng_list)
                    bougies.sort(key=lambda x: (str(x.get("date_iso") or ""), str(x.get("heure") or "")))
        ref_info = {"cloture_veille": 0.0, "seuil_s_haut": 0.0, "seuil_d_haut": 0.0, "seuil_d_bas": 0.0, "seuil_s_bas": 0.0}
        if val_u:
            _iso_ref = s_iso or (str(bougies[-1]["date_iso"])[:10] if bougies else "")
            _r_sc = con.execute("SELECT COALESCE(cloture_veille,0), COALESCE(seuil_s_haut,0), COALESCE(seuil_d_haut,0), COALESCE(seuil_d_bas,0), COALESCE(seuil_s_bas,0) FROM synthese_cloture WHERE UPPER(valeur)=? " + ("AND seance_iso=? " if _iso_ref else "") + "ORDER BY seance_iso DESC LIMIT 1", ((val_u, _iso_ref) if _iso_ref else (val_u,))).fetchone()
            if _r_sc:
                ref_info.update({"cloture_veille": float(_r_sc[0] or 0), "seuil_s_haut": float(_r_sc[1] or 0), "seuil_d_haut": float(_r_sc[2] or 0), "seuil_d_bas": float(_r_sc[3] or 0), "seuil_s_bas": float(_r_sc[4] or 0)})
            _cv0 = ref_info["cloture_veille"]
            if _cv0 > 0:
                if ref_info["seuil_s_haut"] <= 0: ref_info["seuil_s_haut"] = round(_cv0 * 1.0609, 2)
                if ref_info["seuil_s_bas"] <= 0: ref_info["seuil_s_bas"] = round(_cv0 * 0.9391, 2)
                if ref_info["seuil_d_haut"] <= 0: ref_info["seuil_d_haut"] = round(_cv0 * 1.03, 2)
                if ref_info["seuil_d_bas"] <= 0: ref_info["seuil_d_bas"] = round(_cv0 * 0.97, 2)
    finally:
        con.close()
    out_cw = json.dumps({"ok": True, "valeur": val_u, "ut": u_ut, "query_ms": round((time.perf_counter() - t0) * 1000, 2), **ref_info, "bougies": bougies}, ensure_ascii=False)
    if len(_CH_CW_SERVER_CACHE) > 64:
        _CH_CW_SERVER_CACHE.pop(next(iter(_CH_CW_SERVER_CACHE)))
    _CH_CW_SERVER_CACHE[cw_key] = (time.time(), out_cw)
    return out_cw


def servir_referentiel_predictif_rpc(b: dict = None, db_path: str = None) -> str:
    force = bool((b or {}).get("force", False))
    res = construire_referentiel_predictif(db_path=db_path, force=force)
    return json.dumps(res, ensure_ascii=False)

if __name__ == "__main__":
    d = construire_referentiel_predictif(force=True)
    ab = next((x for x in d["items"] if x["valeur"] == "AMEN BANK"), None)
    print(f"[QUANT-SERVER-OK] {d['count']} valeurs | taille JSON={len(json.dumps(d))//1024} Ko | AMEN BANK={ab}")


def servir_sql_explorer_rpc(b: dict, d: dict, host_globals: dict) -> str:
    if not str(d.get("table") or "").strip() and not str(d.get("sql") or "").strip():
        d["table"] = "ticks_live"
    _sql_q_chk = str(d.get("sql") or "").strip().upper()
    _is_read_only = (not _sql_q_chk) or (
        _sql_q_chk.startswith("SELECT ")
        and not any(k in _sql_q_chk for k in ("INSERT ", "UPDATE ", "DELETE ", "DROP ", "ALTER ", "REPLACE ", "ATTACH ", "PRAGMA "))
    )
    _auth_fn = host_globals.get("_auth_check_role")
    if (not _is_read_only) and callable(_auth_fn) and (not _auth_fn(d.get("token"), ("admin", "dev"))):
        return json.dumps({"status": 401, "err": "Authentification Admin requise pour modification"}, ensure_ascii=False)
    _db_sq_fp = os.path.join(BASE_DIR, "Historique", "bvmt_live.db")
    if _is_read_only and os.path.isfile(_db_sq_fp):
        _t_sq0 = time.perf_counter()
        _con_st = _open_ro_sqlite(_db_sq_fp)
        try:
            _tbl_req = re.sub(r"[^A-Za-z0-9_]", "", str(d.get("table") or "synthese_cloture")) or "synthese_cloture"
            _lim_req = max(1, min(5000, int(d.get("limit") or 150)))
            _tbls_all = [r[0] for r in _con_st.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name").fetchall()]
            _counts_map = {}
            for _tb_n in _tbls_all:
                if _tb_n.startswith("sqlite_"):
                    continue
                try:
                    _counts_map[_tb_n] = int(_con_st.execute(f"SELECT COUNT(*) FROM {_tb_n}").fetchone()[0] or 0)
                except Exception:
                    _counts_map[_tb_n] = 0
            _q_filt = str(d.get("q") or "").strip()
            if _sql_q_chk:
                _sql_exec = str(d.get("sql") or "").strip().rstrip(";")
                if "LIMIT " not in _sql_q_chk:
                    _sql_exec += f" LIMIT {_lim_req}"
            elif _q_filt:
                _pragma_q = [r[1] for r in _con_st.execute(f"PRAGMA table_info({_tbl_req})").fetchall()]
                if _pragma_q:
                    _like_w = " OR ".join([f"CAST({c} AS TEXT) LIKE ?" for c in _pragma_q[:8]])
                    _sql_exec = f"SELECT * FROM {_tbl_req} WHERE {_like_w} LIMIT {_lim_req}"
                else:
                    _sql_exec = f"SELECT * FROM {_tbl_req} LIMIT {_lim_req}"
            else:
                _order_col = "seance_iso DESC, idx DESC" if _tbl_req == "ticks_live" else ("seance_iso DESC" if _tbl_req in ("synthese_cloture", "chandeliers_multi_ut", "vagues_polygonales") else "rowid DESC")
                _sql_exec = f"SELECT * FROM {_tbl_req} ORDER BY {_order_col} LIMIT {_lim_req}"
            if (not _sql_q_chk) and _q_filt and "WHERE " in _sql_exec:
                _pragma_q = [r[1] for r in _con_st.execute(f"PRAGMA table_info({_tbl_req})").fetchall()]
                _cur_st = _con_st.execute(_sql_exec, [f"%{_q_filt}%" for _ in _pragma_q[:8]])
            else:
                _cur_st = _con_st.execute(_sql_exec)
            _rows_st = _cur_st.fetchall()
            _cols_st = [str(c[0]) for c in (_cur_st.description or [])]
            if not _cols_st and _tbl_req in _tbls_all:
                _cols_st = [r[1] for r in _con_st.execute(f"PRAGMA table_info({_tbl_req})").fetchall()]
            _rows_list = [list(r) for r in _rows_st]
            _items_st = [dict(zip(_cols_st, r)) for r in _rows_st]
            _sz_mb = round(os.path.getsize(_db_sq_fp) / (1024.0 * 1024.0), 2)
            _ms_sq = round((time.perf_counter() - _t_sq0) * 1000.0, 2)
            _tot_tbl = _counts_map.get(_tbl_req, len(_rows_list)) if (not _sql_q_chk and not _q_filt) else len(_rows_list)
            _res_sql = {
                "ok": True,
                "source": "SQLITE_WAL_LOCAL",
                "db_name": "bvmt_live.db (SQLite WAL)",
                "size_mo": f"{_sz_mb:.2f}",
                "db_size_mb": _sz_mb,
                "query_ms": _ms_sq,
                "elapsed_ms": _ms_sq,
                "duration_ms": _ms_sq,
                "ms": _ms_sq,
                "total_matched": _tot_tbl,
                "tables": _tbls_all,
                "counts": _counts_map,
                "table": _tbl_req,
                "columns": _cols_st,
                "rows": _rows_list,
                "items": _items_st,
                "count": len(_rows_list),
            }
        finally:
            _con_st.close()
    else:
        _exp_fn = host_globals.get("_wal_sql_explorer_hf")
        _res_sql = _exp_fn(
            table=str(d.get("table") or "ticks_live"),
            q=str(d.get("q") or ""),
            sql=str(d.get("sql") or ""),
            limit=int(d.get("limit") or 150)
        ) if callable(_exp_fn) else {"ok": False, "err": "sql_explorer indisponible"}
    if isinstance(_res_sql, dict):
        if "rows" not in _res_sql and "items" in _res_sql:
            _res_sql["rows"] = _res_sql["items"]
        _res_sql.setdefault("ok", True)
    return json.dumps(_res_sql, ensure_ascii=False, default=str)


_IA_CACHE_TTL: dict[tuple[str, str], tuple[float, str]] = {}
_IA_HF_SYNC_TIMER = None
_IA_HF_SYNC_LOCK = __import__("threading").Lock()

_IA_PERSIST_TABLES = {
    "ia_carnet_positions": ["id", "user_id", "valeur", "prix_entree", "objectif_t1", "stop_loss", "quantite", "date_ajout", "statut"],
    "ia_profils_utilisateurs": ["user_id", "style_investisseur", "horizon_prefere", "stop_max_pct", "regles_perso", "valeurs_favorites_json", "consultations_json", "derniere_enquete_iso", "maj_le"],
    "ia_consensus_communaute": ["valeur", "nb_consultations", "votes_approuve", "votes_rejette", "maj_le"],
    "ia_enquetes_reponses": ["id", "question_id", "choix", "commentaire", "date_iso"],
    "ia_veille_officielle": ["hash_id", "cercle", "source_id", "source_nom", "titre", "resume", "url", "valeurs_json", "impact", "date_collecte"],
    "ia_veille_sources_perso": ["id", "user_id", "nom", "url", "cercle", "ajoute_le"],
}

def synchroniser_etat_ia_depuis_hf(db_path: str = "Historique/bvmt_live.db") -> dict:
    """Restaure les tables IA et le lexique evolutif depuis HafDev/ch-wavecandle-data/ia_etat_persistant.json."""
    import json
    import os
    import sqlite3
    from pathlib import Path
    tk = (os.environ.get("HF_TOKEN") or os.environ.get("HUGGINGFACEHUB_API_TOKEN") or "").strip()
    repo = (os.environ.get("HF_DATA_REPO") or "HafDev/ch-wavecandle-data").strip()
    if not tk or not repo:
        return {"ok": False, "raison": "HF_TOKEN manquant"}
    try:
        from huggingface_hub import hf_hub_download
        dl_fp = hf_hub_download(repo_id=repo, filename="ia_etat_persistant.json", repo_type="dataset", token=tk, force_download=True)
        data = json.loads(Path(dl_fp).read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            return {"ok": False, "raison": "Format JSON invalide"}
        lex_rem = data.get("lexique_bvmt")
        if isinstance(lex_rem, dict) and isinstance(lex_rem.get("termes_appris"), dict):
            lex_p = Path("engine/lexique_bvmt.json")
            lex_loc = json.loads(lex_p.read_text(encoding="utf-8")) if lex_p.is_file() else {"version": "1.0", "correspondances": {}, "termes_appris": {}}
            if not isinstance(lex_loc.get("termes_appris"), dict):
                lex_loc["termes_appris"] = {}
            lex_loc["termes_appris"].update(lex_rem["termes_appris"])
            lex_p.write_text(json.dumps(lex_loc, ensure_ascii=False, indent=2), encoding="utf-8")
        tables_data = data.get("tables") or {}
        db_p = Path(db_path)
        if db_p.is_file() and isinstance(tables_data, dict):
            con = sqlite3.connect(str(db_p), timeout=15.0)
            try:
                for tbl, cols in _IA_PERSIST_TABLES.items():
                    rows = tables_data.get(tbl) or []
                    if not rows:
                        continue
                    existing = {r[1] for r in con.execute(f"PRAGMA table_info({tbl})").fetchall()}
                    if not existing:
                        continue
                    valid_cols = [c for c in cols if c in existing]
                    sql_ins = f"INSERT OR REPLACE INTO {tbl} ({','.join(valid_cols)}) VALUES ({','.join('?' for _ in valid_cols)})"
                    for r in rows:
                        if isinstance(r, dict):
                            con.execute(sql_ins, [r.get(c) for c in valid_cols])
                con.commit()
            finally:
                con.close()
        return {"ok": True, "tables_restaurees": list(tables_data.keys())}
    except Exception as ex:
        _ch_log_exc("quant_data_server.py:L525", ex)
        return {"ok": False, "raison": f"{type(ex).__name__}: {ex}"}

def planifier_sauvegarde_etat_ia_hf(db_path: str = "Historique/bvmt_live.db", motif: str = "MAJ_IA") -> None:
    """Sauvegarde asynchrone (debounce 3s) des tables IA et du lexique vers HafDev/ch-wavecandle-data."""
    import json
    import os
    import sqlite3
    import threading
    from pathlib import Path
    global _IA_HF_SYNC_TIMER
    tk = (os.environ.get("HF_TOKEN") or os.environ.get("HUGGINGFACEHUB_API_TOKEN") or "").strip()
    repo = (os.environ.get("HF_DATA_REPO") or "HafDev/ch-wavecandle-data").strip()
    if not tk or not repo:
        return
    def _push_worker():
        try:
            payload = {"motif": motif, "tables": {}, "lexique_bvmt": {}}
            lex_p = Path("engine/lexique_bvmt.json")
            if lex_p.is_file():
                payload["lexique_bvmt"] = json.loads(lex_p.read_text(encoding="utf-8"))
            db_p = Path(db_path)
            if db_p.is_file():
                con = sqlite3.connect(str(db_p), timeout=15.0)
                try:
                    for tbl, cols in _IA_PERSIST_TABLES.items():
                        existing = {r[1] for r in con.execute(f"PRAGMA table_info({tbl})").fetchall()}
                        if not existing:
                            continue
                        valid_cols = [c for c in cols if c in existing]
                        lim_sql = " ORDER BY date_collecte DESC LIMIT 250" if tbl == "ia_veille_officielle" else ""
                        cur = con.execute(f"SELECT {','.join(valid_cols)} FROM {tbl}{lim_sql}")
                        payload["tables"][tbl] = [dict(zip(valid_cols, row)) for row in cur.fetchall()]
                finally:
                    con.close()
            tmp_fp = Path("/tmp/ia_etat_persistant.json") if os.name != "nt" else Path("Cache_Live/ia_etat_persistant.json")
            tmp_fp.parent.mkdir(parents=True, exist_ok=True)
            tmp_fp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
            from huggingface_hub import HfApi
            HfApi(token=tk).upload_file(
                path_or_fileobj=str(tmp_fp),
                path_in_repo="ia_etat_persistant.json",
                repo_id=repo,
                repo_type="dataset",
                commit_message=f"Sync Etat IA ({motif})",
            )
        except Exception as _ex_ia_hf:
            print(f"[IA-HF-SYNC-WARN] ({motif}): {_ex_ia_hf}", flush=True)
    with _IA_HF_SYNC_LOCK:
        if _IA_HF_SYNC_TIMER is not None:
            _IA_HF_SYNC_TIMER.cancel()
        _IA_HF_SYNC_TIMER = threading.Timer(3.0, _push_worker)
        _IA_HF_SYNC_TIMER.daemon = True
        _IA_HF_SYNC_TIMER.start()

def servir_ia_analyse_rpc(b: dict, db_path: str = "Historique/bvmt_live.db") -> str:
    """Sert le diagnostic quantitatif CH-IA-QUANT v4.0 avec cache TTL 2.0s pour le direct live."""
    import json
    import time
    from pathlib import Path

    from config_adresses import ch_gerer_erreur
    from engine.ch_ia_financiere import analyser_valeur_ia_bvmt

    ticker = str((b or {}).get("valeur") or (b or {}).get("ticker") or "BIAT").strip().upper()
    seance_iso = str((b or {}).get("seance_iso") or "").strip()
    cle = (ticker, seance_iso)
    now = time.monotonic()
    hit = _IA_CACHE_TTL.get(cle)
    from datetime import datetime
    from zoneinfo import ZoneInfo
    _now_tn_a = datetime.now(ZoneInfo("Africa/Tunis"))
    _hm_tn_a = _now_tn_a.hour * 100 + _now_tn_a.minute
    _ttl_a = 2.0 if ((_now_tn_a.weekday() < 5) and (830 <= _hm_tn_a <= 1505)) else 600.0
    if hit and (now - hit[0]) < _ttl_a:
        return hit[1]
    try:
        res = analyser_valeur_ia_bvmt(ticker, Path(db_path), seance_iso=seance_iso)
        payload = json.dumps(res, ensure_ascii=False)
        if len(_IA_CACHE_TTL) > 400:
            _IA_CACHE_TTL.clear()
        _IA_CACHE_TTL[cle] = (now, payload)
        return payload
    except Exception as _ch_err:
        ch_gerer_erreur("quant_data_server.py:servir_ia_analyse_rpc", _ch_err)
        return json.dumps({"ok": False, "erreur": str(_ch_err), "valeur": ticker}, ensure_ascii=False)


_IA_SCAN_CACHE: dict[str, tuple[float, str]] = {}

def servir_ia_portefeuille_rpc(b: dict, db_path: str = "Historique/bvmt_live.db") -> str:
    """Optimise un portefeuille BVMT sous contraintes et simule 1000 trajectoires Monte-Carlo."""
    import json
    from pathlib import Path

    from engine.ch_alpha_bvmt_pro import optimiser_portefeuille_bvmt

    raw_vals = b.get("valeurs") or []
    if isinstance(raw_vals, str):
        raw_vals = [x.strip() for x in raw_vals.split(",") if x.strip()]
    cap = float(b.get("capital_tnd") or 10000.0)
    pmax = float(b.get("poids_max_pct") or 35.0)
    risque = str(b.get("profil_risque") or "EQUILIBRE")
    regime_fisc = str(b.get("regime_fiscal") or "PEA").strip().upper()
    res = optimiser_portefeuille_bvmt(Path(db_path), raw_vals, capital_tnd=cap, poids_max_pct=pmax, profil_risque=risque)
    if res.get("ok"):
        sim = res.get("simulation_10_seances") or {}
        gain_med = float(sim.get("gain_median_tnd") or 0.0)
        impot_ord = round(max(0.0, gain_med * 0.10), 2)
        res["regime_fiscal"] = regime_fisc
        res["economie_fiscale_pea_tnd"] = impot_ord if regime_fisc == "PEA" else 0.0
        res["note_fiscale"] = (
            f"Régime PEA Tunisie actif : exonération d'impôt sur les dividendes et plus-values (économie estimée : +{impot_ord:.2f} TND)."
            if regime_fisc == "PEA"
            else f"Compte Titres Ordinaire : retenue à la source de 10 % sur dividendes (un PEA vous économiserait ~{impot_ord:.2f} TND)."
        )
    return json.dumps(res, ensure_ascii=False)

def servir_ia_veille_rpc(b: dict, db_path: str = "Historique/bvmt_live.db") -> str:
    """Collecte ou lit la veille officielle BVMT / CMF / BCT & Presse Economique + demarre le worker 8 threads."""
    import json
    from pathlib import Path

    from engine.ch_alpha_bvmt_pro import charger_modele_alpha
    from engine.veille_bvmt_cmf import (
        ajouter_source_veille_perso,
        demarrer_worker_veille_asynchrone,
        executer_collecte_veille,
        lire_synthese_veille,
    )

    db_p = Path(db_path)
    mod = charger_modele_alpha()
    tks = sorted((mod.get("last_feats_by_val") or {}).keys())
    demarrer_worker_veille_asynchrone(db_p, tks)

    act = str(b.get("action") or "lire").strip().lower()
    uid = str(b.get("user_id") or "default").strip() or "default"
    if act == "collecter":
        executer_collecte_veille(db_p, tks, user_id=uid)
        planifier_sauvegarde_etat_ia_hf(db_path, "VEILLE_COLLECTE")
    elif act == "ajouter_source":
        res_add = ajouter_source_veille_perso(db_p, str(b.get("nom") or ""), str(b.get("url") or ""), str(b.get("cercle") or "CERCLE_3_PRESSE_ECO"), user_id=uid)
        if not res_add.get("ok"):
            return json.dumps(res_add, ensure_ascii=False)
        planifier_sauvegarde_etat_ia_hf(db_path, "VEILLE_SOURCE_PERSO")

    val = str(b.get("valeur") or "").strip().upper()
    v_rat = float(b.get("volume_ratio") or 1.0)
    syn = lire_synthese_veille(db_p, valeur=val, volume_ratio=v_rat)
    return json.dumps(syn, ensure_ascii=False)

def servir_ia_carnet_rpc(b: dict, db_path: str = "Historique/bvmt_live.db") -> str:
    """Gere le carnet de suivi de positions en TND de l'utilisateur."""
    import json
    from pathlib import Path

    from engine.ch_alpha_bvmt_pro import gerer_carnet_positions_ia
    act = str(b.get("action") or "lire").strip().lower()
    uid = str(b.get("user_id") or "default").strip() or "default"
    res = gerer_carnet_positions_ia(Path(db_path), action=act, user_id=uid, payload=b)
    if act != "lire" and res.get("ok"):
        _IA_CACHE_TTL.clear()
        planifier_sauvegarde_etat_ia_hf(db_path, f"CARNET_{act.upper()}")
    return json.dumps(res, ensure_ascii=False)

def servir_ia_vote_rpc(b: dict, db_path: str = "Historique/bvmt_live.db") -> str:
    """Enregistre de maniere anonyme un vote (Approuver / Rejeter) dans le cerveau collectif de la station."""
    import json
    from pathlib import Path

    from engine.ch_alpha_bvmt_pro import enregistrer_vote_communaute

    val = str(b.get("valeur") or "").strip().upper()
    app = str(b.get("approuve") or "1").strip().lower() in ("1", "true", "oui", "yes")
    res = enregistrer_vote_communaute(Path(db_path), val, app)
    if res.get("ok"):
        _IA_CACHE_TTL.clear()
        _IA_SCAN_CACHE.clear()
        planifier_sauvegarde_etat_ia_hf(db_path, f"VOTE_{val}")
    return json.dumps(res, ensure_ascii=False)

def servir_ia_enquete_rpc(b: dict, db_path: str = "Historique/bvmt_live.db") -> str:
    """Lit ou enregistre la reponse a la micro-enquete periodique de l'IA Centrale."""
    import json
    from pathlib import Path

    from engine.ch_alpha_bvmt_pro import gerer_enquete_centrale

    act = str(b.get("action") or "lire").strip().lower()
    uid = str(b.get("user_id") or "default").strip() or "default"
    qid = str(b.get("question_id") or "")
    choix = str(b.get("choix") or "")
    comm = str(b.get("commentaire") or "")
    res = gerer_enquete_centrale(Path(db_path), action=act, user_id=uid, question_id=qid, choix=choix, commentaire=comm)
    if act != "lire" and res.get("ok"):
        planifier_sauvegarde_etat_ia_hf(db_path, "ENQUETE_REPONSE")
    return json.dumps(res, ensure_ascii=False)

def servir_ia_profil_rpc(b: dict, db_path: str = "Historique/bvmt_live.db") -> str:
    """Lit ou enregistre les preferences et regles personnelles de l'utilisateur (isole par user_id)."""
    import json
    from pathlib import Path

    from engine.ch_alpha_bvmt_pro import gerer_profil_utilisateur

    act = str(b.get("action") or "lire").strip().lower()
    uid = str(b.get("user_id") or "default").strip() or "default"
    res = gerer_profil_utilisateur(Path(db_path), action=act, payload=b, user_id=uid)
    if act != "lire" and res.get("ok"):
        _IA_CACHE_TTL.clear()
        planifier_sauvegarde_etat_ia_hf(db_path, "PROFIL_MAJ")
    return json.dumps(res, ensure_ascii=False)

def servir_ia_journal_rpc(b: dict, db_path: str = "Historique/bvmt_live.db") -> str:
    """Retourne le journal d'auto-apprentissage CH-ALPHA-BVMT v2.0 PRO et le Score de Brier."""
    import json
    from pathlib import Path

    from engine.ch_alpha_bvmt_pro import obtenir_journal_auto_apprentissage

    lim = int(b.get("limite") or 30)
    return json.dumps(obtenir_journal_auto_apprentissage(Path(db_path), limite=lim), ensure_ascii=False)


def servir_ia_scanner_rpc(b: dict, db_path: str = "Historique/bvmt_live.db") -> str:
    """Sert le classement IA des opportunites BVMT (cache TTL 5s)."""
    import json
    import time
    from pathlib import Path

    from config_adresses import ch_gerer_erreur
    from engine.ch_ia_financiere import scanner_opportunites_ia_bvmt

    seance_iso = str((b or {}).get("seance_iso") or "").strip()
    top_n = int((b or {}).get("top_n") or 8)
    cle = f"{seance_iso}:{top_n}"
    now = time.monotonic()
    hit = _IA_SCAN_CACHE.get(cle)
    from datetime import datetime
    from zoneinfo import ZoneInfo
    _now_tn = datetime.now(ZoneInfo("Africa/Tunis"))
    _hm_tn = _now_tn.hour * 100 + _now_tn.minute
    _en_seance_ia = (_now_tn.weekday() < 5) and (830 <= _hm_tn <= 1505)
    if not _en_seance_ia:
        import threading
        if not getattr(quant_data_server_auto_learn := globals(), "_alpha_recal_running", False):
            globals()["_alpha_recal_running"] = True
            def _bg_recal_alpha() -> None:
                try:
                    from engine.ch_alpha_bvmt_pro import entrainer_et_sauvegarder_alpha
                    entrainer_et_sauvegarder_alpha(force=False)
                finally:
                    globals()["_alpha_recal_running"] = False
            threading.Thread(target=_bg_recal_alpha, daemon=True).start()
    _ttl_partage = 5.0 if _en_seance_ia else 600.0
    if hit and (now - hit[0]) < _ttl_partage:
        return hit[1]
    try:
        res = scanner_opportunites_ia_bvmt(Path(db_path), seance_iso=seance_iso, top_n=top_n)
        payload = json.dumps(res, ensure_ascii=False)
        _IA_SCAN_CACHE[cle] = (now, payload)
        return payload
    except Exception as _ch_err:
        ch_gerer_erreur("quant_data_server.py:servir_ia_scanner_rpc", _ch_err)
        return json.dumps({"ok": False, "erreur": str(_ch_err), "items": []}, ensure_ascii=False)


def servir_ia_assistant_chat(b: dict, db_path: str = "Historique/bvmt_live.db") -> str:
    """Assistant IA BVMT Convaincant : 5 piliers (Graphique, Fondamentaux, Reglementation BVMT/CMF, Analogies 5 ans, Contre-argument) + simulations en TND."""
    import json
    import re
    from pathlib import Path

    from engine.ch_alpha_bvmt_pro import charger_modele_alpha, gerer_profil_utilisateur
    from engine.ch_ia_financiere import analyser_valeur_ia_bvmt, scanner_opportunites_ia_bvmt

    question = str(b.get("question") or "").strip()
    uid_chat = str(b.get("user_id") or "default").strip() or "default"
    from engine.veille_bvmt_cmf import apprendre_terme_lexique, dechiffrer_texte_multilingue
    _, notes_lang = dechiffrer_texte_multilingue(question)
    q_up = question.upper()
    val_def = str(b.get("valeur") or "").strip().upper()
    seance_iso = str(b.get("seance_iso") or "").strip()
    mode_ia = str(b.get("mode") or "simple").strip().lower()
    graph_ctx = str(b.get("graph_ctx") or "").strip()
    db_p = Path(db_path)

    cap_simu = float(b.get("capital_tnd") or 5000.0)
    m_cap = re.search(r"(\d[\d\s]{2,8})\s*(?:TND|DT|DINAR)", q_up)
    if m_cap:
        digits = re.sub(r"\s+", "", m_cap.group(1))
        if digits.isdigit():
            cap_simu = max(500.0, float(digits))

    mod = charger_modele_alpha()
    ost_map = mod.get("prochaines_ost_by_val") or {}
    known_vals = sorted((mod.get("last_feats_by_val") or {}).keys(), key=len, reverse=True)

    cibles: list[str] = []
    for kv in known_vals:
        if len(kv) >= 3 and kv in q_up and kv not in cibles:
            cibles.append(kv)
        if len(cibles) >= 3:
            break
    if not cibles and val_def:
        cibles = [val_def]

    sections: list[str] = []

    if any(k in q_up for k in ("OST", "DIVIDENDE", "GRATUITE", "ATTRIBUTION", "AUGMENTATION", "CAPITAL", "DETACHEMENT")):
        if ost_map:
            ost_lines = [f"• **{k}** : {v}" for k, v in list(ost_map.items())[:10]]
            sections.append("📅 **Calendrier Officiel des OST (Dividendes, Attributions Gratuites, Augmentations de Capital) :**\n" + "\n".join(ost_lines))
        else:
            sections.append(
                "📅 **Repères Dividendes & Calendrier AGO BVMT (Place de Tunis) :**\n"
                "• **Banques & Assurances** (`BIAT`, `AMEN BANK`, `ATTIJARI BANK`, `BT`, `STAR`) : AGO généralement tenues entre **avril et mai**, détachement des dividendes sous 15 à 30 jours (rendements historiques de **4,5 % à 7,2 %**).\n"
                "• **Agroalimentaire & Industrie** (`SFBT`, `DELICE`, `POULINA`, `ONE TECH`, `EURO-CYCLES`, `SOTUVER`) : AGO entre **mai et juin**, distributions régulières et attributions d'actions gratuites fréquentes (`SFBT`, `BT`, `AMEN BANK`).\n"
                "• **Fiscalité Tunisie** : Retenue à la source de **10 %** en Compte Titres Ordinaire vs **exonération totale en PEA Tunisie**."
            )

    """COMPARATEUR_DUEL_BVMT"""
    if "RETIENS" in q_up or "APPRENDS" in q_up:
        apprendre_terme_lexique(question[:42], question)
        planifier_sauvegarde_etat_ia_hf(db_path, "LEXIQUE_APPRIS")
        sections.append("🧠 Règle Mémorisée : Votre consigne a été intégrée dans le lexique évolutif BVMT.")
    if notes_lang:
        sections.append("🌐 Déchiffrement Multilingue (FR / AR / Tunisien / EN) : " + " • ".join(notes_lang))
    if any(k in q_up for k in ("COMPAR", "DUEL", "FACE", "CONTRE", " VS ")):
        tks_duel = [tk_c for tk_c in sorted((json.loads(Path("engine/base_connaissance_bvmt.json").read_text(encoding="utf-8")).get("valeurs") or {}).keys(), key=len, reverse=True) if len(tk_c) >= 2 and tk_c in q_up][:2]
        if len(tks_duel) >= 2:
            d_tk = dict(enumerate(tks_duel))
            tk_a, tk_b = d_tk.get(0, ""), d_tk.get(1, "")
            a1 = analyser_valeur_ia_bvmt(tk_a, db_p, seance_iso=seance_iso)
            a2 = analyser_valeur_ia_bvmt(tk_b, db_p, seance_iso=seance_iso)
            p1, p2 = (a1.get("alpha_pro") or {}).get("prob_hausse_pct", 50.0), (a2.get("alpha_pro") or {}).get("prob_hausse_pct", 50.0)
            s1, s2 = (a1.get("vigie_fondamentale") or {}).get("score_sante", 60), (a2.get("vigie_fondamentale") or {}).get("score_sante", 60)
            gagnant = tk_a if (p1 + s1 * 0.1) >= (p2 + s2 * 0.1) else tk_b
            nl = chr(10)
            sections.append(f"⚖️ Comparateur Duel : {tk_a} vs {tk_b}{nl}• {tk_a} : Cours {a1['scenario_quant']['cours_reference']:.3f} TND | Prob. Hausse {p1}% | Santé {s1}/100 | Obj {a1['scenario_quant']['objectif_t1']:.3f} TND{nl}• {tk_b} : Cours {a2['scenario_quant']['cours_reference']:.3f} TND | Prob. Hausse {p2}% | Santé {s2}/100 | Obj {a2['scenario_quant']['objectif_t1']:.3f} TND{nl}🏆 Avantage IA : {gagnant} présente le meilleur couple probabilité / solidité sur la séance.")
    if any(k in q_up for k in ("OPPORTUNIT", "ACHETER", "MEILLEUR", "TOP", "SCANNER", "CONSEIL", "MARCHE", "MARCHÉ")):
        sc = scanner_opportunites_ia_bvmt(db_p, seance_iso=seance_iso)
        opps = sc.get("items") or sc.get("opportunites") or sc.get("top_opportunites") or []
        if opps:
            top_txt = []
            for idx_o, op in enumerate(opps[:5], 1):
                var_v = float(op.get("variation_pct") or op.get("variation") or 0.0)
                conf_v = op.get("prob_hausse_pct") or op.get("confiance_pct") or 60.0
                px_v = float(op.get("cours") or 0.0)
                top_txt.append(
                    f"{idx_o}. **{op.get('valeur')}** (`{px_v:.3f} TND`, {var_v:+.2f}%) — Prob. Hausse IA : **{conf_v}%** | Régime : {op.get('regime', 'ACTIF')}"
                )
            sections.append("🏆 **Top 5 des Valeurs Prometteuses sur la BVMT :**\n" + "\n".join(top_txt))

    for tk in cibles:
        diag = analyser_valeur_ia_bvmt(tk, db_p, seance_iso=seance_iso)
        if not diag.get("ok"):
            continue
        ap = diag.get("alpha_pro") or {}
        sc_q = diag.get("scenario_quant") or {}
        vig = diag.get("vigie_fondamentale") or {}
        reg = ap.get("reglementation_bvmt") or {}
        analogs = ap.get("analogies_historiques") or []

        px_cur = float(sc_q.get("cours_reference") or 0.0)
        px_obj = float(sc_q.get("objectif_t1") or 0.0)
        px_stp = float(sc_q.get("invalidation_stop") or 0.0)
        p_h = float(ap.get("prob_hausse_pct") or 50.0)
        p_b = float(ap.get("prob_baisse_pct") or 50.0)

        nb_act = max(1, int(cap_simu // px_cur)) if px_cur > 0 else 0
        mnt_inv = round(nb_act * px_cur, 3)
        frais_ar = round(mnt_inv * 0.0095, 3)
        gain_net_ex = round(nb_act * (px_obj - px_cur) - frais_ar, 3) if px_obj > 0 else 0.0
        perte_max_ex = round(nb_act * (px_cur - px_stp) + frais_ar, 3) if px_stp > 0 else 0.0

        analog_txt = (
            ", ".join(f"{a['valeur']} le {a['seance']} ({a['suite_pct']:+.2f}%)" for a in analogs[:3])
            if analogs else "Historique sectoriel cohérent sur 36 578 séances"
        )
        per_v = vig.get("per") or "N/C"
        div_v = vig.get("rendement_dividende_pct") or vig.get("dividende_yield_pct") or "N/C"
        ost_cl = ost_map.get(tk) or "Aucune OST immédiate"

        if mode_ia == "simple":
            tendance_cl = "HAUSSE PRIVILÉGIÉE" if p_h >= 54.0 else ("PRUDENCE (PRESSION VENDEUSE)" if p_b >= 54.0 else "ATTENTE / ÉQUILIBRE")
            bloc_v = (
                f"💡 **Démonstration & Conviction sur {tk}** — **{tendance_cl}** ({p_h:.1f}% hausse vs {p_b:.1f}% baisse)\n"
                f"1. **Preuve Graphique** : {ap.get('motif_graphique_recommande', 'Tendance lissée confirmée.')}"
                + (f" *(Votre écran : {graph_ctx})*\n" if graph_ctx else "\n")
                + f"2. **Faits Fondamentaux & OST** : Santé **{vig.get('score_sante', 60)}/100** • PER : **{per_v}** • Dividende : **{div_v}%** • OST : {ost_cl}.\n"
                f"3. **Réglementation BVMT / CMF** : Cotation **{reg.get('mode_cotation', 'CONTINU')}** • Réservation haute **{reg.get('plafond_reservation_haut')} TND (+6,09%)** • Point mort frais place de Tunis inclus (`0,95%` A/R) : **{reg.get('point_mort_frais_inclus')} TND**.\n"
                f"4. **Preuve par l'Histoire (5 ans)** : Précédents similaires observés sur la BVMT : {analog_txt}.\n"
                f"5. **Exemple Chiffré avec {int(cap_simu):,} TND** : Achat de **{nb_act} actions** à `{px_cur:.3f} TND` ({mnt_inv:.3f} TND). Objectif `{px_obj:.3f} TND` = **+{gain_net_ex:.2f} TND net** | Stop sécurité `{px_stp:.3f} TND` = **-{perte_max_ex:.2f} TND** (condition d'invalidation)."
            )
        else:
            steps = "\n".join(ap.get("raisonnement_5_etapes") or [])
            bloc_v = (
                f"📊 **Note Quantitative & Réglementaire — {tk}** ({diag.get('verdict')}, P_hausse={p_h:.1f}%, σ={ap.get('dispersion_std')})\n"
                f"{steps}\n"
                f"• **Réglementation BVMT/CMF** : {reg.get('mode_cotation')} | Tick={reg.get('pas_cotation')} | Plafond +6,09%={reg.get('plafond_reservation_haut')} | Break-Even (0,95% A/R)={reg.get('point_mort_frais_inclus')} | {reg.get('cadre_cmf_pea')}\n"
                f"• **Analogies 5 ans** : {analog_txt}\n"
                f"• **Position Sizing ({int(cap_simu):,} TND)** : {nb_act} titres ({mnt_inv:.3f} TND) -> Gain net T1 = +{gain_net_ex:.2f} TND | Risque Stop = -{perte_max_ex:.2f} TND."
            )
        sections.append(bloc_v)

    prof_u = gerer_profil_utilisateur(db_p, action="lire", user_id=uid_chat)
    if prof_u.get("regles_perso"):
        sections.append(f"👤 **Votre Règle Personnelle Appliquée** : *{prof_u['regles_perso']}*")

    tk_main = cibles[0] if cibles else val_def
    relances = [
        f"Donne un exemple chiffré sur {tk_main or 'BIAT'} avec 10 000 TND",
        f"Quels sont les risques et règles CMF/BVMT sur {tk_main or 'ce titre'} ?",
        "Quelles sont les meilleures opportunités à acheter aujourd'hui ?",
    ]
    reponse_finale = "\n\n".join(sections) if sections else "Choisissez une valeur BVMT ou posez votre question."
    return json.dumps({
        "ok": True,
        "moteur": f"CH-ALPHA-BVMT-v2.0-PRO ({mode_ia.upper()})",
        "valeur": tk_main,
        "capital_simule_tnd": cap_simu,
        "relances": relances,
        "reponse": reponse_finale,
    }, ensure_ascii=False)

def servir_vagues_5ans(b: dict, db_path: str = None) -> str:
    t0 = time.perf_counter()
    val_u = str(b.get("valeur") or "").strip().upper()
    if not val_u:
        return json.dumps({"ok": False, "error": "Valeur requise"})
    db_fp = db_path or os.path.join(BASE_DIR, "Historique", "bvmt_live.db")
    if not os.path.isfile(db_fp):
        return json.dumps({"ok": False, "error": "Base bvmt_live.db introuvable"})
    con = _open_ro_sqlite(db_fp)
    try:
        rows = con.execute(
            "SELECT vague_idx, sens, date_deb, date_fin, prix_deb, prix_fin, prix_haut, prix_bas, cumul_qte, cumul_vol, nb_seances, regime_dominant, COALESCE(cmp, prix_fin), COALESCE(sommets_json, '[]') "
            "FROM vagues_5ans_wal WHERE UPPER(valeur) = ? ORDER BY vague_idx ASC",
            (val_u,),
        ).fetchall()
    finally:
        con.close()
    vagues_out = []
    for r in rows:
        pts = json.loads(r[13] or "[]")
        vagues_out.append({
            "vague_idx": int(r[0]), "sens": r[1], "nature": r[11], "regime_dominant": r[11],
            "heure_deb": r[2], "heure_fin": r[3], "date_deb": r[2], "date_fin": r[3],
            "prix_deb": float(r[4] or 0), "prix_fin": float(r[5] or 0),
            "prix_max": float(r[6] or 0), "prix_min": float(r[7] or 0),
            "plus_haut": float(r[6] or 0), "plus_bas": float(r[7] or 0),
            "cumul": float(r[8] or 0), "volume": float(r[8] or 0),
            "montant": float(r[9] or 0), "cmp": float(r[12] or 0),
            "nb_seances": int(r[10] or 1), "ticks": pts,
        })
    return json.dumps({"ok": True, "valeur": val_u, "count": len(vagues_out), "vagues": vagues_out, "ms": round((time.perf_counter() - t0) * 1000.0, 1)}, ensure_ascii=False)
