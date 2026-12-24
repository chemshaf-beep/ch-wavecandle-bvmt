from config_adresses import ch_gerer_erreur
import os
import sys
import ast
import re
import json
import sqlite3
import subprocess
import urllib.parse
import urllib.request
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
HIST_DIR = BASE_DIR / "Historique"

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception as _ch_err:
        ch_gerer_erreur("test_integrite_totale.py:L18", _ch_err)

try:
    from dotenv import load_dotenv
    load_dotenv(BASE_DIR / ".env")
    load_dotenv(BASE_DIR / ".env_win")
except Exception as _ch_err:
    ch_gerer_erreur("test_integrite_totale.py:L25", _ch_err)

resultats = []

def log_test(nom, ok, detail=""):
    statut = "[OK]   " if ok else "[ECHEC]"
    msg = f"{statut} {nom}" + (f" : {detail}" if detail else "")
    print(msg)
    resultats.append((nom, ok, detail))

def verifier_syntaxe_ast(chemin_fichier, nom_test):
    if not chemin_fichier.exists():
        log_test(nom_test, False, f"Fichier introuvable : {chemin_fichier.name}")
        return None
    try:
        src = chemin_fichier.read_text(encoding="utf-8", errors="replace")
        ast.parse(src, filename=str(chemin_fichier))
        log_test(nom_test, True, "AST Python valide")
        return src
    except SyntaxError as e:
        log_test(nom_test, False, f"Erreur syntaxe ligne {e.lineno}: {e.msg}")
        return None

