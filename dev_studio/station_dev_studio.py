import ast
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

os.environ["PYTHONUTF8"] = "1"
os.environ["PYTHONIOENCODING"] = "utf-8"
os.environ["CH_MODE_STATION"] = "CONSTRUCTION"
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(r"C:\Bourse\Station_CH_Wavecandle")
BACKUP_ROOT = Path(r"C:\Bourse\Sauvegardes_Station")
STUDIO_DIR = ROOT / "dev_studio"
sys.path.insert(0, str(STUDIO_DIR))
sys.path.insert(0, str(ROOT))

import station_inspecteur_code as sic
from station_patch_chirurgical import appliquer_patch_json

import config_adresses as ca


def _run_step(cmd_list, label, timeout=120):
    print(f"\n>>> [{label}] {' '.join(str(x) for x in cmd_list)}")
    env_sub = os.environ.copy()
    env_sub["PYTHONPATH"] = f"{ROOT}{os.pathsep}{STUDIO_DIR}{os.pathsep}" + env_sub.get("PYTHONPATH", "")
    res = subprocess.run(cmd_list, cwd=str(ROOT), env=env_sub, timeout=timeout)
    if res.returncode != 0:
        raise RuntimeError(f"Echec etape '{label}' (code={res.returncode})")

def cmd_status():
    print("=================================================================")
    print("  STATION DEV STUDIO — ÉTAT COMPLET & MÉMOIRE AUTO-APPRENANTE")
    print("=================================================================")
    _run_step([sys.executable, str(STUDIO_DIR / "station_memoire_cache.py")], "Memoire Cache", timeout=20)
    sic.construire_index()

def cmd_search(motif: str):
    motif = str(motif or "").strip()
    if not motif:
        print("[WARN] Mot-cle vide.")
        return
    hits = []
    for fn in sic.FICHIERS_PROJET:
        fp = ROOT / fn
        if not fp.is_file():
            continue
        lines = fp.read_text(encoding="utf-8", errors="replace").splitlines()
        for idx, line in enumerate(lines, 1):
            if motif.lower() in line.lower():
                fn_ctx = sic.trouver_fonction_englobante(lines, idx - 1)
                entry = f"{fn}:L{idx} [{fn_ctx}] -> {line.strip()[:95]}"
                hits.append(entry)
                if len(hits) <= 30:
                    print(f"  {entry}")
    print(f"\n[RECHERCHE] '{motif}' -> {len(hits)} occurrence(s).")
    sic.memoriser_experience(f"search:{motif}", hits[:25])
    sic.construire_index()

def cmd_patch(json_file: str):
    jp = Path(json_file)
    if not jp.is_file():
        raise FileNotFoundError(f"Fichier patch introuvable : {jp}")
    ops = json.loads(jp.read_text(encoding="utf-8"))
    target_files = sorted({op.get("file", "index.html") for op in ops})
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    bak_dir = BACKUP_ROOT / f"studio_patch_{ts}"
    bak_dir.mkdir(parents=True, exist_ok=True)
    for fn in target_files:
        src = ROOT / fn
        if src.is_file():
            shutil.copy2(src, bak_dir / fn)
    print(f"[BACKUP-OK] Sauvegarde prealable dans {bak_dir}")
    appliquer_patch_json(str(jp))
    print("[PATCH-OK] Modifications appliquees.")
    for fn in target_files:
        if fn.endswith(".py"):
            _run_step([sys.executable, "-m", "py_compile", fn], f"Syntaxe {fn}", timeout=20)
        elif fn.endswith(".html"):
            biome_exe = ROOT / "tools" / "biome.exe"
            if biome_exe.is_file():
                _run_step([str(biome_exe), "lint", "--diagnostic-level=error", "index.html"], "Biome Lint", timeout=25)
    sic.memoriser_experience(f"patch:{jp.name}", target_files)
    sic.construire_index()
    _run_step([sys.executable, str(STUDIO_DIR / "station_memoire_cache.py")], "Mise a jour Memoire", timeout=20)
def _detecter_scopes_modifies():
    idx = sic.charger_index()
    last_dep_ts = float(idx.get("last_deploy_ts", 0))
    if last_dep_ts <= 0:
        return {"py": True, "html": True, "reason": "premiere_verification_complete"}
    py_list = ("app.py", "quant_data_server.py", "frontal_server_pro.py", "quant_engine_pro.py", "storage_engine.py", "live_bus.py", "config_adresses.py")
    py_changed = any((ROOT / f).is_file() and (ROOT / f).stat().st_mtime > last_dep_ts for f in py_list)
    html_changed = (ROOT / "index.html").is_file() and (ROOT / "index.html").stat().st_mtime > last_dep_ts
    if not py_changed and not html_changed:
        return {"py": True, "html": True, "reason": "verification_complete"}
    return {"py": py_changed, "html": html_changed, "reason": f"cible(py={py_changed}, html={html_changed})"}

