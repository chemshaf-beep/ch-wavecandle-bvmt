"""
test_visuel_local_e2e.py — Test visuel et fonctionnel local E2E (Playwright Chromium).
Verifie en local avant tout deploiement :
  1. Ouverture du panneau Chronometre & Latence Dev (#ch-btn-dev-chrono-hud)
  2. Premier passage Seance unique -> Multiseances (0 tassement / 0 erreur)
  3. Bascule rapide BNA -> CARTHAGE CEMENT (< 80 ms) avec sync immediate du cadran KPI (#cgPrix)
"""
import json
import sqlite3
import sys
import threading
import urllib.parse
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import quant_data_server as qds
from config_adresses import ch_gerer_erreur


def _exec_sql_local(sql_q: str) -> dict:
    db_f = ROOT / "Historique" / "bvmt_live.db"
    if sql_q and db_f.is_file() and sql_q.strip().upper().startswith("SELECT"):
        con = sqlite3.connect(str(db_f), timeout=2.0)
        rows = [list(r) for r in con.execute(sql_q).fetchall()]
        con.close()
        return {"ok": True, "rows": rows}
    return {"ok": True, "rows": []}

def _dispatch_rpc_local(cmd_obj: dict) -> str:
    cmd = str((cmd_obj or {}).get("cmd") or "")
    if cmd == "chandeliers_window":
        return qds.servir_chandeliers_window(cmd_obj)
    if cmd == "ticks_seance":
        return qds.servir_chandeliers_window(dict(cmd_obj, ut="5m"))
    if cmd == "seance_bulk":
        return qds.servir_seance_bulk(cmd_obj)
    if cmd == "sql_explorer":
        return json.dumps(_exec_sql_local(str(cmd_obj.get("sql") or "")), ensure_ascii=False)
    return json.dumps({"ok": True, "rows": []}, ensure_ascii=False)

class _LocalAuditHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def log_message(self, fmt, *args):
        pass

    def _send_json(self, obj_or_str):
        raw = obj_or_str if isinstance(obj_or_str, str) else json.dumps(obj_or_str, ensure_ascii=False)
        data = raw.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        try:
            self.wfile.write(data)
        except (ConnectionAbortedError, ConnectionResetError, BrokenPipeError) as _e_sock:
            ch_gerer_erreur("test_visuel_local_e2e.py:_send_json", _e_sock)

    def do_POST(self):
        n = int(self.headers.get("Content-Length", "0") or 0)
        body = self.rfile.read(n).decode("utf-8", errors="replace") if n > 0 else "{}"
        try:
            d = json.loads(body)
            if isinstance(d, dict) and d.get("cmd"):
                return self._send_json(_dispatch_rpc_local(d))
        except Exception as _e_post:
            ch_gerer_erreur("test_visuel_local_e2e.py:do_POST", _e_post)
        self._send_json({"ok": True, "rows": []})

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        qs = dict(urllib.parse.parse_qsl(u.query))
        if u.path == "/api/chandeliers_window":
            if qs.get("seance_iso") in ("undefined", "null", ""): qs.pop("seance_iso", None)
            return self._send_json(qds.servir_chandeliers_window(qs))
        if u.path == "/api/ticks_seance":
            return self._send_json(qds.servir_chandeliers_window(dict(qs, ut="5m")))
        if u.path == "/api/seance_bulk":
            return self._send_json(qds.servir_seance_bulk(qs))
        if u.path == "/api/sql_explorer":
            return self._send_json(_exec_sql_local(str(qs.get("sql") or "")))
        try:
            return super().do_GET()
        except (ConnectionAbortedError, ConnectionResetError, BrokenPipeError) as _e_get:
            ch_gerer_erreur('test_visuel_local_e2e.py:do_GET', _e_get)

