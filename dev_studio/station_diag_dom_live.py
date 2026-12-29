import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from playwright.sync_api import sync_playwright


def diag_live():
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True)
        pg = b.new_page(viewport={"width": 1366, "height": 768})
        pg.goto("file:///C:/Bourse/Station_CH_Wavecandle/index.html", wait_until="domcontentloaded")
        pg.wait_for_timeout(2000)
        res = pg.evaluate("""async () => {
            const btnAut = Array.from(document.querySelectorAll("button")).find(b => /Autres/i.test(b.textContent || ""));
            if (btnAut) btnAut.click();
            const menu = document.querySelector(".ch-autres-flyout-root");
            let mutCount = 0;
            const mutAuthors = new Set();
            if (menu) {
                const mo = new MutationObserver((muts) => {
                    mutCount += muts.length;
                    for (const m of muts) {
                        for (const n of m.addedNodes) {
                            const lbl = (n.id || (n.textContent || "").trim().slice(0, 32));
                            if (lbl) mutAuthors.add(lbl);
                        }
                    }
                });
                mo.observe(menu, { childList: true, subtree: true });
                await new Promise(r => setTimeout(r, 1500));
                mo.disconnect();
            }
            const cards = menu ? Array.from(menu.querySelectorAll(".ch-autres-group-card")).map(c => ({
                id: c.id,
                titre: c.querySelector(".ch-grp-title-txt")?.textContent || "",
                w: Math.round(c.getBoundingClientRect().width),
                h: Math.round(c.getBoundingClientRect().height)
            })) : [];
            return {
                menuWidth: menu ? Math.round(menu.getBoundingClientRect().width) : 0,
                mutations1500ms: mutCount,
                mutAuthors: Array.from(mutAuthors).slice(0, 5),
                cards,
                scaleStd: window.__CH_GAUGE_STD_SCALE || 1,
                scaleRad: window.__CH_GAUGE_RAD_SCALE || 1,
                scalePie: window.__CH_PIE_SCALE || 1
            };
        }""")
        print("=== DIAG DOM & STABILITÉ LIVE (PLAYWRIGHT) ===")
        print(f"  * Menu Autres largeur={res['menuWidth']}px | MutationsDOM(1.5s)={res['mutations1500ms']} | Mutants={res['mutAuthors']}")
        print(f"  * Échelles actives : Pie={res['scalePie']} | Standard={res['scaleStd']} | Radar={res['scaleRad']}")
        for c in res["cards"]:
            print(f"    - {c['id']:<20} : {c['titre']} ({c['w']}x{c['h']}px)")
        barre_ctrl = pg.evaluate("""() => {
            const ids = ["selTicker", "selHorizon", "selCadenceLive", "btnOuvrirIaBvmt"];
            return ids.map(id => {
                const el = document.getElementById(id);
                const st = el ? window.getComputedStyle(el) : null;
                return { id, ok: Boolean(el && st && st.display !== "none" && st.visibility !== "hidden" && el.getBoundingClientRect().width > 0) };
            });
        }""")
        manquants = [x["id"] for x in barre_ctrl if not x["ok"]]
        print(f"  * Verrou Barre Outils : {[x['id'] for x in barre_ctrl if x['ok']]} | Manquants={manquants}")
        assert not manquants, f"STOP ANTI-REGRESSION : Controles masques ou absents dans la barre : {manquants}"
        b.close()

if __name__ == "__main__":
    diag_live()