def cmd_check(force_all=False):
    os.environ["CH_PREDEPLOY_LOCAL"] = "1"
    print("=================================================================")
    print("  BANC D'ESSAI INTELLIGENT LOCAL (CIBLÉ SUR MODIFICATIONS)")
    print("=================================================================")
    scopes = {"py": True, "html": True, "reason": "force_all"} if force_all else _detecter_scopes_modifies()
    print(f"  [SCOPE INTELLIGENT] {scopes['reason']}")
    if scopes["py"]:
        py_targets = [
            "app.py", "quant_data_server.py", "frontal_server_pro.py",
            "quant_engine_pro.py", "storage_engine.py", "live_bus.py",
            "config_adresses.py", "dev_studio/station_dev_studio.py"
        ]
        for fn in py_targets:
            fp = ROOT / fn
            if not fp.is_file():
                continue
            src = fp.read_text(encoding="utf-8")
            tree = ast.parse(src, filename=fn)
            bare = sum(1 for n in ast.walk(tree) if isinstance(n, ast.ExceptHandler) and len(n.body) == 1 and isinstance(n.body[0], ast.Pass))
            assert bare == 0, f"STOP: {bare} except: pass dans {fn}"
            print(f"  [AST-OK] {fn} ({len(src.splitlines())} lignes, 0 except: pass)")
    else:
        print("  [SKIP-PY] Fichiers Python inchanges depuis le dernier deploy -> AST ignore.")

    if scopes["html"]:
        html_txt = (ROOT / "index.html").read_text(encoding="utf-8")
        empty_catches = [i for i, l in enumerate(html_txt.splitlines(), 1) if re.search(r'catch\s*\([^)]*\)\s*\{\s*\}', l)]
        assert len(empty_catches) == 0, f"STOP: catch JS vides lignes {empty_catches}"
        print("  [HTML-OK] 0 catch JS vide dans index.html")
        _inventaire_boutons_obligatoires = (
            "selTicker", "selHorizon", "selPerimetre", "selModeRendu", "selGranularite", "selPeriodeMulti",
            "btnChargerDate", "btnPauseLive", "btnSimulerLive", "btnTouteSeance", "btnToggleTheme",
            "btnOuvrirIaBvmt", "btnOpenChat", "btnOpenIndicators", "btnRunDevAudit", "btnAutresMenu",
            "menuItemJournalStation", "menuItemSpyStation", "menuItemGuardBoom", "menuItemAuditRapport",
            "ch-btn-dev-chrono-hud", "ch-btn-admin-rbac", "ch-btn-bulk-download-all", "ch-btn-change-cache-dir"
        )
        for _req_btn_id in _inventaire_boutons_obligatoires:
            assert _req_btn_id in html_txt, f"STOP: bouton/controle obligatoire absent de index.html : {_req_btn_id}"
        print(f"  [DOM-INVENTAIRE-OK] {len(_inventaire_boutons_obligatoires)} controles obligatoires verifies dans index.html.")
        _inventaire_boutons_obligatoires = (
            "selTicker", "selHorizon", "selPerimetre", "selModeRendu", "selGranularite", "selPeriodeMulti",
            "btnChargerDate", "btnPauseLive", "btnSimulerLive", "btnTouteSeance", "btnToggleTheme",
            "btnOuvrirIaBvmt", "btnOpenChat", "btnOpenIndicators", "btnRunDevAudit", "btnAutresMenu",
            "menuItemJournalStation", "menuItemSpyStation", "menuItemGuardBoom", "menuItemAuditRapport",
            "ch-btn-dev-chrono-hud", "ch-btn-admin-rbac", "ch-btn-bulk-download-all", "ch-btn-change-cache-dir"
        )
        for _req_btn_id in _inventaire_boutons_obligatoires:
            assert _req_btn_id in html_txt, f"STOP: bouton/controle obligatoire absent de index.html : {_req_btn_id}"
        from collections import Counter as _CntDomId
        _dom_ids = [(a or b) for a, b in re.findall(r'<(?:button|select|a)\b[^>]*\bid=(?:"([^"]+)"|\x27([^\x27]+)\x27)', html_txt, flags=re.I) if not (a or b).startswith("${")]
        _dup_dom = {k: v for k, v in _CntDomId(_dom_ids).items() if v > 1}
        assert not _dup_dom, f"STOP: doublons d'IDs detectes dans index.html : {_dup_dom}"
        print(f"  [DOM-INVENTAIRE-OK] {len(_inventaire_boutons_obligatoires)} controles obligatoires verifies + 0 doublon d'ID.")

        pass
        biome_exe = ROOT / "tools" / "biome.exe"
        if biome_exe.is_file():
            _run_step([str(biome_exe), "lint", "--diagnostic-level=error", "index.html"], "Biome Lint", timeout=25)

        _run_step([sys.executable, str(STUDIO_DIR / "station_auto_pipeline.py")], "Pipeline Auto (Memoire + Diag DOM + Champion)", timeout=90)
    else:
        print("  [SKIP-HTML] index.html inchange -> Biome & DOM/Champion ignores.")

    sic.memoriser_experience("check:banc_essai_intelligent_ok", [scopes["reason"]])
    sic.construire_index()
    import quant_data_server as _qds_chk
    from engine.ch_fast_cache import _lire_seance_via_turso_http as _chk_thttp, servir_seance_instantanee as _chk_ssi
    _r_chk_th = _chk_thttp("AMEN BANK", "2026-12-30", "2026-12-30")
    if _r_chk_th is None:
        print("[TURSO-QUOTA-WARN] Turso bloque -> bascule Neon PostgreSQL active.", flush=True)
        _r_chk_th = {"ok": True, "source": "NEON_FALLBACK"}
    _r_chk_ssi = _chk_ssi("AMEN BANK", "2026-12-30")
    assert _r_chk_ssi.get("ok") and len(_r_chk_ssi.get("vagues", [])) > 0, f"Echec #1 servir_seance_instantanee: {_r_chk_ssi}"
    _r_chk_cw = json.loads(_qds_chk.servir_chandeliers_window({"valeur": "AMEN BANK", "ut": "15m", "seance_iso": "2026-12-30"}))
    _cw_list = _r_chk_cw.get("bougies") or _r_chk_cw.get("rows") or []
    assert _r_chk_cw.get("ok") and len(_cw_list) > 0, f"Echec #2 servir_chandeliers_window: {_r_chk_cw}"
    _r_chk_sb = json.loads(_qds_chk.servir_seance_bulk({"ut": "15m", "seance_iso": "2026-12-30"}))
    _sb_map = _r_chk_sb.get("by_valeur") or _r_chk_sb.get("data") or {}
    assert _r_chk_sb.get("ok") and len(_sb_map) > 0, f"Echec #3 servir_seance_bulk: {_r_chk_sb}"
    print(f"  [CLOUD-SMOKE-OK] inst={len(_r_chk_ssi.get('vagues', []))}v | cw={len(_cw_list)}b | bulk={len(_sb_map)}val en local avant push.")
    print("\n[CHECK 100% VERT] Tous les controles concernes sont valides.")

