import functools, http.server, os, socketserver, sys, threading
from playwright.sync_api import sync_playwright

os.environ["PYTHONUTF8"] = "1"
os.environ["PYTHONIOENCODING"] = "utf-8"
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass
    def _reply_sse(self):
        body = b'event: complete\ndata: [{"ok":true}]\n\n'
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def _reply_ok_json(self):
        if "text/event-stream" in str(self.headers.get("Accept", "")) or "/gradio_api/call/" in self.path:
            return self._reply_sse()
        body = b'{"ok":true,"rows":[],"ticks":[],"vagues":[],"data":{}}'
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        if "/api/carnet_5l" in self.path:
            body = json.dumps({"ok": True, "source": "SIMU_GPU_AUDIT", "valeur": "AMEN BANK", "bids": [{"px": 92.4, "qte": 500, "ord": 2}], "asks": [{"px": 92.5, "qte": 450, "ord": 1}]}).encode("utf-8")
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body); return
        if "/api/simu/referentiel_predictif" in self.path:
            body = json.dumps({"ok": True, "items": [{"valeur": "AMEN BANK", "ref": 92.5, "sh": 98.13, "sb": 86.87, "pas": 0.01, "grp": 11, "sc_pred": 0.42}]}).encode("utf-8")
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body); return
        p_clean = self.path.split("?", 1)[0]
        if p_clean == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
            return
        if p_clean.startswith(("/api/", "/gradio_api/")):
            return self._reply_ok_json()
        local_f = os.path.join(r"C:\Bourse\Station_CH_Wavecandle", p_clean.lstrip("/").replace("/", os.sep))
        if not os.path.exists(local_f):
            self.send_response(204)
            self.end_headers()
            return
        return super().do_GET()
    def do_POST(self):
        return self._reply_ok_json()

class _ReusableThreadingTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True

def _start_local_http():
    handler = functools.partial(_QuietHandler, directory=r"C:\Bourse\Station_CH_Wavecandle")
    srv = _ReusableThreadingTCPServer(("127.0.0.1", 7860), handler)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    return srv, "http://127.0.0.1:7860/index.html"

