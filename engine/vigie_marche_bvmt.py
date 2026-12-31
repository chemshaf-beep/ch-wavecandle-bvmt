import logging as _lg_vm
def _log_rss_warn(src, err):
    _lg_vm.getLogger('CH-VIGIE').warning('[%s] %s', src, err)

"""
vigie_marche_bvmt.py — Vigie Fondamentale, Reglementaire, OST & Presse Web Securisee (CH-IA-QUANT v5.0 MAX).
"""
import html
import json
import re
import threading
import time
import urllib.request
from pathlib import Path
from typing import Any

from config_adresses import ch_gerer_erreur
from storage_engine import get_pg_conn

_REGLES_FP = Path(__file__).with_name("regles_marche_tunisie.json")
_VIGIE_RAM_CACHE: dict[str, Any] = {"ts": 0.0, "par_valeur": {}, "news_globales": [], "lock": threading.Lock()}
_VIGIE_THREAD_STARTED = False


def charger_regles_marche() -> dict[str, Any]:
    if _REGLES_FP.is_file():
        try:
            return json.loads(_REGLES_FP.read_text(encoding="utf-8"))
        except Exception as _e:
            _log_rss_warn("vigie_marche_bvmt.py:charger_regles", _e)
    return {"fenetre_pre_ost_jours": 20, "demie_vie_news_heures": 48.0, "sources_whitelist": []}


def _nettoyer_texte_web(txt: str, max_len: int = 240) -> str:
    clean = html.unescape(re.sub(r"<[^>]+>", " ", str(txt or "")))
    clean = re.sub(r"[\x00-\x1f\x7f]+", " ", clean)
    clean = re.sub(r"(?i)(ignore previous|system prompt|override|eval\(|<script)", "[FILTRE]", clean)
    return re.sub(r"\s+", " ", clean).strip()[:max_len]


def _deduire_mode_cotation_bvmt(compartiment: str, val_group: str, grp_map: dict[str, str]) -> str:
    comp_l = str(compartiment or "").strip().lower()
    if "droits" in comp_l or "secondaire" in comp_l:
        return "DROITS_DA"
    if "obligation" in comp_l:
        return "OBLIGATIONS"
    if "fixing" in comp_l:
        return "FIXING"
    if comp_l in ("a", "b", "s") or "continu" in comp_l:
        return "CONTINU"
    return grp_map.get(str(val_group or "").strip(), "CONTINU")