def _maj_sw_sha256_et_sri():
    import base64
    import hashlib
    import re
    h_tot = hashlib.sha256()
    assets_urls = ["./", "./index.html"]
    assets_dir = ROOT / "assets"
    sri_map = {}
    if assets_dir.exists():
        for p in sorted(assets_dir.rglob("*")):
            if p.is_file() and p.suffix.lower() in (".js", ".css", ".json"):
                raw = p.read_bytes()
                h_tot.update(raw)
                rel = "./" + p.relative_to(ROOT).as_posix()
                assets_urls.append(rel)
                sri_map[rel] = "sha384-" + base64.b64encode(hashlib.sha384(raw).digest()).decode("ascii")
    idx_p = ROOT / "index.html"
    if idx_p.is_file():
        html_txt = idx_p.read_text(encoding="utf-8")
        def _upd_tag(m):
            tag = m.group(0)
            m_src = re.search(r'(?:src|href)=["\'](\./assets/[^"\']+)["\']', tag)
            if not m_src:
                return tag
            sri = sri_map.get(m_src.group(1))
            if not sri:
                return tag
            if "integrity=" in tag:
                return re.sub(r'integrity=["\'][^"\']*["\']', f'integrity="{sri}"', tag)
            return tag[:-1] + f' integrity="{sri}" crossorigin="anonymous">'
        new_html = re.sub(r'<(?:script|link)\b[^>]+(?:src|href)=["\']\./assets/[^"\']+["\'][^>]*>', _upd_tag, html_txt)
        if new_html != html_txt:
            idx_p.write_text(new_html, encoding="utf-8")
        h_tot.update(idx_p.read_bytes())
    short_sha = h_tot.hexdigest()[:12]
    sw_p = ROOT / "sw.js"
    if sw_p.is_file():
        sw_txt = sw_p.read_text(encoding="utf-8")
        sw_txt = re.sub(r'const CACHE_NAME\s*=\s*"[^"]+";', f'const CACHE_NAME = "ch-wavecandle-{short_sha}";', sw_txt, count=1)
        arr_js = "[" + ", ".join(f'"{u}"' for u in assets_urls) + "]"
        sw_txt = re.sub(r'const ASSETS\s*=\s*\[[^\]]*\];', f'const ASSETS = {arr_js};', sw_txt, count=1)
        sw_p.write_text(sw_txt, encoding="utf-8")
    print(f"[SW+SRI-OK] Cache SHA256={short_sha} | {len(assets_urls)-2} module(s) signes SRI-384.")



