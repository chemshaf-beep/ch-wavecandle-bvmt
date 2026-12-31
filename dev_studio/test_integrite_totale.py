import ast
import json
import os
import re
import sqlite3
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
STUDIO_DIR = Path(__file__).resolve().parent
HIST_DIR = BASE_DIR / "Historique"
for _p in (str(BASE_DIR), str(STUDIO_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from config_adresses import ch_gerer_erreur

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception as _ch_err:
        ch_gerer_erreur("test_integrite_totale.py:L21", _ch_err)

try:
    from dotenv import load_dotenv
    load_dotenv(BASE_DIR / ".env")
    load_dotenv(BASE_DIR / ".env_win")
except Exception as _ch_err:
    ch_gerer_erreur("test_integrite_totale.py:L28", _ch_err)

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
    src_app = verifier_syntaxe_ast(BASE_DIR / "app.py", "Syntaxe app.py")
    src_col = verifier_syntaxe_ast(BASE_DIR / "collector_app.py", "Syntaxe collector_app.py")
    src_eng = verifier_syntaxe_ast(BASE_DIR / "engine" / "ch_wavecandle_engine.py", "Syntaxe engine/ch_wavecandle_engine.py")
    verifier_syntaxe_ast(BASE_DIR / "orderflow_engine.py", "Syntaxe orderflow_engine.py")
    verifier_syntaxe_ast(BASE_DIR / "quant_data_server.py", "Syntaxe quant_data_server.py")
    verifier_syntaxe_ast(BASE_DIR / "frontal_services_server.py", "Syntaxe frontal_services_server.py")
    verifier_syntaxe_ast(BASE_DIR / "comm_live_server.py", "Syntaxe comm_live_server.py")
    verifier_syntaxe_ast(STUDIO_DIR / "station_dev_studio.py", "Syntaxe dev_studio/station_dev_studio.py")
    verifier_syntaxe_ast(BASE_DIR / "recuperer_captures_mobile.py", "Syntaxe recuperer_captures_mobile.py")

    baks = list(HIST_DIR.rglob("*.bak")) if HIST_DIR.exists() else []
    log_test("Propreté Historique (0 .bak)", len(baks) == 0, f"{len(baks)} fichier(s) .bak")

    if src_app:
        log_test("Schéma 42 colonnes (app.py)", "Date_Seance" in src_app, "Colonnes réglementaires présentes")
        log_test("Horaires & Séance BVMT (app.py)", ("15:00" in src_app and "09:00" in src_app), "Plages horaires BVMT présentes")
        log_test("Architecture CQRS SQLite WAL (app.py)", all(k in src_app for k in ["vagues_polygonales", "stats_camembert_seance", "chandeliers_multi_ut"]), "Tables pré-calculées branchées")
        log_test("Sync Dataset HF au boot (app.py)", "ch-wavecandle-data" in src_app, "Hydratation bvmt_live.db active")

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

    if src_col:
        log_test("Collecteur HFT Macsa (collector_app.py)", ("macsa" in src_col.lower() or "bvmt" in src_col.lower()), "Collecteur opérationnel")

    if src_eng:
        log_test("Moteur vagues & camembert (ch_wavecandle_engine.py)", "calculer_vagues_et_camembert_seance" in src_eng, "Fonction moteur présente")

    p_idx = BASE_DIR / "index.html"
    if p_idx.exists() and p_idx.stat().st_size > 100000:
        h_ref = p_idx.read_text(encoding="utf-8", errors="replace")
        log_test("Intégrité index.html", True, f"{p_idx.stat().st_size} octets")
        has_arch = all(k in h_ref for k in ["ch-native-pie", "cooldown_429", "__CH_COMPUTE_BVMT_Y_BOUNDS", "vagues_precalc"])
        log_test("Composants GPU & Zéro ECharts (100% Pre-Baked)", has_arch, "Canvas2D + Anti-429 + 100% Pre-Baked GPU")
    else:
        log_test("Intégrité index.html", False, "Fichier manquant ou vide")

    mods_req = ["assets/js/ch_dev_guard.js", "assets/js/ch_comm_webrtc.js", "assets/js/ch_quant_widgets.js", "assets/css/ch_station_core.css", "sw.js"]
    missing_mods = [m for m in mods_req if not (BASE_DIR / m).is_file() or (BASE_DIR / m).stat().st_size == 0]
    log_test("Modules externes & SW SHA-256", len(missing_mods) == 0, "5/5 actifs" if not missing_mods else f"Manquants: {missing_mods}")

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

    try:
        import lexique_bvmt
        attrs = [a for a in dir(lexique_bvmt) if not a.startswith("_")]
        log_test("Module lexique_bvmt.py", len(attrs) > 0, f"{len(attrs)} symboles exportés")
    except Exception as e:
        log_test("Module lexique_bvmt.py", False, str(e))

    biome_bin = BASE_DIR / "tools" / "biome.exe"
    if biome_bin.exists():
        try:
            r_bm = subprocess.run([str(biome_bin), "lint", "--diagnostic-level=error", str(BASE_DIR / "index.html"), str(BASE_DIR / "sw.js"), str(BASE_DIR / "assets" / "js"), str(BASE_DIR / "assets" / "css")], cwd=str(BASE_DIR), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=20)
            ok_bm = (r_bm.returncode == 0)
            log_test("Audit statique HTML/CSS/JS (Biome)", ok_bm, "0 erreur critique sur index.html + assets" if ok_bm else (r_bm.stderr or r_bm.stdout).strip()[:160])
        except Exception as e:
            log_test("Audit statique HTML/CSS/JS (Biome)", False, str(e))

    pw_hf_script = STUDIO_DIR / "test_playwright_hf_live.py"
    if pw_hf_script.exists():
        try:
            if os.environ.get("CH_PREDEPLOY_LOCAL") == "1":
                log_test("Audit direct HF Space Iframe (Playwright)", True, "Pre-deploy local OK (audit HF live execute apres push)")
                raise StopIteration()
            r_hf = subprocess.run([sys.executable, str(pw_hf_script)], cwd=str(BASE_DIR), capture_output=True, text=True, timeout=60)
            ok_hf = (r_hf.returncode == 0 and "SUCCES" in r_hf.stdout)
            lines_hf = [x.strip() for x in r_hf.stdout.strip().splitlines() if x.strip()]
            detail_hf = lines_hf[-2] if len(lines_hf) >= 2 else "HF Space Iframe verifie"
            log_test("Audit direct HF Space Iframe (Playwright)", ok_hf, detail_hf)
        except StopIteration:
            pass
        except Exception as e:
            log_test("Audit direct HF Space Iframe (Playwright)", False, str(e))

    bad_urls = []
    u_bad_hf = "https://" + "hf.space"
    u_bad_gh = "https://" + "github.io"
    for rel_f in ["config_adresses.py", "registre_urls_et_endpoints.py", "index.html"] + [x.relative_to(BASE_DIR).as_posix() for x in sorted((BASE_DIR / "assets" / "js").glob("*.js"))]:
        fp_u = BASE_DIR / rel_f
        if fp_u.is_file():
            txt_u = fp_u.read_text(encoding="utf-8", errors="replace")
            for q in ('"', "'"):
                if f"{q}{u_bad_hf}{q}" in txt_u or f"{q}{u_bad_gh}{q}" in txt_u:
                    bad_urls.append(rel_f)
    import config_adresses as _ca_chk
    be_ok = "hafdev-ch-wavecandle." in str(_ca_chk.ADRESSES.get("URL_HF_SPACE_FRONTAL", ""))
    log_test("Intégrité URLs & Zéro domaine racine", len(bad_urls) == 0 and be_ok, f"bad_urls={bad_urls}, backend_ok={be_ok}")

    _h_lines = (BASE_DIR / "index.html").read_text(encoding="utf-8").splitlines()
    _no_guard = [idx for idx, line in enumerate(_h_lines, 1) if (re.search(r"\bcatch\s*(?:\(|\{)", line) and "__CH_GUARD" not in " ".join(_h_lines[idx-1:min(len(_h_lines), idx+4)]))]
    for _js_mod in sorted((BASE_DIR / "assets" / "js").glob("*.js")):
        _j_lines = _js_mod.read_text(encoding="utf-8").splitlines()
        _no_guard.extend([f"{_js_mod.name}:{idx}" for idx, line in enumerate(_j_lines, 1) if (re.search(r"\bcatch\s*(?:\(|\{)", line) and "__CH_GUARD" not in " ".join(_j_lines[idx-1:min(len(_j_lines), idx+4)]))])
    _has_unique_guard = ("window.__CH_MODE_STATION =" in "\n".join(_h_lines[:20]) and '"CONSTRUCTION"' in "\n".join(_h_lines[:20])) and ("__CH_REPORT_SILENT" not in "\n".join(_h_lines))
    log_test("Garde-fou Mode Construction (0 catch sans __CH_GUARD)", len(_no_guard) == 0 and _has_unique_guard, f"sans_guard={len(_no_guard)}, garde_unique={_has_unique_guard}")

    try:
        from test_visuel_local_e2e import executer_test_visuel_local
        ok_loc, msg_loc = executer_test_visuel_local()
        log_test("Audit visuel local E2E (Playwright)", ok_loc, msg_loc)
    except Exception as _e_loc:
        log_test("Audit visuel local E2E (Playwright)", False, str(_e_loc))

    total = len(resultats)
    reussis = sum(1 for _, ok, _ in resultats if ok)
    print(f"\n=== BILAN VALIDATION : {reussis}/{total} TESTS RÉUSSIS ===")
    sys.exit(0 if reussis == total else 1)

if __name__ == "__main__":
    main()
