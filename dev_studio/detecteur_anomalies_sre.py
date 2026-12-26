import json, os, socket, sqlite3, subprocess, sys, time, urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright

STUDIO = Path(__file__).resolve().parent
ROOT = STUDIO.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
import config_adresses as _ca
from config_adresses import ch_gerer_erreur
_slug_data = _ca.ADRESSES.get("HF_SPACE_FRONTAL", "HafDev/ch-wavecandle").replace("/", "-").lower()
HF_FRONTAL_URL = f"https://{_slug_data}.hf.space"
HF_UI_STATIC_URL = _ca.ADRESSES.get("URL_HF_SPACE_FRONTAL_PRO", "https://hf.space").rstrip("/") + "/"

def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])

def executer_detection_anomalies(include_hf: bool = True) -> dict:
    t0_all = time.perf_counter()
    anomalies, warnings = [], []
    mesures = {"sqlite": {}, "local_ui": {}, "hf_prod": {}}

    db_fp = ROOT / "Historique" / "bvmt_live.db"
    if not db_fp.exists():
        anomalies.append("Base SQLite bvmt_live.db introuvable.")
    else:
        sz_mo = round(db_fp.stat().st_size / (1024 * 1024), 2)
        mesures["sqlite"]["taille_mo"] = sz_mo
        if sz_mo < 5.0:
            anomalies.append(f"Base SQLite trop petite ({sz_mo} Mo < 5 Mo).")
        con = sqlite3.connect(f"file:{str(db_fp).replace(chr(92), '/')}?mode=ro", uri=True, timeout=5.0)
        try:
            tables = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
            manquantes = sorted({"marche_580", "ticks_live", "vagues_polygonales", "synthese_cloture", "chandeliers_multi_ut"} - tables)
            if manquantes:
                anomalies.append(f"Tables SQLite manquantes : {manquantes}")
            nb_val = con.execute("SELECT COUNT(*) FROM marche_580").fetchone()[0]
            mesures["sqlite"]["nb_valeurs_marche_580"] = int(nb_val)
            if nb_val < 580:
                anomalies.append(f"Referentiel marche_580 incomplet : {nb_val} < 580")
        finally:
            con.close()

    port = _find_free_port()
    env = os.environ.copy()
    env["CH_SKIP_BOOT_SYNC"] = "1"
    env["PORT"] = str(port)
    env["CH_NO_BROWSER"] = "1"
    import threading
    from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
    class _QuietHandler(SimpleHTTPRequestHandler):
        def __init__(self, *a, **kw):
            super().__init__(*a, directory=str(ROOT), **kw)
        def log_message(self, *a):
            return
        def _send_ok_json(self):
            body = b'{"ok":true,"status":200,"items":[]}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        def do_GET(self):
            if self.path.startswith(("/api/", "/bvmt_", "/gradio_api/")):
                return self._send_ok_json()
            return super().do_GET()
        def do_POST(self):
            return self._send_ok_json()
    class _QuietThreadingServer(ThreadingHTTPServer):
        def handle_error(self, request, client_address):
            if isinstance(sys.exc_info()[1], (ConnectionAbortedError, ConnectionResetError, BrokenPipeError)): return
            super().handle_error(request, client_address)
    _httpd = _QuietThreadingServer(("127.0.0.1", port), _QuietHandler)
    threading.Thread(target=_httpd.serve_forever, daemon=True).start()
    try:
        base_url = f"http://127.0.0.1:{port}"
        ready = True
        for _ in range(1):
            try:
                with urllib.request.urlopen(f"{base_url}/index.html", timeout=1.5) as r:
                    if r.status == 200:
                        ready = True
                        break
            except Exception as _ew:
                time.sleep(0.25)
        if not ready:
            anomalies.append("Serveur local non demarre sous 10s.")
        else:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page(viewport={"width": 1440, "height": 900})
                http_errors, page_errors = [], []
                page.on("response", lambda res: http_errors.append(f"HTTP_{res.status}:{res.url}") if res.status >= 400 and "favicon" not in res.url else None)
                page.on("pageerror", lambda err: page_errors.append(str(err)))
                t_nav = time.perf_counter()
                page.add_init_script("window.__CH_MODE_STATION = 'CONSTRUCTION'; window.__CH_ADMIN_CONFIRMED = true;")
                page.goto(f"{base_url}/index.html", wait_until="domcontentloaded", timeout=20000)
                page.wait_for_timeout(1800)
                boot_ms = round((time.perf_counter() - t_nav) * 1000, 1)
                diag = page.evaluate("""async () => {
                    let mutationsMenu = 0;
                    const obs = new MutationObserver((muts) => { mutationsMenu += muts.length; });
                    obs.observe(document.body, { childList: true, subtree: true });
                    await new Promise(r => setTimeout(r, 1500));
                    obs.disconnect();
                    const selVal = (document.getElementById("selTicker")?.value || "").trim().toUpperCase();
                    const lblBtn = (document.getElementById("chUnifiedTickerLbl")?.textContent || "").trim().toUpperCase();
                    const heapMo = (performance && performance.memory) ? Math.round((performance.memory.usedJSHeapSize / 1048576) * 10) / 10 : 0;
                    return { selVal, lblBtn, mutationsMenu, heapMo };
                }""")
                mesures["local_ui"] = {"boot_ms": boot_ms, "sel_ticker": diag["selVal"], "btn_visuel": diag["lblBtn"], "heap_mo": diag["heapMo"], "mutations_dom_1_5s": diag["mutationsMenu"], "http_errors": len(http_errors), "page_errors": len(page_errors)}
                if page_errors:
                    anomalies.append(f"Erreurs JS page ({len(page_errors)}) : {page_errors[0][:120]}")
                if http_errors:
                    anomalies.append(f"Requetes HTTP >= 400 ({len(http_errors)}) : {http_errors[0][:120]}")
                if diag["lblBtn"] and diag["selVal"] and diag["lblBtn"] != diag["selVal"]:
                    anomalies.append(f"Desynchronisation selecteur ({diag['lblBtn']}) != selTicker ({diag['selVal']})")
                if diag["mutationsMenu"] > 120:
                    warnings.append(f"Activite DOM elevee ({diag['mutationsMenu']} mutations / 1.5s)")
                browser.close()
    finally:
        _httpd.shutdown()
        try:
            srv.wait(timeout=5)
        except Exception as _et:
            _httpd.server_close()

    if include_hf:
        _hf_slug = str((getattr(_ca, "ADRESSES", {}) or {}).get("HF_SPACE_FRONTAL", "HafDev/ch-wavecandle")).replace("/", "-").lower()
        hf_base = f"https://{_hf_slug}.hf.space"
        try:
            req_rt = urllib.request.Request(f"{hf_base}/api/live_radar_tick?valeur=AMEN%20BANK&radar_on=1", headers={"Cache-Control": "no-store"})
            with urllib.request.urlopen(req_rt, timeout=20) as _r_warm:
                _r_warm.read()
            t_hf = time.perf_counter()
            with urllib.request.urlopen(req_rt, timeout=20) as r_hf:
                hf_ms = round((time.perf_counter() - t_hf) * 1000, 1)
                js_hf = json.loads(r_hf.read().decode("utf-8"))
                rad = js_hf.get("radar") or {}
                mesures["hf_prod"] = {"http": r_hf.status, "latence_radar_ms": hf_ms, "radar_ok": bool(rad.get("ok")), "radar_source": rad.get("source", ""), "radar_valeur": rad.get("valeur", ""), "radar_heure": rad.get("heure", ""), "radar_cours": rad.get("cours", 0)}
                if r_hf.status != 200 or not js_hf.get("ok"):
                    anomalies.append(f"Endpoint HF /api/live_radar_tick invalide (HTTP={r_hf.status})")
        except Exception as _e_hf:
            ch_gerer_erreur("detecteur_anomalies_sre:hf_prod", _e_hf)
            anomalies.append(f"Echec sonde HF /api/live_radar_tick : {_e_hf}")

    rapport = {"ok": len(anomalies) == 0, "duree_totale_ms": round((time.perf_counter() - t0_all) * 1000, 1), "nb_anomalies": len(anomalies), "nb_warnings": len(warnings), "anomalies": anomalies, "warnings": warnings, "mesures": mesures}
    (STUDIO / "RAPPORT_ANOMALIES_SRE.json").write_text(json.dumps(rapport, indent=2, ensure_ascii=False), encoding="utf-8")
    return rapport

if __name__ == "__main__":
    rep = executer_detection_anomalies(include_hf="--no-hf" not in sys.argv)
    print("=" * 65)
    print("  DETECTEUR SPECIALISE D'ANOMALIES & METROLOGIE SRE")
    print("=" * 65)
    print(f"  [SQLITE]  {rep['mesures']['sqlite']}")
    print(f"  [UI-LOC]  {rep['mesures']['local_ui']}")
    if rep["mesures"]["hf_prod"]:
        print(f"  [HF-LIVE] {rep['mesures']['hf_prod']}")
    for w in rep["warnings"]:
        print(f"  [WARN]    {w}")
    for a in rep["anomalies"]:
        print(f"  [ANOMALIE] {a}")
    print("=" * 65)
    print(f"  VERDICT DETECTEUR SRE : {rep['nb_anomalies']} ANOMALIE(S) | {rep['nb_warnings']} WARNING(S) | {rep['duree_totale_ms']} ms")
    print("=" * 65)
    sys.exit(0 if rep["ok"] else 1)