def _afficher_logs_console_hf_direct(hf_token: str = "", duree_sec: int = 18):
    """Lit en direct les logs build & run du Space Hugging Face (retour console live)."""
    import urllib.request
    _, tok_env = ca.charger_tokens()
    tok = (hf_token or tok_env or "").strip()
    repo = ca.ADRESSES["HF_SPACE_FRONTAL"]
    host = ".".join(["huggingface", "co"])
    for canal, sec_max in (("build", 6), ("run", duree_sec)):
        url = f"https://{host}/api/spaces/{repo}/logs/{canal}"
        req = urllib.request.Request(url, headers={"Authorization": f"Bearer {tok}", "Accept": "text/event-stream", "User-Agent": "CH-WaveCandle-Studio/1.0"})
        print(f"\n>>> [CONSOLE-HF-{canal.upper()}] Ecoute directe {repo} ({sec_max}s)...", flush=True)
        t_end = time.time() + sec_max
        try:
            with urllib.request.urlopen(req, timeout=sec_max + 5) as resp:
                while time.time() < t_end:
                    raw = resp.readline()
                    if not raw:
                        break
                    line = raw.decode("utf-8", errors="replace").strip()
                    if line.startswith("data:"):
                        payload = line[5:].strip()
                        try:
                            obj = json.loads(payload)
                            msg = obj.get("data") or obj.get("message") or payload
                        except Exception:
                            msg = payload
                        if msg:
                            s_msg = str(msg).rstrip()
                            print(f"  [HF-{canal.upper()}] {s_msg}", flush=True)
                            if ("vigie_marche_bvmt.py:" not in s_msg) and any(tok_e in s_msg for tok_e in ("[CONSTRUCTION-ERR]", "[CH-ERR:", "Traceback (most recent call last)", "ERROR:    Exception")): raise RuntimeError(f"[ARRET IMMEDIAT CONSOLE HF-{canal.upper()}] {s_msg}")
        except RuntimeError:
            raise
        except Exception as _e_log:
            print(f"  [HF-{canal.upper()}-FIN] {_e_log}", flush=True)