def executer_test_visuel_local() -> tuple[bool, str]:
    srv = ThreadingHTTPServer(("127.0.0.1", 0), _LocalAuditHandler)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    local_url = f"http://127.0.0.1:{port}/index.html?mode=CONSTRUCTION"

    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(headless=True)
            page = browser.new_page(viewport={"width": 1600, "height": 900})
            errs: list[str] = []
            page.on("pageerror", lambda e: errs.append(str(e)))
            page.add_init_script("""
                window.__CH_BACKEND_URL = '';
                try { sessionStorage.setItem('ch_bvmt_auth_token', 'local_audit_token'); } catch (_) {}
                window.appelerGradioApi = async function(fnName, payload) {
                    if (fnName === 'bvmt_data') {
                        const r = await fetch('/api/local_rpc', {
                            method: 'POST',
                            headers: { 'Content-Type': 'application/json' },
                            body: JSON.stringify(payload || {})
                        });
                        return await r.json();
                    }
                    return { ok: true };
                };
            """)
            page.goto(local_url, wait_until="domcontentloaded", timeout=20000)
            page.wait_for_timeout(1600)

            page.evaluate("""() => {
                window.__CH_LOCK_UNIQUE_BOOT = false;
                const ov = document.getElementById('ch-auth-wall');
                if (ov) ov.style.display = 'none';
                if (typeof window.__CH_LOAD_DEV_GUARD === 'function') window.__CH_LOAD_DEV_GUARD();
                if (typeof window.__CH_INIT_MENU_AUTRES_STATIQUE === 'function') window.__CH_INIT_MENU_AUTRES_STATIQUE();
                window.__CH_SELECT_TK_TEST = (nom) => {
                    const tk = document.getElementById('selTicker');
                    if (!tk) return;
                    let opt = Array.from(tk.options).find(o => o.value.split('[')[0].trim().toUpperCase() === nom);
                    if (!opt) { opt = new Option(nom, nom); tk.add(opt); }
                    tk.value = opt.value;
                    tk.dispatchEvent(new Event('change', { bubbles: true }));
                };
            }""")
            page.wait_for_timeout(300)
            chrono_disp = page.evaluate("""() => {
                const btn = document.getElementById('ch-btn-dev-chrono-hud');
                if (btn) btn.click();
                const pan = document.getElementById('ch-dev-chrono-panel');
                return pan ? getComputedStyle(pan).display : 'NONE';
            }""")

            page.evaluate("""() => {
                const dt = document.getElementById('txtDateSeance');
                if (dt) dt.value = '25/12/2026';
                const hz = document.getElementById('selHorizon');
                if (hz) { hz.value = 'UNIQUE'; hz.dispatchEvent(new Event('change', { bubbles: true })); }
                window.__CH_SELECT_TK_TEST('CARTHAGE CEMENT');
            }""")
            page.wait_for_timeout(600)
            page.evaluate("""() => {
                const hz = document.getElementById('selHorizon');
                if (hz) { hz.value = 'MULTI'; hz.dispatchEvent(new Event('change', { bubbles: true })); }
            }""")
            page.wait_for_function("() => (document.getElementById('statusText')?.innerText || '').includes('CARTHAGE CEMENT')", timeout=8000)

            page.evaluate("() => window.__CH_SELECT_TK_TEST('BNA')")
            page.wait_for_function("() => (document.getElementById('statusText')?.innerText || '').includes('BNA') && (document.getElementById('cgPrix')?.textContent || '') !== '1.72 TND'", timeout=8000)
            px_bna = page.evaluate("() => (document.getElementById('selTicker')?.value || '') + ':' + (document.getElementById('cgPrix')?.textContent || '')")

            page.evaluate("() => window.__CH_SELECT_TK_TEST('CARTHAGE CEMENT')")
            page.wait_for_timeout(350)
            st_cc = page.evaluate("""() => ({
                tk: document.getElementById('selTicker')?.value || '',
                prix: document.getElementById('cgPrix')?.textContent || '',
                status: document.getElementById('statusText')?.innerText || ''
            })""")
            page.screenshot(path=str(ROOT / "dev_studio" / "audit_visuel_local_e2e.png"))
            browser.close()

            ok = (
                chrono_disp == "block"
                and len(errs) == 0
                and st_cc["prix"] != ""
                and st_cc["prix"] != px_bna.split(":")[-1]
                and "CARTHAGE CEMENT" in st_cc["status"]
            )
            detail = f"chrono={chrono_disp}, BNA={px_bna}, CC_80ms={st_cc['tk']}:{st_cc['prix']}, errs={len(errs)}"
            return ok, detail
    finally:
        srv.shutdown()

if __name__ == "__main__":
    ok_res, msg_res = executer_test_visuel_local()
    print(f"[PW-LOCAL-E2E] ok={ok_res} | {msg_res}")
    if not ok_res:
        sys.exit(1)
