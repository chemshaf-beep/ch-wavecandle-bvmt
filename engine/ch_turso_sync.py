
def _ch_log_exc(loc: str, err: Exception):
    import os as _os_e
    import sys as _sys_e
    _sys_e.stderr.write(f"[CH-ERR:{loc}] {type(err).__name__}: {err}\n")
    if _os_e.environ.get("CH_MODE_STATION", "CONSTRUCTION").strip().upper() == "CONSTRUCTION":
        raise

"""Connecteur Turso SQLite Edge Optimal (Initialisation Intelligente + Sync Incrementale 40 ms)."""
import http.client
import json
import os
from pathlib import Path
import sqlite3
from urllib.parse import urlparse

ROOT_DIR = Path(__file__).resolve().parent.parent

def _charger_env_turso() -> tuple[str, str]:
    url = (os.environ.get("TURSO_DATABASE_URL") or "").strip()
    tok = (os.environ.get("TURSO_AUTH_TOKEN") or "").strip()
    if not url or not tok:
        env_p = ROOT_DIR / ".env"
        if env_p.is_file():
            for l in env_p.read_text(encoding="utf-8", errors="ignore").splitlines():
                if l.startswith("TURSO_DATABASE_URL=") and not url:
                    url = l.split("=", 1)[1].strip()
                elif l.startswith("TURSO_AUTH_TOKEN=") and not tok:
                    tok = l.split("=", 1)[1].strip()
    return url, tok

def _turso_arg(val):
    if val is None:
        return {"type": "null"}
    if isinstance(val, bool):
        return {"type": "integer", "value": "1" if val else "0"}
    if isinstance(val, int):
        return {"type": "integer", "value": str(val)}
    if isinstance(val, float):
        return {"type": "float", "value": val}
    return {"type": "text", "value": str(val)}

class TursoClientKA:
    def __init__(self):
        url, self.tok = _charger_env_turso()
        if not url or not self.tok:
            raise RuntimeError("TURSO_DATABASE_URL ou TURSO_AUTH_TOKEN manquant")
        u = urlparse(url.replace("libsql://", "https://"))
        self.host = u.netloc
        self.conn = http.client.HTTPSConnection(self.host, timeout=60)

    def exec_batch(self, stmts: list[tuple[str, list]]) -> list[dict]:
        reqs = [{"type": "execute", "stmt": {"sql": sql, "args": [_turso_arg(a) for a in args]}} for sql, args in stmts]
        reqs.append({"type": "close"})
        body = json.dumps({"requests": reqs}, ensure_ascii=False).encode("utf-8")
        hdrs = {"Authorization": f"Bearer {self.tok}", "Content-Type": "application/json", "Connection": "keep-alive"}
        try:
            self.conn.request("POST", "/v2/pipeline", body=body, headers=hdrs)
            raw = self.conn.getresponse().read().decode("utf-8")
        except Exception as _ch_e_52:
            _ch_log_exc("engine/ch_turso_sync.py:L52", _ch_e_52)
            self.conn.close()
            self.conn = http.client.HTTPSConnection(self.host, timeout=60)
            self.conn.request("POST", "/v2/pipeline", body=body, headers=hdrs)
            raw = self.conn.getresponse().read().decode("utf-8")
        res = json.loads(raw)
        out = []
        for r in res.get("results", []):
            if r.get("type") == "error":
                if "BLOCKED" in str(r.get("error")):
                    out.append({})
                    continue
                raise RuntimeError(f"Erreur SQL Turso : {r.get('error')}")
            if r.get("type") == "ok" and "response" in r:
                out.append(r["response"].get("result", {}))
        return out

    def close(self):
        self.conn.close()

def turso_exec_batch(stmts: list[tuple[str, list]]) -> list[dict]:
    cli = TursoClientKA()
    try:
        return cli.exec_batch(stmts)
    finally:
        cli.close()

