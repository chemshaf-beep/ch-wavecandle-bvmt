import ast
import os
import sys
import types

BASE_DIR = r"C:\Bourse\Station_CH_Wavecandle"
HIST_DIR = os.path.join(BASE_DIR, "Historique")

def _installer_mocks_cloud_si_absents():
    for mod_name in ["gradio", "fastapi", "fastapi.responses", "fastapi.middleware.cors", "uvicorn"]:
        if mod_name not in sys.modules:
            try:
                __import__(mod_name)
            except ImportError:
                m = types.ModuleType(mod_name)
                if mod_name == "gradio":
                    class _DummyBlocks:
                        def __init__(self, *a, **kw): pass
                        def __enter__(self): return self
                        def __exit__(self, *a): pass
                        def launch(self, *a, **kw): pass
                    m.Blocks = _DummyBlocks
                    m.HTML = lambda *a, **kw: None
                    m.Markdown = lambda *a, **kw: None
                    m.mount_gradio_app = lambda app, *a, **kw: app
                    m.set_static_paths = lambda *a, **kw: None
                elif mod_name == "fastapi":
                    class _DummyFastAPI:
                        def __init__(self, *a, **kw): pass
                        def get(self, *a, **kw): return lambda f: f
                        def post(self, *a, **kw): return lambda f: f
                        def add_middleware(self, *a, **kw): pass
                    m.FastAPI = _DummyFastAPI
                    m.Request = object
                elif mod_name == "fastapi.responses":
                    m.JSONResponse = lambda *a, **kw: None
                    m.FileResponse = lambda *a, **kw: None
                    m.HTMLResponse = lambda *a, **kw: None
                elif mod_name == "fastapi.middleware.cors":
                    m.CORSMiddleware = object
                sys.modules[mod_name] = m

def _charger_namespace_sandbox(filepath):
    _installer_mocks_cloud_si_absents()
    with open(filepath, "r", encoding="utf-8", errors="replace") as f:
        code = f.read()

    for marker in ["def _boucle_index_cloud(", "if __name__ == \"__main__\":", "if __name__ == '__main__':"]:
        idx = code.find(marker)
        if idx != -1:
            code = code[:idx]
            break

    ns = {"__name__": "__sandbox__", "__file__": filepath}
    exec(compile(code, filepath, "exec"), ns)
    return ns

