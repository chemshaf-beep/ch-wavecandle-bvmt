import os, sys, subprocess
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = r"C:\Bourse\Station_CH_Wavecandle"

def executer_pipeline(patch_json=None):
    if patch_json:
        print(f"[1/4] Application patch chirurgical : {patch_json}")
        r0 = subprocess.run(["python", "station_patch_chirurgical.py", patch_json], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=40)
        if r0.returncode != 0:
            print((r0.stdout + "\n" + r0.stderr).strip())
            sys.exit(1)
    print("[2/4] Mise à jour Mémoire Cache & Index Technique...")
    r1 = subprocess.run(["python", "station_memoire_cache.py"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=15)
    print(r1.stdout.strip())

    print("\n[3/4] Diagnostic DOM & Stabilité Temps Réel...")
    r2 = subprocess.run(["python", "station_diag_dom_live.py"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=25)
    print((r2.stdout + "\n" + r2.stderr).strip())

    print("\n[4/4] Audit Champion BVMT (PageErrs=0 | ConsoleErrs=0 | GuardLogs=0)...")
    r3 = subprocess.run(["python", "audit_champion_bvmt.py"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=35)
    for l in (r3.stdout + "\n" + r3.stderr).splitlines():
        if l.strip():
            print(l[:115])

if __name__ == "__main__":
    executer_pipeline(sys.argv[1] if len(sys.argv) > 1 else None)
try:
    from generer_briefing_definitif import generer_briefing_az
    generer_briefing_az()
except Exception as _e_br:
    print(f"[WARN] Briefing auto: {_e_br}")