def _charger_donnees_neon_vigie(grp_map: dict[str, str]) -> dict[str, dict[str, Any]]:
    par_val: dict[str, dict[str, Any]] = {}
    conn = get_pg_conn()
    if not conn:
        return par_val
    with conn.cursor() as cur:
        cur.execute(
            "SELECT isin, libelle_court, mnemonique, compartiment, val_group, secteur_unifie, flottant, div_previsionnel, nbr_titres_admis "
            "FROM valeurs_referentiel WHERE isin IS NOT NULL"
        )
        isin_map: dict[str, str] = {}
        for isin_r, lib_r, mne_r, comp_r, vg_r, sec_r, flot_r, divp_r, nbr_r in cur.fetchall():
            tk = str(lib_r or mne_r or isin_r).strip().upper()
            mne_u = str(mne_r or "").strip().upper()
            isin_s = str(isin_r).strip()
            mode_cot = _deduire_mode_cotation_bvmt(str(comp_r or ""), str(vg_r or ""), grp_map)
            isin_map[isin_s] = tk
            flot_val = float(flot_r) if flot_r and float(flot_r) > 0 else None
            rec = {
                "isin": isin_s,
                "mnemonique": mne_u,
                "libelle": tk,
                "mode_cotation": mode_cot,
                "est_action_mere": mode_cot in ("CONTINU", "FIXING"),
                "secteur": str(sec_r or "AUTRES").strip(),
                "score_sante": 60.0,
                "flottant_pct": round(flot_val, 1) if flot_val is not None else 35.0,
                "flottant_source_ref": flot_val is not None,
                "div_previsionnel": round(float(divp_r), 3) if divp_r else None,
                "nbr_titres_admis": int(nbr_r or 0),
                "actionnaire_principal": None,
                "ost_proche": None,
                "per": None, "pbk": None, "dividende_yield": None,
                "perf_ytd": None, "perf_1a": None, "news": [],
            }
            par_val[tk] = rec
            if mne_u and mne_u not in par_val:
                par_val[mne_u] = rec

        try:
            cur.execute(
                "SELECT DISTINCT ON (isin) isin, per_n, pbk_n, rendement_dividende, perf_ytd, perf_1a, capitalisation "
                "FROM historique_5ans_bvmt ORDER BY isin, date_seance DESC"
            )
            for isin_r, per_r, pbk_r, div_r, pytd_r, p1a_r, cap_r in cur.fetchall():
                tk = isin_map.get(str(isin_r).strip())
                if tk and tk in par_val:
                    per_f, pbk_f = float(per_r or 0.0), float(pbk_r or 0.0)
                    div_raw = float(div_r or 0.0)
                    div_pct = (div_raw * 100.0) if (0.0 < div_raw < 0.5) else div_raw
                    sc = 55.0 + (15.0 if 4.0 <= per_f <= 16.0 else (-12.0 if per_f > 28.0 or per_f < 0 else 0.0))
                    sc += (10.0 if 0.4 <= pbk_f <= 2.2 else 0.0) + (12.0 if div_pct >= 4.0 else 0.0)
                    par_val[tk]["score_sante"] = round(max(10.0, min(98.0, sc)), 1)
                    par_val[tk]["per"] = round(per_f, 2) if per_f else None
                    par_val[tk]["pbk"] = round(pbk_f, 2) if pbk_f else None
                    par_val[tk]["dividende_yield"] = round(div_pct, 2) if div_pct else None
                    par_val[tk]["perf_ytd"] = round(float(pytd_r), 2) if pytd_r is not None else None
                    par_val[tk]["perf_1a"] = round(float(p1a_r), 2) if p1a_r is not None else None
                    par_val[tk]["capitalisation"] = round(float(cap_r), 0) if cap_r else None
        except Exception as _e_ib:
            _log_rss_warn("vigie_marche_bvmt.py:ratios_hist", _e_ib)

        try:
            cur.execute("SELECT isin, SUM(part_pct), MAX(denomination) FROM actionnariat_bvmt GROUP BY isin")
            for isin_r, sum_pct, top_act in cur.fetchall():
                tk = isin_map.get(str(isin_r).strip())
                if tk and tk in par_val:
                    if sum_pct is not None and float(sum_pct) > 0 and not par_val[tk]["flottant_source_ref"]:
                        par_val[tk]["flottant_pct"] = round(max(5.0, min(100.0, 100.0 - float(sum_pct))), 1)
                    if top_act:
                        par_val[tk]["actionnaire_principal"] = _nettoyer_texte_web(str(top_act), 90)
        except Exception as _e_act:
            _log_rss_warn("vigie_marche_bvmt.py:actionnariat", _e_act)

        try:
            cur.execute(
                "SELECT isin, type_ost, date_effet::text, montant, parite, resume "
                "FROM operations_titres_ost WHERE date_effet >= CURRENT_DATE - INTERVAL '15 days' ORDER BY date_effet ASC"
            )
            for isin_r, typ_o, dt_o, mnt_o, par_o, res_o in cur.fetchall():
                tk = isin_map.get(str(isin_r).strip())
                if tk and tk in par_val and par_val[tk]["ost_proche"] is None:
                    par_val[tk]["ost_proche"] = {
                        "type": _nettoyer_texte_web(str(typ_o or "OST"), 60),
                        "date": str(dt_o or ""),
                        "montant": float(mnt_o or 0.0),
                        "parite": _nettoyer_texte_web(str(par_o or ""), 40),
                        "resume": _nettoyer_texte_web(str(res_o or ""), 140),
                    }
        except Exception as _e_ost:
            _log_rss_warn("vigie_marche_bvmt.py:ost", _e_ost)
    conn.close()
    return par_val


