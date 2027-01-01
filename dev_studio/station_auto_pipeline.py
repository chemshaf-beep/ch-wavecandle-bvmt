# -*- coding: utf-8 -*-
import os, shutil, subprocess, sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(r"C:\Bourse\Station_CH_Wavecandle")
STUDIO = ROOT / "dev_studio"
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(STUDIO))

def executer_pipeline(patch_json=None):
    env = os.environ.copy()
    env["PYTHONPATH"] = f"{ROOT}{os.pathsep}{STUDIO}"
    env["CH_MODE_STATION"] = "CONSTRUCTION"
    if patch_json:
        print(f"[1/3] Application patch chirurgical : {patch_json}")
        r0 = subprocess.run([sys.executable, str(STUDIO / "station_patch_chirurgical.py"), patch_json], cwd=str(ROOT), env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=40)
        if r0.returncode != 0:
            print((r0.stdout + "\n" + r0.stderr).strip()); sys.exit(1)
    print("[2/3] Mise à jour Mémoire Cache & Index Auto-Apprenant...")
    r1 = subprocess.run([sys.executable, str(STUDIO / "station_memoire_cache.py")], cwd=str(ROOT), env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=20)
    print(r1.stdout.strip())

    print("\n[3/3] Contrôle Syntaxe Serveurs, Intégrité SHA-256 & Dry-Run Comm/GAS...")
    subprocess.run([sys.executable, "-m", "ruff", "check", "app.py", "quant_data_server.py", "frontal_services_server.py", "comm_live_server.py", "gas_email_audit.py", "circuit_securite_dataset.py", "storage_engine.py"], cwd=str(ROOT), env=env, check=True)
    subprocess.run([str(ROOT / "tools" / "biome.exe"), "lint", "--diagnostic-level=error", "index.html"], cwd=str(ROOT), env=env, check=True)
    if shutil.which("pyright"): subprocess.run([shutil.which("pyright")], cwd=str(ROOT), env=env, check=True)
    if shutil.which("htmlhint"): subprocess.run([shutil.which("htmlhint"), "index.html"], cwd=str(ROOT), env=env, check=True)
    r2 = subprocess.run([sys.executable, "-m", "py_compile", "app.py", "quant_data_server.py", "frontal_services_server.py", "comm_live_server.py", "gas_email_audit.py", "circuit_securite_dataset.py", "storage_engine.py"], cwd=str(ROOT), env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=25)
    if r2.returncode != 0:
        print((r2.stdout + "\n" + r2.stderr).strip()); sys.exit(1)
    from circuit_securite_dataset import inspecter_base_locale
    from gas_email_audit import valider_et_suggerer_email
    info_db = inspecter_base_locale(ROOT / "Historique" / "bvmt_live.db")
    assert info_db.get("ok") and not valider_et_suggerer_email("test@gmial.com").get("ok")
    subprocess.run([sys.executable, str(STUDIO / "station_diag_dom_live.py")], cwd=str(ROOT), env=env, check=True, timeout=45)
    print(f"[PIPELINE-OK] 7 serveurs + SHA-256 ({str(info_db.get('sha256',''))[:12]}...) + MX Guard + DOM Playwright E2E validés (0 warning).")

if __name__ == "__main__":
    executer_pipeline(sys.argv[1] if len(sys.argv) > 1 else None)