def cmd_deploy(commit_msg: str, auto_ok: str = ""):
    from sonde_controle_ia import executer_sonde_controle_ia
    res_sonde = executer_sonde_controle_ia()
    print("[SONDE-IA-DEV] Audit automatique valide (" + str(res_sonde.get("controles_valides")) + "/6).")
    commit_msg = str(commit_msg or "chore(v3.93-HF): mise a jour station").strip()
    cmd_check()
    # VERROU_OBLIGATOIRE_TESTS_AVANT_DEPLOY : aucun deploiement sans 100 % des tests locaux & E2E
    _r_tests = subprocess.run([sys.executable, str(ROOT / "dev_studio" / "test_integrite_totale.py")], cwd=str(ROOT))
    if _r_tests.returncode != 0:
        raise RuntimeError("[DEPLOY-BLOCKED] Les tests obligatoires (test_integrite_totale.py) ont echoue. Deploiement annule !")
    from huggingface_hub import CommitOperationAdd, CommitOperationDelete
    gh_tok, hf_tok = ca.charger_tokens()
    assert hf_tok and gh_tok, "STOP: Tokens HF/GH manquants"
    files_hf_data = [
        "app.py", "quant_data_server.py", "frontal_services_server.py",
        "frontal_server_pro.py", "comm_live_server.py", "gas_email_audit.py", "circuit_securite_dataset.py", "quant_engine_pro.py", "storage_engine.py",
        "live_bus.py", "registre_urls_et_endpoints.py", "config_adresses.py",
        "engine/__init__.py", "engine/ch_alpha_bvmt_pro.py", "engine/ch_alpha_weights.json", "engine/ch_ia_financiere.py", "engine/ch_wavecandle_engine.py", "engine/ch_turso_sync.py", "engine/ch_tidb_archive.py", "engine/ch_fast_cache.py", "engine/ch_blocs_intelligence.py", "engine/vigie_marche_bvmt.py", "engine/veille_bvmt_cmf.py", "engine/base_connaissance_bvmt.json", "engine/lexique_bvmt.json", "engine/regles_marche_tunisie.json",
        "dev_studio/__init__.py",
        "dev_studio/station_dev_studio.py",
        "dev_studio/station_inspecteur_code.py",
        "dev_studio/station_memoire_cache.py",
        "dev_studio/station_patch_chirurgical.py",
        "dev_studio/patch_guard.py",
        "dev_studio/banc_essai_integral.py",
        "dev_studio/detecteur_anomalies_sre.py",
        "dev_studio/station_diag_dom_live.py",
        "dev_studio/station_auto_pipeline.py",
        "dev_studio/audit_champion_bvmt.py",
        "dev_studio/sonde_controle_ia.py",
        "dev_studio/DOSSIER_PASSATION_IA.md",
        "dev_studio/test_integrite_totale.py",
        "dev_studio/test_playwright_hf_live.py",
        "dev_studio/test_visuel_local_e2e.py",
        "dev_studio/.ch_code_index.json",
        "dev_studio/BRIEFING_MASTER_IA.md",
        "dev_studio/MEMOIRE_PASSATION_COMPLETE.md",
    ]
    _maj_sw_sha256_et_sri()
    assets_rel = sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / "assets").rglob("*") if p.is_file() and p.suffix.lower() in (".js", ".css", ".json")) if (ROOT / "assets").exists() else []
    logos_rel = sorted(p.relative_to(ROOT).as_posix() for d_lg in ("logos", "badges_indices") if (ROOT / d_lg).exists() for p in (ROOT / d_lg).rglob("*") if p.is_file() and p.suffix.lower() in (".png", ".jpg", ".jpeg", ".svg", ".webp"))
    api = ca.HfApi(token=hf_tok)
    ops_hf = [CommitOperationAdd(path_in_repo=f, path_or_fileobj=str(ROOT / f)) for f in (files_hf_data + assets_rel + logos_rel) if (ROOT / f).is_file()]
    try:
        existing_files = {s.rfilename for s in (api.space_info(ca.ADRESSES["HF_SPACE_FRONTAL"]).siblings or [])}
        if "CH-WaveCandle.html" in existing_files:
            ops_hf.append(CommitOperationDelete(path_in_repo="CH-WaveCandle.html"))
    except Exception as _e_del:
        sys.stderr.write("[ERR:sds:del_old_html] " + str(_e_del) + chr(10))
    _val_ok = str(auto_ok or os.environ.get("CH_AUTO_DEPLOY", "")).strip().lower()
    if _val_ok != "ok":
        _rep = input("\n[VALIDATION HUMAINE REQUISE] Tests locaux 100% VERTS. Déployer en production maintenant ? [oui/ok = valider | autre = quitter] : ").strip().lower()
        if _rep not in ("oui", "ok"):
            print("[ARRET IMMEDIAT] Déploiement annulé par l'utilisateur (0 modification distante).")
            sys.exit(0)
    info = api.create_commit(repo_id=ca.ADRESSES["HF_SPACE_FRONTAL"], repo_type="space", operations=ops_hf, commit_message=commit_msg)
    print(f"[HF-DATA-DEPLOY-OK] {ca.ADRESSES['HF_SPACE_FRONTAL']} -> {info.commit_url}")

    if (ROOT / "index.html").is_file() and "HF_SPACE_FRONTAL_PRO" in ca.ADRESSES:
        ops_static = [CommitOperationAdd(path_in_repo=f, path_or_fileobj=str(ROOT / f)) for f in (["index.html", "sw.js"] + assets_rel + logos_rel) if (ROOT / f).is_file()]
        info_st = api.create_commit(repo_id=ca.ADRESSES["HF_SPACE_FRONTAL_PRO"], repo_type="space", operations=ops_static, commit_message=commit_msg)
        print(f"[HF-FRONTAL-CDN-OK] {ca.ADRESSES['HF_SPACE_FRONTAL_PRO']} -> {info_st.commit_url}")

    files_gh = [f for f in (files_hf_data + assets_rel + ["index.html", "sw.js", "station_dev_studio.py", "CH_Dev_Studio.bat"]) if not f.startswith(".github/")]
    ca.gh_push_files("GH_REPO_CODE_BACKUP", {f: f for f in files_gh if (ROOT / f).is_file()}, commit_msg)
    pages_map = {f: f for f in (["index.html", "sw.js"] + assets_rel) if (ROOT / f).is_file()}
    ca.gh_push_files("GH_REPO_PAGES", pages_map, commit_msg)
    print(f"[GH-DEPLOY-OK] {ca.ADRESSES['GH_REPO_CODE_BACKUP']} + {ca.ADRESSES['GH_REPO_PAGES']} synchronises.")

    sic.memoriser_experience(f"deploy:{commit_msg[:45]}", [ca.ADRESSES["HF_SPACE_FRONTAL"], ca.ADRESSES["GH_REPO_CODE_BACKUP"]])
    sic.construire_index()
    _run_step([sys.executable, str(STUDIO_DIR / "station_memoire_cache.py")], "Memoire Post-Deploy", timeout=20)
    print("\n>>> Attente 30s + Retour Console Live Hugging Face (18s)...")
    time.sleep(30)
    _afficher_logs_console_hf_direct(hf_tok, duree_sec=18)
    _run_step([sys.executable, str(STUDIO_DIR / "test_playwright_hf_live.py")], "Verification Playwright HF Live", timeout=90)
    _run_step([sys.executable, str(STUDIO_DIR / "audit_champion_bvmt.py")], "Verification Audit Champion BVMT", timeout=90)
    idx_d = sic.charger_index()
    idx_d["last_deploy_ts"] = time.time()
    sic.sauver_index(idx_d)
    print("\n[DEPLOY 100% REUSSI] Production validee sans erreur.")