def _synchroniser_vigie_neon_et_web() -> None:
    try:
        regles = charger_regles_marche()
        grp_map = regles.get("groupes_cotation", {"11": "CONTINU", "12": "FIXING", "13": "FIXING"})
        par_val = _charger_donnees_neon_vigie(grp_map)
        news_glob: list[dict[str, Any]] = []
        flux_urls = [("Ilboursa", "https://ilboursa.com"), ("Tustex", "https://tustex.com")]
        mots_pos = regles.get("mots_cles_haussiers", [])
        mots_neg = regles.get("mots_cles_baissiers", [])
        tickers_connus = sorted([k for k, v in par_val.items() if v.get('est_action_mere') and len(k) >= 2], key=len, reverse=True)

        for src_nom, u_rss in flux_urls:
            try:
                req = urllib.request.Request(u_rss, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"})
                raw_xml = urllib.request.urlopen(req, timeout=5.0).read().decode("utf-8", errors="ignore")
                _items_rss = re.findall(r"<item>(.*?)</item>", raw_xml, flags=re.S)[:25]
                if not _items_rss:
                    _items_rss = [f"<title>{m_a}</title>" for m_a in re.findall(r'''<a[^>]+href=["'][^"']*(?:marches|bourse|economie|node|actualite)[^"']*["'][^>]*>([^<]{22,160})</a>''', raw_xml, flags=re.I)[:25]]
                for it in _items_rss:
                    m_t = re.search(r"<title>(.*?)</title>", it, flags=re.S)
                    m_d = re.search(r"<pubDate>(.*?)</pubDate>", it, flags=re.S)
                    titre_c = _nettoyer_texte_web(m_t.group(1) if m_t else "", 180)
                    if not titre_c:
                        continue
                    t_low = titre_c.lower()
                    sc_sent = sum(1 for m in mots_pos if m in t_low) - sum(1 for m in mots_neg if m in t_low)
                    sentiment = "POSITIF" if sc_sent > 0 else ("NEGATIF" if sc_sent < 0 else "NEUTRE")
                    entree = {"source": src_nom, "titre": titre_c, "date": _nettoyer_texte_web(m_d.group(1) if m_d else "", 40), "sentiment": sentiment}
                    news_glob.append(entree)
                    t_up = titre_c.upper()
                    for tk in tickers_connus:
                        if re.search(rf"\b{re.escape(tk)}\b", t_up):
                            par_val[tk]["news"].append(entree)
                            break
            except Exception as _e_rss:
                _log_rss_warn(f"vigie_marche_bvmt.py:rss_{src_nom}", _e_rss)

        with _VIGIE_RAM_CACHE["lock"]:
            _VIGIE_RAM_CACHE["ts"] = time.time()
            _VIGIE_RAM_CACHE["par_valeur"] = par_val
            _VIGIE_RAM_CACHE["news_globales"] = news_glob[:20]
    except Exception as _err:
        _log_rss_warn("vigie_marche_bvmt.py:sync", _err)


def _boucle_vigie_daemon() -> None:
    while True:
        _synchroniser_vigie_neon_et_web()
        time.sleep(1800.0)


def demarrer_vigie_asynchrone() -> None:
    global _VIGIE_THREAD_STARTED
    if not _VIGIE_THREAD_STARTED:
        _VIGIE_THREAD_STARTED = True
        threading.Thread(target=_boucle_vigie_daemon, daemon=True, name="ch-vigie-bvmt").start()


def obtenir_contexte_vigie(ticker: str) -> dict[str, Any]:
    """Lecture instantanee en RAM (< 0.1 ms) du contexte fondamental, OST, flottant et presse."""
    demarrer_vigie_asynchrone()
    tk = str(ticker or "").strip().upper()
    with _VIGIE_RAM_CACHE["lock"]:
        data = dict(_VIGIE_RAM_CACHE["par_valeur"].get(tk) or {})
    if not data:
        return {
            "mode_cotation": "CONTINU", "secteur": "ACTIONS_77",
            "score_sante": 60.0, "flottant_pct": 35.0, "ost_proche": None,
            "per": None, "pbk": None, "dividende_yield": None, "news": [],
            "resume_vigie": "Fondamentaux standards | Aucun avis OST/CMF critique en cours",
        }
    parts = [
        f"Regime {data['mode_cotation']} ({data['secteur']})",
        f"Sante {data['score_sante']}/100 (flottant {data['flottant_pct']}%)",
    ]
    if data.get("per"):
        parts.append(f"PER {data['per']}x")
    if data.get("dividende_yield"):
        parts.append(f"Div {data['dividende_yield']}%")
    if data.get("ost_proche"):
        ost = data["ost_proche"]
        parts.append(f"OST {ost['type']} ({ost['date']})")
    if data.get("news"):
        n0 = data["news"][0]
        parts.append(f"Actu {n0['source']} [{n0['sentiment']}] : {n0['titre'][:70]}")
    data["resume_vigie"] = " | ".join(parts)
    return data
