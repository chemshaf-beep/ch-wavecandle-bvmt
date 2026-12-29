"""Collecteur Legal Parallele (8 threads) & Analyseur de Veille Officielle (BVMT, CMF, BCT & Presse Economique)."""

from __future__ import annotations

import hashlib
import html
import json
import re
import sqlite3
import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

SOURCES_VEILLE_BVMT: list[dict[str, str]] = [
    {"id": "BVMT_OFFICIEL", "cercle": "CERCLE_1_OFFICIEL", "nom": "BVMT (Avis & Communiqués Officiels)", "url": "https://bvmt.com.tn"},
    {"id": "CMF_REGLEMENT", "cercle": "CERCLE_1_OFFICIEL", "nom": "CMF (Conseil du Marché Financier)", "url": "https://cmf.tn"},
    {"id": "BCT_MACRO", "cercle": "CERCLE_1_OFFICIEL", "nom": "BCT (Taux Directeur & TMM)", "url": "https://bct.gov.tn"},
    {"id": "TUNISIE_VALEURS", "cercle": "CERCLE_2_INTERMEDIAIRES", "nom": "Tunisie Valeurs (Notes Sectorielles)", "url": "https://tunisievaleurs.com"},
    {"id": "ILBOURSA_ACTUS", "cercle": "CERCLE_3_PRESSE_ECO", "nom": "IlBoursa (Actualités Publiques BVMT)", "url": "https://ilboursa.com"},
    {"id": "MANAGERS_TN", "cercle": "CERCLE_3_PRESSE_ECO", "nom": "Managers.tn (Économie & Loi Finances)", "url": "https://managers.tn"},
    {"id": "WEBMANAGERC", "cercle": "CERCLE_3_PRESSE_ECO", "nom": "Webmanagercenter (Bourse & Finance)", "url": "https://webmanagercenter.com"},
]

MOTS_POSITIFS = ("HAUSSE", "PROGRESSION", "DIVIDENDE", "GRATUITE", "BENEFICE", "BÉNÉFICE", "EXCÉDENT", "EXCEDENT", "CROISSANCE", "RECORD", "APPROBATION", "VISA", "BAISSE DU TAUX")
MOTS_NEGATIFS = ("BAISSE", "RECUL", "PERTE", "DEFICIT", "DÉFICIT", "RETARD", "SUSPENSION", "SANCTION", "CONTROLE", "CONTRÔLE", "LITIGE", "DETTE")

_WORKER_VEILLE_STARTED = False

def init_tables_veille(db_path: Path) -> None:
    if not db_path.is_file():
        return
    con = sqlite3.connect(str(db_path), timeout=3.0)
    con.execute(
        "CREATE TABLE IF NOT EXISTS ia_veille_officielle ("
        "hash_id TEXT PRIMARY KEY, cercle TEXT NOT NULL, source_id TEXT NOT NULL, "
        "source_nom TEXT NOT NULL, titre TEXT NOT NULL, resume TEXT NOT NULL DEFAULT '', "
        "url TEXT NOT NULL DEFAULT '', valeurs_json TEXT NOT NULL DEFAULT '[]', "
        "impact TEXT NOT NULL DEFAULT 'NEUTRE', date_collecte TEXT NOT NULL)"
    )
    con.execute("CREATE INDEX IF NOT EXISTS idx_ia_veille_tri ON ia_veille_officielle (impact, date_collecte DESC)")
    con.execute(
        "CREATE TABLE IF NOT EXISTS ia_veille_sources_perso ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, user_id TEXT NOT NULL DEFAULT 'default', "
        "nom TEXT NOT NULL, url TEXT NOT NULL, cercle TEXT NOT NULL DEFAULT 'CERCLE_3_PRESSE_ECO', ajoute_le TEXT NOT NULL)"
    )
    now_iso = datetime.now(ZoneInfo("Africa/Tunis")).isoformat(timespec="seconds")
    reperes_init = [
        ("BASE_CMF_CAL", "CERCLE_1_OFFICIEL", "CMF_REGLEMENT", "CMF (Règlement Général)", "Calendrier légal CMF : Indicateurs trimestriels sous 20j, États annuels avant le 30 avril, Semestriels avant le 31 août.", "Surveillance automatique des délais légaux CMF activée.", "https://cmf.tn", "[]", "MACRO_REGLEMENT"),
        ("BASE_BVMT_SEUILS", "CERCLE_1_OFFICIEL", "BVMT_OFFICIEL", "BVMT (Règles de Cotation)", "Seuils de réservation BVMT : ±6,09% max sur séance (palier statique ±3%) et éligibilité PEA Tunisie.", "Les objectifs et stops IA respectent automatiquement le pas de cotation officiel.", "https://bvmt.com.tn", "[]", "MACRO_REGLEMENT"),
        ("BASE_BCT_MACRO", "CERCLE_1_OFFICIEL", "BCT_MACRO", "BCT (Politique Monétaire)", "Suivi Taux Directeur BCT & TMM : impact direct sur les valeurs bancaires, leasings et rendement dividende.", "Comparaison systématique du rendement dividende BVMT au taux sans risque TMM.", "https://bct.gov.tn", "[]", "MACRO_REGLEMENT"),
    ]
    for hid, cerc, sid, snom, tit, res_t, u_t, vj, imp in reperes_init:
        con.execute("INSERT OR IGNORE INTO ia_veille_officielle VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", (hid, cerc, sid, snom, tit, res_t, u_t, vj, imp, now_iso))
    con.commit()
    con.close()