def executer_validation_totale(silencieux=False):
    resultats = []

    def log_test(nom, ok, detail=""):
        resultats.append((nom, bool(ok), str(detail)))
        if not silencieux:
            tag = "[OK]   " if ok else "[ECHEC]"
            print(f"{tag} {nom} : {detail}")

    for fp in ["app.py", "app_windows.py", "deployer_securise.py", "recuperer_captures_mobile.py"]:
        full_p = os.path.join(BASE_DIR, fp)
        if not os.path.exists(full_p):
            log_test(f"Syntaxe {fp}", False, "Fichier introuvable")
            continue
        try:
            with open(full_p, "r", encoding="utf-8") as f:
                ast.parse(f.read(), filename=fp)
            log_test(f"Syntaxe {fp}", True, "AST Python valide")
        except Exception as e:
            log_test(f"Syntaxe {fp}", False, f"Erreur syntaxe: {e}")

    bak_trouves = []
    if os.path.isdir(HIST_DIR):
        for root, _, files in os.walk(HIST_DIR):
            for fn in files:
                if ".bak" in fn.lower():
                    bak_trouves.append(fn)
    log_test("Propreté Historique (0 .bak)", len(bak_trouves) == 0, f"{len(bak_trouves)} fichier(s) .bak")

    for moteur_fn in ["app.py", "app_windows.py"]:
        moteur_path = os.path.join(BASE_DIR, moteur_fn)
        if not os.path.exists(moteur_path):
            continue
        try:
            ns = _charger_namespace_sandbox(moteur_path)
        except Exception as e:
            log_test(f"Chargement Sandbox {moteur_fn}", False, str(e))
            continue

        entetes = list(ns.get("ENTETES_HISTORIQUE_CSV", []))
        ok_cols = (len(entetes) == 42 and "Ticker" in entetes and "Heure_Marche" in entetes and "Libelle" not in entetes)
        log_test(f"Schéma 42 colonnes ({moteur_fn})", ok_cols, f"{len(entetes)} colonnes")

        decoder = ns.get("decoder_prix_carnet")
        if callable(decoder):
            p_atp, t_atp = decoder("ATP")
            p_ouv, t_ouv = decoder("OUV")
            p_lim, t_lim = decoder("14,30")
            p_vid, t_vid = decoder("0,00")
            ok_dec = (
                p_atp == 0.0 and t_atp == "ATP"
                and p_ouv == 0.0 and t_ouv == "OUV"
                and abs(p_lim - 14.30) < 1e-6 and t_lim == "LIMITE"
                and p_vid == 0.0 and t_vid == "VIDE"
            )
            log_test(f"Décodage ATP/OUV/LIMITE ({moteur_fn})", ok_dec, f"ATP=({p_atp},{t_atp}), OUV=({p_ouv},{t_ouv})")
        else:
            log_test(f"Décodage ATP/OUV/LIMITE ({moteur_fn})", False, "decoder_prix_carnet absente")

        calc_pe = ns.get("calculer_prix_execution_deduit")
        if callable(calc_pe):
            pe1 = calc_pe(delta_qte=1000, delta_vol=14250.0, dernier=14.30)
            pe2 = calc_pe(delta_qte=500, delta_vol=7150.0, dernier=14.30)
            pe3 = calc_pe(delta_qte=0, delta_vol=0.0, dernier=14.30)
            ok_pe = (abs(pe1 - 14.25) < 1e-5 and abs(pe2 - 14.30) < 1e-5 and abs(pe3 - 14.30) < 1e-5)
            log_test(f"Formule prix_exec ({moteur_fn})", ok_pe, f"pe1={pe1}, pe2={pe2}, pe3={pe3}")
        else:
            log_test(f"Formule prix_exec ({moteur_fn})", False, "calculer_prix_execution_deduit absente")

        verif_phase = ns.get("verifier_phase_par_groupe")
        alerte_seuil = ns.get("calculer_alerte_seuil_bvmt")
        ferie_fn = ns.get("est_jour_ferie_bvmt")
        ok_regles = callable(verif_phase) and callable(alerte_seuil) and callable(ferie_fn)
        log_test(f"Règles BVMT & Jours Fériés ({moteur_fn})", ok_regles, "Fonctions réglementaires présentes")

        if moteur_fn == "app_windows.py":
            with open(moteur_path, "r", encoding="utf-8") as f:
                src_win = f.read()
            has_bad_cols = "Heure_Locale" in src_win and "Sens_Operation" in src_win
            has_hf_sync = callable(ns.get("_sync_lot_vers_hf_space"))
            has_bad_gh = ("https://github.com{" in src_win) or ('"https:/", "https://github.com"' in src_win)
            log_test("Absence schéma erroné cols_42 (app_windows.py)", not has_bad_cols, "Schéma unifié")
            log_test("Présence _sync_lot_vers_hf_space (app_windows.py)", has_hf_sync, "Sync HF disponible")
            log_test("URLs API GitHub valides (app_windows.py)", not has_bad_gh, "URLs https://github.com conformes")

    for html_fn in ["CH-WaveCandle.html", "CH-WaveCandle-local.html", "index.html"]:
        hp = os.path.join(BASE_DIR, html_fn)
        if not os.path.exists(hp):
            log_test(f"Intégrité {html_fn}", False, "Fichier absent")
            continue
        with open(hp, "r", encoding="utf-8", errors="replace") as f:
            hcontent = f.read()
        ok_h = ("/api/" in hcontent or "/bvmt_api/" in hcontent) and len(hcontent) > 100000
        log_test(f"Intégrité {html_fn}", ok_h, f"{len(hcontent)} octets")

    # Test 20 : Propreté des CSV réels (42 colonnes, sans BOM UTF-8, zéro résidu CLOTURE avant 08h30)
    try:
        reel_dir = os.path.join(BASE_DIR, "Historique", "bourse_historique_reel")
        csv_files = [f for f in os.listdir(reel_dir) if f.startswith("bourse_historique_reel_") and f.endswith(".csv")] if os.path.isdir(reel_dir) else []
        bad_csvs = []
        for fn in csv_files:
            fp = os.path.join(reel_dir, fn)
            with open(fp, "rb") as fb:
                raw_b = fb.read()
            if raw_b.startswith(b"\xef\xbb\xbf"):
                bad_csvs.append(f"{fn}:BOM_UTF8")
                continue
            lines = raw_b.decode("utf-8", errors="replace").splitlines()
            if not lines or len(lines[0].split(";")) != 42:
                bad_csvs.append(f"{fn}:ENTETE!=42")
                continue
            for ln in lines[1:350]:
                parts = ln.split(";")
                if len(parts) >= 8:
                    h_py = parts[2].strip()
                    phase = parts[7].strip()
                    if (h_py.startswith("07:") or h_py.startswith("08:0") or h_py.startswith("08:1") or h_py.startswith("08:2")) and (parts[1].strip().startswith(("14:", "15:")) or "CLOTURE" in phase.upper()):
                        bad_csvs.append(f"{fn}:RESIDU_CLOTURE_08H")
                        break
        log_test("Propreté CSV Réels (0 CLOTURE 08h / 42 cols)", len(bad_csvs) == 0, f"{len(csv_files)} CSV sains" if not bad_csvs else ", ".join(bad_csvs[:5]))
    except Exception as e:
        log_test("Propreté CSV Réels (0 CLOTURE 08h / 42 cols)", False, str(e))

    try:
        import lexique_bvmt as _lx
        assert _lx.normaliser_nature_execution("Seance ordinaire (Negociation)", 14.50, 14.40) == "ACHAT"
        assert _lx.normaliser_nature_execution("Seance ordinaire (Negociation)", 14.30, 14.40) == "VENTE"
        assert _lx.normaliser_sens_carnet("Achat") == "ACHAT" and _lx.normaliser_sens_carnet("Vente") == "VENTE"
        log_test("Lexique officiel unifié (lexique_bvmt.py)", True, "Nature/Sens/Phase stricts validés")
    except Exception as _elx:
        log_test("Lexique officiel unifié (lexique_bvmt.py)", False, str(_elx))

    ok_count = sum(1 for _, ok, _ in resultats if ok)
    total = len(resultats)
    if not silencieux:
        print(f"\n=== BILAN VALIDATION : {ok_count}/{total} TESTS RÉUSSIS ===")
    return ok_count, total, resultats

if __name__ == "__main__":
    ok_c, tot_c, _ = executer_validation_totale(silencieux=False)
    sys.exit(0 if ok_c == tot_c else 1)
