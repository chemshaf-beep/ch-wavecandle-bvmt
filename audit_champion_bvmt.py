# -*- coding: utf-8 -*-
import os, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HTML_FILE = Path(__file__).resolve().parent / "CH-WaveCandle.html"

def run_champion():
    url = HTML_FILE.as_uri()
    page_errs, console_errs = [], []
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True)
        ctx = b.new_context(viewport={"width": 1440, "height": 900})
        page = ctx.new_page()
        cdp = ctx.new_cdp_session(page)
        cdp.send("Performance.enable")
        page.on("pageerror", lambda e: page_errs.append(str(e)))
        page.on("console", lambda m: console_errs.append(m.text) if m.type == "error" and "ERR_CONNECTION_REFUSED" not in m.text else None)

        t0 = time.perf_counter()
        page.goto(url, wait_until="domcontentloaded", timeout=30000)
        page.wait_for_timeout(2200)
        dt_ms = round((time.perf_counter() - t0) * 1000, 1)

        # 1. Controle initial (Ticker, Camembert, Vagues)
        init_info = page.evaluate("""() => ({
            tk: document.getElementById('selTicker')?.value || '',
            date: document.getElementById('txtDateSeance')?.value || '',
            pie: (document.getElementById('ch-pie-w-bot')?.innerText || '').trim(),
            engine: window.__CH_ACTIVE_ENGINE || '',
            vagues_count: (window.__CH_LAST_PRECALC && Array.isArray(window.__CH_LAST_PRECALC.vagues)) ? window.__CH_LAST_PRECALC.vagues.length : 0
        })""")

        # 2. Parcours des 4 modes graphiques + Multiseances
        modes_ok = page.evaluate("""() => {
            const m = document.getElementById('selModeRendu');
            const c = document.querySelector('#chart-container canvas');
            if (!m || !c) return { ok: false, tested: 0 };
            let tested = 0;
            for (const opt of Array.from(m.options)) {
                if (opt.disabled) continue;
                m.value = opt.value;
                m.dispatchEvent(new Event('change', { bubbles: true }));
                tested++;
            }
            m.value = 'VAGUES';
            m.dispatchEvent(new Event('change', { bubbles: true }));
            const hz = document.getElementById('selHorizon');
            if (hz) { hz.value = 'MULTI'; hz.dispatchEvent(new Event('change', { bubbles: true })); }
            return { ok: (c.width > 0 && c.height > 0), tested };
        }""")
        page.wait_for_timeout(1000)
        multi_pie = page.evaluate("() => (document.getElementById('ch-pie-w-bot')?.innerText || '').trim()")

        # 3. Mesure Memoire CDP & Responsive Mobile
        metrics = {m["name"]: m["value"] for m in cdp.send("Performance.getMetrics")["metrics"]}
        heap_mb = round(metrics.get("JSHeapUsedSize", 0) / (1024 * 1024), 2)
        c_logs = page.evaluate("() => (window.__CH_CONSTRUCTION_LOGS || []).filter(x => !String(x.msg).includes('SecurityError'))")

        page.set_viewport_size({"width": 390, "height": 844})
        page.wait_for_timeout(400)
        mob_overflow = page.evaluate("() => document.documentElement.scrollWidth > document.documentElement.clientWidth + 4")
        b.close()

    print(f"[CHAMPION] Boot={dt_ms}ms | Heap={heap_mb}Mo | Engine={init_info['engine']} | VaguesPrecalc={init_info['vagues_count']}")
    print(f"[CHAMPION] Init Ticker={init_info['tk']} | Date={init_info['date']} | Pie={init_info['pie']}")
    print(f"[CHAMPION] Modes={modes_ok} | MultiPie={multi_pie} | MobileOverflow={mob_overflow}")
    print(f"[CHAMPION] PageErrs={len(page_errs)} | ConsoleErrs={len(console_errs)} | GuardLogs={len(c_logs)}")
    for cl in c_logs[:5]:
        print("   [GUARD]", cl.get("msg", "")[:140])
    ok = (len(page_errs) == 0 and len(c_logs) == 0 and modes_ok["ok"] and not mob_overflow and init_info["tk"] != "ASTREE")
    print(f"=== VERDICT AUDITEUR CHAMPION : {'100% VALIDE' if ok else 'ANOMALIE DETECTEE'} ===")
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    run_champion()
