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
        page.wait_for_timeout(5500)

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

        st1 = target_frame.evaluate("""() => {
          const b = document.body ? document.body.innerText : '';
          const m = b.match(/v[23]\\.\\d+-HF/);
          const opt = (typeof chart !== 'undefined' && chart) ? chart.getOption() : null;
          return {
            ver: m ? m[0] : 'ABSENT',
            hz: document.getElementById('selHorizon')?.value,
            eng: window.__CH_ACTIVE_ENGINE,
            seriesCount: opt && Array.isArray(opt.series) ? opt.series.length : -1,
            data0Count: opt && Array.isArray(opt.series) && opt.series[0] && Array.isArray(opt.series[0].data) ? opt.series[0].data.length : -1
          };
        }""")
        print(f"[PW-HF-LIVE] Boot T=5.5s -> {st1}")

        target_frame.evaluate("""() => {
          const hz = document.getElementById('selHorizon');
          if (hz && hz.value !== 'MULTI') {
            hz.value = 'MULTI';
            if (typeof hz.onchange === 'function') hz.onchange({target: hz});
          }
        }""")
        page.wait_for_timeout(3500)

        st2 = target_frame.evaluate("""() => {
          const opt = (typeof chart !== 'undefined' && chart) ? chart.getOption() : null;
          return {
            hz: document.getElementById('selHorizon')?.value,
            eng: window.__CH_ACTIVE_ENGINE,
            seriesCount: opt && Array.isArray(opt.series) ? opt.series.length : -1,
            data0Count: opt && Array.isArray(opt.series) && opt.series[0] && Array.isArray(opt.series[0].data) ? opt.series[0].data.length : -1
          };
        }""")
        print(f"[PW-HF-LIVE] Multi T=9.0s -> {st2} | page_errors={len(page_errors)}")
        browser.close()

    ok = (http_st == 200) and (len(page_errors) == 0) and (st2["seriesCount"] > 0) and (st2["data0Count"] > 0)
    print(f"=== BILAN PLAYWRIGHT HF LIVE : {'SUCCES' if ok else 'ECHEC'} ===")
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    run_hf_live_audit()
