import json
import os
import py_compile
import re
import shutil
import sys
from pathlib import Path

os.environ["PYTHONUTF8"] = "1"
os.environ["PYTHONIOENCODING"] = "utf-8"
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

ROOT = r"C:\Bourse\Station_CH_Wavecandle"
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "dev_studio"))


def appliquer_patch_json(json_path: str):
    from patch_guard import valider_contenu
    ops = json.loads(open(json_path, "r", encoding="utf-8").read())
    by_file = {}
    for i, op in enumerate(ops, 1):
        fn = op.get("file", "index.html")
        by_file.setdefault(fn, []).append((i, op))

    touche_ui = False
    for fn, file_ops in by_file.items():
        target = os.path.join(ROOT, fn.replace("/", os.sep))
        bak = target + ".bak_chirurgical"
        shutil.copyfile(target, bak)
        txt = open(target, "r", encoding="utf-8").read()
        try:
            for i, op in file_ops:
                kind = op["type"]
                if kind == "replace_exact":
                    assert op["old"] in txt, f"Op #{i} ({fn}) introuvable: {op['old'][:60]}"
                    txt = txt.replace(op["old"], op["new"], op.get("count", 1))
                elif kind == "replace_regex":
                    new_txt, n = re.subn(op["pattern"], lambda _m: op["new"], txt, count=op.get("count", 1), flags=re.S)
                    assert n > 0, f"Op regex #{i} ({fn}) sans correspondance: {op['pattern'][:60]}"
                    txt = new_txt
            if fn.endswith((".html", ".js")):
                valider_contenu(Path(target), txt)
            open(target, "w", encoding="utf-8").write(txt)
            if fn.endswith(".py"):
                py_compile.compile(target, doraise=True)
            if fn == "index.html" or fn.startswith("assets/"):
                touche_ui = True
            os.remove(bak)
            print(f"[PATCH-CHIRURGICAL-OK] {fn} ({len(file_ops)} op(s))", flush=True)
        except Exception as e:
            shutil.copyfile(bak, target)
            os.remove(bak)
            raise RuntimeError(f"Patch annule (restauration .bak effectuee) : {e}")

    if touche_ui:
        os.environ["CH_MODE_STATION"] = "CONSTRUCTION"
        idx_f = Path(ROOT) / "index.html"
        if idx_f.is_file():
            it = idx_f.read_text(encoding="utf-8")
            old_m = 'window.__CH_MODE_STATION = (typeof localStorage !== "undefined" && localStorage.getItem("ch_station_access_mode") === "dev") ? "CONSTRUCTION" : "NORMAL";'
            new_m = 'window.__CH_MODE_STATION = (typeof localStorage !== "undefined" && localStorage.getItem("ch_station_access_mode") === "user") ? "NORMAL" : "CONSTRUCTION";'
            if old_m in it:
                idx_f.write_text(it.replace(old_m, new_m, 1), encoding="utf-8")
        import station_dev_studio as sds
        sds._maj_sw_sha256_et_sri()
        print("[MODE-CONSTRUCTION-DEV ACTIVE] Demarrage en mode CONSTRUCTION / utilisateur developpeur.", flush=True)


if __name__ == "__main__":
    appliquer_patch_json(sys.argv[1])
