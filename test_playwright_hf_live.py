import sys
from playwright.sync_api import sync_playwright

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

def run_hf_live_audit():
    hf_url = "https://" + "hafdev-ch-wavecandle" + ".hf.space/"
    page_errors = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(viewport={"width": 1440, "height": 900})
        page = ctx.new_page()
        page.on("pageerror", lambda e: page_errors.append(str(e)))
        resp = page.goto(hf_url, wait_until="domcontentloaded", timeout=45000)
        http_st = resp.status if resp else 0
        page.wait_for_timeout(6000)

        target_frame = None
        for fr in page.frames:
            try:
                if fr.evaluate("() => !!document.getElementById('selHorizon')"):
                    target_frame = fr
                    break
            except Exception:
                pass

        if not target_frame:
            browser.close()
            print("[PW-HF-LIVE] Iframe Gradio introuvable")
            sys.exit(1)

        st_last = {}
        for sec in (6, 12, 18, 24):
            if sec > 6:
                page.wait_for_timeout(6000)
            st_last = target_frame.evaluate("""() => {
              const b = document.body ? document.body.innerText : '';
              const m = b.match(/v[23]\\.\\d+-HF/);
              const opt = (typeof chart !== 'undefined' && chart) ? chart.getOption() : null;
              return {
                ver: m ? m[0] : 'ABSENT',
                hz: document.getElementById('selHorizon')?.value,
                eng: window.__CH_ACTIVE_ENGINE,
                status: (document.getElementById('statusText')?.innerText || '').slice(0, 75),
                seriesCount: opt && Array.isArray(opt.series) ? opt.series.length : -1,
                data0Count: opt && Array.isArray(opt.series) && opt.series[0] && Array.isArray(opt.series[0].data) ? opt.series[0].data.length : -1
              };
            }""")
            print(f"[PW-HF-LIVE] T={sec:2d}s -> {st_last}")
            if st_last.get("seriesCount", 0) > 0 and st_last.get("data0Count", 0) > 0:
                break

        browser.close()

    ok = (http_st == 200) and (len(page_errors) == 0) and (st_last.get("seriesCount", 0) > 0) and (st_last.get("data0Count", 0) > 0)
    print(f"[PW-HF-LIVE] page_errors={len(page_errors)}")
    print(f"=== BILAN PLAYWRIGHT HF LIVE : {'SUCCES' if ok else 'ECHEC'} ===")
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    run_hf_live_audit()
