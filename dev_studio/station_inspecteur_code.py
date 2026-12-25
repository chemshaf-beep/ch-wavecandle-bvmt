# -*- coding: utf-8 -*-
import os, sys, re, json
from datetime import datetime
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = r"C:\Bourse\Station_CH_Wavecandle"
FICHIERS_PROJET = [
    "index.html", "app.py", "macsa_flux_live.py", "collector_app.py",
    "quant_engine_pro.py", "frontal_server_pro.py", "storage_engine.py",
    "live_bus.py", "audit_champion_bvmt.py", "test_integrite_totale.py",
    "audit_sondes_dates_historiques.py", "station_memoire_cache.py"
]
INDEX_FILE = os.path.join(ROOT, "dev_studio", ".ch_code_index.json")

def charger_index():
    if os.path.exists(INDEX_FILE):
        try:
            return json.loads(open(INDEX_FILE, "r", encoding="utf-8").read())
        except Exception as _e_sic: sys.stderr.write('[ERR:sic] ' + str(_e_sic) + chr(10))
    return {"files": {}, "learned_queries": {}}

def sauver_index(idx_data):
    open(INDEX_FILE, "w", encoding="utf-8", newline="\n").write(json.dumps(idx_data, ensure_ascii=False, indent=2))

def trouver_fonction_englobante(hl, idx):
    for j in range(idx, max(-1, idx - 180), -1):
        m = re.search(r'(?:async\s+)?function\s+([a-zA-Z0-9_$]+)|def\s+([a-zA-Z0-9_]+)|<script\s+id=["\']([^"\']+)["\']|<style\s+id=["\']([^"\']+)["\']', hl[j])
        if m:
            return m.group(1) or m.group(2) or f"script#{m.group(3)}" or f"style#{m.group(4)}"
    return "global"

def construire_index():
    idx_data = charger_index()
    files_map = {}
    for f in FICHIERS_PROJET:
        fp = os.path.join(ROOT, f)
        if not os.path.exists(fp):
            continue
        hl = open(fp, "r", encoding="utf-8", errors="replace").read().splitlines()
        symbols = []
        for i, l in enumerate(hl, 1):
            m = re.search(r'(?:async\s+)?function\s+([a-zA-Z0-9_$]+)\s*\(|def\s+([a-zA-Z0-9_]+)\s*\(|<(?:script|style)\s+id=["\']([^"\']+)["\']', l)
            if m:
                nom = m.group(1) or m.group(2) or m.group(3)
                symbols.append({"name": nom, "line": i})
        files_map[f] = {"lines": len(hl), "symbols": symbols}
    idx_data["files"] = files_map
    idx_data["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    sauver_index(idx_data)
    print(f"[INDEX AUTO-APPRENANT] {len(files_map)} fichiers ({sum(len(v['symbols']) for v in files_map.values())} symboles) + {len(idx_data.get('learned_queries', {}))} recherches apprises.")

def memoriser_experience(cle, hits_summary):
    idx_data = charger_index()
    lq = idx_data.setdefault("learned_queries", {})
    prev = lq.get(cle, {})
    lq[cle] = {
        "count": int(prev.get("count", 0)) + 1,
        "last_seen": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "hits": hits_summary[:25]
    }
    sauver_index(idx_data)

def chercher_ecrivains(var_name, fichier="index.html"):
    fp = os.path.join(ROOT, fichier)
    if not os.path.exists(fp):
        return
    hl = open(fp, "r", encoding="utf-8", errors="replace").read().splitlines()
    rx_w = re.compile(rf'\b{re.escape(var_name)}\b\s*(?:\.[a-zA-Z0-9_$]+\s*)?=(?!=)')
    hits = [i for i, l in enumerate(hl) if rx_w.search(l)]
    summary = []
    print(f"=== ECRIVAINS (=) DE '{var_name}' DANS {fichier} : {len(hits)} point(s) ===")
    for idx in hits:
        fn = trouver_fonction_englobante(hl, idx)
        print(f"  L{idx+1:5d} [{fn}] : {hl[idx].strip()[:135]}")
        summary.append({"file": fichier, "line": idx + 1, "fn": fn, "code": hl[idx].strip()[:100]})
    memoriser_experience(f"writers:{fichier}:{var_name}", summary)

def inspecter(arg, fichier="index.html", rayon=6):
    if arg == "--index":
        construire_index()
        return
    if arg == "--learned":
        lq = charger_index().get("learned_queries", {})
        print(f"=== EXPERIENCE APPRISE ({len(lq)} requetes memorisees) ===")
        for k, v in lq.items():
            print(f"  * {k} (x{v.get('count',1)}, {v.get('last_seen','')}) -> {len(v.get('hits',[]))} repere(s)")
        return
    if arg == "--writers" and len(sys.argv) > 2:
        chercher_ecrivains(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "index.html")
        return

    idx_data = charger_index()
    learned_prev = idx_data.get("learned_queries", {}).get(f"search:{fichier}:{arg.lower()}")
    if learned_prev:
        print(f"[MEMOIRE RAPIDE] Deja recherche {learned_prev['count']}x (derniere: {learned_prev['last_seen']})")

    cibles = FICHIERS_PROJET if fichier == "--all" else [fichier]
    summary = []
    for f in cibles:
        fp = os.path.join(ROOT, f)
        if not os.path.exists(fp):
            continue
        hl = open(fp, "r", encoding="utf-8", errors="replace").read().splitlines()
        if ":" in arg and arg.replace(":", "").isdigit():
            a, b = map(int, arg.split(":"))
            print(f"=== {f} (L{a} -> L{b}) ===")
            for i in range(max(0, a - 1), min(len(hl), b)):
                print(f"L{i+1:5d}: {hl[i]}")
            continue
        trouves = [i for i, l in enumerate(hl) if arg.lower() in l.lower()]
        if not trouves:
            continue
        print(f"=== {f} | RECHERCHE '{arg}' : {len(trouves)} occurrence(s) ===")
        for idx in trouves[:10]:
            fn = trouver_fonction_englobante(hl, idx)
            summary.append({"file": f, "line": idx + 1, "fn": fn, "code": hl[idx].strip()[:100]})
            print(f"--- [L{idx+1} dans {fn}()] ---")
            for j in range(max(0, idx - rayon), min(len(hl), idx + rayon + 1)):
                marq = ">>>" if j == idx else "   "
                print(f"{marq} L{j+1:5d}: {hl[j][:140]}")
    if summary:
        memoriser_experience(f"search:{fichier}:{arg.lower()}", summary)

if __name__ == "__main__":
    if len(sys.argv) > 1:
        f_arg = sys.argv[2] if len(sys.argv) > 2 else "index.html"
        inspecter(sys.argv[1], f_arg)
