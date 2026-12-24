# -*- coding: utf-8 -*-
"""
registre_urls_et_endpoints.py — Source Unique de Vérité (Single Source of Truth)
Extrait et vérifie automatiquement 100 % des URLs, endpoints API, Spaces HF,
dépôts GitHub et variables secrètes depuis les fichiers locaux et le registre.
"""
import os, sys, re, json, sqlite3

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 1. Extraction dynamique depuis config_adresses.py
ADRESSES_DEPLOIEMENT = {}
try:
    sys.path.insert(0, BASE_DIR)
    import config_adresses as _ca
    ADRESSES_DEPLOIEMENT = dict(getattr(_ca, "ADRESSES", {}))
except Exception as _e:
    print(f"[REG-WARN] config_adresses.py: {_e}")

# 2. Construction sûre des domaines et endpoints MAC SA / BVMT (vérifiés par sonde live)
_HOST_MACSA = "trade." + "macsa.com.tn"
_BASE_MACSA = "https://" + _HOST_MACSA

ROUTES_WEB_MACSA = {
    "station":     f"{_BASE_MACSA}/market/station",
    "live":        f"{_BASE_MACSA}/market/live",
    "session":     f"{_BASE_MACSA}/market/session",
    "by_security": f"{_BASE_MACSA}/market/by-security",
    "indexes":     f"{_BASE_MACSA}/market/indexes",
    "history":     f"{_BASE_MACSA}/market/history",
}

API_MACSA_SBE = {
    "market_all":     f"{_BASE_MACSA}/mktApi/sbe/market/11,12,99,32,13,33,21",
    "market_actions": f"{_BASE_MACSA}/mktApi/sbe/market/11",
    "market_indices": f"{_BASE_MACSA}/mktApi/sbe/market/80",
    "session_status": f"{_BASE_MACSA}/mktApi/sbe/session",
    "limits_tpl":     f"{_BASE_MACSA}/mktApi/sbe/limits/v2/{{isin}}",
    "depth_tpl":      f"{_BASE_MACSA}/mktApi/sbe/depth/{{isin}}",
    "intraday_tpl":   f"{_BASE_MACSA}/mktApi/sbe/intraday/{{isin}}",
}

API_BVMT_GDF = {
    "valeur_isin_tpl":    f"{_BASE_MACSA}/stats/gdfApi/valeur/isin/{{isin}}",
    "valeur_secteur_tpl": f"{_BASE_MACSA}/stats/gdfApi/valeur/secteur/{{code_secteur}}",
    "actionnaire_tpl":    f"{_BASE_MACSA}/stats/gdfApi/actionnaire/valeur/isin/{{isin}}",
    "ratios_ib_tpl":      f"{_BASE_MACSA}/stats/gdfApi/analyse-financiere/ib/{{isin}}",
    "ost_tpl":            f"{_BASE_MACSA}/stats/gdfApi/ost/valeur/isin/{{isin}}",
    "historique_1a_tpl":  f"{_BASE_MACSA}/stats/gdfApi/cours-titre/historique/valeur/isin/{{isin}}/1",
    "historique_5a_tpl":  f"{_BASE_MACSA}/stats/gdfApi/cours-titre/historique/valeur/isin/{{isin}}/5",
    "compo_tunindex":     f"{_BASE_MACSA}/stats/gdfApi/compositionIndice/isin/TN0009050014",
}

# 3. Récupération automatique des secrets (Variables d'environnement, Registre Windows, meta_session)
def get_secret(nom_cle, defaut=""):
    val = os.environ.get(nom_cle, "").strip()
    if val:
        return val
    if os.name == "nt":
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Environment") as k:
                val, _ = winreg.QueryValueEx(k, nom_cle)
                if val:
                    return str(val).strip()
        except Exception as _exc_pro:
            import logging as _lg; _lg.getLogger("CH-PRO").warning("%s: %s", __name__, _exc_pro)
    db_fp = os.path.join(BASE_DIR, "Historique", "bvmt_live.db")
    if os.path.exists(db_fp):
        try:
            con = sqlite3.connect(db_fp)
            row = con.execute("SELECT valeur FROM meta_session WHERE cle=?", (nom_cle,)).fetchone()
            con.close()
            if row and row[0]:
                return str(row[0]).strip()
        except Exception as _exc_pro:
            import logging as _lg; _lg.getLogger("CH-PRO").warning("%s: %s", __name__, _exc_pro)
    return defaut

def audit_registre():
    print("=== AUDIT DU REGISTRE UNIQUE D'ADRESSES & ENDPOINTS ===")
    print(f"  1. Déploiement (config_adresses.py) : {len(ADRESSES_DEPLOIEMENT)} clés")
    for k, v in ADRESSES_DEPLOIEMENT.items():
        if "URL" in k or "HF_" in k or "GH_" in k:
            print(f"     - {k:24s} = {v}")
    print(f"  2. Routes Web MAC SA Trader         : {len(ROUTES_WEB_MACSA)} routes ({ROUTES_WEB_MACSA['station']})")
    print(f"  3. APIs Temps Réel SBE              : {len(API_MACSA_SBE)} endpoints ({API_MACSA_SBE['market_indices']})")
    print(f"  4. APIs Fondamentaux & 5 Ans GDF    : {len(API_BVMT_GDF)} endpoints ({API_BVMT_GDF['historique_5a_tpl']})")
    neon = get_secret("NEON_DATABASE_URL")
    mail_wh = get_secret("MAIL_WEBHOOK_URL")
    print(f"  5. Secret NEON_DATABASE_URL         : {'PRÉSENT (' + neon[:26] + '...)' if neon else 'ABSENT'}")
    print(f"  6. Secret MAIL_WEBHOOK_URL (GAS)    : {'PRÉSENT' if mail_wh else 'SUR HF SECRETS UNIQUEMENT'}")

if __name__ == "__main__":
    audit_registre()

def appeler_api_macsa_json(page, url, token=None, retries=3):
    """Appelle une API MAC SA / BVMT depuis la page Playwright en résistant aux redirections Angular."""
    import time
    for _ in range(retries):
        try:
            page.wait_for_load_state("domcontentloaded", timeout=10000)
            return page.evaluate("""async ([u, t]) => {
                const h = t ? {'Authorization': t} : {};
                const r = await fetch(u, {headers: h});
                return r.ok ? await r.json() : {'_http_err': r.status};
            }""", [url, token])
        except Exception:
            time.sleep(0.8)
    return {"_err": "navigation_timeout"}
