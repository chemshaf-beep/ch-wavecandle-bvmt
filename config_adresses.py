
def _ch_log_exc(loc: str, err: Exception):
    import os as _os_e
    import sys as _sys_e
    _sys_e.stderr.write(f"[CH-ERR:{loc}] {type(err).__name__}: {err}\n")
    if _os_e.environ.get("CH_MODE_STATION", "CONSTRUCTION").strip().upper() == "CONSTRUCTION":
        raise

import sys
import traceback
from datetime import datetime

# -*- coding: utf-8 -*-
"""
Référentiel unique et centralisé de toutes les adresses, dépôts, Spaces et URLs
de la Station Quantitative BVMT CH-WaveCandle HFT.
"""
import base64
import json
import os
import time
import urllib.parse
import urllib.request

from huggingface_hub import HfApi

ROOT = r"C:\Bourse\Station_CH_Wavecandle"

ADRESSES = {
    # 1. URLs Publiques Web
    "URL_HF_SPACE_FRONTAL": "https://hafdev-ch-wavecandle.hf.space",
    "URL_HF_SPACE_FRONTAL_PRO": "https://hafdev-ch-wavecandle-frontal.static.hf.space",
    "URL_HF_SPACE_COLLECTOR": "https://hafdev-ch-wavecandle-collector.hf.space",
    "URL_GITHUB_PAGES": "https://ch-wavecandle.github.io",
    "URL_LOCAL_WINDOWS": "http://127.0.0.1:7860",

    # 2. Dépôts Hugging Face (Spaces & Dataset)
    "HF_SPACE_FRONTAL": "HafDev/ch-wavecandle",
    "HF_SPACE_FRONTAL_PRO": "HafDev/ch-wavecandle-frontal",
    "HF_SPACE_COLLECTOR": "HafDev/ch-wavecandle-collector",
    "HF_DATASET_DATA": "HafDev/ch-wavecandle-data",

    # 3. Dépôts GitHub (Miroir Public, Stock Code Source, Archive Base < 25 Mo)
    "GH_REPO_PAGES": "ch-wavecandle/ch-wavecandle.github.io",
    "GH_REPO_CODE_BACKUP": "chemshaf-beep/ch-wavecandle-bvmt",
    "GH_REPO_DATA_CHUNKS": "chemshaf-beep/ch-wavecandle-data",
    "GH_API_HOST": ".".join(("api", "github", "com")),

    # 4. Topologie stricte des 3 fichiers HTML
    "HTML_MAITRE_HF": "index.html",
    "HTML_GITHUB_PAGES": "index.html",
    "HTML_LOCAL_WINDOWS": "index.html",

"DB_OFFLINE_JS_REL": "Historique/bvmt_offline_db.js",
    "RAM_LIVE_TRUTH_LINUX": "/dev/shm/ch_live_truth.json",
    "RAM_LIVE_TRUTH_WIN": "Historique/ch_live_truth.json",

    # 6. Bases Cloud Hybrides (Neon Chaude + Turso Tiede + TiDB Froide) & Cron
    "NEON_PG_ENV_KEYS": ("NEON_DATABASE_URL", "DATABASE_URL"),
    "TURSO_EDGE_URL_DEFAULT": "libsql://ch-wavecandle-graph-chems-haf.aws-eu-central-1.turso.io",
    "TURSO_ENV_KEYS": ("TURSO_DATABASE_URL", "TURSO_AUTH_TOKEN"),
    "TIDB_CLOUD_HOST": "https://tidbcloud.com",
    "TIDB_CLOUD_PORT": 4000,
    "TIDB_ENV_KEYS": ("TIDB_DATABASE_URL", "TIDB_HOST", "TIDB_PORT", "TIDB_USER", "TIDB_PASSWORD"),
    "CRON_JOB_PORTAL": "https://cron-job.org",
    "CRON_ENV_KEYS": ("CRON_SECRET",),
    "SECRETS_LOCATIONS": (".env (racine Windows)", ".env_win (tokens GitHub/HF)", "Secrets Hugging Face Space (HafDev/ch-wavecandle)"),
}


