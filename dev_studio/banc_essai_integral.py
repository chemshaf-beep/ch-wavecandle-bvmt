# -*- coding: utf-8 -*-
"""
banc_essai_integral.py — Banc d'essai & metrologie SRE (Port Ephemere 0, Core Web Vitals, Heap 32-bit, Audit Reseau + HF Live).
"""
import functools
import http.server
import json
import socketserver
import sys
import threading
import time
import urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright

STUDIO_DIR = Path(__file__).resolve().parent
ROOT = STUDIO_DIR.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(STUDIO_DIR))
import config_adresses as ca
import quant_data_server as qds
import storage_partition_manager as spm
import station_inspecteur_code as sic

class _ThreadingQuietServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True
    def handle_error(self, request, client_address):
        pass

class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass
    def do_POST(self):
        cl = int(self.headers.get("Content-Length", 0))
        if cl > 0:
            self.rfile.read(cl)
        body = b'{"ok": true, "status": 200}'
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

def _demarrer_serveur_ephemere(directory: Path):
    handler = functools.partial(_QuietHandler, directory=str(directory))
    httpd = _ThreadingQuietServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    th = threading.Thread(target=httpd.serve_forever, daemon=True)
    th.start()
    return httpd, port

def executer_audit_complet():
    rapport = {"ts": time.strftime("%Y-%m-%d %H:%M:%S"), "modules_py": {}, "partitions": {}, "local_ui": {}, "hf_prod": {}, "anomalies": []}

    print("=================================================================")
    print("  1. METROLOGIE SERVEURS MODULAIRES PYTHON (quant_data_server)")
    print("=================================================================")
    t0 = time.perf_counter()
    r_bulk = json.loads(qds.servir_seance_bulk({"ut": "5m"}))
    ms_bulk = round((time.perf_counter() - t0) * 1000, 2)

    t0 = time.perf_counter()
    r_cw = json.loads(qds.servir_chandeliers_window({"valeur": "AMEN BANK", "ut": "1J", "limit": 30}))
    ms_cw = round((time.perf_counter() - t0) * 1000, 2)

    t0 = time.perf_counter()
    r_ref = qds.construire_referentiel_predictif(force=True)
    ms_ref = round((time.perf_counter() - t0) * 1000, 2)

    rapport["modules_py"] = {
        "seance_bulk": {"ok": r_bulk.get("ok"), "nb_valeurs": r_bulk.get("nb_valeurs"), "ms": ms_bulk},
        "chandeliers_window": {"ok": r_cw.get("ok"), "nb_bougies": len(r_cw.get("bougies", [])), "ms": ms_cw},
        "referentiel_predictif": {"ok": r_ref.get("ok"), "nb_valeurs": r_ref.get("count"), "ms": ms_ref},
    }
    print(f"  [QDS] seance_bulk={ms_bulk} ms ({r_bulk.get('nb_valeurs')} val) | chandeliers_window={ms_cw} ms ({len(r_cw.get('bougies', []))} bougies) | ref_predictif={ms_ref} ms ({r_ref.get('count')} val)")
    if not (r_bulk.get("ok") and r_cw.get("ok") and r_ref.get("ok")):
        rapport["anomalies"].append("Echec endpoint quant_data_server.py")

    print("\n=================================================================")
    print("  2. METROLOGIE PARTITIONS COLD/WARM/HOT (<= 8 Mo + SHA-256)")
    print("=================================================================")
    man_fp = ROOT / "Historique" / "partitions" / "manifest_partitions.json"
    if not man_fp.is_file():
        spm.generer_manifeste_global("25/12/2026")
    man = json.loads(man_fp.read_text(encoding="utf-8"))
    tiers = man.get("tiers", {})
    max_part_mb = 0.0
    for t_name, t_obj in tiers.items():
        for pt in t_obj.get("parts", []):
            mb = round(pt.get("gzip_bytes", 0) / (1024 * 1024), 2)
            if mb > max_part_mb:
                max_part_mb = mb
            if mb > 8.0 or len(pt.get("sha256", "")) != 64:
                rapport["anomalies"].append(f"Partition hors norme: {t_name}/{pt.get('file')} ({mb} Mo)")
    rapport["partitions"] = {
        "hot_kb": round(tiers.get("HOT", {}).get("gzip_total_bytes", 0) / 1024, 1),
        "warm_mb": round(tiers.get("WARM", {}).get("gzip_total_bytes", 0) / (1024 * 1024), 2),
        "cold_mb": round(tiers.get("COLD", {}).get("gzip_total_bytes", 0) / (1024 * 1024), 2),
        "max_part_mb": max_part_mb,
        "conforme_8mo": max_part_mb <= 8.0,
    }
    print(f"  [PARTITIONS] HOT={rapport['partitions']['hot_kb']} Ko | WARM={rapport['partitions']['warm_mb']} Mo | COLD={rapport['partitions']['cold_mb']} Mo | MaxTranche={max_part_mb} Mo (<=8Mo: {max_part_mb <= 8.0})")

    print("\n=================================================================")
    print("  3. METROLOGIE CORE WEB VITALS & GPU LOCAL (PORT EPHEMERE 0)")
    print("=================================================================")
    httpd, port = _demarrer_serveur_ephemere(ROOT)
    url_loc = f"http://127.0.0.1:{port}/index.html"
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page(viewport={"width": 1440, "height": 900})
            page_errs, console_errs = [], []
            page.on("pageerror", lambda e: page_errs.append(str(e)))
            page.on("console", lambda m: console_errs.append(m.text) if m.type == "error" else None)

            t_boot0 = time.perf_counter()
            page.add_init_script("window.__CH_MODE_STATION = 'CONSTRUCTION'; window.__CH_ADMIN_CONFIRMED = true;")
            page.goto(url_loc, wait_until="domcontentloaded", timeout=30000)
            page.wait_for_selector("#selTicker", state="attached", timeout=15000)
            boot_ms = round((time.perf_counter() - t_boot0) * 1000, 1)
            page.wait_for_timeout(1500)

            vitals = page.evaluate("""() => {
                const nav = performance.getEntriesByType('navigation')[0];
                const fcp = performance.getEntriesByName('first-contentful-paint')[0];
                const heapMb = performance.memory ? +(performance.memory.usedJSHeapSize / 1048576).toFixed(2) : 0;
                return { domMs: nav ? Math.round(nav.domContentLoadedEventEnd) : 0, fcpMs: fcp ? Math.round(fcp.startTime) : 0, heapMb };
            }""")

            t_modes0 = time.perf_counter()
            modes_res = page.evaluate("""() => {
                const sel = document.getElementById('selModeRendu');
                if (!sel) return { ok: false, count: 0 };
                const opts = Array.from(sel.options).map(o => o.value);
                for (const v of opts) { sel.value = v; sel.dispatchEvent(new Event('change')); }
                sel.value = 'VAGUES';
                sel.dispatchEvent(new Event('change'));
                return { ok: opts.length === 10, count: opts.length };
            }""")
            modes_ms = round((time.perf_counter() - t_modes0) * 1000, 1)

            modules_dom = page.evaluate("""() => ({
                simuWorker: !!window.__CH_SIMU_WORKER_ENGINE,
                opfsEngine: !!window.__CH_OPFS_PARTITIONS,
                adminModalFn: typeof window.__CH_OUVRIR_ADMIN === 'function',
                voiceBtn: !!document.getElementById('btnChatVoiceRec'),
                guards: Array.isArray(window.__CH_CONSTRUCTION_ERRORS) ? window.__CH_CONSTRUCTION_ERRORS.length : 0
            })""")

            real_console_errs = [c for c in console_errs if "404" not in c and "ERR_CONNECTION_REFUSED" not in c]
            rapport["local_ui"] = {
                "url": url_loc, "boot_ms": boot_ms, "vitals": vitals,
                "modes_gpu": {**modes_res, "switch_10_modes_ms": modes_ms},
                "modules_dom": modules_dom, "page_errors": len(page_errs),
                "console_errors": len(real_console_errs), "console_err_details": real_console_errs,
                "guard_logs": modules_dom["guards"],
            }
            print(f"  [VITALS] Boot={boot_ms} ms | DOM={vitals['domMs']} ms | FCP={vitals['fcpMs']} ms | Heap32bit={vitals['heapMb']} Mo | 10ModesSwitch={modes_ms} ms")
            print(f"  [MODULES] ModesGPU={modes_res['count']}/10 | Worker={modules_dom['simuWorker']} | OPFS={modules_dom['opfsEngine']} | Voice={modules_dom['voiceBtn']} | Admin={modules_dom['adminModalFn']}")
            print(f"  [QUALITY] PageErrs={len(page_errs)} | RealConsoleErrs={len(real_console_errs)} | GuardLogs={modules_dom['guards']}")
            for ce in real_console_errs:
                print("    -> DETAIL CONSOLE_ERR:", ce)
            if len(page_errs) > 0 or len(real_console_errs) > 0 or modules_dom["guards"] > 0 or modes_res["count"] != 10:
                rapport["anomalies"].append(f"Anomalie UI locale: page_errs={page_errs}, console_errs={real_console_errs}, guards={modules_dom['guards']}")
            browser.close()
    finally:
        httpd.shutdown()
        httpd.server_close()

    print("\n=================================================================")
    print("  4. METROLOGIE PRODUCTION LIVE HUGGING FACE")
    print("=================================================================")
    hf_slug = str(ca.ADRESSES.get("HF_SPACE_FRONTAL", "HafDev/ch-wavecandle")).replace("/", "-").lower()
    hf_url = str(ca.ADRESSES.get("HF_FRONTAL_URL") or f"https://{hf_slug}.hf.space").rstrip("/")
    t_hf0 = time.perf_counter()
    req_root = urllib.request.urlopen(hf_url + "/", timeout=20)
    root_ms = round((time.perf_counter() - t_hf0) * 1000, 1)
    api_ms, nb_val_hf, api_ok = 0.0, 0, False
    try:
        t_a0 = time.perf_counter()
        req_call = urllib.request.Request(
            hf_url + "/gradio_api/call/bvmt_data",
            data=json.dumps({"data": [json.dumps({"cmd": "simu_referentiel_predictif"})]}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST"
        )
        r_c = urllib.request.urlopen(req_call, timeout=20)
        ev_id = json.loads(r_c.read().decode("utf-8")).get("event_id")
        if ev_id:
            r_sse = urllib.request.urlopen(f"{hf_url}/gradio_api/call/bvmt_data/{ev_id}", timeout=25)
            sse_txt = r_sse.read().decode("utf-8", errors="replace")
            for ln in sse_txt.splitlines():
                if ln.startswith("data: "):
                    arr_d = json.loads(ln[6:])
                    if isinstance(arr_d, list) and arr_d:
                        js_a = json.loads(arr_d[0]) if isinstance(arr_d[0], str) else arr_d[0]
                        if isinstance(js_a, dict) and js_a.get("ok"):
                            api_ms = round((time.perf_counter() - t_a0) * 1000, 1)
                            nb_val_hf = int(js_a.get("count") or 0)
                            api_ok = True
                            break
    except Exception as _e_ep:
        rapport["anomalies"].append(f"Erreur RPC Gradio bvmt_data HF: {_e_ep}")
    hf_ms = api_ms or root_ms
    rapport["hf_prod"] = {"url": hf_url, "http": req_root.status, "root_ms": root_ms, "api_ref_ms": api_ms, "valeurs": nb_val_hf}
    print(f"  [HF-PROD] URL={hf_url} | HTTP={req_root.status} | Root={root_ms} ms | API_Ref={api_ms} ms ({nb_val_hf} valeurs)")
    if req_root.status != 200:
        rapport["anomalies"].append("Anomalie HTTP racine HF")

    rep_fp = STUDIO_DIR / "DERNIER_RAPPORT_VERIFICATION.json"
    rep_fp.write_text(json.dumps(rapport, indent=2, ensure_ascii=False), encoding="utf-8")
    sic.memoriser_experience("audit_integral_sre_v2", [f"anomalies={len(rapport['anomalies'])}", f"boot_ms={rapport['local_ui']['boot_ms']}", f"hf_ms={hf_ms}"])
    sic.construire_index()

    print("\n=================================================================")
    print(f"  BILAN METROLOGIE SRE : {len(rapport['anomalies'])} ANOMALIE(S) | Rapport={rep_fp.name}")
    print("=================================================================")
    return rapport

if __name__ == "__main__":
    rep = executer_audit_complet()
    sys.exit(1 if rep["anomalies"] else 0)
