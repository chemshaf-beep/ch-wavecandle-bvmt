try:
    from config_adresses import ch_gerer_erreur
except ImportError:
    def ch_gerer_erreur(ctx, err):
        print(f"[CH-ERR] {ctx}: {err}", flush=True)
from datetime import datetime, timezone, timedelta
JOURS_FERIES_BVMT_2026 = {
    "2026-01-01", "2026-03-20", "2026-04-09", "2026-05-01",
    "2026-05-27", "2026-05-28", "2026-06-16", "2026-07-25",
    "2026-08-13", "2026-08-25", "2026-10-15", "2026-12-17",
}
TZ_TUNIS_HFT = timezone(timedelta(hours=1))

def _est_jour_ouvre_bvmt(dt_tn=None):
    d = dt_tn or datetime.now(TZ_TUNIS_HFT)
    return (d.weekday() < 5) and (d.strftime("%Y-%m-%d") not in JOURS_FERIES_BVMT_2026)

_CH_BN_LAST_NEON_COUNT = 0
_CH_BN_LAST_HF_TS = 0.0

def _archiver_boite_noire_10_seances_hf(ticks_list, seance_iso, final_cloture=False) -> bool:
    """
    Archive atomique JSONL.GZ dans HafDev/ch-wavecandle-data/boite_noire_10s/seance_YYYY-MM-DD.jsonl.gz
    avec rotation glissante stricte a 10 seances ouvrees (0 commit supplementaire).
    """
    if not ticks_list or not seance_iso:
        return True
    try:
        import gzip
        from huggingface_hub import HfApi, CommitOperationAdd, CommitOperationDelete
        import config_adresses as _ca_bn
        _, _hf_tok = _ca_bn.charger_tokens()
        if not _hf_tok:
            return False
        ds_repo = _ca_bn.ADRESSES.get("HF_DATASET_DATA", "HafDev/ch-wavecandle-data")
        api = HfApi(token=_hf_tok)
        raw_jsonl = chr(10).join(json.dumps(t, ensure_ascii=False) for t in ticks_list).encode("utf-8")
        gz_bytes = gzip.compress(raw_jsonl, compresslevel=6)
        target_path = f"boite_noire_10s/seance_{seance_iso}.jsonl.gz"
        ops = [CommitOperationAdd(path_in_repo=target_path, path_or_fileobj=gz_bytes)]
        if final_cloture:
            info = api.dataset_info(ds_repo)
            bn_files = sorted([s.rfilename for s in (info.siblings or []) if s.rfilename.startswith("boite_noire_10s/seance_") and s.rfilename.endswith(".jsonl.gz")])
            if target_path not in bn_files:
                bn_files.append(target_path)
                bn_files.sort()
            for old_f in bn_files[:-10]:
                ops.append(CommitOperationDelete(path_in_repo=old_f))
        api.create_commit(
            repo_id=ds_repo,
            repo_type="dataset",
            operations=ops,
            commit_message=f"data(boite-noire-10s): {seance_iso} ({len(ticks_list)} ops, {round(len(gz_bytes)/1024, 1)} Ko)"
        )
        print(f"[BOITE-NOIRE-10S-OK] {target_path} ({len(ticks_list)} ops | {round(len(gz_bytes)/1024, 1)} Ko)", flush=True)
        return True
    except Exception as _e_bn:
        ch_gerer_erreur("macsa_flux_live.py:boite_noire_10s", _e_bn)
        return False

_CH_BN_QUEUE = None
_CH_BN_WORKER_STARTED = False

def _bn_worker_loop():
    global _CH_BN_LAST_NEON_COUNT, _CH_BN_LAST_HF_TS
    while True:
        try:
            seance_iso, snap_ticks = _CH_BN_QUEUE.get()
            if not snap_ticks:
                _CH_BN_LAST_NEON_COUNT = 0
                continue
            if len(snap_ticks) > _CH_BN_LAST_NEON_COUNT:
                nouveaux = snap_ticks[_CH_BN_LAST_NEON_COUNT:]
                try:
                    import storage_engine as _se_bn
                    _pg = _se_bn.get_pg_conn()
                    with _pg.cursor() as _cur_pg:
                        for _tk_i, _tk in enumerate(nouveaux, start=_CH_BN_LAST_NEON_COUNT + 1):
                            _val_u = str(_tk.get("ticker") or _tk.get("valeur") or "").strip().upper()
                            _hr_u = str(_tk.get("heure") or "09:00:00").strip()
                            _px_u = float(_tk.get("prix") or _tk.get("cours") or 0.0)
                            _qt_u = float(_tk.get("qte") or _tk.get("delta_qte") or 0.0)
                            _sn_u = str(_tk.get("sens") or _tk.get("statut") or "NEUTRE").strip().upper()
                            if _val_u and _px_u > 0 and _qt_u > 0:
                                _cur_pg.execute(
                                    "INSERT INTO ticks_intraday_pro (seance_iso, valeur, idx, heure, cours, delta_qte, sens_lr) VALUES (%s, %s, %s, %s, %s, %s, %s) ON CONFLICT DO NOTHING",
                                    (seance_iso, _val_u, _tk_i, _hr_u, _px_u, _qt_u, _sn_u)
                                )
                    _pg.commit()
                    _CH_BN_LAST_NEON_COUNT = len(snap_ticks)
                except Exception as _e_pg_bn:
                    ch_gerer_erreur("macsa_flux_live.py:neon_worker_async", _e_pg_bn)
            now_m = time.monotonic()
            if (now_m - _CH_BN_LAST_HF_TS) >= 900.0:
                if _archiver_boite_noire_10_seances_hf(snap_ticks, seance_iso, final_cloture=False):
                    _CH_BN_LAST_HF_TS = now_m
        except Exception as _e_wk:
            ch_gerer_erreur("macsa_flux_live.py:bn_worker_loop", _e_wk)
            time.sleep(2.0)

def _sauver_dump_seance_ram(ticks_list, seance_iso):
    global _CH_BN_QUEUE, _CH_BN_WORKER_STARTED
    try:
        dump_fp = "/tmp/chw_seance_ram.json" if os.name != "nt" else os.path.join(os.environ.get("TEMP", "."), "chw_seance_ram.json")
        tmp_fp = dump_fp + ".tmp"
        with open(tmp_fp, "w", encoding="utf-8") as _df:
            json.dump({"version": "v4.0-HFT", "seance_iso": seance_iso, "count": len(ticks_list), "ticks": ticks_list}, _df, ensure_ascii=False)
        os.replace(tmp_fp, dump_fp)
        import queue, threading
        if _CH_BN_QUEUE is None:
            _CH_BN_QUEUE = queue.Queue(maxsize=1)
        if not _CH_BN_WORKER_STARTED:
            _CH_BN_WORKER_STARTED = True
            threading.Thread(target=_bn_worker_loop, daemon=True, name="ch-boite-noire-worker").start()
        if _CH_BN_QUEUE.full():
            try:
                _CH_BN_QUEUE.get_nowait()
            except Exception as _eq_drop:
                ch_gerer_erreur("macsa_flux_live.py:queue_drop_stale", _eq_drop)
        _CH_BN_QUEUE.put_nowait((seance_iso, list(ticks_list)))
    except Exception as _ch_err:
        ch_gerer_erreur("macsa_flux_live.py:L20", _ch_err)

def _purger_operations_seance_achevee(seance_iso, raison="ACK_BASE_FRONTAL"):
    global _COL_ALL_SEANCE_TICKS, _CH_BN_LAST_NEON_COUNT
    nb_purges = len(_COL_ALL_SEANCE_TICKS)
    if nb_purges > 0:
        ok_archive = _archiver_boite_noire_10_seances_hf(list(_COL_ALL_SEANCE_TICKS), seance_iso, final_cloture=True)
        if not ok_archive:
            print(f"[PURGE-BLOQUEE-SECURITE] Echec archivage boite_noire_10s pour {seance_iso} : {nb_purges} operations conservees en RAM.", flush=True)
            return False
        _COL_ALL_SEANCE_TICKS.clear()
        _CH_BN_LAST_NEON_COUNT = 0
        _sauver_dump_seance_ram([], seance_iso)
        print(f"[PURGE-COLLECTOR-OK] {nb_purges} opérations de la séance {seance_iso} archivées (10 séances) puis vidées ({raison}).", flush=True)
    return True
# === [TABLEAU_INDEX_ARCHITECTURE_DEBUT] ===
# FICHIER : macsa_flux_live.py | Collecteur Temps Reel WebSocket/REST MAC SA (77 valeurs BVMT -> SQLite WAL ticks_reels, ticks_live, limites_carnet, carnet_variations)
# TOTAL   : 977 lignes | 4 definitions principales (Recherche rapide : Ctrl+F [IDX-])
# ----------------------------------------------------------------------------------------------------
# [IDX-001] L49    : init_sqlite_wal()
# [IDX-002] L149   : wal_upsert_marche(items_maj)
# [IDX-003] L176   : wal_sync_carnets_et_ticks(carnets_dict, profondeur_dict, ticks_dict, marche_dict, isins_cibles)
# [IDX-004] L264   : main()
# === [TABLEAU_INDEX_ARCHITECTURE_FIN] ===
from orderflow_engine import (
    init_tables_orderflow, qualifier_tick_lee_ready_6n,
    calculer_wobi_reglementaire, detecter_nature_et_alertes, publier_heartbeat_flux
)
# -*- coding: utf-8 -*-
import os, sys, json, time, sqlite3
try:
    import msvcrt
except ImportError:
    msvcrt = None
from datetime import datetime
try:
    from openpyxl import Workbook
except ImportError:
    Workbook = None
try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sync_playwright = None

VERSION = 'v2.41'
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROFILE_DIR = os.path.join(BASE_DIR, 'chrome_macsa_profile')
CACHE = os.path.join(os.getenv('LOCALAPPDATA') or os.getenv('TEMP') or tempfile.gettempdir(), 'Temp', 'Bourse_MACSA_Cache') if os.getenv('LOCALAPPDATA') else os.path.join(os.getenv('TEMP', ''), 'Bourse_MACSA_Cache')
os.makedirs(CACHE, exist_ok=True)

COMPARTIMENTS = {
    '11': 'Négociation continue', '99': 'Négociation continue',
    '12': 'Négociation au fixing', '13': 'Négociation au fixing',
    '32': 'Droits / Lignes secondaires', '33': 'Lignes secondaires',
    '21': 'Obligations', '80': 'Indices BVMT'
}

ENTETES_42 = [
    'Date','Heure','Ticker','Etat','Qt.A','Achat','Vente','Qt.V','Cloture','CTO','VTO',
    'Ouverture','Dernier','Var','CMP','Qte','Volume','P.Haut','P.Bas','Seuil.S.Haut',
    'Seuil.S.Bas','Seuil.D.Haut','Seuil.D.Bas','Sens','Delta_Qte','Delta_Vol','T0_Prix',
    'T_Prix','T_CMP','T_Qte','T_Vol','T_Nb_Trd','T_Ouv','T_Haut','T_Bas','T_Var',
    'T_Alerte_Seuil','T_Alerte_Volatilis','T_Alerte_Carnet','T_Score_Anomalie',
    'T_Imbalance_Carnet','T_Spread_Pct'
]


