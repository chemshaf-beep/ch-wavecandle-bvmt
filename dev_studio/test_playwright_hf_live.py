import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from playwright.sync_api import sync_playwright

import config_adresses as ca
from config_adresses import ch_gerer_erreur

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception as _ch_err:
        ch_gerer_erreur("test_playwright_hf_live.py:L15", _ch_err)


def run_hf_live_audit():
    hf_url = ca.ADRESSES.get("URL_HF_SPACE_FRONTAL_PRO", "").rstrip("/") + "/"
    assert "hafdev-ch-wavecandle-frontal" in hf_url, f"URL frontale invalide: {hf_url}"
    page_errors = []
    net_404 = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(viewport={"width": 1440, "height": 900})
        ctx.add_init_script('localStorage.setItem("ch_station_access_mode", "dev");')
        page = ctx.new_page()
        page.on("pageerror", lambda e: page_errors.append(str(e)))
        page.on("response", lambda r: net_404.append(f"{r.status}:{r.url}") if r.status >= 400 and "hf.space" in r.url else None)
        resp = page.goto(hf_url, wait_until="domcontentloaded", timeout=45000)
        http_st = resp.status if resp else 0
        page.wait_for_timeout(8000)

        target_frame = None
        print(f"[PW-HF-LIVE] HTTP={http_st} title={page.title()!r} url={page.url}")
        for _w in range(12):
            for fr in page.frames:
                try:
                    if fr.evaluate("() => !!document.getElementById('selHorizon')"):
                        target_frame = fr
                        break
                except Exception as _ch_err:
                    ch_gerer_erreur("test_playwright_hf_live.py:L43", _ch_err)
            if target_frame:
                break
            page.wait_for_timeout(3000)

        if not target_frame:
            body_txt = (page.inner_text("body") or "")[:200].replace("\n", " ")
            browser.close()
            print(f"[PW-HF-LIVE] Interface introuvable (HTTP={http_st}) body={body_txt!r} errors={page_errors}")
            sys.exit(1)

        page.wait_for_timeout(6000)
        st_last = target_frame.evaluate("""() => {
          const b = document.body ? document.body.innerText : '';
          const m = b.match(/v[23]\\.\\d+-HF/);
          const logs = Array.isArray(window.__CH_CONSTRUCTION_LOGS) ? window.__CH_CONSTRUCTION_LOGS : [];
          const crit = logs.filter(x => /GRADIO_EMPTY|FETCH_BRIDGE_ERR|NET_ERR/.test(String(x && x.msg || '')));
          return {
            ver: m ? m[0] : 'ABSENT',
            hz: document.getElementById('selHorizon')?.value,
            eng: window.__CH_ACTIVE_ENGINE,
            status: (document.getElementById('statusText')?.innerText || '').slice(0, 75),
            critLogs: crit.length,
            sampleCrit: crit.slice(0, 2).map(x => String(x.msg || '').slice(0, 110))
          };
        }""")
        print(f"[PW-HF-LIVE] AUDIT -> {st_last} | http404={net_404[:3]}")
        browser.close()

    ok = (
        (http_st == 200)
        and (len(page_errors) == 0)
        and (len(net_404) == 0)
        and (st_last.get("eng") == "prebaked")
        and str(st_last.get("ver", "")).startswith("v3.")
        and (int(st_last.get("critLogs", 1)) == 0)
    )
    print(f"[PW-HF-LIVE] page_errors={len(page_errors)} critLogs={st_last.get('critLogs')} http404={len(net_404)}")
    print(f"=== BILAN PLAYWRIGHT HF LIVE : {'SUCCES' if ok else 'ECHEC'} ===")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    run_hf_live_audit()
