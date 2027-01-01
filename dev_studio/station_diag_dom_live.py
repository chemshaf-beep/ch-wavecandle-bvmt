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
            const idsBarre = ["chUnifiedTickerBtn", "selHorizon", "selPerimetre", "selModeRendu", "btnChargerDate", "btnOuvrirIaBvmt", "btnOpenChat", "btnOpenIndicators", "btnAutresMenu"];
            const resBarre = idsBarre.map(id => {
                const el = document.getElementById(id);
                const st = el ? window.getComputedStyle(el) : null;
                return { id, ok: Boolean(el && st && st.display !== "none" && st.visibility !== "hidden" && el.getBoundingClientRect().width > 0) };
            });
            const hdrDiag = document.querySelector("#ch-grp-4-diag .ch-autres-group-hdr");
            if (hdrDiag) hdrDiag.click();
            const idsDiag = ["menuItemJournalStation", "menuItemSpyStation", "menuItemGuardBoom", "menuItemAuditRapport", "ch-btn-dev-chrono-hud"];
            const resDiag = idsDiag.map(id => {
                const el = document.getElementById(id);
                const st = el ? window.getComputedStyle(el) : null;
                return { id, ok: Boolean(el && st && st.display !== "none" && st.visibility !== "hidden" && el.getBoundingClientRect().width > 0) };
            });
            const btnJ = document.getElementById("menuItemJournalStation");
            const jl0 = document.getElementById("bootLog");
            const vis0 = Boolean(jl0 && window.getComputedStyle(jl0).display !== "none");
            if (btnJ) btnJ.click();
            const jl1 = document.getElementById("bootLog");
            const vis1 = Boolean(jl1 && window.getComputedStyle(jl1).display !== "none");
            const journalFonctionnel = Boolean(btnJ && jl1 && (vis1 !== vis0 || vis1 === true));
            const seen = new Set(), dups = [];
            document.querySelectorAll("[id]").forEach(n => {
                if (!n.id) return;
                if (seen.has(n.id)) dups.push(n.id);
                seen.add(n.id);
            });
            return { items: [...resBarre, ...resDiag], journalFonctionnel, dups };
        }""")
        manquants = [x["id"] for x in barre_ctrl["items"] if not x["ok"]]
        print(f"  * Verrou DOM Reel ({len(barre_ctrl['items'])} controles) : OK={len(barre_ctrl['items']) - len(manquants)} | Manquants={manquants} | JournalClic={barre_ctrl['journalFonctionnel']} | DoublonsDOM={barre_ctrl['dups']}")
        assert not manquants, f"STOP ANTI-REGRESSION : Controles masques ou absents dans le DOM rendu : {manquants}"
        assert barre_ctrl["journalFonctionnel"], "STOP ANTI-REGRESSION : Le bouton menuItemJournalStation n'ouvre pas #bootLog"
        assert not barre_ctrl["dups"], f"STOP ANTI-REGRESSION : Doublons d'ID dans le DOM rendu : {barre_ctrl['dups']}"
        b.close()

if __name__ == "__main__":
    diag_live()
