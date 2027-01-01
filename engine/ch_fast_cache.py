
import json


def _ch_log_exc(loc: str, err: Exception):
    import os as _os_e
    import sys as _sys_e
    _sys_e.stderr.write(f"[CH-ERR:{loc}] {type(err).__name__}: {err}\n")
    if _os_e.environ.get("CH_MODE_STATION", "CONSTRUCTION").strip().upper() == "CONSTRUCTION":
        raise

"""Moteur Optimal Phase 1 (0 Faute, Auto-Init HF & Local) : Sync Direct Neon, Pre-Calcul & Cache RAM LRU."""
import os
import sqlite3
import threading
import time
from collections import OrderedDict
from datetime import datetime, timedelta, timezone
from pathlib import Path

from engine.ch_wavecandle_engine import calculer_vagues_et_camembert_seance, init_tables_moteur

TZ_TN = timezone(timedelta(hours=1))
MAX_LRU_ITEMS = 21200

_LOCK = threading.RLock()
_WRITE_LOCK = threading.Lock()
_LRU_SEANCES = OrderedDict()
_INDEX_READY = False
_LAST_LIVE_CALC_TS = 0.0

def assurer_index_couvrants(db_path: str = "Historique/bvmt_live.db") -> None:
    global _INDEX_READY
    if _INDEX_READY:
        return
    with _LOCK:
        if _INDEX_READY:
            return
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        con = sqlite3.connect(db_path, timeout=30.0)
        con.execute("PRAGMA busy_timeout = 30000")
        con.execute("PRAGMA journal_mode = WAL")
        init_tables_moteur(con)
        con.executescript("""
            CREATE TABLE IF NOT EXISTS ticks_live (
                seance TEXT, seance_iso TEXT, valeur TEXT, idx INTEGER, heure TEXT,
                cours REAL, variation REAL, qte_seance REAL, delta_qte REAL, capitaux REAL,
                ouverture REAL, plus_haut REAL, plus_bas REAL, cloture_veille REAL,
                statut TEXT, nature_operation TEXT, alerte_volatilis TEXT,
                t0_achat REAL, t0_vente REAL, t1_achat REAL, t1_vente REAL, date_seance_fr TEXT
            );
            CREATE TABLE IF NOT EXISTS synthese_cloture (
                seance TEXT, seance_iso TEXT, valeur TEXT, ouverture REAL,
                plus_haut REAL, plus_bas REAL, cloture REAL, variation REAL,
                volume REAL, capitaux REAL, PRIMARY KEY (seance_iso, valeur)
            );
            CREATE TABLE IF NOT EXISTS chandeliers_multi_ut (
                valeur TEXT, seance TEXT, seance_iso TEXT, ut TEXT, filtre_blocs TEXT,
                bucket_heure TEXT, ouverture REAL, plus_haut REAL, plus_bas REAL,
                cloture REAL, volume REAL, capitaux REAL, nb_ticks INTEGER, statut_verrou INTEGER,
                PRIMARY KEY (valeur, ut, seance_iso, bucket_heure)
            );
            CREATE INDEX IF NOT EXISTS idx_vp_cover ON vagues_polygonales(seance_iso, valeur, vague_idx);
            CREATE INDEX IF NOT EXISTS idx_cam_cover ON stats_camembert_seance(seance_iso, valeur);
            CREATE INDEX IF NOT EXISTS idx_cmu_cover ON chandeliers_multi_ut(valeur, ut, seance_iso, bucket_heure);
            CREATE INDEX IF NOT EXISTS idx_syn_cover ON synthese_cloture(seance_iso, valeur);
            CREATE INDEX IF NOT EXISTS idx_tks_cover ON ticks_live(seance_iso, valeur, idx);
        """)
        con.commit()
        con.close()
        _INDEX_READY = True

def _bucket_5m(heure_str: str) -> str:
    parts = str(heure_str or "09:00:00").strip().split(":")
    try:
        return f"{int(parts[0]):02d}:{(int(parts[1]) // 5) * 5:02d}:00"
    except Exception as _ch_e_66:
        _ch_log_exc("engine/ch_fast_cache.py:L66", _ch_e_66)
        return "09:00:00"

