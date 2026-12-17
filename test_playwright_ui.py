import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

BASE_DIR = Path(__file__).resolve().parent
HTML_FILE = BASE_DIR / "CH-WaveCandle.html"

def run_ui_audit():
    page_errors = []
    console_errors = []
    url = HTML_FILE.as_uri()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1440, "height": 900})
        page = context.new_page()
        page.on("pageerror", lambda err: page_errors.append(str(err)))
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)

        page.goto(url, wait_until="domcontentloaded", timeout=30000)
        page.wait_for_timeout(2500)

        ver = page.evaluate("""() => {
            const b = document.body ? document.body.innerText : '';
            const m = b.match(/v[23]\\.\\d+-HF/);
            return m ? m[0] : 'INCONNUE';
        }""")
        pie_ok = page.evaluate("""() => {
            const c = document.querySelector('#ch-pie-w-canvas canvas.ch-native-pie');
            return !!(c && c.width > 0 && c.height > 0);
        }""")
        dup_dom_ids = page.evaluate("""() => {
            const seen = new Set(), dups = [];
            document.querySelectorAll('[id]').forEach(el => {
                if (seen.has(el.id)) dups.push(el.id);
                else seen.add(el.id);
            });
            return Array.from(new Set(dups));
        }""")

        # Bascule Multiseances -> Standard ECharts & Pre-Baked GPU
        page.evaluate("""() => {
            const hz = document.getElementById('selHorizon');
            if (hz) { hz.value = 'MULTI'; if (typeof hz.onchange === 'function') hz.onchange({target: hz}); }
        }""")
        page.wait_for_timeout(1200)
        has_nan = page.evaluate("""() => {
            const txt = document.getElementById('chart-container')?.innerText || '';
            return txt.includes('NaN');
        }""")

        browser.close()

    print(f"[PW-UI] Version detectee    : {ver}")
    print(f"[PW-UI] Camembert Canvas2D  : {'OK' if pie_ok else 'VIDE'}")
    print(f"[PW-UI] IDs DOM dupliques   : {len(dup_dom_ids)} -> {dup_dom_ids}")
    print(f"[PW-UI] Presence NaN chart  : {has_nan}")
    print(f"[PW-UI] Erreurs JS page     : {len(page_errors)}")
    for e in page_errors[:5]:
        print(f"   -> {e[:180]}")

    ok = (len(page_errors) == 0) and pie_ok and (not has_nan)
    print(f"\n=== BILAN PLAYWRIGHT HEADLESS : {'SUCCES' if ok else 'ECHEC'} ===")
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    run_ui_audit()