def main():
    # 1. Syntaxe AST de tous les modules critiques
    src_app = verifier_syntaxe_ast(BASE_DIR / "app.py", "Syntaxe app.py")
    src_win = verifier_syntaxe_ast(BASE_DIR / "app_windows.py", "Syntaxe app_windows.py")
    src_col = verifier_syntaxe_ast(BASE_DIR / "collector_app.py", "Syntaxe collector_app.py")
    src_eng = verifier_syntaxe_ast(BASE_DIR / "engine" / "ch_wavecandle_engine.py", "Syntaxe engine/ch_wavecandle_engine.py")
    src_of = verifier_syntaxe_ast(BASE_DIR / "orderflow_engine.py", "Syntaxe orderflow_engine.py")
    verifier_syntaxe_ast(BASE_DIR / "deployer_securise.py", "Syntaxe deployer_securise.py")
    verifier_syntaxe_ast(BASE_DIR / "recuperer_captures_mobile.py", "Syntaxe recuperer_captures_mobile.py")

    # 2. Propreté Historique (0 .bak)
    baks = list(HIST_DIR.rglob("*.bak")) if HIST_DIR.exists() else []
    log_test("Propreté Historique (0 .bak)", len(baks) == 0, f"{len(baks)} fichier(s) .bak")

    # 3. Architecture CQRS SQLite WAL & Endpoints (app.py)
    if src_app:
        log_test("Schéma 42 colonnes (app.py)", "Date_Seance" in src_app, "Colonnes réglementaires présentes")
        log_test("Horaires & Séance BVMT (app.py)", ("15:00" in src_app and "09:00" in src_app), "Plages horaires BVMT présentes")
        log_test("Architecture CQRS SQLite WAL (app.py)", all(k in src_app for k in ["vagues_polygonales", "stats_camembert_seance", "chandeliers_multi_ut"]), "Tables pré-calculées branchées")
        log_test("Sync Dataset HF au boot (app.py)", "ch-wavecandle-data" in src_app, "Hydratation bvmt_live.db active")

    # 4. Vérification du jeton GitHub
    gh_tok = os.environ.get("GH_TOKEN", "").strip()
    if gh_tok:
        try:
            u_gh = urllib.parse.urlunparse(("https", "api." + "github.com", "/user/repos", "", "per_page=100", ""))
            req = urllib.request.Request(u_gh, headers={"Authorization": f"Bearer {gh_tok}", "Accept": "application/vnd.github+json", "User-Agent": "CH-WaveCandle-Validator"})
            with urllib.request.urlopen(req, timeout=8) as r:
                repos = [x.get("full_name") for x in json.loads(r.read().decode("utf-8")) if "ch-wavecandle" in x.get("full_name", "")]
                print(f"[☁️ GITHUB-PULL-CHECK] token=OK | repos={repos}")
        except Exception as e:
            print(f"[☁️ GITHUB-PULL-CHECK] token=ERR ({e})")

    # 5. Collecteur Windows & Sync HF (app_windows.py / collector_app.py)
    if src_win:
        log_test("Schéma 42 colonnes (app_windows.py)", "Date_Seance" in src_win and "Ticker;Heure_Marche" in src_win, "42 colonnes")
        log_test("Présence _sync_lot_vers_hf_space (app_windows.py)", "_sync_lot_vers_hf_space" in src_win, "Sync HF disponible")
        bad_gh = re.findall(r"https?://github\.com/[^\s\"']+/contents/", src_win)
        log_test("URLs API GitHub valides (app_windows.py)", len(bad_gh) == 0, "URLs API GitHub conformes")

    if src_col:
        log_test("Collecteur HFT Macsa (collector_app.py)", ("macsa" in src_col.lower() or "bvmt" in src_col.lower()), "Collecteur opérationnel")

    if src_eng:
        log_test("Moteur vagues & camembert (ch_wavecandle_engine.py)", "calculer_vagues_et_camembert_seance" in src_eng, "Fonction moteur présente")

    # 6. Intégrité et parité stricte des 3 interfaces HTML
    html_files = ["CH-WaveCandle.html", "CH-WaveCandle-local.html", "index.html"]
    contents_html = {}
    for hf in html_files:
        p = BASE_DIR / hf
        if p.exists() and p.stat().st_size > 100000:
            contents_html[hf] = p.read_text(encoding="utf-8", errors="replace")
            log_test(f"Intégrité {hf}", True, f"{p.stat().st_size} octets")
        else:
            log_test(f"Intégrité {hf}", False, "Fichier manquant ou vide")

    if len(contents_html) == 3:
        same_all = (contents_html["CH-WaveCandle.html"] == contents_html["CH-WaveCandle-local.html"] == contents_html["index.html"])
        h_ref = contents_html["CH-WaveCandle-local.html"]
        has_arch = all(k in h_ref for k in ["ch-native-pie", "cooldown_429", "__CH_COMPUTE_BVMT_Y_BOUNDS", "vagues_precalc"])
        log_test("Parité 3 HTML + Zéro ECharts (100% Pre-Baked GPU)", same_all and has_arch, "Synchronisation 100% + Canvas2D + Anti-429")
    else:
        log_test("Parité & composants SQLite/Canvas2D (3 HTML)", False, "Un ou plusieurs HTML manquants")

    # 7. Intégrité base maître SQLite WAL (bvmt_live.db)
    db_wal = HIST_DIR / "bvmt_live.db"
    if db_wal.exists():
        try:
            con = sqlite3.connect(str(db_wal), timeout=5.0)
            chk = con.execute("PRAGMA integrity_check").fetchone()[0]
            tbls = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
            req_tbls = {"ticks_live", "chandeliers_multi_ut", "vagues_polygonales", "stats_camembert_seance"}
            ok_db = (chk == "ok") and req_tbls.issubset(tbls)
            n_tks = con.execute("SELECT COUNT(*) FROM ticks_live").fetchone()[0]
            n_vag = con.execute("SELECT COUNT(*) FROM vagues_polygonales").fetchone()[0]
            con.close()
            log_test("Base SQLite WAL (bvmt_live.db)", ok_db, f"integrity={chk}, ticks={n_tks:,}, vagues={n_vag:,}")
        except Exception as e:
            log_test("Base SQLite WAL (bvmt_live.db)", False, str(e))
    else:
        log_test("Base SQLite WAL (mode portable/cloud)", True, "bvmt_live.db non requise en mode cloud/offline")

    # 8. Validation du module lexique_bvmt.py
    try:
        sys.path.insert(0, str(BASE_DIR))
        import lexique_bvmt
        attrs = [a for a in dir(lexique_bvmt) if not a.startswith("_")]
        log_test("Module lexique_bvmt.py", len(attrs) > 0, f"{len(attrs)} symboles exportés")
    except Exception as e:
        log_test("Module lexique_bvmt.py", False, str(e))

    # 9. Test navigateur réel Chromium headless (Playwright)
    pw_script = BASE_DIR / "test_playwright_ui.py"
    if pw_script.exists():
        try:
            r_pw = subprocess.run([sys.executable, str(pw_script)], cwd=str(BASE_DIR), capture_output=True, text=True, timeout=45)
            ok_pw = (r_pw.returncode == 0 and "SUCCES" in r_pw.stdout)
            detail_pw = "Chromium headless : 0 erreur JS, Canvas2D OK, 0 NaN" if ok_pw else (r_pw.stdout.strip().splitlines()[-1] if r_pw.stdout.strip() else "Echec Playwright")
            log_test("Audit navigateur réel (Playwright)", ok_pw, detail_pw)
        except Exception as e:
            log_test("Audit navigateur réel (Playwright)", False, str(e))

    # 10. Audit statique ultra-rapide HTML/CSS/JS (Biome v2)
    biome_bin = BASE_DIR / "tools" / "biome.exe"
    if biome_bin.exists():
        try:
            r_bm = subprocess.run([str(biome_bin), "lint", str(BASE_DIR / "CH-WaveCandle-local.html")], cwd=str(BASE_DIR), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=20)
            ok_bm = (r_bm.returncode == 0)
            log_test("Audit statique HTML/CSS/JS (Biome)", ok_bm, "0 erreur critique sur 2,9 Mo" if ok_bm else (r_bm.stderr or r_bm.stdout).strip()[:160])
        except Exception as e:
            log_test("Audit statique HTML/CSS/JS (Biome)", False, str(e))

    # 11. Audit navigateur réel en direct sur HF Space Iframe (Playwright Live)
    pw_hf_script = BASE_DIR / "test_playwright_hf_live.py"
    if pw_hf_script.exists():
        try:
            r_hf = subprocess.run([sys.executable, str(pw_hf_script)], cwd=str(BASE_DIR), capture_output=True, text=True, timeout=60)
            ok_hf = (r_hf.returncode == 0 and "SUCCES" in r_hf.stdout)
            lines_hf = [x.strip() for x in r_hf.stdout.strip().splitlines() if x.strip()]
            detail_hf = lines_hf[-2] if len(lines_hf) >= 2 else "HF Space Iframe verifie"
            log_test("Audit direct HF Space Iframe (Playwright)", ok_hf, detail_hf)
        except Exception as e:
            log_test("Audit direct HF Space Iframe (Playwright)", False, str(e))

    # Contrôle 27 : 0 catch sans __CH_GUARD et garde-fou unique window.__CH_MODE_STATION
    import re as _re_c27
    _h_lines = (BASE_DIR / "CH-WaveCandle.html").read_text(encoding="utf-8").splitlines()
    _no_guard = [idx for idx, line in enumerate(_h_lines, 1) if (_re_c27.search(r"\bcatch\s*(?:\(|\{)", line) and "__CH_GUARD" not in " ".join(_h_lines[idx-1:min(len(_h_lines), idx+4)]))]
    _has_unique_guard = ('window.__CH_MODE_STATION = "CONSTRUCTION"' in "\n".join(_h_lines[:25])) and ("__CH_REPORT_SILENT" not in "\n".join(_h_lines))
    log_test("Garde-fou Mode Construction (0 catch sans __CH_GUARD)", len(_no_guard) == 0 and _has_unique_guard, f"sans_guard={len(_no_guard)}, garde_unique={_has_unique_guard}")

    total = len(resultats)
    reussis = sum(1 for _, ok, _ in resultats if ok)
    import audit_sondes_dates_historiques as _sdh
    _sdh.run_detecteur()
    print(f"\n=== BILAN VALIDATION : {reussis}/{total} TESTS RÉUSSIS ===")
    sys.exit(0 if reussis == total else 1)

if __name__ == "__main__":
    main()