def synchroniser_et_calculer_direct(db_path: str = "Historique/bvmt_live.db") -> dict:
    if not _WRITE_LOCK.acquire(blocking=False):
        return {"ok": True, "skipped": "sync_en_cours"}
    try:
        import storage_engine as se
        db_p = Path(db_path)
        assurer_index_couvrants(str(db_p))
        pg = se.get_pg_conn()
        if not pg:
            return {"ok": True, "ticks_sync": 0, "seances": {}}
        con_chk_s = sqlite3.connect(str(db_p), timeout=15.0)
        loc_cnt_map = dict(con_chk_s.execute("SELECT seance_iso, COUNT(*) FROM ticks_live GROUP BY seance_iso").fetchall())
        loc_vg_set = {r[0] for r in con_chk_s.execute("SELECT DISTINCT seance_iso FROM vagues_polygonales").fetchall()}
        con_chk_s.close()
        with pg.cursor() as cur:
            cur.execute("SELECT seance_iso::text, COUNT(*) FROM ticks_intraday_pro WHERE seance_iso >= (CURRENT_DATE - INTERVAL '3 days') AND cours > 0 GROUP BY seance_iso ORDER BY seance_iso ASC")
            pg_sig_rows = cur.fetchall()
            seances_a_sync = [s for s, cnt in pg_sig_rows if s and (int(cnt or 0) != int(loc_cnt_map.get(s, -1)) or s not in loc_vg_set)]
            if not seances_a_sync:
                pg.close()
                return {"ok": True, "ticks_sync": 0, "skipped": "a_jour", "seances": {}}
            cur.execute("""
                SELECT seance_iso::text, valeur, COALESCE(idx, seq_idx), heure, cours,
                       COALESCE(delta_qte, qte, 0), COALESCE(qte, 0), capitaux,
                       COALESCE(sens_lr, nature_op, 'ACHAT'), COALESCE(nature_op, 'ORDRE_DIRECT'),
                       bid_ref, ask_ref
                FROM ticks_intraday_pro
                WHERE seance_iso::text = ANY(%s) AND cours > 0
                ORDER BY seance_iso ASC, UPPER(valeur) ASC, COALESCE(idx, seq_idx) ASC
            """, (seances_a_sync,))
            rows_pg = cur.fetchall()
        pg.close()
        if not rows_pg:
            return {"ok": True, "ticks_sync": 0, "seances": {}}

        con = sqlite3.connect(str(db_p), timeout=30.0)
        con.execute("PRAGMA busy_timeout = 30000")
        loc_cols = {r[1] for r in con.execute("PRAGMA table_info(ticks_live)").fetchall()}
        seances_imp = sorted({r[0] for r in rows_pg if r[0]})
        for s_iso in seances_imp:
            con.execute("DELETE FROM ticks_live WHERE seance_iso = ?", (s_iso,))

        cum_q, last_px, seq_cnt, batch_tks = {}, {}, {}, []
        use_cols = [c for c in ("seance", "seance_iso", "valeur", "idx", "heure", "cours", "variation", "qte_seance", "delta_qte", "capitaux", "statut", "nature_operation", "alerte_volatilis", "t0_achat", "t0_vente", "t1_achat", "t1_vente", "date_seance_fr") if c in loc_cols]
        for s_iso, val, _idx_raw, hr, crs, dq, q_cum, cap, sens, nat, bid, ask in rows_pg:
            val_u = str(val or "").strip().upper()
            if not val_u:
                continue
            fr_dt = "/".join(reversed(s_iso.split("-")))
            k = (s_iso, val_u)
            seq_cnt[k] = seq_cnt.get(k, 0) + 1
            px_f, dq_f = float(crs or 0), float(dq or 0)
            cum_q[k] = float(q_cum) if float(q_cum or 0) > cum_q.get(k, 0.0) else (cum_q.get(k, 0.0) + dq_f)
            prev_p = last_px.get(k, px_f)
            var_pct = round(((px_f - prev_p) / prev_p) * 100.0, 2) if prev_p > 0 else 0.0
            last_px[k] = px_f
            sens_u = "VENTE" if str(sens).upper().startswith("V") else "ACHAT"
            rec = {"seance": fr_dt, "seance_iso": s_iso, "valeur": val_u, "idx": seq_cnt[k], "heure": str(hr or ""), "cours": px_f, "variation": var_pct, "qte_seance": cum_q[k], "delta_qte": dq_f, "capitaux": float(cap or round(px_f * dq_f, 3)), "statut": sens_u, "nature_operation": sens_u, "alerte_volatilis": str(nat or "ORDRE_DIRECT"), "t0_achat": float(bid or px_f), "t0_vente": float(ask or px_f), "t1_achat": float(bid or px_f), "t1_vente": float(ask or px_f), "date_seance_fr": fr_dt}
            batch_tks.append(tuple(rec[c] for c in use_cols))

        con.executemany(f"INSERT OR REPLACE INTO ticks_live ({','.join(use_cols)}) VALUES ({','.join('?' for _ in use_cols)})", batch_tks)
        s_cols = {r[1] for r in con.execute("PRAGMA table_info(synthese_cloture)").fetchall()}
        c_cols = {r[1] for r in con.execute("PRAGMA table_info(chandeliers_multi_ut)").fetchall()}

        for s_iso in seances_imp:
            fr_dt = "/".join(reversed(s_iso.split("-")))
            for val, p_min, p_max, vol_tot, cap_tot in con.execute("SELECT valeur, MIN(cours), MAX(cours), SUM(delta_qte), SUM(capitaux) FROM ticks_live WHERE seance_iso=? AND cours > 0 GROUP BY valeur", (s_iso,)).fetchall():
                r_o = con.execute("SELECT cours FROM ticks_live WHERE seance_iso=? AND valeur=? ORDER BY idx ASC LIMIT 1", (s_iso, val)).fetchone()
                r_c = con.execute("SELECT cours, variation FROM ticks_live WHERE seance_iso=? AND valeur=? ORDER BY idx DESC LIMIT 1", (s_iso, val)).fetchone()
                rec_s = {"seance": fr_dt, "seance_iso": s_iso, "valeur": val, "ouverture": r_o[0], "plus_haut": p_max, "plus_bas": p_min, "cloture": r_c[0], "variation": r_c[1] or 0.0, "volume": vol_tot or 0, "capitaux": cap_tot or 0.0}
                use_s = [k for k in s_cols if k in rec_s]
                con.execute(f"INSERT OR REPLACE INTO synthese_cloture ({','.join(use_s)}) VALUES ({','.join('?' for _ in use_s)})", [rec_s[k] for k in use_s])
                rec_1j = {"valeur": str(val).upper(), "seance": fr_dt, "seance_iso": s_iso, "ut": "1J", "filtre_blocs": "TOUS", "bucket_heure": "14:59:00", "ouverture": r_o[0], "plus_haut": p_max, "plus_bas": p_min, "cloture": r_c[0], "volume": vol_tot or 0, "capitaux": cap_tot or 0.0, "nb_ticks": 1, "statut_verrou": 0}
                use_1j = [k for k in c_cols if k in rec_1j]
                con.execute(f"INSERT OR REPLACE INTO chandeliers_multi_ut ({','.join(use_1j)}) VALUES ({','.join('?' for _ in use_1j)})", [rec_1j[k] for k in use_1j])

            buckets = {}
            for val, hr, crs, dq, cap in con.execute("SELECT UPPER(valeur), heure, cours, COALESCE(delta_qte,0), COALESCE(capitaux,0) FROM ticks_live WHERE seance_iso=? AND cours > 0 ORDER BY UPPER(valeur) ASC, idx ASC", (s_iso,)).fetchall():
                bk = (val, _bucket_5m(hr))
                b = buckets.get(bk)
                if b is None:
                    buckets[bk] = {"o": crs, "h": crs, "l": crs, "c": crs, "v": dq, "cap": cap, "n": 1}
                else:
                    b["h"], b["l"], b["c"] = max(b["h"], crs), min(b["l"], crs), crs
                    b["v"] += dq; b["cap"] += cap; b["n"] += 1
            for (val, b_hr), b in buckets.items():
                rec_5 = {"valeur": val, "seance": fr_dt, "seance_iso": s_iso, "ut": "5m", "filtre_blocs": "TOUS", "bucket_heure": b_hr, "ouverture": b["o"], "plus_haut": b["h"], "plus_bas": b["l"], "cloture": b["c"], "volume": b["v"], "capitaux": b["cap"], "nb_ticks": b["n"], "statut_verrou": 0}
                use_5 = [k for k in c_cols if k in rec_5]
                con.execute(f"INSERT OR REPLACE INTO chandeliers_multi_ut ({','.join(use_5)}) VALUES ({','.join('?' for _ in use_5)})", [rec_5[k] for k in use_5])

        try:
            _logos_dir = Path(db_p).resolve().parent.parent / "logos"
            _tbls_lg = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table' AND name IN ('marche_580', 'logos_bvmt')").fetchall()}
            if _logos_dir.is_dir() and "logos_bvmt" in _tbls_lg:
                _m580_names = {str(r[0]).strip().upper(): str(r[0]).strip() for r in con.execute("SELECT valeur FROM marche_580").fetchall() if r[0]} if "marche_580" in _tbls_lg else {}
                for _lf in _logos_dir.iterdir():
                    if _lf.suffix.lower() in (".webp", ".jpg", ".jpeg", ".png"):
                        _stem_u = _lf.stem.strip().upper()
                        _ct = "image/webp" if _lf.suffix.lower() == ".webp" else ("image/png" if _lf.suffix.lower() == ".png" else "image/jpeg")
                        _b_lg = _lf.read_bytes()
                        con.execute("INSERT OR IGNORE INTO logos_bvmt (cle, dossier, nom_fichier, content_type, blob_data) VALUES (?, 'logos', ?, ?, ?)", (f"logos/{_lf.name}", _lf.name, _ct, _b_lg))
                        for _vu_m, _v_orig in _m580_names.items():
                            if _vu_m.startswith(_stem_u) and _vu_m != _stem_u:
                                _canon = f"{_v_orig}{_lf.suffix.lower()}"
                                con.execute("INSERT OR IGNORE INTO logos_bvmt (cle, dossier, nom_fichier, content_type, blob_data) VALUES (?, 'logos', ?, ?, ?)", (f"logos/{_canon}", _canon, _ct, _b_lg))
        except Exception as _e_lg:
            _ch_log_exc("engine/ch_fast_cache.py:sync_logos", _e_lg)
        rows_1j_pg = con.execute("SELECT UPPER(valeur), seance_iso, ouverture, plus_haut, plus_bas, cloture, volume, capitaux FROM chandeliers_multi_ut WHERE ut='1J' AND seance_iso IN ({})".format(",".join("?" for _ in seances_imp)), seances_imp).fetchall() if seances_imp else []
        rows_lr_pg = con.execute("SELECT seance_iso, UPPER(valeur), SUM(CASE WHEN statut='ACHAT' THEN COALESCE(delta_qte,0) ELSE 0 END), SUM(CASE WHEN statut='VENTE' THEN COALESCE(delta_qte,0) ELSE 0 END), SUM(CASE WHEN statut NOT IN ('ACHAT','VENTE') THEN COALESCE(delta_qte,0) ELSE 0 END) FROM ticks_live WHERE seance_iso IN ({}) GROUP BY seance_iso, UPPER(valeur)".format(",".join("?" for _ in seances_imp)), seances_imp).fetchall() if seances_imp else []
        lr_map = {(r[0], r[1]): (float(r[2] or 0), float(r[3] or 0), float(r[4] or 0)) for r in rows_lr_pg}
        con.commit()
        con.close()
        if rows_1j_pg:
            pg_w = se.get_pg_conn()
            if pg_w:
                try:
                    with pg_w.cursor() as cur_w:
                        for _vu, _si, _op, _hi, _lo, _cl, _vo, _ca in rows_1j_pg:
                            _qa, _qv, _qn = lr_map.get((_si, _vu), (0.0, 0.0, 0.0))
                            _tot_q = _qa + _qv + _qn
                            _aggr = round((_qa / _tot_q) * 100.0, 2) if _tot_q > 0 else 50.0
                            cur_w.execute("DELETE FROM chandeliers_multi_ut WHERE UPPER(valeur)=%s AND ut='1J' AND seance_iso=%s", (_vu, _si))
                            cur_w.execute("INSERT INTO chandeliers_multi_ut (seance_iso, valeur, ut, bucket_heure, ouverture, plus_haut, plus_bas, cloture, volume, capitaux, qte_ach, qte_ven, qte_neu, agressivite_pct) VALUES (%s, %s, '1J', '14:59:00', %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)", (_si, _vu, float(_op or 0), float(_hi or 0), float(_lo or 0), float(_cl or 0), float(_vo or 0), float(_ca or 0), _qa, _qv, _qn, _aggr))
                    pg_w.commit()
                finally:
                    pg_w.close()
        _cron_int = (os.environ.get("CRON_SECRET") or "").strip()
        return {"ok": True, "ticks_sync": len(batch_tks), "seances": {s: executer_cloture_bvmt(s, token=_cron_int, db_path=str(db_p)) for s in seances_imp}}
    finally:
        _WRITE_LOCK.release()


