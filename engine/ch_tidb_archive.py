
def _ch_log_exc(loc: str, err: Exception):
    import os as _os_e
    import sys as _sys_e
    _sys_e.stderr.write(f"[CH-ERR:{loc}] {type(err).__name__}: {err}\n")
    if _os_e.environ.get("CH_MODE_STATION", "CONSTRUCTION").strip().upper() == "CONSTRUCTION":
        raise

"""Archive Froide TiDB Cloud (50 Go) : Transfert Rapide & Reprise Automatique Audit Carnet."""
import csv
import io
import os
from pathlib import Path
import sqlite3
import time
import psycopg2
from psycopg2.extras import execute_values

ROOT_DIR = Path(__file__).resolve().parent.parent

def _charger_tidb_dsn() -> str:
    dsn = (os.environ.get("TIDB_DATABASE_URL") or "").strip()
    if not dsn:
        env_p = ROOT_DIR / ".env"
        if env_p.is_file():
            for l in env_p.read_text(encoding="utf-8", errors="ignore").splitlines():
                if l.startswith("TIDB_DATABASE_URL="):
                    dsn = l.split("=", 1)[1].strip()
                    break
    return dsn

def archiver_audit_vers_tidb(db_path: str = "Historique/bvmt_live.db", chunk_size: int = 25000) -> dict:
    dsn = _charger_tidb_dsn()
    if not dsn:
        raise RuntimeError("TIDB_DATABASE_URL manquant dans .env")
    db_fp = ROOT_DIR / db_path
    s_con = sqlite3.connect(f"file:{db_fp.as_posix()}?mode=ro", uri=True, timeout=30.0)
    p_con = psycopg2.connect(dsn, connect_timeout=20)
    p_con.autocommit = True

    tables_cibles = ("carnet_variations", "orderflow_alertes", "carnet_ordres_audit")
    rapport = {}
    try:
        with p_con.cursor() as p_cur:
            for tbl in tables_cibles:
                t0 = time.perf_counter()
                info = s_con.execute(f"PRAGMA table_info([{tbl}])").fetchall()
                cols = [r[1] for r in info if r[1].lower() != "id"]
                pg_defs = []
                for r in info:
                    c_name, c_type = r[1], (r[2] or "TEXT").upper()
                    if c_name.lower() == "id":
                        continue
                    pg_t = "DOUBLE PRECISION" if "REAL" in c_type else ("BIGINT" if "INT" in c_type else "TEXT")
                    pg_defs.append(f'"{c_name}" {pg_t}')

                p_cur.execute(f'CREATE TABLE IF NOT EXISTS "{tbl}" ({", ".join(pg_defs)})')
                total_local = s_con.execute(f"SELECT COUNT(*) FROM [{tbl}]").fetchone()[0]
                p_cur.execute(f'SELECT COUNT(*) FROM "{tbl}"')
                deja_tidb = p_cur.fetchone()[0]

                if deja_tidb >= total_local:
                    print(f"  [{tbl}] Deja complet sur TiDB ({deja_tidb}/{total_local}) -> saute.", flush=True)
                    rapport[tbl] = {"local": total_local, "tidb": deja_tidb, "sec": 0.0}
                    continue

                sel_cols = ", ".join(f'"{c}"' for c in cols)
                s_cur = s_con.execute(f"SELECT {sel_cols} FROM [{tbl}] LIMIT -1 OFFSET {deja_tidb}")
                ins_sql = f'INSERT INTO "{tbl}" ({sel_cols}) VALUES %s'
                envoye = deja_tidb

                while True:
                    batch = s_cur.fetchmany(chunk_size)
                    if not batch:
                        break
                    try:
                        buf = io.StringIO()
                        w = csv.writer(buf, lineterminator=chr(10))
                        w.writerows(batch)
                        buf.seek(0)
                        p_cur.copy_expert(f'COPY "{tbl}" ({sel_cols}) FROM STDIN WITH (FORMAT CSV)', buf)
                    except Exception as _ch_e_74:
                        _ch_log_exc("engine/ch_tidb_archive.py:L74", _ch_e_74)
                        execute_values(p_cur, ins_sql, batch, page_size=5000)
                    envoye += len(batch)
                    if envoye % 100000 < chunk_size or envoye >= total_local:
                        print(f"  [{tbl}] {envoye}/{total_local} lignes archivees ({round(envoye * 100 / max(1, total_local), 1)}%)...", flush=True)

                p_cur.execute(f'SELECT COUNT(*) FROM "{tbl}"')
                final_tidb = p_cur.fetchone()[0]
                rapport[tbl] = {"local": total_local, "tidb": final_tidb, "sec": round(time.perf_counter() - t0, 1)}

            p_cur.execute('CREATE INDEX IF NOT EXISTS idx_coa_seance_ticker ON "carnet_ordres_audit" ("seance_iso", "ticker")')
    finally:
        p_con.close()
        s_con.close()
    return {"ok": True, "tables": rapport}