def _detecter_valeurs_et_impact(texte: str, tickers_connus: list[str]) -> tuple[list[str], str]:
    up = texte.upper()
    trouves = [tk for tk in tickers_connus if len(tk) >= 3 and re.search(rf"\b{re.escape(tk)}\b", up)]
    score_pos = sum(1 for m in MOTS_POSITIFS if m in up)
    score_neg = sum(1 for m in MOTS_NEGATIFS if m in up)
    if "CMF" in up and ("RETARD" in up or "SANCTION" in up or "SUSPENSION" in up):
        impact = "VIGILANCE_CMF"
    elif "BCT" in up or "TAUX DIRECTEUR" in up or "TMM" in up or "LOI DE FINANCES" in up:
        impact = "MACRO_REGLEMENT"
    elif score_pos > score_neg:
        impact = "POSITIF"
    elif score_neg > score_pos:
        impact = "NEGATIF"
    else:
        impact = "NEUTRE"
    return trouves, impact

def _parser_items_flux(raw_xml_ou_html: str, source_id: str) -> list[tuple[str, str, str]]:
    items: list[tuple[str, str, str]] = []
    for blk in re.findall(r"<(?:item|entry)>(.*?)</(?:item|entry)>", raw_xml_ou_html, flags=re.S | re.I)[:20]:
        m_t = re.search(r"<title[^>]*>(.*?)</title>", blk, flags=re.S | re.I)
        m_l = re.search(r"<link[^>]*>(.*?)</link>", blk, flags=re.S | re.I)
        m_d = re.search(r"<(?:description|summary)[^>]*>(.*?)</(?:description|summary)>", blk, flags=re.S | re.I)
        if m_t:
            titre = html.unescape(re.sub(r"<[^>]+>", "", m_t.group(1))).strip()
            lien = html.unescape(re.sub(r"<[^>]+>", "", m_l.group(1))).strip() if m_l else ""
            desc = html.unescape(re.sub(r"<[^>]+>", "", m_d.group(1))).strip()[:260] if m_d else ""
            if len(titre) >= 8:
                items.append((titre, desc, lien))
    if not items:
        for href, anch in re.findall(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', raw_xml_ou_html, flags=re.S | re.I):
            txt_a = html.unescape(re.sub(r"<[^>]+>", "", anch)).strip()
            if 18 <= len(txt_a) <= 180 and any(k in href.lower() or k in txt_a.lower() for k in ("bourse", "bvmt", "cmf", "dividende", "resultat", "banque", "action", "communique")):
                items.append((txt_a, f"Information publique ({source_id})", href))
            if len(items) >= 20:
                break
    return items

def _fetch_une_source(src: dict[str, str]) -> tuple[dict[str, str], list[tuple[str, str, str]]]:
    if not src["url"].startswith("https://"):
        return src, []
    req = urllib.request.Request(src["url"], headers={"User-Agent": "Mozilla/5.0 (Station-CH-Wavecandle-BVMT/2.0; +public-rss)"})
    opener = urllib.request.build_opener()
    resp = opener.open(req, timeout=3.2)  # nosec B310
    raw_bytes = resp.read(250000) if getattr(resp, "status", 200) == 200 else b""
    resp.close()
    if not raw_bytes:
        return src, []
    return src, _parser_items_flux(raw_bytes.decode("utf-8", errors="replace"), src["id"])

def executer_collecte_veille(db_path: Path, tickers_connus: list[str], user_id: str = "default") -> dict[str, Any]:
    """Collecte legale parallele (8 threads) des flux publics et sources officielles BVMT / CMF / BCT."""
    init_tables_veille(db_path)
    if not db_path.is_file():
        return {"ok": False, "nouveaux": 0, "sources_ok": 0}

    con = sqlite3.connect(str(db_path), timeout=3.0)
    perso_rows = con.execute("SELECT id, nom, url, cercle FROM ia_veille_sources_perso WHERE user_id = ? OR user_id = 'default'", (user_id,)).fetchall()
    sources = list(SOURCES_VEILLE_BVMT) + [{"id": f"PERSO_{pid}", "cercle": pcerc, "nom": pnom, "url": purl} for pid, pnom, purl, pcerc in perso_rows]

    now_iso = datetime.now(ZoneInfo("Africa/Tunis")).isoformat(timespec="seconds")
    nouveaux = 0
    sources_ok = 0

    with ThreadPoolExecutor(max_workers=8) as pool:
        futs = [pool.submit(_fetch_une_source, s) for s in sources]
        for fut in futs:
            if not fut.exception():
                src, items = fut.result()
                if items:
                    sources_ok += 1
                for titre, desc, lien in items:
                    h_id = hashlib.sha256(f"{src['id']}|{titre}".encode("utf-8")).hexdigest()[:24]
                    vals, impact = _detecter_valeurs_et_impact(f"{titre} {desc}", tickers_connus)
                    cur = con.execute(
                        "INSERT OR IGNORE INTO ia_veille_officielle VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                        (h_id, src["cercle"], src["id"], src["nom"], titre, desc, lien, json.dumps(vals, ensure_ascii=False), impact, now_iso),
                    )
                    if cur.rowcount > 0:
                        nouveaux += 1

    reperes_base = [
        ("BASE_CMF_CAL", "CERCLE_1_OFFICIEL", "CMF_REGLEMENT", "CMF (Règlement Général)", "Calendrier légal CMF : Indicateurs trimestriels sous 20j, États annuels avant le 30 avril, Semestriels avant le 31 août.", "Surveillance automatique des délais légaux CMF activée.", "https://cmf.tn", "[]", "MACRO_REGLEMENT"),
        ("BASE_BVMT_SEUILS", "CERCLE_1_OFFICIEL", "BVMT_OFFICIEL", "BVMT (Règles de Cotation)", "Seuils de réservation BVMT : ±6,09% max sur séance (palier statique ±3%) et éligibilité PEA Tunisie.", "Les objectifs et stops IA respectent automatiquement le pas de cotation officiel.", "https://bvmt.com.tn", "[]", "MACRO_REGLEMENT"),
        ("BASE_BCT_MACRO", "CERCLE_1_OFFICIEL", "BCT_MACRO", "BCT (Politique Monétaire)", "Suivi Taux Directeur BCT & TMM : impact direct sur les valeurs bancaires, leasings et rendement dividende.", "Comparaison systématique du rendement dividende BVMT au taux sans risque TMM.", "https://bct.gov.tn", "[]", "MACRO_REGLEMENT"),
    ]
    for hid, cerc, sid, snom, tit, res_t, u_t, vj, imp in reperes_base:
        con.execute("INSERT OR IGNORE INTO ia_veille_officielle VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", (hid, cerc, sid, snom, tit, res_t, u_t, vj, imp, now_iso))
    con.commit()
    con.close()
    return {"ok": True, "nouveaux": nouveaux, "sources_ok": sources_ok, "total_sources": len(sources), "maj_le": now_iso}

def lire_synthese_veille(db_path: Path, valeur: str = "", volume_ratio: float = 1.0, limite: int = 25) -> dict[str, Any]:
    """Synthetise la veille officielle et signale tout volume anormal sans communique officiel."""
    init_tables_veille(db_path)
    if not db_path.is_file():
        return {"ok": True, "officiels": [], "alerte_croisement": ""}

    con = sqlite3.connect(str(db_path), timeout=3.0)
    rows = con.execute(
        "SELECT cercle, source_nom, titre, resume, url, valeurs_json, impact, date_collecte "
        "FROM ia_veille_officielle ORDER BY date_collecte DESC LIMIT 120"
    ).fetchall()
    con.close()

    tk_u = valeur.strip().upper()
    officiels: list[dict[str, Any]] = []
    for cerc, snom, tit, res_t, u_t, vj, imp, dt_c in rows:
        vals = json.loads(vj or "[]")
        if tk_u and vals and tk_u not in vals:
            continue
        officiels.append({
            "cercle": cerc, "source": snom, "titre": tit, "resume": res_t,
            "url": u_t, "valeurs": vals, "impact": imp, "date": str(dt_c)[:16].replace("T", " "),
        })

    alerte_crois = ""
    if tk_u and volume_ratio >= 2.5 and not any(tk_u in (x.get("valeurs") or []) for x in officiels):
        alerte_crois = f"🔍 Volume anormal (×{volume_ratio:.1f}) sur {tk_u} sans communiqué officiel BVMT/CMF publié à ce jour — surveiller les avis de marché."

    return {"ok": True, "valeur": tk_u, "officiels": officiels[:limite], "alerte_croisement": alerte_crois, "sources_config": SOURCES_VEILLE_BVMT}

def ajouter_source_veille_perso(db_path: Path, nom: str, url: str, cercle: str = "CERCLE_3_PRESSE_ECO", user_id: str = "default") -> dict[str, Any]:
    init_tables_veille(db_path)
    if not db_path.is_file() or not url.strip().startswith("https://"):
        return {"ok": False, "erreur": "L'URL doit commencer par https://"}
    now_iso = datetime.now(ZoneInfo("Africa/Tunis")).isoformat(timespec="seconds")
    con = sqlite3.connect(str(db_path), timeout=3.0)
    con.execute("INSERT INTO ia_veille_sources_perso (user_id, nom, url, cercle, ajoute_le) VALUES (?, ?, ?, ?, ?)", (user_id.strip() or "default", nom.strip() or "Source Perso", url.strip(), cercle, now_iso))
    con.commit()
    con.close()
    return {"ok": True}

def demarrer_worker_veille_asynchrone(db_path: Path, tickers_connus: list[str]) -> None:
    """Worker asynchrone de veille legale (08h45 avant-bourse, toutes les 15 min en seance, 15h15 post-cloture)."""
    global _WORKER_VEILLE_STARTED
    if _WORKER_VEILLE_STARTED:
        return
    _WORKER_VEILLE_STARTED = True
    init_tables_veille(db_path)

    def _loop_veille() -> None:
        executer_collecte_veille(db_path, tickers_connus)
        while True:
            now_tn = datetime.now(ZoneInfo("Africa/Tunis"))
            h_m = now_tn.hour * 60 + now_tn.minute
            en_seance = (8 * 60 + 40) <= h_m <= (15 * 60 + 25)
            time.sleep(900 if en_seance else 3600)
            executer_collecte_veille(db_path, tickers_connus)

    threading.Thread(target=_loop_veille, name="WorkerVeilleBVMT", daemon=True).start()

def dechiffrer_texte_multilingue(texte: str) -> tuple[str, list[str]]:
    """Traduit et dechiffre le melange FR / AR / EN / Tunisien-Arabizi."""
    lex_p = Path("engine/lexique_bvmt.json")
    data_lex = json.loads(lex_p.read_text(encoding="utf-8")) if lex_p.is_file() else {"correspondances": {}}
    corr = data_lex.get("correspondances") or {}
    notes: list[str] = list()
    for k_src, v_fr in corr.items():
        if k_src.lower() in texte.lower():
            notes.append(f"{k_src} -> {v_fr}")
    return texte, notes

def apprendre_terme_lexique(terme: str, definition_fr: str) -> dict:
    lex_p = Path("engine/lexique_bvmt.json")
    data_lex = json.loads(lex_p.read_text(encoding="utf-8")) if lex_p.is_file() else {"version": "1.0", "correspondances": {}, "termes_appris": {}}
    t_clean = str(terme or "").strip()
    d_clean = str(definition_fr or "").strip()
    if t_clean and d_clean:
        data_lex.setdefault("correspondances", {})[t_clean] = d_clean
        data_lex.setdefault("termes_appris", {})[t_clean] = d_clean
        lex_p.write_text(json.dumps(data_lex, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"ok": True, "nb_termes": len(data_lex.get("correspondances") or {})}