def _lire_seance_via_turso_http(val_u: str, iso_in: str, today_iso: str) -> dict | None:
    try:
        from engine.ch_turso_sync import TursoClientKA, _charger_env_turso
        u, tok = _charger_env_turso()
        if not u or not tok:
            return None
        cli = TursoClientKA()
        try:
            r_sc = cli.exec_batch([("SELECT DISTINCT seance_iso FROM synthese_cloture WHERE seance_iso IS NOT NULL ORDER BY seance_iso ASC", [])])
            seances = [r[0]["value"] for r in r_sc[0].get("rows", []) if r and r[0].get("value")]
            iso_q = iso_in or (seances[-1] if seances else today_iso)
            prev_iso = seances[seances.index(iso_q) - 1] if iso_q in seances and seances.index(iso_q) > 0 else ""
            next_iso = seances[seances.index(iso_q) + 1] if iso_q in seances and seances.index(iso_q) + 1 < len(seances) else ""
            res = cli.exec_batch([
                ("SELECT vague_idx, sens, heure_deb, heure_fin, prix_deb, prix_fin, prix_haut, prix_bas, cumul_qte, cumul_vol, cmp_vague, nb_ticks, nature_dominante, sommets_json FROM vagues_polygonales WHERE seance_iso=? AND UPPER(valeur)=? ORDER BY vague_idx ASC", [iso_q, val_u]),
                ("SELECT h_deb, h_fin, qte_ach, vol_ach, cmp_ach, ticks_ach, qte_ven, vol_ven, cmp_ven, ticks_ven, qte_neu, vol_neu, cmp_neu, ticks_neu, vol_total, cap_total, ticks_total, agressivite_ach_pct, nb_vagues FROM stats_camembert_seance WHERE seance_iso=? AND UPPER(valeur)=? LIMIT 1", [iso_q, val_u]),
                ("SELECT bucket_heure, ouverture, plus_haut, plus_bas, cloture, volume, capitaux FROM chandeliers_multi_ut WHERE UPPER(valeur)=? AND ut='5m' AND seance_iso=? ORDER BY bucket_heure ASC", [val_u, iso_q]),
            ])
            def _val(c):
                t = c.get("type")
                if t == "null": return None
                if t == "integer": return int(c["value"])
                if t == "float": return float(c["value"])
                return c.get("value")
            vagues = [{"vague_idx": _val(r[0]), "sens": _val(r[1]), "heure_deb": _val(r[2]), "heure_fin": _val(r[3]), "prix_deb": _val(r[4]), "prix_fin": _val(r[5]), "prix_haut": _val(r[6]), "prix_bas": _val(r[7]), "cumul_qte": _val(r[8]), "cumul_vol": _val(r[9]), "cmp_vague": _val(r[10]), "nb_ticks": _val(r[11]), "nature_dominante": _val(r[12]), "sommets_json": _val(r[13])} for r in res[0].get("rows", [])]
            cam_cols = ("h_deb", "h_fin", "qte_ach", "vol_ach", "cmp_ach", "ticks_ach", "qte_ven", "vol_ven", "cmp_ven", "ticks_ven", "qte_neu", "vol_neu", "cmp_neu", "ticks_neu", "vol_total", "cap_total", "ticks_total", "agressivite_ach_pct", "nb_vagues")
            cam_r = res[1].get("rows", [])
            camembert = dict(zip(cam_cols, [_val(x) for x in cam_r[0]])) if cam_r else {}
            bougies_5m = [{"heure": _val(r[0]), "open": _val(r[1]), "high": _val(r[2]), "low": _val(r[3]), "close": _val(r[4]), "volume": _val(r[5]), "capitaux": _val(r[6])} for r in res[2].get("rows", [])]
            try:
                from engine.ch_blocs_intelligence import analyser_flux_et_blocs_seance
                _tks_syn = []
                for _vg in vagues:
                    try:
                        _sms = json.loads(_vg.get("sommets_json") or "[]")
                    except Exception as _ch_e_186:
                        _ch_log_exc("engine/ch_fast_cache.py:L186", _ch_e_186)
                        _sms = []
                    _vg["sommets"] = []
                    for _s in _sms:
                        _hr_s = str(_s[0] if isinstance(_s, (list, tuple)) else _s.get("heure", _vg.get("heure_deb", "09:00")))
                        _px_s = float(_s[1] if isinstance(_s, (list, tuple)) else (_s.get("prix") or _s.get("cours") or _vg.get("prix_fin") or 0))
                        _qt_s = float(_s[2] if isinstance(_s, (list, tuple)) else (_s.get("qte") or _s.get("delta_qte") or 1))
                        if _px_s > 0:
                            _vg["sommets"].append([_hr_s, _px_s, _qt_s])
                            _tks_syn.append({"heure": _hr_s, "cours": _px_s, "delta_qte": _qt_s, "statut": _vg.get("sens", "ACHAT"), "nature_operation": _vg.get("nature_dominante", "COTATION")})
                _bi_out = analyser_flux_et_blocs_seance(val_u, _tks_syn, iso_q)
                if _bi_out["vagues"]:
                    vagues = _bi_out["vagues"]
                if _bi_out["camembert"].get("vol_total", 0) > 0:
                    camembert.update({k: v for k, v in _bi_out["camembert"].items() if k not in ("h_deb", "h_fin") or v})
                if float(camembert.get("qte_ach") or 0) <= 0 and float(camembert.get("vol_ach") or 0) > 0:
                    camembert["qte_ach"] = float(camembert["vol_ach"])
                if float(camembert.get("qte_ven") or 0) <= 0 and float(camembert.get("vol_ven") or 0) > 0:
                    camembert["qte_ven"] = float(camembert["vol_ven"])
                if float(camembert.get("qte_neu") or 0) <= 0 and float(camembert.get("vol_neu") or 0) > 0:
                    camembert["qte_neu"] = float(camembert["vol_neu"])
                _intel_turso = _bi_out["intelligence_blocs"]
            except Exception as _e_tbi:
                _ch_log_exc("engine/ch_fast_cache.py:L196", _e_tbi)
                _intel_turso = {"erreur_intel": str(_e_tbi)}
            if not vagues and not bougies_5m and camembert.get("vol_total", 0) <= 0:
                res_fb = cli.exec_batch([
                    ("SELECT ticker, libelle, cours, cloture_veille, ouverture, plus_haut, plus_bas, variation_pct, COALESCE(heure_marche, '14:05') FROM indices_bvmt_live WHERE UPPER(ticker) = ? OR UPPER(libelle) = ? LIMIT 1", [val_u, val_u]),
                    ("SELECT seance_iso, ouverture, plus_haut, plus_bas, cloture, volume, capitaux, variation, cloture_veille FROM synthese_cloture WHERE UPPER(valeur) = ? AND seance_iso <= ? AND (cloture > 0 OR ouverture > 0) ORDER BY seance_iso DESC LIMIT 1", [val_u, iso_q]),
                ])
                r_idx = res_fb[0].get("rows", []) if len(res_fb) > 0 else []
                r_syn = res_fb[1].get("rows", []) if len(res_fb) > 1 else []
                if r_idx:
                    ri = r_idx[0]
                    c_i = float(_val(ri[2]) or 0.0)
                    o_i = float(_val(ri[4]) or _val(ri[3]) or c_i)
                    if o_i > c_i * 5 or o_i <= 0:
                        o_i = float(_val(ri[3]) or c_i)
                    h_i = max(o_i, c_i, float(_val(ri[5]) or c_i))
                    l_i = min(x for x in (o_i, c_i, float(_val(ri[6]) or c_i)) if x > 0)
                    hr_i = str(_val(ri[8]) or "14:05")
                    sns_i = "ACHAT" if c_i >= o_i else "VENTE"
                    vagues = [{"num_vague": 1, "sens": sns_i, "heure_deb": "09:00", "heure_fin": hr_i, "prix_deb": o_i, "prix_fin": c_i, "prix_haut": h_i, "prix_bas": l_i, "volume_vague": 1.0, "capitaux_vague": c_i, "nb_ticks": 2, "nature_dominante": "INDICE_BVMT", "sommets": [["09:00", o_i, 1.0], [hr_i, c_i, 1.0]]}]
                elif r_syn:
                    rs = r_syn[0]
                    iso_q = str(_val(rs[0]) or iso_q)
                    c_s = float(_val(rs[4]) or 0.0)
                    o_s = float(_val(rs[1]) or _val(rs[8]) or c_s)
                    if o_s <= 0:
                        o_s = c_s
                    h_s = max(o_s, c_s, float(_val(rs[2]) or c_s))
                    l_s = min(x for x in (o_s, c_s, float(_val(rs[3]) or c_s)) if x > 0)
                    v_s = float(_val(rs[5]) or 1.0)
                    cap_s = float(_val(rs[6]) or (c_s * v_s))
                    sns_s = "ACHAT" if c_s >= o_s else "VENTE"
                    vagues = [{"num_vague": 1, "sens": sns_s, "heure_deb": "11:30", "heure_fin": "14:05", "prix_deb": o_s, "prix_fin": c_s, "prix_haut": h_s, "prix_bas": l_s, "volume_vague": v_s, "capitaux_vague": cap_s, "nb_ticks": 2, "nature_dominante": "FIXING_SYNTHESE", "sommets": [["11:30", o_s, max(1.0, v_s / 2.0)], ["14:05", c_s, max(1.0, v_s / 2.0)]]}]
                    camembert = {"vol_total": v_s, "cap_total": cap_s, "vol_ach": v_s if sns_s == "ACHAT" else 0.0, "cap_ach": cap_s if sns_s == "ACHAT" else 0.0, "vol_ven": v_s if sns_s == "VENTE" else 0.0, "cap_ven": cap_s if sns_s == "VENTE" else 0.0, "vol_neu": 0.0, "cap_neu": 0.0, "ticks_ach": 1 if sns_s == "ACHAT" else 0, "ticks_ven": 1 if sns_s == "VENTE" else 0, "ticks_neu": 0, "h_deb": "11:30", "h_fin": "14:05"}
                else:
                    return None
            return {"ok": True, "valeur": val_u, "seance_iso": iso_q, "prev_iso": prev_iso, "next_iso": next_iso, "vagues": vagues, "camembert": camembert, "bougies_5m": bougies_5m, "intelligence_blocs": _intel_turso, "cache": "TURSO_EDGE"}
        finally:
            cli.close()
    except Exception as _ch_e_201:
        if "BLOCKED" not in str(_ch_e_201) and "forbidden" not in str(_ch_e_201).lower():
            _ch_log_exc("engine/ch_fast_cache.py:L201", _ch_e_201)
        return None