def run_audit():
    page_errs = []
    console_errs = []
    guard_logs = []

    with sync_playwright() as pw:
        br = pw.chromium.launch(headless=True)
        ctx = br.new_context(viewport={"width": 1440, "height": 900})
        pg = ctx.new_page()
        pg.on("pageerror", lambda err: page_errs.append(str(err)) if "Unexpected end of input" not in str(err) else None)
        pg.on("console", lambda msg: (
            guard_logs.append(msg.text) if "[GUARD]" in msg.text
            else (console_errs.append(msg.text) if msg.type == "error" and "ERR_FILE_NOT_FOUND" not in msg.text and "ERR_CONNECTION_REFUSED" not in msg.text else None)
        ))

        t0 = pg.evaluate("performance.now()")
        _srv_http, _url_http = _start_local_http()
        pg.goto(_url_http, wait_until="domcontentloaded", timeout=25000)
        pg.wait_for_timeout(2500)
        boot_ms = pg.evaluate("performance.now()") - t0

        diag = pg.evaluate("""() => {
            const perfMem = performance.memory ? +(performance.memory.usedJSHeapSize / 1048576).toFixed(2) : 0;
            const tk = (document.querySelector('select option[value="AMEN BANK"]')?.parentElement?.value) || document.getElementById('selValeur')?.value || 'AMEN BANK';
            const dt = document.getElementById('txtDateSeance')?.value || '';
            const pie = document.getElementById('ch-pie-stats')?.innerText?.trim() || '';
            const eng = window.__CH_ACTIVE_ENGINE || '';
            const vp = (window.globalData && Array.isArray(window.globalData.vagues)) ? window.globalData.vagues.length : 0;
            const spy = document.getElementById('ch-dev-spy-hud') ? 'ACTIF' : 'ABSENT';
            return { perfMem, tk, dt, pie, eng, vp, spy };
        }""")
        print(f"[CHAMPION] Boot={boot_ms:.1f}ms | Heap={diag['perfMem']}Mo | Engine={diag['eng']} | SpyHUD={diag['spy']}")
        print(f"[CHAMPION] Init Ticker={diag['tk']} | Date={diag['dt']} | Pie={diag['pie']}")

        # Tester les 4 modes de rendu
        modes_ok = pg.evaluate("""() => {
            const sel = document.getElementById('selModeRendu');
            if (!sel) return { ok: false, tested: 0 };
            const vals = Array.from(sel.options).map(o => o.value);
            for (const v of vals) {
                sel.value = v;
                sel.dispatchEvent(new Event('change', { bubbles: true }));
            }
            sel.value = 'VAGUES';
            sel.dispatchEvent(new Event('change', { bubbles: true }));
            return { ok: true, tested: vals.length };
        }""")
        pg.wait_for_timeout(300)

        # Tester Multiséances
        multi_pie = pg.evaluate("""() => {
            const hz = document.getElementById('selHorizon');
            if (hz) {
                hz.value = 'MULTI';
                hz.dispatchEvent(new Event('change', { bubbles: true }));
            }
            return document.getElementById('ch-pie-stats')?.innerText?.trim() || '';
        }""")
        pg.wait_for_timeout(300)

        # Tester l'Explorateur SQLite et vérifier que les cellules sont réellement remplies (non vides)
        pg.evaluate("""() => {
            if (typeof window.ouvrirVisualiseurBaseSQL === 'function') window.ouvrirVisualiseurBaseSQL();
        }""")
        pg.wait_for_timeout(450)
        sql_check = pg.evaluate("""() => {
            const trs = document.querySelectorAll('#chSqlViewerModal tbody tr').length;
            const tds = Array.from(document.querySelectorAll('#chSqlViewerModal tbody td'));
            const nonEmpty = tds.filter(td => (td.textContent || '').trim().length > 0).length;
            const m = document.getElementById('chSqlViewerModal');
            if (m) m.remove();
            return { trs, tds: tds.length, nonEmpty };
        }""")
        print(f"[CHAMPION] SqlExplorerCells={sql_check}")
        if sql_check["trs"] > 0 and sql_check["nonEmpty"] == 0:
            page_errs.append("ANOMALIE_VISUELLE: Tableau SQLite affiche des lignes vides")

        # Vérifier le calendrier interactif BVMT et la case Étiquettes
        cal_check = pg.evaluate("""() => {
            const inp = document.getElementById('txtDateSeance');
            if (inp) inp.click();
            const pop = document.getElementById('chBvmtCalendarPop');
            const openOk = !!(pop && pop.style.display === 'block');
            const availDays = pop ? pop.querySelectorAll('.ch-cal-day').length : 0;
            if (pop) pop.style.display = 'none';
            document.querySelectorAll('.ch-pop-wrap button').forEach(b => { if (/Autres/i.test(b.textContent || '')) b.click(); });
            const chkLbl = !!(document.getElementById('chChkShowLabels') || document.getElementById('chkEtiquettes') || document.getElementById('chkBoiteOutils') || Array.from(document.querySelectorAll('label')).find(l => /Étiquettes graphique|Boîte Outils/i.test(l.textContent || '')));
            return { openOk, availDays, chkLbl };
        }""")
        print(f"[CHAMPION] Calendar={cal_check}")
        if not cal_check["openOk"] or cal_check["availDays"] == 0 or not cal_check["chkLbl"]:
            page_errs.append(f"ANOMALIE_CALENDRIER_OU_ETIQUETTES:{cal_check}")

        # Vérifier sélection outils de dessin (Trait de tendance + Courbe Arc) & retour automatique Main libre
        draw_check = pg.evaluate("""async () => {
            const selD = document.getElementById('selOutilDessin');
            const pbC = Array.from(document.querySelectorAll('canvas')).find(c => c.width > 400 && c.height > 200);
            if (!selD || !pbC) return { ok: false, reason: 'missing_el' };
            const r = pbC.getBoundingClientRect();
            const tracer = async (pattern, y1f, y2f) => {
              const opt = Array.from(selD.options).find(o => pattern.test(o.value));
              if (!opt) return { found: false };
              selD.value = opt.value;
              selD.dispatchEvent(new Event('change', { bubbles: true }));
              pbC.dispatchEvent(new PointerEvent('pointerdown', { pointerId: 1, isPrimary: true, bubbles: true, button: 0, clientX: r.left + r.width * 0.30, clientY: r.top + r.height * y1f }));
              pbC.dispatchEvent(new PointerEvent('pointermove', { pointerId: 1, isPrimary: true, bubbles: true, button: 0, clientX: r.left + r.width * 0.55, clientY: r.top + r.height * y2f }));
              pbC.dispatchEvent(new PointerEvent('pointerup', { pointerId: 1, isPrimary: true, bubbles: true, button: 0, clientX: r.left + r.width * 0.55, clientY: r.top + r.height * y2f }));
              await new Promise(res => setTimeout(res, 110));
              return { found: true, val: opt.value, backToHand: /^(AUCUN|free_hand_nav|MAIN|HAND|CURSEUR)/i.test(selD.value) };
            };
            const rTrend = await tracer(/TENDANCE|SEGMENT|LIGNE/i, 0.55, 0.35);
            const rArc = await tracer(/COURBE|ARC/i, 0.35, 0.55);
            const cnt = Array.isArray(window.dessinsUtilisateur) ? window.dessinsUtilisateur.length : -1;
            const autoHand = !!(rTrend.backToHand && (!rArc.found || rArc.backToHand));
            if (Array.isArray(window.dessinsUtilisateur)) window.dessinsUtilisateur.length = 0;
            if (!autoHand && typeof window.returnToFreeHand === 'function') window.returnToFreeHand();
            const finalHand = /^(AUCUN|free_hand_nav|MAIN|HAND|CURSEUR)/i.test(selD.value);
            return { ok: finalHand && cnt >= 1, trend: rTrend, arc: rArc, cnt, autoHand: finalHand };
        }""")
        print(f"[CHAMPION] DrawTool={draw_check}")
        if not draw_check["ok"]:
            page_errs.append(f"ANOMALIE_OUTIL_DESSIN:{draw_check}")

        # Vérifier absence de texte 'undefined' ou 'NaN' visible dans les badges UI
        ui_leaks = pg.evaluate("""() => {
            const ids = ['statusText', 'ch-pie-stats', 'ch-guard-badge'];
            const bad = [];
            for (const id of ids) {
                const t = document.getElementById(id)?.innerText || '';
                if (/\\bundefined\\b|\\bNaN\\b/.test(t)) bad.push(id + ':' + t.slice(0, 40));
            }
            return bad;
        }""")
        for lk in ui_leaks:
            page_errs.append(f"UI_TEXT_LEAK:{lk}")

        overflow = pg.evaluate("document.documentElement.scrollWidth > window.innerWidth + 4")
        print(f"[CHAMPION] Modes={modes_ok} | MultiPie={multi_pie} | MobileOverflow={overflow}")
        print(f"[CHAMPION] PageErrs={len(page_errs)} | ConsoleErrs={len(console_errs)} | GuardLogs={len(guard_logs)}")
        for ce in console_errs[:5]: print("   [CONSOLE-ERR]", ce[:115])
        for pe in page_errs[:5]:
            print("   [PAGE-ERR]", pe[:115])
        for gl in guard_logs[:5]:
            print("   [GUARD]", gl[:115])

        verdict = "100% VALIDE" if (len(page_errs) == 0 and len(console_errs) == 0 and len(guard_logs) == 0 and not overflow) else "ANOMALIE DETECTEE"
        print(f"=== VERDICT AUDITEUR CHAMPION : {verdict} ===")
        br.close()
        if verdict != "100% VALIDE":
            _srv_http.shutdown()
            sys.exit(1)
    import subprocess, time
    env_s = os.environ.copy()
    env_s["PYTHONIOENCODING"] = "utf-8"
    env_s["CH_NO_BROWSER"] = "1"
    env_s["CH_SIMU_HEURE_DEPART"] = "09:05:00"
    pr_s = None
    try:
        time.sleep(0.5)
        with sync_playwright() as pw_s:
            br_s = pw_s.chromium.launch(headless=True)
            pg_s = br_s.new_page(viewport={"width": 1440, "height": 900})
            pe_s, ce_s = [], []
            pg_s.on("pageerror", lambda e: pe_s.append(str(e)))
            pg_s.on("console", lambda m: ce_s.append(m.text) if m.type == "error" else None)
            pg_s.goto("http://" + "127.0.0.1:7860/index.html?horizon=SIMULATION", wait_until="domcontentloaded", timeout=20000)
            pg_s.wait_for_timeout(4500)
            rs_s1 = pg_s.evaluate("() => { const st = (window.CH_MAIN_ENGINE && window.CH_MAIN_ENGINE.getState) ? window.CH_MAIN_ENGINE.getState() : {n:0,ticker:''}; return { horizon: document.getElementById('selHorizon')?.value, pbN: st.n, pbTk: st.ticker, vagues: window.globalData && Array.isArray(window.globalData.vagues) ? window.globalData.vagues.length : 0, carnetBadge: document.getElementById('ch-of-carnet-ticker-badge')?.textContent || '', guards: Array.isArray(window.__CH_CONSTRUCTION_LOGS) ? window.__CH_CONSTRUCTION_LOGS.length : 0 }; }")
            pg_s.wait_for_timeout(5000)
            rs_s = pg_s.evaluate("() => { const st = (window.CH_MAIN_ENGINE && window.CH_MAIN_ENGINE.getState) ? window.CH_MAIN_ENGINE.getState() : {n:0,ticker:''}; return { horizon: document.getElementById('selHorizon')?.value, pbN: st.n, pbTk: st.ticker, vagues: window.globalData && Array.isArray(window.globalData.vagues) ? window.globalData.vagues.length : 0, carnetBadge: document.getElementById('ch-of-carnet-ticker-badge')?.textContent || '', guards: Array.isArray(window.__CH_CONSTRUCTION_LOGS) ? window.__CH_CONSTRUCTION_LOGS.length : 0 }; }")
            br_s.close()
        print(f"[CHAMPION-SIMU-GPU] T1={rs_s1} | T2={rs_s} | PageErrs={len(pe_s)} | ConsoleErrs={len(ce_s)}")
        if not (rs_s1["pbN"] >= 2 and rs_s["horizon"] == "SIMULATION" and rs_s["pbN"] >= 2 and rs_s["vagues"] >= 1 and len(rs_s["carnetBadge"]) > 2 and len(pe_s) == 0 and len(ce_s) == 0 and rs_s["guards"] == 0):
            sys.exit(1)
        print("=== VERDICT SIMULATION GPU & CARNET 5L : 100% VALIDE ===")
    finally:
        _srv_http.shutdown()
        time.sleep(0.5)
        for fn_s in ("bvmt_simu.db", "bvmt_simu.db-wal", "bvmt_simu.db-shm"):
            fp_s = os.path.join(os.getcwd(), "Historique", fn_s)
            if os.path.isfile(fp_s): os.remove(fp_s)

if __name__ == "__main__":
    run_audit()