def charger_tokens():
    """Charge HF_TOKEN et le GH_TOKEN ayant les droits push depuis .env et .env_win."""
    gh_cands = [v.strip() for v in (os.environ.get("GH_TOKEN"), os.environ.get("GITHUB_TOKEN")) if v and v.strip()]
    hf_tok = (os.environ.get("HF_TOKEN") or os.environ.get("HUGGINGFACEHUB_API_TOKEN") or os.environ.get("TOKEN_HF") or "").strip()
    for fn in (".env", ".env_win"):
        fp = os.path.join(ROOT, fn)
        if os.path.exists(fp):
            with open(fp, "r", encoding="utf-8", errors="ignore") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#") and "=" in line:
                        k, v = line.split("=", 1)
                        val = v.strip().strip('"').strip("'")
                        if val.startswith(("ghp_", "github_pat_")) and val not in gh_cands:
                            gh_cands.append(val)
                        elif k.strip() == "HF_TOKEN" and val and not hf_tok:
                            hf_tok = val
    gh_ok = ""
    for tok in gh_cands:
        try:
            url = urllib.parse.urlunparse(("https", ADRESSES["GH_API_HOST"], f"/repos/{ADRESSES['GH_REPO_PAGES']}", "", "", ""))
            req = urllib.request.Request(url, headers={
                "Authorization": f"Bearer {tok}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "CH-WaveCandle-Station"
            })
            info = json.loads(urllib.request.urlopen(req, timeout=15).read().decode("utf-8"))
            if info.get("permissions", {}).get("push"):
                gh_ok = tok
                break
        except Exception as _ch_e_93:
            _ch_log_exc("config_adresses.py:L93", _ch_e_93)
            continue
    return gh_ok, hf_tok


def gh_req(method, path, payload=None, gh_token=None):
    """Requête REST GitHub avec 4 tentatives automatiques en cas de coupure réseau."""
    if not gh_token:
        gh_token, _ = charger_tokens()
    url = urllib.parse.urlunparse(("https", ADRESSES["GH_API_HOST"], path, "", "", ""))
    headers = {
        "Authorization": f"Bearer {gh_token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "CH-WaveCandle-Station",
    }
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    for essai in range(1, 5):
        try:
            req = urllib.request.Request(url, data=data, headers=headers, method=method)
            with urllib.request.urlopen(req, timeout=90) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception as _ch_e_115:
            _ch_log_exc("config_adresses.py:L115", _ch_e_115)
            if essai == 4:
                raise
            time.sleep(2.5 * essai)


def hf_upload(local_rel, remote_rel, repo_key="HF_SPACE_FRONTAL", repo_type="space", msg="Update"):
    """Envoi résilient (4 tentatives) vers un Space ou Dataset Hugging Face."""
    _, hf_tok = charger_tokens()
    api = HfApi(token=hf_tok)
    repo_id = ADRESSES[repo_key]
    local_fp = os.path.join(ROOT, local_rel.replace("/", os.sep))
    for essai in range(1, 5):
        try:
            api.upload_file(
                path_or_fileobj=local_fp,
                path_in_repo=remote_rel,
                repo_id=repo_id,
                repo_type=repo_type,
                commit_message=msg,
            )
            print(f"[HF-OK] {remote_rel} -> {repo_id}")
            return
        except Exception as _ch_e_138:
            _ch_log_exc("config_adresses.py:L138", _ch_e_138)
            if essai == 4:
                raise
            time.sleep(3.0 * essai)