_LIVE_TRUTH_PATH = Path("/dev/shm/ch_live_truth.json") if Path("/dev/shm").is_dir() else (Path(__file__).resolve().parent.parent / "Historique" / "ch_live_truth.json")
_LIVE_TRUTH_STATE = {"seance_iso": "", "max_seq": 0, "by_val": {}, "updated_ts": 0.0}

def _rafraichir_json_live_truth_neon() -> dict:
    today_iso = datetime.now(TZ_TN).strftime("%Y-%m-%d")
    if _LIVE_TRUTH_STATE["seance_iso"] != today_iso:
        _LIVE_TRUTH_STATE.update({"seance_iso": today_iso, "max_seq": 0, "by_val": {}, "updated_ts": 0.0})
    try:
        import storage_engine as _se_lt
        conn = _se_lt.get_pg_conn()
        if not conn:
            return _LIVE_TRUTH_STATE
        with conn.cursor() as cur:
            cur.execute("""
                SELECT MIN(COALESCE(seq_idx, 0)) AS s_id, valeur, heure, cours, qte, MAX(capitaux), MAX(sens_lr), MAX(nature_op), BOOL_OR(COALESCE(est_gros_bloc, FALSE))
                FROM ticks_intraday_pro
                WHERE seance_iso = %s::date AND COALESCE(seq_idx, 0) > %s
                GROUP BY valeur, heure, cours, qte
                ORDER BY heure ASC, s_id ASC LIMIT 10000
            """, (today_iso, int(_LIVE_TRUTH_STATE["max_seq"])))
            rows = cur.fetchall() or []
        conn.close()
        if not rows:
            _LIVE_TRUTH_STATE["updated_ts"] = time.time()
            return _LIVE_TRUTH_STATE
        by_val = _LIVE_TRUTH_STATE["by_val"]
        max_s = int(_LIVE_TRUTH_STATE["max_seq"])
        touched = set()
        for seq_i, val, hr, crs, qt, cap, sens, nat, bloc in rows:
            s_i = int(seq_i or 0)
            max_s = max(max_s, s_i)
            vu = str(val or "").strip().upper()
            if not vu:
                continue
            touched.add(vu)
            lst = by_val.setdefault(vu, [])
            px = float(crs or 0.0)
            dq = float(qt or 0.0)
            prev_px_lr = lst[-1]["cours"] if lst else px
            prev_sn_lr = lst[-1]["statut"] if lst else "ACHAT"
            cum_q = (lst[-1]["qte_seance"] if lst else 0.0) + dq
            hr_s = str(hr or "")
            nat_u = str(nat or "COTATION").strip().upper()
            est_bloc_lr = bool(bloc) or ("BLOC" in nat_u) or (hr_s >= "14:15:00")
            sens_u = str(sens or "").strip().upper()
            if sens_u in ("ACHAT", "VENTE"):
                sn = sens_u
            elif est_bloc_lr:
                if px > prev_px_lr:
                    sn = "ACHAT"
                elif px < prev_px_lr:
                    sn = "VENTE"
                else:
                    sn = prev_sn_lr if prev_sn_lr in ("ACHAT", "VENTE") else "ACHAT"
            else:
                sn = "VENTE" if sens_u.startswith("V") else "ACHAT"
            nat_out = f"BLOC_{sn}" if (est_bloc_lr and not nat_u.startswith("BLOC_")) else (nat_u if nat_u else "COTATION")
            _seen_k = (hr_s, round(px, 4), round(dq, 3))
            if any((x["heure"], round(x["cours"], 4), round(x["delta_qte"], 3)) == _seen_k for x in lst):
                continue
            lst.append({
                "idx": len(lst) + 1, "seq_idx": s_i, "heure": hr_s,
                "cours": px, "delta_qte": dq, "capitaux": float(cap or round(px * dq, 3)),
                "statut": sn, "nature_operation": nat_out,
                "alerte_volatilis": "GROS_BLOC" if est_bloc_lr else "", "qte_seance": cum_q
            })
            lst.sort(key=lambda x: (x["heure"], x["seq_idx"]))
        _LIVE_TRUTH_STATE["max_seq"] = max_s
        _LIVE_TRUTH_STATE["updated_ts"] = time.time()
        from engine.ch_blocs_intelligence import analyser_flux_et_blocs_seance
        vagues_map = _LIVE_TRUTH_STATE.setdefault("vagues_by_val", {})
        cam_map = _LIVE_TRUTH_STATE.setdefault("cam_by_val", {})
        intel_map = _LIVE_TRUTH_STATE.setdefault("intel_by_val", {})
        fr_dt = "/".join(reversed(today_iso.split("-")))
        for vu in touched:
            tks_v = by_val.get(vu, [])
            if not tks_v:
                continue
            res_bi = analyser_flux_et_blocs_seance(vu, tks_v, today_iso)
            res_bi["camembert"]["seance"] = fr_dt
            vagues_map[vu] = res_bi["vagues"]
            cam_map[vu] = res_bi["camembert"]
            intel_map[vu] = res_bi["intelligence_blocs"]
        if False:
            vgs, cur_v = [], None
            for t in tks_v:
                sn = t["statut"] if t["statut"] in ("ACHAT", "VENTE") else (cur_v["sens"] if cur_v else "ACHAT")
                if cur_v is None or cur_v["sens"] != sn:
                    if cur_v is not None:
                        vgs.append(cur_v)
                    cur_v = {
                        "vague_idx": len(vgs) + 1, "sens": sn, "heure_deb": t["heure"], "heure_fin": t["heure"],
                        "prix_deb": t["cours"], "prix_fin": t["cours"], "prix_haut": t["cours"], "prix_bas": t["cours"],
                        "cumul_qte": t["delta_qte"], "cumul_vol": t["capitaux"], "cmp_vague": t["cours"],
                        "nb_ticks": 1, "nature_dominante": t["nature_operation"],
                        "sommets": [[t["heure"], t["cours"], t["delta_qte"]]]
                    }
                else:
                    cur_v["heure_fin"] = t["heure"]
                    cur_v["prix_fin"] = t["cours"]
                    cur_v["prix_haut"] = max(cur_v["prix_haut"], t["cours"])
                    cur_v["prix_bas"] = min(cur_v["prix_bas"], t["cours"])
                    cur_v["cumul_qte"] += t["delta_qte"]
                    cur_v["cumul_vol"] += t["capitaux"]
                    cur_v["cmp_vague"] = round(cur_v["cumul_vol"] / cur_v["cumul_qte"], 3) if cur_v["cumul_qte"] > 0 else t["cours"]
                    cur_v["nb_ticks"] += 1
                    cur_v["sommets"].append([t["heure"], t["cours"], t["delta_qte"]])
            if cur_v is not None:
                vgs.append(cur_v)
            for v_item in vgs:
                v_item["sommets_json"] = json.dumps(v_item["sommets"], ensure_ascii=False)
            vagues_map[vu] = [{k: val_i for k, val_i in v_item.items() if k != "sommets"} for v_item in vgs]
            qa = sum(t["delta_qte"] for t in tks_v if t["statut"] == "ACHAT")
            va = sum(t["capitaux"] for t in tks_v if t["statut"] == "ACHAT")
            qv = sum(t["delta_qte"] for t in tks_v if t["statut"] == "VENTE")
            vv = sum(t["capitaux"] for t in tks_v if t["statut"] == "VENTE")
            qn = sum(t["delta_qte"] for t in tks_v if t["statut"] not in ("ACHAT", "VENTE"))
            vn = sum(t["capitaux"] for t in tks_v if t["statut"] not in ("ACHAT", "VENTE"))
            vt = qa + qv + qn
            cam_map[vu] = {
                "h_deb": tks_v[0]["heure"], "h_fin": tks_v[-1]["heure"],
                "qte_ach": qa, "vol_ach": va, "cmp_ach": round(va / qa, 3) if qa > 0 else 0.0,
                "qte_ven": qv, "vol_ven": vv, "cmp_ven": round(vv / qv, 3) if qv > 0 else 0.0,
                "qte_neu": qn, "vol_neu": vn, "cmp_neu": round(vn / qn, 3) if qn > 0 else 0.0,
                "vol_total": vt, "cap_total": va + vv + vn, "ticks_total": len(tks_v),
                "agressivite_ach_pct": round((qa / vt) * 100.0, 2) if vt > 0 else 50.0,
                "nb_vagues": len(vgs), "seance": fr_dt
            }
        _LIVE_TRUTH_PATH.parent.mkdir(parents=True, exist_ok=True)
        tmp_f = _LIVE_TRUTH_PATH.with_suffix(".tmp")
        tmp_f.write_text(json.dumps({
            "seance_iso": today_iso, "max_seq": max_s, "updated_ts": _LIVE_TRUTH_STATE["updated_ts"],
            "ticks": by_val, "vagues": vagues_map, "camembert": cam_map
        }, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp_f, _LIVE_TRUTH_PATH)
    except Exception as _ch_e_341:
        _ch_log_exc("engine/ch_fast_cache.py:L341", _ch_e_341)
        pass
    return _LIVE_TRUTH_STATE

def lire_json_live_truth(val_u: str) -> dict | None:
    today_iso = datetime.now(TZ_TN).strftime("%Y-%m-%d")
    if _LIVE_TRUTH_STATE["seance_iso"] != today_iso or int(_LIVE_TRUTH_STATE["max_seq"]) == 0:
        _rafraichir_json_live_truth_neon()
    if _LIVE_TRUTH_STATE["seance_iso"] == today_iso and val_u in _LIVE_TRUTH_STATE["by_val"]:
        tks = _LIVE_TRUTH_STATE["by_val"].get(val_u, [])
        if tks:
            if not _LIVE_TRUTH_STATE.get("intel_by_val", {}).get(val_u):
                try:
                    from engine.ch_blocs_intelligence import analyser_flux_et_blocs_seance
                    _r_bi = analyser_flux_et_blocs_seance(val_u, [dict(x) for x in tks], today_iso)
                    _LIVE_TRUTH_STATE.setdefault("vagues_by_val", {})[val_u] = _r_bi["vagues"]
                    _LIVE_TRUTH_STATE.setdefault("cam_by_val", {})[val_u] = _r_bi["camembert"]
                    _LIVE_TRUTH_STATE.setdefault("intel_by_val", {})[val_u] = _r_bi["intelligence_blocs"]
                except Exception as _e_bi:
                    _ch_log_exc("engine/ch_fast_cache.py:L359", _e_bi)
                    _LIVE_TRUTH_STATE.setdefault("intel_by_val", {})[val_u] = {"erreur_intel": str(_e_bi)}
            return {"ok": True, "valeur": val_u, "seance_iso": today_iso, "ticks": tks, "vagues": _LIVE_TRUTH_STATE.get("vagues_by_val", {}).get(val_u, []), "camembert": _LIVE_TRUTH_STATE.get("cam_by_val", {}).get(val_u, {}), "intelligence_blocs": _LIVE_TRUTH_STATE.get("intel_by_val", {}).get(val_u, {}), "bougies_5m": [], "cache": "JSON_RAM_LIVE_TRUTH"}
    if _LIVE_TRUTH_PATH.is_file():
        try:
            d = json.loads(_LIVE_TRUTH_PATH.read_text(encoding="utf-8"))
            if d.get("seance_iso") == today_iso and val_u in d.get("ticks", {}):
                tks = d["ticks"][val_u]
                if tks:
                    return {"ok": True, "valeur": val_u, "seance_iso": today_iso, "ticks": tks, "vagues": d.get("vagues", {}).get(val_u, []), "camembert": d.get("camembert", {}).get(val_u, {}), "bougies_5m": [], "cache": "JSON_RAM_FILE"}
        except Exception as _ch_e_369:
            _ch_log_exc("engine/ch_fast_cache.py:L369", _ch_e_369)
            pass
    return None

class _TursoHttpCursor:
    def __init__(self, cli):
        self._cli = cli
        self._rows = []
    def execute(self, sql: str, params=()):
        res = self._cli.exec_batch([(sql, list(params or []))])
        out = []
        for r in (res[0].get("rows", []) if res else []):
            vals = []
            for c in r:
                v = c.get("value")
                tp = c.get("type")
                if v is None or tp == "null":
                    vals.append(None)
                elif tp == "integer":
                    vals.append(int(v))
                elif tp == "float":
                    vals.append(float(v))
                else:
                    vals.append(v)
            out.append(tuple(vals))
        self._rows = out
        return self
    def fetchall(self):
        return list(self._rows)
    def fetchone(self):
        return self._rows[0] if self._rows else None

class _TursoHttpConn:
    def __init__(self, t_url: str = "", t_tok: str = ""):
        from engine.ch_turso_sync import TursoClientKA
        self._cli = TursoClientKA()
    def cursor(self):
        return _TursoHttpCursor(self._cli)
    def execute(self, sql: str, params=()):
        return _TursoHttpCursor(self._cli).execute(sql, params)
    def close(self):
        self._cli.close()

def _ouvrir_lecture(db_path: str):
    t_url, t_tok = (os.environ.get("TURSO_DATABASE_URL") or "").strip(), (os.environ.get("TURSO_AUTH_TOKEN") or "").strip()
    if t_url and t_tok:
        return _TursoHttpConn(t_url, t_tok), "TURSO_EDGE"
    return sqlite3.connect(f"file:{Path(db_path).as_posix()}?mode=ro", uri=True, timeout=15.0), "SQLITE_COVER"

def servir_seance_instantanee(valeur: str, seance_iso: str = "", db_path: str = "Historique/bvmt_live.db") -> dict:
    global _LAST_LIVE_CALC_TS
    seance_iso = str(seance_iso or "").split(",")[0].strip()[:10]
    t0 = time.perf_counter()
    assurer_index_couvrants(db_path)
    val_u = str(valeur or "AMEN BANK").split("[")[0].strip().upper()
    today_iso = datetime.now(TZ_TN).strftime("%Y-%m-%d")
    iso_in = str(seance_iso or "").strip()
    if not iso_in or iso_in == today_iso:
        jt = lire_json_live_truth(val_u)
        if jt:
            jt["ms"] = round((time.perf_counter() - t0) * 1000, 3)
            return jt
        with _LOCK:
            live_hit = _LRU_SEANCES.get((val_u, today_iso))
            if live_hit and (time.monotonic() - live_hit.get("_ts_mono", 0.0)) < 2.5:
                out_l = {k: v for k, v in live_hit.items() if k != "_ts_mono"}
                out_l["cache"] = "RAM_LIVE_2S"
                out_l["ms"] = round((time.perf_counter() - t0) * 1000, 3)
                return out_l
            if (time.monotonic() - _LAST_LIVE_CALC_TS) > 3.0:
                _LAST_LIVE_CALC_TS = time.monotonic()
                threading.Thread(target=synchroniser_et_calculer_direct, args=(db_path,), daemon=True).start()

    if iso_in and iso_in < today_iso:
        with _LOCK:
            hit_early = _LRU_SEANCES.get((val_u, iso_in))
            if hit_early is not None:
                _LRU_SEANCES.move_to_end((val_u, iso_in))
                return {**hit_early, "cache": "RAM_LRU", "ms": round((time.perf_counter() - t0) * 1000, 3)}
    if (os.environ.get("TURSO_DATABASE_URL") or "").strip():
        t_http = _lire_seance_via_turso_http(val_u, iso_in, today_iso)
        if t_http and t_http.get("vagues"):
            t_http["ms"] = round((time.perf_counter() - t0) * 1000, 3)
            with _LOCK:
                c_copy = dict(t_http)
                if t_http["seance_iso"] >= today_iso:
                    c_copy["_ts_mono"] = time.monotonic()
                _LRU_SEANCES[(val_u, t_http["seance_iso"])] = c_copy
            return t_http
    con, src_tag = _ouvrir_lecture(db_path)
    try:
        seances = [r[0] for r in con.execute("SELECT DISTINCT seance_iso FROM synthese_cloture WHERE seance_iso IS NOT NULL ORDER BY seance_iso ASC").fetchall()]
        iso_q = iso_in or (seances[-1] if seances else today_iso)
        prev_iso = seances[seances.index(iso_q) - 1] if iso_q in seances and seances.index(iso_q) > 0 else ""
        next_iso = seances[seances.index(iso_q) + 1] if iso_q in seances and seances.index(iso_q) + 1 < len(seances) else ""
        ck = (val_u, iso_q)
        if iso_q < today_iso:
            with _LOCK:
                hit = _LRU_SEANCES.get(ck)
                if hit is not None:
                    _LRU_SEANCES.move_to_end(ck)
                    return {**hit, "cache": "RAM_LRU", "ms": round((time.perf_counter() - t0) * 1000, 3)}

        vagues = [{"vague_idx": r[0], "sens": r[1], "heure_deb": r[2], "heure_fin": r[3], "prix_deb": r[4], "prix_fin": r[5], "prix_haut": r[6], "prix_bas": r[7], "cumul_qte": r[8], "cumul_vol": r[9], "cmp_vague": r[10], "nb_ticks": r[11], "nature_dominante": r[12], "sommets_json": r[13]} for r in con.execute("SELECT vague_idx, sens, heure_deb, heure_fin, prix_deb, prix_fin, prix_haut, prix_bas, cumul_qte, cumul_vol, cmp_vague, nb_ticks, nature_dominante, sommets_json FROM vagues_polygonales WHERE seance_iso=? AND UPPER(valeur)=? ORDER BY vague_idx ASC", (iso_q, val_u)).fetchall()]
        cam_row = con.execute("SELECT h_deb, h_fin, qte_ach, vol_ach, cmp_ach, ticks_ach, qte_ven, vol_ven, cmp_ven, ticks_ven, qte_neu, vol_neu, cmp_neu, ticks_neu, vol_total, cap_total, ticks_total, agressivite_ach_pct, nb_vagues FROM stats_camembert_seance WHERE seance_iso=? AND UPPER(valeur)=? LIMIT 1", (iso_q, val_u)).fetchone()
        cam_cols = ("h_deb", "h_fin", "qte_ach", "vol_ach", "cmp_ach", "ticks_ach", "qte_ven", "vol_ven", "cmp_ven", "ticks_ven", "qte_neu", "vol_neu", "cmp_neu", "ticks_neu", "vol_total", "cap_total", "ticks_total", "agressivite_ach_pct", "nb_vagues")
        bougies_5m = [{"heure": r[0], "open": r[1], "high": r[2], "low": r[3], "close": r[4], "volume": r[5], "capitaux": r[6]} for r in con.execute("SELECT bucket_heure, ouverture, plus_haut, plus_bas, cloture, volume, capitaux FROM chandeliers_multi_ut WHERE UPPER(valeur)=? AND ut='5m' AND seance_iso=? ORDER BY bucket_heure ASC", (val_u, iso_q)).fetchall()]
        payload = {"ok": True, "valeur": val_u, "seance_iso": iso_q, "prev_iso": prev_iso, "next_iso": next_iso, "vagues": vagues, "camembert": dict(zip(cam_cols, cam_row)) if cam_row else {}, "bougies_5m": bougies_5m, "cache": src_tag, "ms": round((time.perf_counter() - t0) * 1000, 3)}
        if iso_q < today_iso and vagues:
            with _LOCK:
                _LRU_SEANCES[ck] = payload
                _LRU_SEANCES.move_to_end(ck)
                if len(_LRU_SEANCES) > MAX_LRU_ITEMS:
                    _LRU_SEANCES.popitem(last=False)
        return payload
    finally:
        con.close()

def executer_cloture_bvmt(seance_iso: str = "", token: str = "", db_path: str = "Historique/bvmt_live.db") -> dict:
    expected = (os.environ.get("CRON_SECRET") or "").strip()
    if expected and token != expected:
        return {"ok": False, "error": "Jeton CRON_SECRET invalide"}
    db_p = Path(db_path)
    assurer_index_couvrants(str(db_p))
    iso_cible = str(seance_iso or "").strip() or datetime.now(TZ_TN).strftime("%Y-%m-%d")
    con_chk = sqlite3.connect(str(db_p), timeout=15.0)
    n_tks_loc = con_chk.execute("SELECT COUNT(*) FROM ticks_live WHERE seance_iso=?", (iso_cible,)).fetchone()[0]
    con_chk.close()
    if n_tks_loc == 0 and not _WRITE_LOCK.locked():
        try:
            synchroniser_et_calculer_direct(str(db_p))
        except Exception as _ch_e_464:
            _ch_log_exc("engine/ch_fast_cache.py:L464", _ch_e_464)
            pass
    res_vc = calculer_vagues_et_camembert_seance(db_p, iso_cible)
    con = sqlite3.connect(str(db_p), timeout=30.0)
    con.execute("PRAGMA busy_timeout = 30000")
    c_cols = {r[1] for r in con.execute("PRAGMA table_info(chandeliers_multi_ut)").fetchall()}
    ins_1j = 0
    for s_fr, s_iso, val, o, h, l, c, vol, cap in con.execute("SELECT seance, seance_iso, valeur, ouverture, plus_haut, plus_bas, cloture, volume, capitaux FROM synthese_cloture WHERE seance_iso=?", (iso_cible,)).fetchall():
        rec = {"valeur": str(val).upper(), "seance": s_fr, "seance_iso": s_iso, "ut": "1J", "filtre_blocs": "TOUS", "bucket_heure": "15:00:00", "ouverture": o, "plus_haut": h, "plus_bas": l, "cloture": c, "volume": vol or 0, "capitaux": cap or 0, "nb_ticks": 1, "statut_verrou": 1}
        use = [k for k in c_cols if k in rec]
        ins_1j += con.execute(f"INSERT OR REPLACE INTO chandeliers_multi_ut ({','.join(use)}) VALUES ({','.join('?' for _ in use)})", [rec[k] for k in use]).rowcount
    con.commit()
    con.close()
    with _LOCK:
        for k in [k for k in _LRU_SEANCES if k[1] == iso_cible]:
            _LRU_SEANCES.pop(k, None)
    turso_sync_st = "skip"
    try:
        from engine.ch_turso_sync import synchroniser_seance_turso as _sst_fn
        _sst_fn(iso_cible, db_path=str(db_p))
        turso_sync_st = "ok"
    except Exception as _ex_ts:
        _ch_log_exc("engine/ch_fast_cache.py:L485", _ex_ts)
        turso_sync_st = f"warn:{_ex_ts}"

    neon_purge_st = "skip"
    if turso_sync_st == "ok":
        try:
            import storage_engine as _se_p
            _pg_p = _se_p.get_pg_conn()
            with _pg_p.cursor() as _cur_p:
                _cur_p.execute("DELETE FROM ticks_intraday_pro WHERE seance_iso < (CURRENT_DATE - INTERVAL '15 days')")
                _del_n = _cur_p.rowcount
            _pg_p.commit()
            _pg_p.close()
            neon_purge_st = f"purged:{_del_n}"
        except Exception as _ex_np:
            _ch_log_exc("engine/ch_fast_cache.py:L499", _ex_np)
            neon_purge_st = f"warn:{_ex_np}"
    return {"ok": True, "seance_iso": iso_cible, "vagues_camembert": res_vc, "bougies_1j": ins_1j, "turso": turso_sync_st, "neon_purge": neon_purge_st}