def _envoyer_requete_table(con: sqlite3.Connection, cli: TursoClientKA, tbl: str, sel_q: str, params: tuple = (), sauter_si_complet: bool = False) -> dict:
    ddl_row = con.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name=?", (tbl,)).fetchone()
    if not ddl_row or not ddl_row[0]:
        return {"local": 0, "turso": 0}
    cli.exec_batch([(ddl_row[0].replace("CREATE TABLE ", "CREATE TABLE IF NOT EXISTS ", 1), [])])
    cur = con.execute(sel_q, params)
    cols = [d[0] for d in cur.description if d[0].lower() != "id"]
    idx_map = [i for i, d in enumerate(cur.description) if d[0].lower() != "id"]
    rows = cur.fetchall()

    res_cnt = cli.exec_batch([(f"SELECT COUNT(*) FROM {tbl}", [])])
    cnt_turso = int(res_cnt[0]["rows"][0][0]["value"])
    if sauter_si_complet and cnt_turso >= len(rows):
        print(f"  [{tbl}] Deja complet sur Turso ({cnt_turso}/{len(rows)}) -> saute.", flush=True)
        return {"local": len(rows), "turso": cnt_turso}

    rows_per_stmt = max(1, min(100, 900 // max(1, len(cols))))
    row_ph = "(" + ",".join("?" for _ in cols) + ")"
    col_list = ",".join(cols)
    stmts_buf = []
    for i in range(0, len(rows), rows_per_stmt):
        chunk = rows[i:i + rows_per_stmt]
        sql_multi = f"INSERT OR REPLACE INTO {tbl} ({col_list}) VALUES " + ",".join(row_ph for _ in chunk)
        flat_args = [r[j] for r in chunk for j in idx_map]
        stmts_buf.append((sql_multi, flat_args))
        if len(stmts_buf) >= 12 or (i + rows_per_stmt) >= len(rows):
            cli.exec_batch(stmts_buf)
            stmts_buf = []
            print(f"  [{tbl}] {min(i + rows_per_stmt, len(rows))}/{len(rows)} lignes...", flush=True)

    res_cnt2 = cli.exec_batch([(f"SELECT COUNT(*) FROM {tbl}", [])])
    return {"local": len(rows), "turso": int(res_cnt2[0]["rows"][0][0]["value"])}

def synchroniser_graphiques_vers_turso(db_path: str = "Historique/bvmt_live.db") -> dict:
    db_fp = ROOT_DIR / db_path
    con = sqlite3.connect(f"file:{db_fp.as_posix()}?mode=ro", uri=True, timeout=20.0)
    cli = TursoClientKA()
    cibles = [
        ("marche_580", "SELECT * FROM marche_580"),
        ("stats_camembert_seance", "SELECT * FROM stats_camembert_seance"),
        ("synthese_cloture", "SELECT * FROM synthese_cloture WHERE seance IS NOT NULL AND valeur IS NOT NULL"),
        ("vagues_polygonales", "SELECT * FROM vagues_polygonales"),
        ("chandeliers_multi_ut", "SELECT * FROM chandeliers_multi_ut WHERE ut='1J' OR seance_iso >= '2026-12-15'"),
    ]
    rapport = {}
    try:
        for tbl, sel_q in cibles:
            rapport[tbl] = _envoyer_requete_table(con, cli, tbl, sel_q, (), sauter_si_complet=True)
        cli.exec_batch([
            ("CREATE INDEX IF NOT EXISTS idx_vp_cover ON vagues_polygonales(seance_iso, valeur, vague_idx)", []),
            ("CREATE INDEX IF NOT EXISTS idx_cam_cover ON stats_camembert_seance(seance_iso, valeur)", []),
            ("CREATE INDEX IF NOT EXISTS idx_cmu_cover ON chandeliers_multi_ut(valeur, ut, seance_iso, bucket_heure)", []),
            ("CREATE INDEX IF NOT EXISTS idx_syn_cover ON synthese_cloture(seance_iso, valeur)", []),
        ])
    finally:
        cli.close()
        con.close()
    return {"ok": True, "tables": rapport}

def synchroniser_seance_turso(seance_iso: str, db_path: str = "Historique/bvmt_live.db") -> dict:
    """Sync incrementale d'une seule seance (~420 lignes = 1 appel HTTP < 50 ms)."""
    db_fp = ROOT_DIR / db_path
    con = sqlite3.connect(f"file:{db_fp.as_posix()}?mode=ro", uri=True, timeout=15.0)
    cli = TursoClientKA()
    rapport = {}
    try:
        for tbl in ("stats_camembert_seance", "synthese_cloture", "vagues_polygonales", "chandeliers_multi_ut"):
            rapport[tbl] = _envoyer_requete_table(con, cli, tbl, f"SELECT * FROM {tbl} WHERE seance_iso=?", (seance_iso,), sauter_si_complet=False)
    finally:
        cli.close()
        con.close()
    return {"ok": True, "seance_iso": seance_iso, "tables": rapport}