def gh_push_files(repo_key, files_map, msg="Update", branch="main"):
    """Commit atomique sur un dépôt GitHub à partir de sa clé dans ADRESSES."""
    gh_tok, _ = charger_tokens()
    repo = ADRESSES[repo_key]
    ref = gh_req("GET", f"/repos/{repo}/git/ref/heads/{branch}", gh_token=gh_tok)
    base_sha = ref["object"]["sha"]
    base_tree = gh_req("GET", f"/repos/{repo}/git/commits/{base_sha}", gh_token=gh_tok)["tree"]["sha"]
    tree_items = []
    for remote_rel, local_rel in files_map.items():
        local_fp = os.path.join(ROOT, local_rel.replace("/", os.sep))
        if not os.path.exists(local_fp):
            continue
        b64 = base64.b64encode(open(local_fp, "rb").read()).decode("ascii")
        bl = gh_req("POST", f"/repos/{repo}/git/blobs", {"content": b64, "encoding": "base64"}, gh_token=gh_tok)
        tree_items.append({"path": remote_rel, "mode": "100644", "type": "blob", "sha": bl["sha"]})
    nt = gh_req("POST", f"/repos/{repo}/git/trees", {"base_tree": base_tree, "tree": tree_items}, gh_token=gh_tok)
    if nt["sha"] != base_tree:
        cm = gh_req("POST", f"/repos/{repo}/git/commits", {
            "message": msg,
            "tree": nt["sha"],
            "parents": [base_sha]
        }, gh_token=gh_tok)
        gh_req("PATCH", f"/repos/{repo}/git/refs/heads/{branch}", {"sha": cm["sha"], "force": False}, gh_token=gh_tok)
        print(f"[GH-OK] {repo} mis à jour ({cm['sha'][:10]}).")
    else:
        print(f"[GH-OK] {repo} déjà à jour.")


# ==============================================================================
# INTERRUPTEUR GLOBAL DE REGIME : "CONSTRUCTION" (strict) vs "STANDARD" (secours)
# ==============================================================================
MODE_STATION = os.getenv("CH_MODE_STATION", "CONSTRUCTION").strip().upper()

LOG_CONSTRUCTION_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Cache_Live", "construction_errors.log")

def ch_gerer_erreur(contexte: str, err: Exception, rethrow: bool = False):
    """Detecte et affiche toute erreur avec sa position exacte en mode CONSTRUCTION."""
    if MODE_STATION == "CONSTRUCTION":
        tb = traceback.extract_tb(err.__traceback__) if getattr(err, "__traceback__", None) else []
        pos = f"{os.path.basename(tb[-1].filename)}:{tb[-1].lineno} ({tb[-1].name})" if tb else "position_inconnue"
        msg = f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]}] [CONSTRUCTION-ERR] {pos} | {contexte} | {type(err).__name__}: {err}"
        print(msg, flush=True)
        try:
            os.makedirs(os.path.dirname(LOG_CONSTRUCTION_PATH), exist_ok=True)
            with open(LOG_CONSTRUCTION_PATH, "a", encoding="utf-8") as _lf:
                _lf.write(msg + "\n")
        except Exception as _e_ast:
            sys.stderr.write(f"[ERR:config_adresses.py:L174] {_e_ast}\n")
        if rethrow:
            raise err
    return None


def charger_tous_secrets_plateformes() -> dict:
    """Charge et verifie la presence des tokens/DSN (HF, GitHub, Neon, Turso, TiDB, Cron) depuis .env/.env_win/env."""
    env_acc = dict(os.environ)
    for fn in (".env", ".env_win"):
        fp = os.path.join(ROOT, fn)
        if os.path.isfile(fp):
            with open(fp, "r", encoding="utf-8", errors="ignore") as f:
                for line in f:
                    s = line.strip()
                    if s and not s.startswith("#") and "=" in s:
                        k, v = s.split("=", 1)
                        val = v.strip().strip('"').strip("'")
                        if val and not env_acc.get(k.strip()):
                            env_acc[k.strip()] = val
    gh_tok, hf_tok = charger_tokens()
    return {
        "HF_TOKEN": hf_tok,
        "GH_TOKEN": gh_tok,
        "NEON_DSN": env_acc.get("NEON_DATABASE_URL") or env_acc.get("DATABASE_URL") or "",
        "TURSO_URL": env_acc.get("TURSO_DATABASE_URL") or ADRESSES["TURSO_EDGE_URL_DEFAULT"],
        "TURSO_TOKEN": env_acc.get("TURSO_AUTH_TOKEN") or "",
        "TIDB_DSN": env_acc.get("TIDB_DATABASE_URL") or "",
        "CRON_SECRET": env_acc.get("CRON_SECRET") or "",
    }