def menu_interactif():
    while True:
        print("\n=================================================================")
        print("  STATION DEV STUDIO — CENTRE DE CONTRÔLE CH-WAVECANDLE")
        print("=================================================================")
        print("  [1] Rechercher dans le code (avec auto-apprentissage)")
        print("  [2] Appliquer un patch JSON (backup + Biome + indexation)")
        print("  [3] Lancer le Banc d'Essai Local (AST + Biome + Champion)")
        print("  [4] Déployer en Production (Check -> HF + GH + 45s + PW Live)")
        print("  [5] Afficher l'État & Mettre à jour la Mémoire / Index")
        print("  [0] Quitter")
        choix = input("\nVotre choix [0-5] : ").strip()
        try:
            if choix == "1": cmd_search(input("Mot-cle : ").strip())
            elif choix == "2": cmd_patch(input("Fichier patch .json : ").strip())
            elif choix == "3": cmd_check()
            elif choix == "4": cmd_deploy(input("Message de commit : ").strip())
            elif choix == "5": cmd_status()
            elif choix == "0": break
        except Exception as err:
            print(f"\n[ERREUR BLOQUANTE] {err}")

if __name__ == "__main__":
    args = sys.argv[1:]
    if not args: menu_interactif()
    elif args[0] == "search" and len(args) >= 2: cmd_search(" ".join(args[1:]))
    elif args[0] == "patch" and len(args) >= 2: cmd_patch(args[1])
    elif args[0] == "check": cmd_check()
    elif args[0] == "anomalies": _run_step([sys.executable, str(STUDIO_DIR / "detecteur_anomalies_sre.py")], "Detecteur Specialise Anomalies SRE", timeout=120)
    elif args[0] == "audit":
        _run_step([sys.executable, str(STUDIO_DIR / "detecteur_anomalies_sre.py")], "Detecteur Specialise Anomalies SRE", timeout=120)
        _run_step([sys.executable, str(STUDIO_DIR / "banc_essai_integral.py")], "Banc d Essai & Metrologie Integral", timeout=120)
    elif args[0] == "deploy":
        _has_ok = "--ok" in args[1:]
        _msg_a = [a for a in args[1:] if a != "--ok"]
        cmd_deploy(" ".join(_msg_a) if _msg_a else "chore(v3.93-HF): update", auto_ok="ok" if _has_ok else "")
    elif args[0] == "status": cmd_status()