os.makedirs(os.path.join(BASE_DIR, "Historique"), exist_ok=True)
DB_WAL_PATH = os.path.join(BASE_DIR, "Historique", "bvmt_live.db")
_WAL_CONN = None
_SEQ_ID = 0
_AUTH_ENDPOINT_DETECTE = ""

def init_sqlite_wal():
    global _WAL_CONN, _SEQ_ID
    if _WAL_CONN is not None:
        return _WAL_CONN
    conn = sqlite3.connect(DB_WAL_PATH, timeout=30.0, check_same_thread=False)
    conn.execute("PRAGMA busy_timeout=30000;")
    conn.execute("PRAGMA synchronous=NORMAL;")
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA synchronous=NORMAL;")
    conn.execute("PRAGMA temp_store=MEMORY;")
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS marche_580 (
            isin TEXT PRIMARY KEY,
            seq_id INTEGER DEFAULT 1,
            compartiment TEXT,
            valeur TEXT,
            code_ticker TEXT,
            cours REAL DEFAULT 0.0,
            cmp REAL DEFAULT 0.0,
            payload_json TEXT
        );
        CREATE INDEX IF NOT EXISTS idx_marche_seq ON marche_580(seq_id);
        CREATE INDEX IF NOT EXISTS idx_marche_comp ON marche_580(compartiment);

        CREATE TABLE IF NOT EXISTS limites_carnet (
            isin TEXT,
            sens TEXT,
            rang INTEGER,
            ordres INTEGER,
            qte INTEGER,
            prix REAL,
            PRIMARY KEY (isin, sens, rang)
        );

        CREATE TABLE IF NOT EXISTS profondeur_ordres (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            isin TEXT,
            sens TEXT,
            heure TEXT,
            qte INTEGER,
            prix REAL,
            ordres INTEGER
        );
        CREATE INDEX IF NOT EXISTS idx_prof_isin ON profondeur_ordres(isin);

        CREATE TABLE IF NOT EXISTS ticks_reels (
            exec_id TEXT PRIMARY KEY,
            isin TEXT,
            valeur TEXT,
            heure TEXT,
            prix REAL,
            qte REAL,
            sens_lr TEXT,
            bid_ref REAL,
            ask_ref REAL,
            seance_iso TEXT DEFAULT ''
        );
        CREATE INDEX IF NOT EXISTS idx_ticks_isin ON ticks_reels(isin);
        CREATE INDEX IF NOT EXISTS idx_ticks_reels_seance_val ON ticks_reels(seance_iso, valeur, heure);

        CREATE TABLE IF NOT EXISTS carnet_variations (
            seance TEXT,
            seance_iso TEXT,
            valeur TEXT,
            heure_python TEXT,
            heure_marche TEXT,
            etat TEXT,
            changements TEXT,
            qt_achat REAL,
            achat REAL,
            vente REAL,
            qt_vente REAL,
            cto REAL,
            vto REAL,
            seuil_s_haut REAL,
            seuil_s_bas REAL,
            seuil_d_haut REAL,
            seuil_d_bas REAL,
            dernier REAL,
            cloture REAL,
            prev_qt_achat REAL,
            prev_achat REAL,
            prev_vente REAL,
            prev_qt_vente REAL,
            prev_cto REAL,
            prev_vto REAL
        );
        CREATE INDEX IF NOT EXISTS idx_cvar_iso_val_hr ON carnet_variations(seance_iso, valeur, heure_marche);

        CREATE TABLE IF NOT EXISTS meta_session (
            cle TEXT PRIMARY KEY,
            valeur TEXT
        );
    """)
    row = conn.execute("SELECT COALESCE(MAX(seq_id), 0) FROM marche_580").fetchone()
    _SEQ_ID = int(row[0] or 0)
    conn.commit()
    _WAL_CONN = conn
    return conn

import queue as _q_mac_rt
import urllib.request as _ur_mac_rt

_MAC_FRONTAL_Q = _q_mac_rt.Queue(maxsize=500)
_MAC_FRONTAL_ON = False

def _mac_frontal_loop():
    while True:
        pkt = _MAC_FRONTAL_Q.get()
        try:
            f_url = (os.environ.get("CH_FRONTAL_URL") or "").strip().rstrip("/")
            if f_url in ("", "https://hf.space", "http://hf.space"):
                f_url = "https://hafdev-ch-wavecandle.hf.space"
            f_tok = (os.environ.get("CH_INGEST_TOKEN") or "").strip()
            if f_url and f_tok:
                _pkt_str = json.dumps(pkt, ensure_ascii=False)
                req = _ur_mac_rt.Request(
                    f"{f_url}/gradio_api/call/bvmt_data",
                    data=json.dumps({"data": [_pkt_str]}, ensure_ascii=False).encode("utf-8"),
                    headers={"Content-Type": "application/json; charset=utf-8"},
                    method="POST"
                )
                with _ur_mac_rt.urlopen(req, timeout=25.0) as r:
                    _ev_res = json.loads(r.read().decode("utf-8") or "{}")
                _ev_id = _ev_res.get("event_id")
                if _ev_id:
                    with _ur_mac_rt.urlopen(f"{f_url}/gradio_api/call/bvmt_data/{_ev_id}", timeout=25.0) as r2:
                        r2.read(256)
        except Exception as _efp:
            print(f"[FRONTAL-PUSH-ERR] ({f_url}/gradio_api/call/bvmt_data) {_efp} -> backoff 15s")
            time.sleep(15.0)
        finally:
            _MAC_FRONTAL_Q.task_done()

_CH_RETRY_QUEUE = []
_CH_NEXT_PUSH_ALLOWED_TS = 0.0
_CH_PENDING_BATCH_TICKS = []
_CH_PENDING_BATCH_ISO = ""

def _vider_file_reessai_frontal():
    global _CH_NEXT_PUSH_ALLOWED_TS
    if time.time() < _CH_NEXT_PUSH_ALLOWED_TS:
        return
    if _CH_PENDING_BATCH_TICKS:
        _batch = list(_CH_PENDING_BATCH_TICKS)
        _iso_b = _CH_PENDING_BATCH_ISO
        _CH_PENDING_BATCH_TICKS.clear()
        _CH_NEXT_PUSH_ALLOWED_TS = time.time() + 0.35
        if not _envoyer_unitaire_frontal("tick_delta", {"seance_iso": _iso_b, "ticks": _batch}):
            _CH_PENDING_BATCH_TICKS[:0] = _batch[-200:]
        return
    if _CH_RETRY_QUEUE:
        ev_t, pl_t = _CH_RETRY_QUEUE[0]
        _CH_NEXT_PUSH_ALLOWED_TS = time.time() + 0.35
        if _envoyer_unitaire_frontal(ev_t, pl_t):
            _CH_RETRY_QUEUE.pop(0)

def _relayer_tick_direct_frontal(event_type, payload):
    global _CH_NEXT_PUSH_ALLOWED_TS, _CH_PENDING_BATCH_ISO
    if event_type == "tick_delta" and isinstance(payload, dict):
        _tks_b = payload.get("ticks") or []
        if _tks_b:
            _CH_PENDING_BATCH_ISO = str(payload.get("seance_iso") or _CH_PENDING_BATCH_ISO)
            _CH_PENDING_BATCH_TICKS.extend(_tks_b)
            if len(_CH_PENDING_BATCH_TICKS) > 300:
                del _CH_PENDING_BATCH_TICKS[:-300]
        _vider_file_reessai_frontal()
        return
    if time.time() < _CH_NEXT_PUSH_ALLOWED_TS:
        # Remplacer l'ancien sync_intraday en attente par le plus recent
        _CH_RETRY_QUEUE[:] = [(e, p) for (e, p) in _CH_RETRY_QUEUE if e != event_type]
        _CH_RETRY_QUEUE.append((event_type, payload))
        return
    _CH_NEXT_PUSH_ALLOWED_TS = time.time() + 0.35
    if not _envoyer_unitaire_frontal(event_type, payload):
        _CH_RETRY_QUEUE[:] = [(e, p) for (e, p) in _CH_RETRY_QUEUE if e != event_type]
        _CH_RETRY_QUEUE.append((event_type, payload))

def _envoyer_unitaire_frontal(event_type, payload):
    global _MAC_FRONTAL_ON
    f_url = (os.environ.get("CH_FRONTAL_URL") or "").strip()
    f_tok = (os.environ.get("CH_INGEST_TOKEN") or "").strip()
    if not f_url or not f_tok:
        return
    if not _MAC_FRONTAL_ON:
        _MAC_FRONTAL_ON = True
        import threading as _th_m
        _th_m.Thread(target=_mac_frontal_loop, daemon=True, name="macsa-frontal-push").start()
    pkt = {"cmd": "ingest_delta", "ingest_token": f_tok, "event_type": event_type, "payload": payload}
    try:
        _MAC_FRONTAL_Q.put_nowait(pkt)
    except _q_mac_rt.Full:
        try:
            _MAC_FRONTAL_Q.get_nowait()
            _MAC_FRONTAL_Q.put_nowait(pkt)
        except Exception as _ch_err:
            ch_gerer_erreur("macsa_flux_live.py:L282", _ch_err)

def wal_upsert_marche(items_maj):
    if items_maj:
        _relayer_tick_direct_frontal("marche_delta", {"items": items_maj})
    global _SEQ_ID
    if not items_maj:
        return
    conn = init_sqlite_wal()
    rows_sql = []
    for isin, v in items_maj:
        _SEQ_ID += 1
        rows_sql.append((
            isin, _SEQ_ID, v.get("Compartiment", ""), v.get("Valeur", ""),
            v.get("Code_Ticker", ""), float(v.get("Cours") or 0),
            float(v.get("CMP") or 0),
            json.dumps({k: val for k, val in v.items() if not k.startswith("_")}, ensure_ascii=False)
        ))
    conn.executemany("""
        INSERT INTO marche_580 (isin, seq_id, compartiment, valeur, code_ticker, cours, cmp, payload_json)
        VALUES (?,?,?,?,?,?,?,?)
        ON CONFLICT(isin) DO UPDATE SET
            seq_id=excluded.seq_id, compartiment=excluded.compartiment, valeur=excluded.valeur,
            code_ticker=excluded.code_ticker, cours=excluded.cours, cmp=excluded.cmp,
            payload_json=excluded.payload_json
    """, rows_sql)
    init_tables_orderflow(conn)
    conn.execute("INSERT OR REPLACE INTO meta_session VALUES ('last_seq_id', ?)", (str(_SEQ_ID),))
    conn.execute("INSERT OR REPLACE INTO meta_session VALUES ('full_sbe_heartbeat', ?)", (f"{time.time():.3f}",))
    conn.commit()

def wal_sync_carnets_et_ticks(carnets_dict, profondeur_dict, ticks_dict, marche_dict, isins_cibles=None):
    conn = init_sqlite_wal()
    cibles_set = set(isins_cibles) if isins_cibles is not None else None
    if carnets_dict:
        l_rows = []
        isins_maj = []
        for isin, lims in carnets_dict.items():
            if cibles_set is not None and isin not in cibles_set:
                continue
            valides = [l for l in (lims or []) if float(l.get("qte") or 0) > 0 or float(l.get("prix") or 0) > 0]
            if not valides:
                continue
            isins_maj.append((isin,))
            for l in valides:
                l_rows.append((isin, l.get("sens", ""), int(l.get("rang", 0)), int(l.get("ordres", 0)), int(l.get("qte", 0)), float(l.get("prix", 0))))
        if isins_maj and l_rows:
            conn.executemany("DELETE FROM limites_carnet WHERE isin=?", isins_maj)
            conn.executemany("INSERT OR REPLACE INTO limites_carnet VALUES (?,?,?,?,?,?)", l_rows)
            conn.execute("INSERT OR REPLACE INTO meta_session VALUES ('carnets_hydratation_seance', ?)", (datetime.now().strftime("%Y-%m-%d"),))
    if profondeur_dict:
        p_rows = []
        p_isins = []
        for isin, ords in profondeur_dict.items():
            if cibles_set is not None and isin not in cibles_set:
                continue
            if not ords:
                continue
            p_isins.append((isin,))
            info_p = marche_dict.get(isin, {})
            tk_p = info_p.get("Code_Ticker") or info_p.get("Valeur") or isin
            lib_p = info_p.get("Valeur") or tk_p
            for idx_o, o in enumerate(ords, 1):
                p_rows.append((tk_p, lib_p, isin, int(o.get("rang", idx_o)), o.get("sens", ""), str(o.get("heure", "")), int(o.get("ordres", 1)), int(o.get("qte", 0)), float(o.get("prix", 0))))
        if p_isins and p_rows:
            conn.executemany("DELETE FROM profondeur_ordres WHERE isin=?", p_isins)
            cols_po = {r[1] for r in conn.execute("PRAGMA table_info(profondeur_ordres)").fetchall()}
            for col_n, col_t in (("ticker","TEXT"),("libelle","TEXT"),("isin","TEXT"),("rang","INTEGER"),("sens","TEXT"),("heure","TEXT"),("ordres","INTEGER"),("quantite","REAL"),("prix","REAL")):
                if col_n not in cols_po:
                    try: conn.execute(f"ALTER TABLE profondeur_ordres ADD COLUMN {col_n} {col_t}")
                    except Exception as _ch_err:
                        ch_gerer_erreur("macsa_flux_live.py:L353", _ch_err)
            conn.executemany("INSERT INTO profondeur_ordres (ticker, libelle, isin, rang, sens, heure, ordres, quantite, prix) VALUES (?,?,?,?,?,?,?,?,?)", p_rows)
    if ticks_dict:
        t_rows = []
        _def_iso = datetime.now().strftime("%Y-%m-%d")
        for isin, tks in ticks_dict.items():
            if cibles_set is not None and isin not in cibles_set:
                continue
            info_t = marche_dict.get(isin, {})
            nom = info_t.get("Valeur", isin)
            sens_def = str(info_t.get("Nature_Operation") or "").strip().upper()
            bid_def = float(info_t.get("T0_Achat") or 0.0)
            ask_def = float(info_t.get("T0_Vente") or 0.0)
            for t in tks:
                eid = str(t.get("id", ""))
                s_iso = str(t.get("seance_iso") or "").strip()
                if not s_iso and len(eid) >= 8:
                    try:
                        s_iso = datetime.fromtimestamp(int(eid[:8], 16)).strftime("%Y-%m-%d")
                    except Exception:
                        s_iso = _def_iso
                if not s_iso:
                    s_iso = _def_iso
                s_t = str(t.get("sens") or sens_def).strip().upper()
                b_t = float(t.get("bid_ref") or bid_def)
                a_t = float(t.get("ask_ref") or ask_def)
                t_rows.append((eid, isin, nom, str(t.get("heure", "")), float(t.get("prix", 0)), float(t.get("qte", 0)), s_t, b_t, a_t, s_iso))
        conn.executemany("INSERT OR IGNORE INTO ticks_reels (exec_id, isin, valeur, heure, prix, qte, sens_lr, bid_ref, ask_ref, seance_iso) VALUES (?,?,?,?,?,?,?,?,?,?)", t_rows)
    init_tables_orderflow(conn)
    now_ts = time.time()
    m_rows = []
    for isin, lims in (carnets_dict or {}).items():
        if cibles_set is not None and isin not in cibles_set:
            continue
        info_m = marche_dict.get(isin, {})
        w_res = calculer_wobi_reglementaire(
            lims,
            float(info_m.get("S. Bas") or 0), float(info_m.get("S. Haut") or 0),
            float(info_m.get("D. Bas") or 0), float(info_m.get("D. Haut") or 0)
        )
        m_rows.append((
            isin, info_m.get("Valeur", isin), info_m.get("Heure", ""),
            w_res["wobi_pct"], w_res["microprice"],
            float(info_m.get("CTO") or 0), float(info_m.get("VTO") or 0),
            w_res["qte_achat_reg"], w_res["qte_vente_reg"], w_res["nb_hors_seuil"],
            info_m.get("_last_nature", "LIM"), info_m.get("_last_regle_lr", ""),
            info_m.get("_last_alerte", ""), now_ts
        ))
    if m_rows:
        conn.executemany("INSERT OR REPLACE INTO orderflow_metrics VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)", m_rows)
    conn.execute("INSERT OR REPLACE INTO meta_session VALUES ('full_sbe_heartbeat', ?)", (f"{now_ts:.3f}",))
    conn.commit()



import uuid as _col_uuid
_COL_VERSION = "v2.54-HFT"
from datetime import datetime as _col_dt, timezone as _col_tz, timedelta as _col_td
_COL_BOOT_DT = _col_dt.now(_col_tz(_col_td(hours=1)))
_COL_BOOT_ID = f"COLLECTOR_{_COL_BOOT_DT.strftime('%Y%m%d_%H%M%S')}_{_col_uuid.uuid4().hex[:6]}"
_COL_HM_BOOT = _COL_BOOT_DT.hour * 100 + _COL_BOOT_DT.minute
_COL_STATUT_INTEGRITE = "INTACT_DEPUIS_OUVERTURE" if (_COL_HM_BOOT < 900 or _COL_HM_BOOT > 1505) else "REDEMARRE_EN_SEANCE"
_COL_ALL_SEANCE_TICKS = []
_COL_LAST_FRONTAL_BOOT_ID = ""

def _signaler_lifecycle_collector(frontal_url: str, nb_val_act: int = 0):
    global _COL_LAST_FRONTAL_BOOT_ID
    if not frontal_url:
        return False
    try:
        payload = {
            "cmd": "collector_lifecycle_report",
            "serveur_id": "COLLECTOR",
            "version_moteur": _COL_VERSION,
            "boot_id": _COL_BOOT_ID,
            "heure_demarrage": _COL_BOOT_DT.strftime("%Y-%m-%d %H:%M:%S"),
            "statut_integrite": _COL_STATUT_INTEGRITE,
            "nb_ticks_memoire": len(_COL_ALL_SEANCE_TICKS),
            "nb_valeurs_actives": int(nb_val_act)
        }
        import urllib.request
        r1 = urllib.request.urlopen(urllib.request.Request(
            f"{frontal_url.rstrip('/')}/gradio_api/call/bvmt_data",
            data=json.dumps({"data": [json.dumps(payload)]}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST"
        ), timeout=10)
        ev = json.loads(r1.read().decode("utf-8")).get("event_id")
        if not ev:
            return False
        r2 = urllib.request.urlopen(f"{frontal_url.rstrip('/')}/gradio_api/call/bvmt_data/{ev}", timeout=10)
        t2 = r2.read().decode("utf-8")
        dl = [l for l in t2.splitlines() if l.startswith("data: ")][-1]
        arr = json.loads(dl[6:])
        res = json.loads(arr[0]) if isinstance(arr, str) else arr
        f_bid = str(res.get("frontal_boot_id") or "")
        if f_bid and f_bid != _COL_LAST_FRONTAL_BOOT_ID:
            _COL_LAST_FRONTAL_BOOT_ID = f_bid
            if res.get("demander_rattrapage_integral") and _COL_ALL_SEANCE_TICKS:
                print(f"[RATTRAPAGE-INTEGRAL] Frontal redémarré ({f_bid}) et Collecteur INTACT_DEPUIS_OUVERTURE -> Rejeu de {len(_COL_ALL_SEANCE_TICKS)} ticks !", flush=True)
                return True
    except Exception as _ch_err:
        ch_gerer_erreur("macsa_flux_live.py:L454", _ch_err)
    return False

def main():
    print("[CH-SERVER-COLLECTOR] Démarrage macsa_flux_live.py v2.54-HFT (Cycle 40ms + 4 Verrous Anti-Perte + Anti-429)", flush=True)
    marche, carnets, profondeur, ticks_intraday, sym_to_isin = {}, {}, {}, {}, {}
    isins_a_rafraichir = set()
    dernier_event_ts = 0.0
    bearer_token = None
    dernier_msg_ts = time.time()
    paquets_recus = 0

    def _decoder_prix(val):
        if val is None or val == "": return 0.0, ""
        s = str(val).strip().upper()
        if s in ("ATP", "MO"): return 0.0, "ATP"
        if s == "OUV": return 0.0, "OUV"
        try:
            f = float(s.replace(",", "."))
            if f >= 88888880.0: return 0.0, "ATP"
            return round(f, 3), ""
        except Exception:
            return 0.0, ""

    def _heure_bvmt(h_raw=""):
        now = datetime.now(TZ_TUNIS_HFT)
        if now.hour > 15 or (now.hour == 15 and (now.minute > 0 or now.second > 0)):
            return "15:00:00"
        s = str(h_raw or "").strip()
        if len(s) == 6 and s.isdigit():
            hh, mm, ss = int(s[:2]), int(s[2:4]), int(s[4:6])
            if hh > 15 or (hh == 15 and (mm > 0 or ss > 0)): return "15:00:00"
            return f"{hh:02d}:{mm:02d}:{ss:02d}"
        if ":" in s and len(s) >= 8:
            return "15:00:00" if s[:8] > "15:00:00" else s[:8]
        return now.strftime("%H:%M:%S")

    def traiter(data):
        nonlocal dernier_msg_ts, paquets_recus, dernier_event_ts
        t0 = time.perf_counter()
        items = []
        if isinstance(data, list): items = data
        elif isinstance(data, dict):
            if "marketData" in data and isinstance(data["marketData"], list): items = data["marketData"]
            elif "isin" in data or "symbolIndex" in data: items = [data]
        if not items: return 0

        dernier_msg_ts = time.time()
        paquets_recus += 1
        nb = 0
        nouvelles_lignes_42 = []
        items_maj_wal = []
        batch_ticks_live = []
        batch_carnet_vars = []
        date_str = datetime.now().strftime("%d/%m/%Y")

        for item in items:
            if not isinstance(item, dict): continue
            ref = item.get("referentiel") or {}
            isin = item.get("isin") or ref.get("isin")
            sym = item.get("symbolIndex") or ref.get("symbolIndex")
            if not isin and sym and sym in sym_to_isin: isin = sym_to_isin[sym]
            if not isin: continue
            if sym: sym_to_isin[sym] = isin

            old = marche.get(isin, {})
            vg = str(ref.get("valGroup") or item.get("valGroup") or old.get("_valGroup") or "")
            comp = COMPARTIMENTS.get(vg, old.get("Compartiment", "Autres"))
            nom = ref.get("stockName") or item.get("stockName") or old.get("Libellé") or old.get("Valeur") or isin
            tick_code = ref.get("ticker") or item.get("ticker") or old.get("Code_Ticker") or nom

            p_ask, m_ask = _decoder_prix(item.get("ask") if "ask" in item else old.get("_raw_ask"))
            p_bid, m_bid = _decoder_prix(item.get("bid") if "bid" in item else old.get("_raw_bid"))
            ask_str = m_ask if m_ask else (f"{p_ask:.2f}" if p_ask > 0 else "0.00")
            bid_str = m_bid if m_bid else (f"{p_bid:.2f}" if p_bid > 0 else "0.00")

            cours = float(item.get("last") if item.get("last") is not None else old.get("Cours", 0.0))
            clot = float(item.get("close") if item.get("close") is not None else old.get("Clôture préc.", 0.0))
            ouv = float(item.get("open") if item.get("open") is not None else old.get("Ouverture", 0.0))
            haut = float(item.get("high") if item.get("high") is not None else old.get("Haut", 0.0))
            bas = float(item.get("low") if item.get("low") is not None else old.get("Bas", 0.0))
            cmp_v = float(item.get("cmp") if item.get("cmp") is not None else old.get("CMP", cours))
            var_p = float(item.get("change") if item.get("change") is not None else old.get("Variation %", 0.0))
            qte = float(item.get("quantity") if item.get("quantity") is not None else old.get("Quantité", 0.0))
            cap = float(item.get("caps") if item.get("caps") is not None else old.get("Capitaux", 0.0))
            trd = int(item.get("tradeCount") if item.get("tradeCount") is not None else old.get("Transactions", 0))
            q_ask = int(item.get("askQty") if item.get("askQty") is not None else old.get("Qté_Vente", 0))
            q_bid = int(item.get("bidQty") if item.get("bidQty") is not None else old.get("Qté_Achat", 0))
            o_ask = int(item.get("askOrd") if item.get("askOrd") is not None else old.get("Ord_Vente", 0))
            o_bid = int(item.get("bidOrd") if item.get("bidOrd") is not None else old.get("Ord_Achat", 0))
            s_bas = float(item.get("staticMin") if item.get("staticMin") is not None else old.get("S. Bas", 0.0))
            s_haut = float(item.get("staticMax") if item.get("staticMax") is not None else old.get("S. Haut", 0.0))
            d_bas = float(item.get("dynamicMin") if item.get("dynamicMin") is not None else old.get("D. Bas", 0.0))
            d_haut = float(item.get("dynamicMax") if item.get("dynamicMax") is not None else old.get("D. Haut", 0.0))
            etat = str(item.get("bookState") if item.get("bookState") is not None else old.get("État", ""))
            h_fmt = _heure_bvmt(item.get("time") or old.get("Heure"))

            _cto_now = float(item.get("theoreticalOpenPrice") or item.get("cto") or (old.get("CTO") if old else 0.0) or 0.0)
            _vto_now = round(((_cto_now - clot) / clot) * 100.0, 2) if (_cto_now > 0 and clot > 0) else float(item.get("vto") or (old.get("VTO") if old else 0.0) or 0.0)
            if old and nom and not nom.upper().startswith("SYS_"):
                def _pf(x):
                    try:
                        return float(str(x or "0").replace(",", ".").strip())
                    except Exception:
                        return 0.0
                _bid_val = _pf(bid_str)
                _ask_val = _pf(ask_str)
                _p_qa = _pf(old.get("Qté_Achat"))
                _p_a = _pf(old.get("Achat"))
                _p_v = _pf(old.get("Vente"))
                _p_qv = _pf(old.get("Qté_Vente"))
                _p_cto = _pf(old.get("CTO"))
                _p_vto = _pf(old.get("VTO"))
                _p_sh = _pf(old.get("S. Haut"))
                _p_sb = _pf(old.get("S. Bas"))
                _p_dh = _pf(old.get("D. Haut"))
                _p_db = _pf(old.get("D. Bas"))
                _chgs = []
                if int(q_bid) != int(_p_qa): _chgs.append(f"Qt. A:{int(_p_qa)}->{int(q_bid)}")
                if round(_bid_val, 3) != round(_p_a, 3): _chgs.append(f"Achat:{_p_a}->{bid_str}")
                if round(_ask_val, 3) != round(_p_v, 3): _chgs.append(f"Vente:{_p_v}->{ask_str}")
                if int(q_ask) != int(_p_qv): _chgs.append(f"Qt.V:{int(_p_qv)}->{int(q_ask)}")
                if round(_cto_now, 3) != round(_p_cto, 3): _chgs.append(f"CTO:{_p_cto}->{_cto_now}")
                if round(_vto_now, 2) != round(_p_vto, 2): _chgs.append(f"VTO:{_p_vto}->{_vto_now}")
                if round(s_haut, 3) != round(_p_sh, 3) and s_haut > 0: _chgs.append(f"Seuil.S. Haut:{_p_sh}->{s_haut}")
                if round(s_bas, 3) != round(_p_sb, 3) and s_bas > 0: _chgs.append(f"Seuil.S. Bas:{_p_sb}->{s_bas}")
                if round(d_haut, 3) != round(_p_dh, 3) and d_haut > 0: _chgs.append(f"Seuil.D. Haut:{_p_dh}->{d_haut}")
                if round(d_bas, 3) != round(_p_db, 3) and d_bas > 0: _chgs.append(f"Seuil.D. Bas:{_p_db}->{d_bas}")
                if _chgs:
                    _hp_now = datetime.now().strftime("%H:%M:%S")
                    batch_carnet_vars.append((
                        nom, _hp_now, h_fmt, etat, " | ".join(_chgs),
                        float(q_bid), _bid_val, _ask_val, float(q_ask),
                        _cto_now, _vto_now, float(s_haut), float(s_bas), float(d_haut), float(d_bas),
                        float(cours), float(clot),
                        _p_qa, _p_a, _p_v, _p_qv, _p_cto, _p_vto
                    ))

            marche[isin] = {
                "Compartiment": comp, "Valeur": nom, "Libellé": nom, "Code_Ticker": tick_code,
                "État": etat, "Reprise": str(item.get("scheduledEventTime") or "").strip(),
                "Cours": cours, "Variation %": round(var_p, 2),
                "Ord_Achat": o_bid, "Qté_Achat": q_bid, "Achat": bid_str,
                "Vente": ask_str, "Qté_Vente": q_ask, "Ord_Vente": o_ask,
                "CMP": cmp_v, "Ouverture": ouv, "Haut": haut, "Bas": bas, "Clôture préc.": clot,
                "S. Bas": s_bas, "S. Haut": s_haut, "D. Bas": d_bas, "D. Haut": d_haut,
                "Quantité": qte, "Capitaux": cap, "Transactions": trd,
                "Qté_Tot_Achat": int(item.get("bidsQty") or old.get("Qté_Tot_Achat", 0)),
                "Qté_Tot_Vente": int(item.get("asksQty") or old.get("Qté_Tot_Vente", 0)),
                "Blocs_Qté": int(item.get("quantityNBlock") or old.get("Blocs_Qté", 0)), "CTO": _cto_now, "VTO": _vto_now,
                "Blocs_Cap": float(item.get("blockCaps") or old.get("Blocs_Cap", 0.0)),
                "Heure": h_fmt, "ISIN": isin, "Symbol index": sym or 0,
                "_valGroup": vg, "_raw_ask": item.get("ask", old.get("_raw_ask")), "_raw_bid": item.get("bid", old.get("_raw_bid"))
            }
            nb += 1
            items_maj_wal.append((isin, marche[isin]))

            marche[isin]["CTO"] = float(item.get("theoPrice") if item.get("theoPrice") is not None else old.get("CTO", 0.0))
            marche[isin]["VTO"] = float(item.get("theoQty") if item.get("theoQty") is not None else old.get("VTO", 0.0))
            old_qte = float(old.get("Quantité", 0.0))
            old_trd = int(old.get("Transactions", 0))
            prev_bid_ref, _ = _decoder_prix(old.get("_raw_bid"))
            prev_ask_ref, _ = _decoder_prix(old.get("_raw_ask"))
            prev_cours = float(old.get("Cours", 0.0))
            old_cap = float(old.get("Capitaux", 0.0))
            dq = (qte - old_qte) if (old and qte > old_qte and cours > 0) else 0.0
            d_cap = round(cap - old_cap, 3) if (old and cap > old_cap and dq > 0) else round(dq * cours, 3)
            carnet_bouge = (
                (not old)
                or (dq > 0)
                or (trd != old_trd)
                or (cours != prev_cours)
                or (bid_str != old.get("Achat"))
                or (ask_str != old.get("Vente"))
                or (q_bid != int(old.get("Qté_Achat", 0)))
                or (q_ask != int(old.get("Qté_Vente", 0)))
                or (o_bid != int(old.get("Ord_Achat", 0)))
                or (o_ask != int(old.get("Ord_Vente", 0)))
            )
            if carnet_bouge:
                isins_a_rafraichir.add(isin)
                dernier_event_ts = time.time()
            sens, regle_lr = qualifier_tick_lee_ready_6n(cours, prev_bid_ref, prev_ask_ref, prev_cours, cmp_v, clot, prev_sens=(old.get('Nature_Operation') if old else 'NEUTRE'), delta_qte=dq, delta_vol=d_cap)
            curr_lims_isin = carnets.get(isin, [])
            nature_ord, alertes_of = detecter_nature_et_alertes(curr_lims_isin, curr_lims_isin, dq, cours, sens, etat, h_fmt)
            marche[isin]["_last_nature"] = nature_ord
            marche[isin]["_last_regle_lr"] = regle_lr
            if alertes_of:
                marche[isin]["_last_alerte"] = alertes_of[0][0]
                prev_sig_of = old.get("_last_of_sig", "")
                new_sig_of = "|".join(f"{x[0]}:{x[1]}:{x[2]}:{h_fmt}" for x in alertes_of)
                marche[isin]["_last_of_sig"] = new_sig_of
                if dq > 0 or (new_sig_of != prev_sig_of and all(x[0] != "VIDE_LIQUIDITE" for x in alertes_of)):
                    for _al_item in alertes_of:
                        print(f"🚨 [ORDERFLOW {h_fmt}] {nom} • {_al_item[0]} ({_al_item[1]} | {_al_item[2]} @ {cours:.3f})")
                try:
                    _c_al = init_sqlite_wal()
                    init_tables_orderflow(_c_al)
                    _siso = datetime.now().strftime("%Y-%m-%d")
                    for _al in alertes_of:
                        _c_al.execute(
                            "INSERT INTO orderflow_alertes (seance_iso, heure, isin, valeur, type_alerte, nature_ordre, sens, prix, qte, nb_paliers, wobi_pct, microprice, details_json) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                            (_siso, h_fmt, isin, nom, _al[0], _al[1], _al[2], cours, dq, _al[3], 0.0, 0.0, _al[4])
                        )
                    _c_al.commit()
                except Exception as _ch_err:
                    ch_gerer_erreur("macsa_flux_live.py:L660", _ch_err)
            if dq > 0:
                ico_s = "🟢" if sens == "ACHAT" else ("🔴" if sens == "VENTE" else "⚪")
                print(f"{ico_s} [TICK {h_fmt}] {nom} • {sens} {int(dq)} @ {cours:.3f} TND ({var_p:+.2f}%)")
                dvol = max(0.0, cap - float(old.get("Capitaux", 0.0))) or round(dq * cours, 3)
                row42 = [
                    date_str, h_fmt, nom, etat, str(q_bid), bid_str, ask_str, str(q_ask),
                    f"{clot:.2f}", "", "", f"{ouv:.2f}", f"{cours:.2f}", f"{var_p:.2f}",
                    f"{cmp_v:.3f}", f"{qte:.0f}", f"{cap:.2f}", f"{haut:.2f}", f"{bas:.2f}",
                    f"{s_haut:.2f}", f"{s_bas:.2f}", f"{d_haut:.2f}", f"{d_bas:.2f}",
                    sens, f"{dq:.0f}", f"{dvol:.2f}", "0.00", f"{cours:.2f}",
                    f"{cmp_v:.3f}", "0", f"{cap:.2f}", str(trd), "0.00",
                    f"{haut:.2f}", f"{bas:.2f}", "0.00", "0", "0", "0", "0", "0.00", "0.00"
                ]
                nouvelles_lignes_42.append(";".join(row42))
                if ouv <= 0 and old and float(old.get("Ouverture") or 0) > 0:
                    ouv = float(old["Ouverture"])
                if ouv <= 0 and cours > 0:
                    ouv = cours
                if haut <= 0 and cours > 0:
                    haut = max(cours, ouv)
                if bas <= 0 and cours > 0:
                    bas = min(cours, ouv)
                _phase_bvmt = (
                    "Pre_Fixing d'ouverture" if "08:30:00" <= h_fmt < "09:00:00" else
                    "Seance ordinaire (Negociation)" if "09:00:00" <= h_fmt < "14:00:00" else
                    "Pre_Fixing de cloture" if "14:00:00" <= h_fmt < "14:05:00" else
                    "Fixing de cloture" if h_fmt == "14:05:00" else
                    "Negociation au dernier cours de cloture (TAL)" if "14:05:01" <= h_fmt <= "14:15:00" else
                    "Cloture seance centrale" if "14:15:01" <= h_fmt < "14:20:00" else
                    "Marche des Blocs (Declaration)" if "14:20:00" <= h_fmt <= "14:45:00" else
                    "Rectifications post-seance BVMT" if "14:45:01" <= h_fmt <= "15:00:00" else
                    "CLOTURE Marche ferme"
                )
                _sens_norm = sens if sens in ("ACHAT", "VENTE", "NEUTRE") else "NEUTRE"
                _wal_42_line = ";".join([
                    nom, h_fmt, h_fmt, _sens_norm, f"{dq:.0f}", f"{cours:.2f}", f"{dvol:.2f}",
                    _phase_bvmt, "Normal", "Normal", "______", f"{cmp_v:.3f}",
                    _phase_bvmt, str(q_bid), bid_str, ask_str, str(q_ask), f"{clot:.2f}", "", "",
                    f"{ouv:.2f}", f"{cours:.2f}", f"{var_p:.2f}", f"{cmp_v:.3f}", f"{qte:.0f}", f"{cap:.2f}", h_fmt,
                    _phase_bvmt, str(q_bid), bid_str, ask_str, str(q_ask), f"{clot:.2f}", "", "",
                    f"{ouv:.2f}", f"{cours:.2f}", f"{var_p:.2f}", f"{cmp_v:.3f}", f"{qte:.0f}", f"{cap:.2f}", date_str
                ])
                batch_ticks_live.append((nom, h_fmt, float(cours), float(var_p), float(qte), float(dq), float(cap), float(ouv), float(haut), float(bas), float(clot), _sens_norm, _wal_42_line))

        # Ecriture CSV continue desactivee en seance : 100% SQLite WAL + RAM JSON (export CSV a la demande ou en cloture)

        if batch_ticks_live:
            try:
                _c_tl = init_sqlite_wal()
                _c_tl.execute("CREATE TABLE IF NOT EXISTS ticks_live (seance TEXT, seance_iso TEXT, valeur TEXT, idx INTEGER, heure TEXT, cours REAL, variation REAL, qte_seance REAL, delta_qte REAL, capitaux REAL, statut TEXT, nature_operation TEXT, marq_vague TEXT, cloture_veille REAL, ouverture REAL, isin TEXT, valide INTEGER DEFAULT 1, PRIMARY KEY (seance_iso, valeur, idx))")
                _now_btl = datetime.now(TZ_TUNIS_HFT)
                _s_dmy = _now_btl.strftime("%d%m%Y")
                _s_iso = _now_btl.strftime("%Y-%m-%d")
                _mx_i = int(_c_tl.execute("SELECT COALESCE(MAX(idx), 0) FROM ticks_live WHERE seance_iso=?", (_s_iso,)).fetchone()[0] or 0)
                _rows_tl = []
                _c_tl.execute("CREATE UNIQUE INDEX IF NOT EXISTS ux_ticks_immuable ON ticks_live(seance_iso, valeur, idx)")
                for _k_tl, _bt in enumerate(batch_ticks_live, 1):
                    _h_bt = str(_bt[1] or "")
                    _dq_bt = float(_bt[5] or 0.0)
                    if (_h_bt in ("14:45:00", "15:00:00") or _h_bt >= "14:45:00") and _dq_bt <= 0.0:
                        continue
                    _nat_bt = "Gros Bloc" if (_dq_bt >= 1000 or "BLOC" in str(_bt[12] or "").upper()) else "Normal"
                    _rows_tl.append((_s_dmy, _s_iso, _bt[0], _mx_i + _k_tl, _bt[1], _bt[2], _bt[3], _bt[4], _bt[5], _bt[6], _bt[11], _nat_bt, "", _bt[10], _bt[7], "", 1))
                if _rows_tl:
                    _c_tl.executemany(
                        "INSERT OR IGNORE INTO ticks_live (seance, seance_iso, valeur, idx, heure, cours, variation, qte_seance, delta_qte, capitaux, statut, nature_operation, marq_vague, cloture_veille, ouverture, isin, valide) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                        _rows_tl
                    )
                _relayer_tick_direct_frontal("tick_delta", {"seance_iso": _s_iso, "ticks": [{"valeur": r[2], "heure": r[4], "cours": r[5], "delta_qte": r[8], "statut": r[10], "nature_operation": r[11]} for r in _rows_tl]})
                _c_tl.commit()
            except Exception as _ch_err:
                ch_gerer_erreur("macsa_flux_live.py:L724", _ch_err)
        if batch_carnet_vars:
            try:
                _c_cv = init_sqlite_wal()
                _s_dmy_c = datetime.now().strftime("%d%m%Y")
                _s_iso_c = datetime.now().strftime("%Y-%m-%d")
                _rows_cv = [(_s_dmy_c, _s_iso_c) + _bv for _bv in batch_carnet_vars]
                _c_cv.executemany(
                    "INSERT INTO carnet_variations VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    _rows_cv
                )
                _c_cv.commit()
            except Exception as _ch_err:
                ch_gerer_erreur("macsa_flux_live.py:L737", _ch_err)
        if items_maj_wal:
            wal_upsert_marche(items_maj_wal)
            publier_heartbeat_flux("FULL_SBE", f"WebSocket/REST actif ({len(marche)} valeurs, {paquets_recus} paquets)")
        if nb > 0:
            pass
        return nb

    def sauvegarder_ram_json():
        f_json = os.path.join(CACHE, f"bourse_state_RAM_reel_{datetime.now().strftime('%d%m%Y')}.json")
        payload = {
            "timestamp": _heure_bvmt(),
            "total_valeurs": len(marche),
            "total_limites": sum(len(v) for v in carnets.values()),
            "derniere_op_globale": _heure_bvmt(),
            "marche": {k: {fk: fv for fk, fv in v.items() if not fk.startswith("_")} for k, v in marche.items()},
            "carnets": carnets,
            "profondeur": profondeur
        }
        raw_json = json.dumps(payload, ensure_ascii=False)
        for _tentative in range(15):
            tmp_json = f"{f_json}.{os.getpid()}.{int(time.perf_counter() * 1_000_000)}.tmp"
            try:
                with open(tmp_json, "w", encoding="utf-8") as f:
                    f.write(raw_json)
                os.replace(tmp_json, f_json)
                break
            except OSError:
                try:
                    if os.path.exists(tmp_json):
                        os.remove(tmp_json)
                except Exception as _ch_err:
                    ch_gerer_erreur("macsa_flux_live.py:L769", _ch_err)
                time.sleep(0.015)
        else:
            try:
                with open(f_json, "w", encoding="utf-8") as f:
                    f.write(raw_json)
            except Exception as _ch_err:
                ch_gerer_erreur("macsa_flux_live.py:L776", _ch_err)
    def _excel_time_num(h_str):
        try:
            parts = str(h_str).strip().split(":")
            if len(parts) == 3:
                return (int(parts[0]) * 3600 + int(parts[1]) * 60 + int(parts[2])) / 86400.0
        except Exception as _ch_err:
            ch_gerer_erreur("macsa_flux_live.py:L783", _ch_err)
        return h_str

    def exporter_excel():
        t0 = time.perf_counter()
        wb = Workbook()
        ws1 = wb.active; ws1.title = "Marche_580"
        cols1 = ["Compartiment","Valeur","Libell?","?tat","Cours","Variation %","Ord_Achat","Qt?_Achat","Achat","Vente","Qt?_Vente","Ord_Vente","CMP","Ouverture","Haut","Bas","Cl?ture pr?c.","Quantit?","Capitaux","Transactions","Heure","ISIN"]
        ws1.append(cols1)
        for v in marche.values():
            row_vals = [v.get(c, "") for c in cols1]
            row_vals[20] = _excel_time_num(row_vals[20])
            ws1.append(row_vals)
            ws1.cell(row=ws1.max_row, column=21).number_format = "hh:mm:ss"

        ws2 = wb.create_sheet("Limites_Carnet")
        ws2.append(["ISIN","Valeur","Sens","Rang","Ordres","Quantite","Prix"])
        for isin, lims in carnets.items():
            nom = marche.get(isin, {}).get("Valeur", isin)
            for l in lims: ws2.append([isin, nom, l.get("sens",""), l.get("rang",0), l.get("ordres",0), l.get("qte",0), l.get("prix",0)])

        ws3 = wb.create_sheet("Profondeur_Ordres")
        ws3.append(["ISIN","Valeur","Sens","Heure","Quantite","Prix"])
        for isin, ords in profondeur.items():
            nom = marche.get(isin, {}).get("Valeur", isin)
            for o in ords:
                ws3.append([isin, nom, o.get("sens",""), _excel_time_num(o.get("heure","")), o.get("qte",0), o.get("prix",0)])
                ws3.cell(row=ws3.max_row, column=4).number_format = "hh:mm:ss"

        ws4 = wb.create_sheet("Ticks_Intraday")
        ws4.append(["ISIN","Valeur","ExecID","Heure","Quantite","Prix"])
        for isin, tks in ticks_intraday.items():
            nom = marche.get(isin, {}).get("Valeur", isin)
            for t in tks:
                ws4.append([isin, nom, t.get("id",""), _excel_time_num(t.get("heure","")), t.get("qte",0), t.get("prix",0)])
                ws4.cell(row=ws4.max_row, column=4).number_format = "hh:mm:ss"

        fname = f"macsa_live_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        wb.save(os.path.join(BASE_DIR, fname))
        ms = (time.perf_counter() - t0) * 1000
        nb_lim = sum(len(v) for v in carnets.values())
        nb_prof = sum(len(v) for v in profondeur.values())
        nb_tks = sum(len(v) for v in ticks_intraday.values())
        print(f"\n--> Export? : {fname} ({len(marche)} valeurs, {nb_lim} limites, {nb_prof} ordres profondeur, {nb_tks} ticks) en {ms:.1f} ms")

    _is_daemon = ("--daemon-wal" in sys.argv) or (os.environ.get("CH_MACSA_DAEMON") == "1")
    _use_headless = bool((_is_daemon or os.name != "nt") and os.environ.get("CH_SHOW_BROWSER") != "1")
    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(
            PROFILE_DIR, headless=_use_headless,
            args=["--disable-blink-features=AutomationControlled"]
        )
        page = ctx.pages[0] if ctx.pages else ctx.new_page()

        def on_request(req):
            nonlocal bearer_token
            u_low = req.url.lower()
            if req.method == "POST" and ("authenticate" in u_low or "login" in u_low):
                try:
                    import urllib.parse as _up_kc
                    pd_raw = req.post_data or ""
                    if "username=" in pd_raw and "password=" in pd_raw:
                        qs_kc = _up_kc.parse_qs(pd_raw)
                        u_cap = (qs_kc.get("username") or [""])[0]
                        p_cap = (qs_kc.get("password") or [""])[0]
                        if u_cap and p_cap:
                            c_kc = init_sqlite_wal()
                            c_kc.execute("INSERT OR REPLACE INTO meta_session VALUES ('macsa_user', ?)", (u_cap,))
                            c_kc.execute("INSERT OR REPLACE INTO meta_session VALUES ('macsa_pass', ?)", (p_cap,))
                            c_kc.commit()
                except Exception as _ch_err:
                    ch_gerer_erreur("macsa_flux_live.py:L854", _ch_err)
            if req.method == "POST" and any(k in u_low for k in ("login", "auth", "token", "signin")):
                try:
                    c = init_sqlite_wal()
                    c.execute("INSERT OR REPLACE INTO meta_session VALUES ('auth_endpoint_macsa', ?)", (req.url,))
                    c.commit()
                except Exception as _ch_err:
                    ch_gerer_erreur("macsa_flux_live.py:L861", _ch_err)
            auth = req.headers.get("authorization") or req.headers.get("Authorization")
            if auth and auth.startswith("Bearer ") and len(auth) > 25:
                bearer_token = auth

        def on_response(resp):
            nonlocal bearer_token
            url = resp.url
            if "/mktApi/" in url and resp.status in (401, 403):
                print(f"[⚠️ PERMIS-EXPIRE HTTP {resp.status}] Reconstitution automatique du permis MAC SA...")
                bearer_token = None
                try:
                    page.goto("https://trade.macsa.com.tn/market/station", wait_until="domcontentloaded", timeout=30000)
                    _tenter_auto_login(page)
                except Exception as _ch_err:
                    ch_gerer_erreur("macsa_flux_live.py:L876", _ch_err)
                return
            if "/mktApi/sbe/market/" in url and resp.status == 200:
                try: traiter(resp.json())
                except Exception as _ch_err:
                    ch_gerer_erreur("macsa_flux_live.py:L881", _ch_err)

        def on_ws(ws):
            def on_frame(payload):
                if isinstance(payload, str) and "{" in payload:
                    idx = payload.find("{")
                    try:
                        obj = json.loads(payload[idx:])
                        if isinstance(obj, dict): traiter(obj)
                    except Exception:
                        idx_arr = payload.find("[")
                        if idx_arr != -1:
                            try:
                                arr = json.loads(payload[idx_arr:])
                                for el in arr:
                                    if isinstance(el, dict): traiter(el)
                            except Exception as _ch_err:
                                ch_gerer_erreur("macsa_flux_live.py:L897", _ch_err)
            ws.on("framereceived", on_frame)

        def _pare_feu_lecture_seule(route):
            req = route.request
            u = req.url.lower()
            if req.method in ("POST", "PUT", "DELETE", "PATCH") and "/boapi/orders/client" not in u and any(k in u for k in ("order", "ordre", "passation", "buy", "sell", "achat", "vente")):
                print(f"\n[SECURITE BLOQUE] Tentative d'envoi d'ordre interceptee et bloquee : {req.method} {req.url}")
                route.abort()
                return
            route.continue_()

        page.route("**/*", _pare_feu_lecture_seule)
        page.on("request", on_request)
        page.on("response", on_response)
        page.on("websocket", on_ws)

        def _tenter_auto_login(pg):
            u_env = os.environ.get("MACSA_USER") or os.environ.get("MACSA_LOGIN") or ""
            p_env = os.environ.get("MACSA_PASS") or os.environ.get("MACSA_PASSWORD") or ""
            if not (u_env and p_env):
                try:
                    _cl = init_sqlite_wal()
                    ru = _cl.execute("SELECT valeur FROM meta_session WHERE cle='macsa_user'").fetchone()
                    rp = _cl.execute("SELECT valeur FROM meta_session WHERE cle='macsa_pass'").fetchone()
                    if ru and rp:
                        u_env, p_env = ru[0], rp[0]
                except Exception as _ch_err:
                    ch_gerer_erreur("macsa_flux_live.py:L924", _ch_err)
            if not (u_env and p_env):
                return
            try:
                if pg.locator('input[type="password"]').count() > 0:
                    pg.fill('input[type="text"], input[type="email"], input[name*="user" i], input[name*="login" i]', u_env)
                    pg.fill('input[type="password"]', p_env)
                    pg.click('#kc-login, button[type="submit"], input[type="submit"]', timeout=3000)
            except Exception as _ch_err:
                ch_gerer_erreur("macsa_flux_live.py:L933", _ch_err)

        t_start = time.perf_counter()
        while True:
            try:
                page.goto("https://trade.macsa.com.tn/market/station", wait_until="domcontentloaded", timeout=60000)
                break
            except Exception as _e_goto:
                publier_heartbeat_flux("FALLBACK_22COL", f"Attente reseau/DNS MAC SA ({str(_e_goto)[:60]})", "DNS_OR_NET_UNREACHABLE")
                time.sleep(15.0)

        # Renouvellement silencieux et automatique du Bearer token en arriere-plan (jamais de fenetre visible en daemon)
        _t_wait0 = time.time()
        _last_login_try = 0.0
        _last_reload_try = _t_wait0
        while not bearer_token:
            page.wait_for_timeout(200)
            now_w = time.time()
            if (now_w - _t_wait0) >= 1.0 and (now_w - _last_login_try) >= 5.0:
                _last_login_try = now_w
                _tenter_auto_login(page)
            if (now_w - _last_reload_try) >= 9.0:
                _last_reload_try = now_w
                try:
                    page.goto("https://trade.macsa.com.tn/market/station", wait_until="domcontentloaded", timeout=20000)
                except Exception as _ch_err:
                    ch_gerer_erreur("macsa_flux_live.py:L959", _ch_err)

        try:
            _ctok = init_sqlite_wal()
            _ctok.execute("INSERT OR REPLACE INTO meta_session VALUES ('bearer_token_live', ?)", (bearer_token,))
            _ctok.execute("INSERT OR REPLACE INTO meta_session VALUES ('bearer_token_ts', ?)", (f"{time.time():.1f}",))
            _ctok.commit()
        except Exception as _ch_err:
            ch_gerer_erreur("macsa_flux_live.py:L967", _ch_err)

        # Hydratation garantie des 580 valeurs + 14 indices
        res_init = page.evaluate("""async ([eps, tok]) => {
            return await Promise.all(eps.map(async (ep) => {
                const r = await fetch(ep, {headers: {'Authorization': tok}}).catch(() => null);
                return (r && r.ok) ? await r.json() : null;
            }));
        }""", [["/mktApi/sbe/market/11,12,99,32,13,33,21", "/mktApi/sbe/market/80"], bearer_token])
        for res in (res_init or []):
            if res: traiter(res)

        t_hyd = time.perf_counter() - t_start
        print(f"[OK] {len(marche)} valeurs chargées en {t_hyd:.2f} s ({VERSION}) !")

        def sync_carnets_actifs(isins_cibles=None):
            def _num(d, *keys):
                for k in keys:
                    val = d.get(k)
                    if val not in (None, '', 'ATP', 'OUV'):
                        try:
                            return float(str(val).replace(',', '.'))
                        except Exception as _ch_err:
                            ch_gerer_erreur("macsa_flux_live.py:L990", _ch_err)
                return 0.0

            if isins_cibles is not None:
                actifs = [k for k in isins_cibles if k in marche]
                if not actifs:
                    return
            else:
                _c_chk = init_sqlite_wal()
                _today_iso = datetime.now().strftime("%Y-%m-%d")
                _nb_carnets_db = int(_c_chk.execute("SELECT COUNT(DISTINCT isin) FROM limites_carnet").fetchone()[0] or 0)
                _r_hyd = _c_chk.execute("SELECT valeur FROM meta_session WHERE cle='carnets_hydratation_seance'").fetchone()
                _seance_hyd = _r_hyd[0] if _r_hyd and _r_hyd[0] else ""
                _hydratation_requise = (_nb_carnets_db < 40) or (_seance_hyd != _today_iso)
                actifs = [
                    k for k, v in marche.items()
                    if ('TUNINDEX' not in str(v.get('Libelle') or '').upper()) and ('INDICE' not in str(v.get('Libelle') or '').upper()) and (str(v.get('_valGroup') or '') in ('11', '12')
                    or any(w in str(v.get('Compartiment') or '').lower() for w in ('continu', 'fixing', 'action')))
                    or (not _hydratation_requise and _num(v, 'Quantit?', 'Quantite', 'Qt?_Achat', 'Qte_Achat', 'Qt?_Vente', 'Qte_Vente', 'Transactions') > 0)
                ]
            t_c0 = time.perf_counter()
            if isins_cibles is None:
                print(f'\n[AMORCAGE-UNIQUE] Aspiration initiale des carnets pour {len(actifs)} valeurs actives...')
            for i in range(0, len(actifs), 25):
                lot = actifs[i:i+25]
                res_lot = page.evaluate("""async ([isins, tok]) => {
                    return await Promise.all(isins.map(async (isin) => {
                        const h = {'Authorization': tok};
                        const [rL, rD, rI] = await Promise.all([
                            fetch('/mktApi/sbe/limits/v2/' + isin, {headers: h}).then(r => r.ok ? r.json() : null).catch(() => null),
                            fetch('/mktApi/sbe/depth/' + isin, {headers: h}).then(r => r.ok ? r.json() : null).catch(() => null),
                            fetch('/mktApi/sbe/intraday/' + isin, {headers: h}).then(r => r.ok ? r.json() : null).catch(() => null)
                        ]);
                        return {isin, limits: rL, depth: rD, intraday: rI};
                    }));
                }""", [lot, bearer_token])
                for r in (res_lot or []):
                    isin = r['isin']
                    raw_l, raw_d, raw_i = r.get('limits'), r.get('depth'), r.get('intraday')

                    lims_out = []
                    if isinstance(raw_l, dict) and ('bids' in raw_l or 'asks' in raw_l or 'buyLimits' in raw_l or 'sellLimits' in raw_l):
                        _b_list = raw_l.get('bids') or raw_l.get('buyLimits') or []
                        _a_list = raw_l.get('asks') or raw_l.get('sellLimits') or []
                        for idx_b, xb in enumerate(_b_list[:5], 1):
                            lims_out.append({'sens': 'A', 'rang': xb.get('rank', idx_b), 'ordres': xb.get('ordCount', xb.get('orders', xb.get('nbOrders', 1))), 'qte': xb.get('qty', xb.get('quantity', 0)), 'prix': xb.get('price', 0)})
                        for idx_a, xa in enumerate(_a_list[:5], 1):
                            lims_out.append({'sens': 'V', 'rang': xa.get('rank', idx_a), 'ordres': xa.get('ordCount', xa.get('orders', xa.get('nbOrders', 1))), 'qte': xa.get('qty', xa.get('quantity', 0)), 'prix': xa.get('price', 0)})
                    else:
                        l_items = raw_l.get('limits', []) if isinstance(raw_l, dict) else (raw_l if isinstance(raw_l, list) else [])
                        r_a, r_v = 0, 0
                        for x in l_items:
                            is_achat = str(x.get('side', '')).upper() in ('1', 'B', 'BUY', 'A', 'ACHAT')
                            if is_achat:
                                r_a += 1
                                rg = r_a
                            else:
                                r_v += 1
                                rg = r_v
                            lims_out.append({
                                'sens': 'A' if is_achat else 'V',
                                'rang': x.get('rank', rg),
                                'ordres': x.get('ordCount', x.get('orders', x.get('nbOrders', 1))),
                                'qte': x.get('qty', x.get('quantity', 0)),
                                'prix': x.get('price', 0)
                            })
                    if lims_out:
                        if isin in carnets and carnets[isin]:
                            globals().setdefault("prev_carnets", {})[isin] = list(carnets[isin])
                        carnets[isin] = lims_out

                    ords_out = []
                    d_items = raw_d.get('limits', []) if isinstance(raw_d, dict) else (raw_d if isinstance(raw_d, list) else [])
                    for x in d_items:
                        h_ord = _heure_bvmt(x.get('time') or x.get('bidTime') or x.get('askTime') or '')
                        if 'side' in x:
                            sens_c = 'A' if str(x.get('side', '')).upper() in ('1', 'B', 'BUY', 'A', 'ACHAT') else 'V'
                            ords_out.append({'sens': sens_c, 'heure': h_ord, 'qte': x.get('qty', x.get('quantity', 0)), 'prix': x.get('price', 0)})
                        else:
                            if float(x.get('bidQty') or 0) > 0 or float(x.get('bid') or 0) > 0:
                                h_b = _heure_bvmt(x.get('bidTime') or x.get('time') or '')
                                ords_out.append({'sens': 'A', 'heure': h_b, 'qte': x.get('bidQty', 0), 'prix': x.get('bid', 0), 'ordres': x.get('bidOrd', 0)})
                            if float(x.get('askQty') or 0) > 0 or float(x.get('ask') or 0) > 0:
                                h_a = _heure_bvmt(x.get('askTime') or x.get('time') or '')
                                ords_out.append({'sens': 'V', 'heure': h_a, 'qte': x.get('askQty', 0), 'prix': x.get('ask', 0), 'ordres': x.get('askOrd', 0)})
                    if ords_out:
                        profondeur[isin] = ords_out

                    i_items = raw_i.get('intradays', []) if isinstance(raw_i, dict) else (raw_i if isinstance(raw_i, list) else [])
                    if i_items:
                        seen = set()
                        tks = []
                        for x in i_items:
                            px_t = x.get('price') or x.get('last') or x.get('executionPrice') or x.get('tradePrice') or 0
                            eid = x.get('executionId') or f"{x.get('time')}_{x.get('qty', x.get('quantity'))}_{px_t}"
                            if eid not in seen:
                                seen.add(eid)
                                tks.append({'id': eid, 'heure': _heure_bvmt(x.get('time')), 'qte': x.get('qty', x.get('quantity', 0)), 'prix': px_t})
                        ticks_intraday[isin] = tks
                if isins_cibles is None:
                    publier_heartbeat_flux("FULL_SBE", f"Amorçage carnets ({min(i+25, len(actifs))}/{len(actifs)})")
            _lr_events_lot = []
            try:
                _tks_non_vides = {k: v for k, v in ticks_intraday.items() if v}
                _tot_tks_m = sum(len(v) for v in _tks_non_vides.values())
                _prev_tot_m = globals().get("_CH_PREV_TOT_TKS_MON", -1)
                _now_tn_m = datetime.now(TZ_TUNIS_HFT)
                _hr_now_m = _now_tn_m.strftime("%H:%M:%S")
                _seance_tn_m = _now_tn_m.strftime("%Y-%m-%d")
                _prev_c_map = globals().get("prev_carnets") or {}
                if _prev_tot_m == -1:
                    globals()["_CH_PREV_TOT_TKS_MON"] = _tot_tks_m
                    for _is_0, _tl_0 in _tks_non_vides.items():
                        globals().setdefault("_CH_PREV_CNT_ISIN", {})[_is_0] = len(_tl_0)
                    print(f"[INIT-OK] Amorçage : {_tot_tks_m} ticks sur {len(_tks_non_vides)} valeurs | 4 verrous anti-perte actifs.", flush=True)
                elif _tot_tks_m > _prev_tot_m:
                    globals()["_CH_PREV_TOT_TKS_MON"] = _tot_tks_m
                    for _is_d, _tl_d in _tks_non_vides.items():
                        _m_d = marche.get(_is_d) or {}
                        _nom_d = str(_m_d.get("Libelle") or _m_d.get("Valeur") or _is_d).strip()
                        _nom_up = _nom_d.upper()
                        _grp_d = str(_m_d.get("_valGroup") or "")
                        _comp_d = str(_m_d.get("Compartiment") or "").lower()
                        if ("TUNINDEX" in _nom_up) or ("INDICE" in _nom_up) or (_grp_d in ("90", "99", "IDX")) or ("indice" in _comp_d):
                            globals().setdefault("_CH_PREV_CNT_ISIN", {})[_is_d] = len(_tl_d)
                            continue
                        _old_cnt = globals().setdefault("_CH_PREV_CNT_ISIN", {}).get(_is_d, 0)
                        if len(_tl_d) > _old_cnt:
                            _nouvelles_ops = _tl_d[_old_cnt:]
                            globals()["_CH_PREV_CNT_ISIN"][_is_d] = len(_tl_d)
                            _c_t1 = _prev_c_map.get(_is_d) or carnets.get(_is_d) or []
                            _b1 = next((x for x in _c_t1 if x.get("sens") == "A"), None)
                            _a1 = next((x for x in _c_t1 if x.get("sens") == "V"), None)
                            _b1_px = float(_b1["prix"]) if _b1 else 0.0
                            _a1_px = float(_a1["prix"]) if _a1 else 0.0
                            _car_str = f"Bid(t-1) {_b1['prix']}x{_b1['qte']}" if _b1 else "Bid -"
                            _car_str += f" | Ask(t-1) {_a1['prix']}x{_a1['qte']}" if _a1 else " | Ask -"
                            for _op_i in _nouvelles_ops:
                                _px_op = float(_op_i.get("prix") or 0)
                                _qt_op = float(_op_i.get("qte") or 0)
                                if _qt_op <= 0 or _px_op <= 0:
                                    continue
                                _prev_px_s = globals().setdefault("_CH_LAST_PX_ISIN", {}).get(_is_d, _px_op)
                                _prev_sens_s = globals().setdefault("_CH_LAST_SENS_ISIN", {}).get(_is_d, "ACHAT")
                                if _a1_px > 0 and _px_op >= _a1_px:
                                    _sens_op = "ACHAT"
                                elif _b1_px > 0 and _px_op <= _b1_px:
                                    _sens_op = "VENTE"
                                elif _px_op > _prev_px_s:
                                    _sens_op = "ACHAT"
                                elif _px_op < _prev_px_s:
                                    _sens_op = "VENTE"
                                else:
                                    _sens_op = _prev_sens_s
                                globals()["_CH_LAST_PX_ISIN"][_is_d] = _px_op
                                globals()["_CH_LAST_SENS_ISIN"][_is_d] = _sens_op
                                _nat_op = "BALAYAGE_LIMITES" if ((_a1 and _sens_op == "ACHAT" and _qt_op > float(_a1.get("qte") or 0)) or (_b1 and _sens_op == "VENTE" and _qt_op > float(_b1.get("qte") or 0))) else "ORDRE_DIRECT"
                                _op_i["sens_lr"] = _sens_op
                                _op_i["nature"] = _nat_op
                                _op_i["bid_ref"] = _b1_px
                                _op_i["ask_ref"] = _a1_px
                                _ev_lr = {
                                    "seance_iso": _seance_tn_m,
                                    "isin": _is_d,
                                    "valeur": _nom_d,
                                    "exec_id": str(_op_i.get("id") or ""),
                                    "heure": str(_op_i.get("heure") or _hr_now_m),
                                    "prix": _px_op,
                                    "qte": _qt_op,
                                    "sens_lr": _sens_op,
                                    "nature": _nat_op,
                                    "bid_ref": _b1_px,
                                    "ask_ref": _a1_px,
                                }
                                _lr_events_lot.append(_ev_lr)
                                _COL_ALL_SEANCE_TICKS.append(_ev_lr)
                                print(f"[OP-EFFECTUEE {_ev_lr['heure']}] {_nom_d} | {_sens_op} ({_nat_op}) | Qté={_qt_op:g} @ {_px_op} TND | {_car_str} (Total={_tot_tks_m})", flush=True)
                    if _lr_events_lot:
                        _sauver_dump_seance_ram(_COL_ALL_SEANCE_TICKS, _seance_tn_m)
                else:
                    _msg_v = f"[VEILLE {_hr_now_m}] Ticks : {_tot_tks_m} ({len(_tks_non_vides)} val) | Carnets : {sum(len(v) for v in carnets.values())} lim"
                    if getattr(sys.stdout, "isatty", lambda: False)():
                        print(chr(13) + f"{_msg_v}   ", end="", flush=True)
                    elif (time.time() - globals().get("_CH_LAST_VEILLE_TS", 0)) >= 5.0:
                        globals()["_CH_LAST_VEILLE_TS"] = time.time()
                        publier_heartbeat_flux("FULL_SBE", _msg_v)
            except Exception as _e_rel0:
                print(f"[LIVE-PUSH-ERR] {_e_rel0}", flush=True)

            wal_sync_carnets_et_ticks(carnets, profondeur, ticks_intraday, marche, isins_cibles=actifs if isins_cibles is not None else None)

            if _lr_events_lot:
                try:
                    _c_lr = init_sqlite_wal()
                    try:
                        _c_lr.execute("ALTER TABLE ticks_reels ADD COLUMN nature TEXT DEFAULT 'Normal'")
                    except Exception:
                        sys.stderr.write("[ERR:macsa_flux_live.py:L1203] exception interceptee" + chr(10))
                    for _ev in _lr_events_lot:
                        _c_lr.execute(
                            "UPDATE ticks_reels SET sens_lr=?, nature=?, bid_ref=?, ask_ref=? WHERE seance_iso=? AND exec_id=?",
                            (_ev["sens_lr"], _ev["nature"], _ev["bid_ref"], _ev["ask_ref"], _ev["seance_iso"], _ev["exec_id"])
                        )
                    _c_lr.commit()
                except Exception as _ch_err:
                    ch_gerer_erreur("macsa_flux_live.py:L1191", _ch_err)

            try:
                _tks_non_vides_p = {k: v for k, v in ticks_intraday.items() if v}
                _cibles_c = list(isins_cibles) if isins_cibles is not None else list(carnets.keys())
                _carnets_p = {k: carnets[k] for k in _cibles_c if k in carnets and carnets[k]}
                _keys_m_p = set(_tks_non_vides_p.keys()) | set(_carnets_p.keys())
                _mrk_actifs_p = {k: marche[k] for k in _keys_m_p if k in marche}
                _cvar_p = list(batch_carnet_vars) if "batch_carnet_vars" in locals() and batch_carnet_vars else []
                _ack_ok = _relayer_tick_direct_frontal("sync_intraday", {
                    "ticks_intraday": _tks_non_vides_p,
                    "marche": _mrk_actifs_p,
                    "ticks_leeready": _lr_events_lot,
                    "carnets": _carnets_p,
                    "carnet_variations": _cvar_p,
                })
                _now_p_tn = datetime.now(TZ_TUNIS_HFT)
                _hm_ack = _now_p_tn.hour * 100 + _now_p_tn.minute
                if _COL_ALL_SEANCE_TICKS and (_hm_ack >= 1502 or not _est_jour_ouvre_bvmt(_now_p_tn)):
                    _s_col = str(_COL_ALL_SEANCE_TICKS[0].get("seance_iso") or _now_p_tn.strftime("%Y-%m-%d"))
                    _purger_operations_seance_achevee(_s_col, "VERIF_SQLITE_CLOTURE")
                _hm_ack = datetime.now(TZ_TUNIS_HFT).hour * 100 + datetime.now(TZ_TUNIS_HFT).minute
                if _ack_ok and (_hm_ack >= 1502 or not _est_jour_ouvre_bvmt()):
                    _purger_operations_seance_achevee(datetime.now(TZ_TUNIS_HFT).strftime("%Y-%m-%d"), "ACK_BASE_SEANCE_ACHEVEE")
            except Exception as _e_push_p:
                print(f"[LIVE-PUSH-ERR] {_e_push_p}", flush=True)

            if isins_cibles is None:
                try:
                    _c_done = init_sqlite_wal()
                    _c_done.execute("INSERT OR REPLACE INTO meta_session VALUES ('carnets_hydratation_seance', ?)", (datetime.now(TZ_TUNIS_HFT).strftime("%Y-%m-%d"),))
                    _c_done.execute("INSERT OR REPLACE INTO meta_session VALUES ('carnets_hydratation_ts', ?)", (f"{time.time():.1f}",))
                    _c_done.commit()
                except Exception as _ch_err:
                    ch_gerer_erreur("macsa_flux_live.py:L1219", _ch_err)
            t_c1 = time.perf_counter() - t_c0
            if isins_cibles is None:
                print(f'[OK] Amorçage initial : {len(actifs)} carnets récupérés en {t_c1:.2f} s ({sum(len(v) for v in carnets.values())} limites) !')

        sync_carnets_actifs()
        sauvegarder_ram_json()
        last_save = time.time()
        if not (("--daemon-wal" in sys.argv) or (os.environ.get("CH_MACSA_DAEMON") == "1")):
            print("\n[ENTRÉE] Excel (4 onglets) | [c] Sync Carnets | [s] Stats | [q] Quitter : ", end="", flush=True)

        _daemon_mode = ("--daemon-wal" in sys.argv) or (os.environ.get("CH_MACSA_DAEMON") == "1")
        isins_a_rafraichir.clear()
        from datetime import timezone, timedelta
        _tz_tunis = timezone(timedelta(hours=1))
        _now_tn0 = datetime.now(_tz_tunis)
        _seance_amorcee_iso = _now_tn0.strftime("%Y-%m-%d") if (_now_tn0.hour * 100 + _now_tn0.minute) >= 832 else ""
        _last_carnet_sync = time.time()
        while True:
            page.wait_for_timeout(40)
            _now_40 = datetime.now(_tz_tunis)
            _tot_40 = sum(len(v) for v in ticks_intraday.values())
            _lim_40 = sum(len(v) for v in carnets.values())
            _clk_str = f"⏱️ MARCHÉ BVMT {_now_40.strftime('%H:%M:%S.%f')[:-3]} | Cycle 40ms ACTIF | Ticks: {_tot_40} | Carnets: {_lim_40} lim"
            globals()["_CH_COLLECTOR_CLOCK_STR"] = _clk_str
            if getattr(sys.stdout, "isatty", lambda: False)():
                print(f"\r{_clk_str}   ", end="", flush=True)
            if isins_a_rafraichir and (time.time() - dernier_event_ts >= 0.08):
                lot_delta = list(isins_a_rafraichir)
                isins_a_rafraichir.clear()
                try:
                    sync_carnets_actifs(isins_cibles=lot_delta)
                    sauvegarder_ram_json()
                    publier_heartbeat_flux("FULL_SBE", f"FULL_SBE Delta ({len(lot_delta)} carnets, {len(marche)} valeurs)")
                    last_save = time.time()
                except Exception as _ch_err:
                    ch_gerer_erreur("macsa_flux_live.py:L1255", _ch_err)
            if time.time() - last_save >= 1.5:
                sauvegarder_ram_json()
                publier_heartbeat_flux("FULL_SBE", f"FULL_SBE actif ({len(marche)} valeurs, {sum(len(v) for v in carnets.values())} limites)")
                last_save = time.time()
            _now_dt = datetime.now(_tz_tunis)
            _today_tn_iso = _now_dt.strftime("%Y-%m-%d")
            _hm_int = _now_dt.hour * 100 + _now_dt.minute
            _jour_ouvre = _est_jour_ouvre_bvmt(_now_dt)
            if _jour_ouvre and (_hm_int >= 832) and (_seance_amorcee_iso != _today_tn_iso):
                _seance_amorcee_iso = _today_tn_iso
                _last_carnet_sync = time.time()
                _purger_operations_seance_achevee(_today_tn_iso, "RESET_OUVERTURE_08H32")
                ticks_intraday.clear()
                globals()["_CH_PREV_TOT_TKS_MON"] = -1
                globals()["_CH_PREV_CNT_ISIN"] = {}
                globals()["_CH_LAST_PX_ISIN"] = {}
                globals()["_CH_LAST_SENS_ISIN"] = {}
                print(f"\n[OUVERTURE-08H32] Séance BVMT active ({_today_tn_iso}) : mémoire vidée et mémoire vérifiée en base et flux live prioritaire démarré.", flush=True)
                if _COL_ALL_SEANCE_TICKS:
                    _s_prev_col = str(_COL_ALL_SEANCE_TICKS[0].get("seance_iso") or "")
                    if _s_prev_col and _s_prev_col != _today_tn_iso:
                        _purger_operations_seance_achevee(_s_prev_col, "VERIF_SQLITE_PRE_OUVERTURE_08H32")
                ticks_intraday.clear()
                globals()["_CH_PREV_TOT_TKS_MON"] = -1
                globals()["_CH_PREV_CNT_ISIN"] = {}
                globals()["_CH_LAST_PX_ISIN"] = {}
                globals()["_CH_LAST_SENS_ISIN"] = {}
                try:
                    isins_a_rafraichir.clear()
                    sync_carnets_actifs()
                    sauvegarder_ram_json()
                except Exception as _e_init_c:
                    print(f"[CARNET-INIT-WARN] {_e_init_c}", flush=True)
            _en_seance = _jour_ouvre and (832 <= _hm_int <= 1505)
            if _en_seance and (time.time() - _last_carnet_sync >= 0.5):
                _last_carnet_sync = time.time()
                _vider_file_reessai_frontal()
                try:
                    _act_c = [
                        k for k, v in marche.items()
                        if ('TUNINDEX' not in str(v.get('Libelle') or '').upper()) and ('INDICE' not in str(v.get('Libelle') or '').upper()) and (str(v.get('_valGroup') or '') in ('11', '12')
                        or any(w in str(v.get('Compartiment') or '').lower() for w in ('continu', 'fixing', 'action')))
                    ][:77]
                    if _act_c:
                        _idx_c = globals().get('_CH_CARNET_SLICE_IDX', 0)
                        _micro_lot = _act_c[_idx_c:_idx_c + 20]
                        globals()['_CH_CARNET_SLICE_IDX'] = (_idx_c + 20) if (_idx_c + 20) < len(_act_c) else 0
                        if _micro_lot:
                            sync_carnets_actifs(isins_cibles=_micro_lot)
                except Exception as _e_per_c:
                    _msg_pc = str(_e_per_c)
                    print(f"[CARNET-PERIOD-WARN] {_msg_pc}", flush=True)
                    if any(k in _msg_pc for k in ("Execution context was destroyed", "Target closed", "Session closed", "Cannot find context")):
                        try:
                            print("[AUTO-HEAL MAC SA] Navigation détectée -> Reconnexion automatique MAC SA...", flush=True)
                            page.goto("https://macsa.com.tn", wait_until="domcontentloaded", timeout=30000)
                            _tenter_auto_login(page)
                        except Exception as _e_heal:
                            ch_gerer_erreur("macsa_flux_live.py:auto_heal", _e_heal)
            if (not _daemon_mode) and msvcrt and msvcrt.kbhit():
                ch = msvcrt.getwch()
                if ch in ("\r", "\n"):
                    exporter_excel()
                    print("\n[ENTRÉE] Excel (4 onglets) | [c] Sync Carnets | [s] Stats | [q] Quitter : ", end="", flush=True)
                elif ch.lower() == "c":
                    sync_carnets_actifs()
                    sauvegarder_ram_json()
                    print("\n[ENTR?E] Excel (4 onglets) | [c] Sync Carnets | [s] Stats | [q] Quitter : ", end="", flush=True)
                elif ch.lower() == "s":
                    nb_lim = sum(len(v) for v in carnets.values())
                    nb_prof = sum(len(v) for v in profondeur.values())
                    nb_tks = sum(len(v) for v in ticks_intraday.values())
                    print(f"\nPaquets: {paquets_recus} | Valeurs: {len(marche)} | Limites carnet: {nb_lim} | Ordres profondeur: {nb_prof} | Ticks uniques: {nb_tks}")
                    print("\n[ENTRÉE] Excel (4 onglets) | [c] Sync Carnets | [s] Stats | [q] Quitter : ", end="", flush=True)
                elif ch.lower() == "q":
                    sauvegarder_ram_json()
                    print("\nArrêt propre.")
                    break
        ctx.close()

if __name__ == "__main__":
    main()
