import os, sys, re, json, shutil, py_compile
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = r"C:\Bourse\Station_CH_Wavecandle"

def appliquer_patch_json(json_path):
    ops = json.loads(open(json_path, "r", encoding="utf-8").read())
    by_file = {}
    for i, op in enumerate(ops, 1):
        fn = op.get("file", "CH-WaveCandle.html")
        by_file.setdefault(fn, []).append((i, op))

    for fn, file_ops in by_file.items():
        target = os.path.join(ROOT, fn)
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
            open(target, "w", encoding="utf-8").write(txt)
            if fn.endswith(".py"):
                py_compile.compile(target, doraise=True)
            if fn == "CH-WaveCandle.html":
                for clone in ("index.html", "CH-WaveCandle-local.html"):
                    shutil.copyfile(target, os.path.join(ROOT, clone))
            os.remove(bak)
        except Exception as e:
            shutil.copyfile(bak, target)
            os.remove(bak)
            raise RuntimeError(f"Patch annulé (restauration .bak effectuée) : {e}")

if __name__ == "__main__":
    appliquer_patch_json(sys.argv[1])
