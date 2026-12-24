# -*- coding: utf-8 -*-
"""
quant_engine_pro.py — Serveur 1 : Moteur Quantitatif Pur & Collecteur Spécialisé
100 % dédié à l'acquisition BVMT/MAC SA, classification Lee-Ready 6 niveaux,
construction des Vagues Polygonales Chemsi Hafedh, Chandeliers 3D (9 UT),
WOBI 5 Limites (hors-seuils exclus), Microprice (µP) et réconciliation 15h10.
"""
import os, sys, json, time, math, sqlite3
from datetime import datetime, date

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)
import registre_urls_et_endpoints as reg
import storage_engine as se
import live_bus as lb

# ==============================================================================
# 1. CARNET 5 LIMITES RÉGLEMENTAIRE BVMT : WOBI (HORS-SEUILS EXCLUS) & MICROPRICE
# ==============================================================================
def calculer_wobi_et_microprice(limites_achat, limites_vente, seuil_bas=0.0, seuil_haut=0.0):
    """
    Calcule le WOBI pondéré sur 5 limites en excluant strictement les ordres
    posés sur les seuils statiques (seuil_bas / seuil_haut), ainsi que le Microprice (µP).
    """
    poids = [1.0, 0.8, 0.6, 0.4, 0.2]
    nb_hors_seuil = 0

    def _filtrer(lims, est_achat):
        nonlocal nb_hors_seuil
        valides = []
        for l in sorted(lims, key=lambda x: int(x.get("rang", 99))):
            px = float(l.get("prix") or 0)
            qt = int(l.get("qte") or 0)
            if px <= 0 or qt <= 0:
                continue
            if est_achat and seuil_bas > 0 and abs(px - seuil_bas) < 1e-4:
                nb_hors_seuil += 1
                continue
            if (not est_achat) and seuil_haut > 0 and abs(px - seuil_haut) < 1e-4:
                nb_hors_seuil += 1
                continue
            valides.append((px, qt))
        return valides[:5]

    ach_v = _filtrer(limites_achat, True)
    ven_v = _filtrer(limites_vente, False)

    w_ach = sum(qt * poids[i] for i, (_, qt) in enumerate(ach_v))
    w_ven = sum(qt * poids[i] for i, (_, qt) in enumerate(ven_v))
    tot_w = w_ach + w_ven
    wobi_pct = round(((w_ach - w_ven) / tot_w) * 100.0, 1) if tot_w > 0 else 0.0

    microprice = 0.0
    if ach_v and ven_v:
        best_bid, q_bid = ach_v[0]
        best_ask, q_ask = ven_v[0]
        if (q_bid + q_ask) > 0:
            microprice = round((best_bid * q_ask + best_ask * q_bid) / (q_bid + q_ask), 3)

    return {
        "wobi_pct": wobi_pct,
        "microprice": microprice,
        "qte_achat_reg": sum(q for _, q in ach_v),
        "qte_vente_reg": sum(q for _, q in ven_v),
        "nb_hors_seuil": nb_hors_seuil
    }

# ==============================================================================
# 2. SEGMENTATION EN VAGUES POLYGONALES CHEMSI HAFEDH
# ==============================================================================
def construire_vagues_chemsi_hafedh(ticks_classified):
    """
    Segmente les ticks en vagues directionnelles : nouvelle vague déclenchée
    uniquement au changement de sens (ACHAT / VENTE / NEUTRE).
    Calcule le plancher de prix, l'enveloppe volumétrique et les 3 étiquettes.
    """
    if not ticks_classified:
        return []
    vagues = []
    cur = None

    for t in ticks_classified:
        sens = t.get("sens_lr") or "NEUTRE"
        px = float(t.get("cours") or 0)
        qt = float(t.get("qte") or 0)
        hr = str(t.get("heure") or "09:00:00")
        if px <= 0 or qt <= 0:
            continue

        if cur is None or cur["sens"] != sens:
            if cur is not None:
                cur["cmp_vague"] = round(cur["cumul_vol"] / cur["cumul_qte"], 3) if cur["cumul_qte"] > 0 else cur["prix_fin"]
                vagues.append(cur)
            cur = {
                "vague_idx": len(vagues) + 1,
                "sens": sens,
                "heure_deb": hr,
                "heure_fin": hr,
                "prix_deb": px,
                "prix_fin": px,
                "prix_haut": px,
                "prix_bas": px,
                "cumul_qte": qt,
                "cumul_vol": round(px * qt, 3),
                "cmp_vague": px,
                "nb_ticks": 1,
                "sommets": [[hr, px, qt]]
            }
        else:
            cur["heure_fin"] = hr
            cur["prix_fin"] = px
            if px > cur["prix_haut"]: cur["prix_haut"] = px
            if px < cur["prix_bas"]: cur["prix_bas"] = px
            cur["cumul_qte"] += qt
            cur["cumul_vol"] = round(cur["cumul_vol"] + px * qt, 3)
            cur["nb_ticks"] += 1
            cur["sommets"].append([hr, px, cur["cumul_qte"]])

    if cur is not None:
        cur["cmp_vague"] = round(cur["cumul_vol"] / cur["cumul_qte"], 3) if cur["cumul_qte"] > 0 else cur["prix_fin"]
        vagues.append(cur)
    return vagues

# ==============================================================================
# 3. CHANDELIERS 3D MULTI-UT (9 HORIZONS : 5m, 15m, 1h, 1J, 1S, 1M, 3M, 6M, 1A)
# ==============================================================================
def _bucket_cle(seance_iso, heure_str, ut):
    """Calcule la clé de regroupement temporel pour chacune des 9 unités de temps."""
    parts = str(heure_str or "09:00:00").split(":")
    hh = int(parts[0]) if len(parts) > 0 and parts[0].isdigit() else 9
    mm = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 0

    if ut == "5m":
        return f"{seance_iso} {hh:02d}:{(mm // 5) * 5:02d}"
    if ut == "15m":
        return f"{seance_iso} {hh:02d}:{(mm // 15) * 15:02d}"
    if ut == "1h":
        return f"{seance_iso} {hh:02d}:00"
    if ut == "1J":
        return seance_iso
    dt = datetime.strptime(seance_iso[:10], "%Y-%m-%d")
    if ut == "1S":
        iso_y, iso_w, _ = dt.isocalendar()
        return f"{iso_y}-S{iso_w:02d}"
    if ut == "1M":
        return f"{dt.year}-{dt.month:02d}"
    if ut == "3M":
        return f"{dt.year}-T{(dt.month - 1) // 3 + 1}"
    if ut == "6M":
        return f"{dt.year}-S{1 if dt.month <= 6 else 2}"
    if ut == "1A":
        return f"{dt.year}"
    return seance_iso

def agreger_chandeliers_3d_9ut(seance_iso, ticks_classified):
    """
    Produit les Chandeliers 3D Volumétriques (OHLC + Volume total haut + % Agressivité bas)
    sur les 9 unités de temps réglementaires.
    """
    uts = ["5m", "15m", "1h", "1J", "1S", "1M", "3M", "6M", "1A"]
    res = {u: {} for u in uts}

    for t in ticks_classified:
        px = float(t.get("cours") or 0)
        qt = float(t.get("qte") or 0)
        if px <= 0 or qt <= 0:
            continue
        sens = t.get("sens_lr") or "NEUTRE"
        hr = str(t.get("heure") or "09:00:00")
        cap = round(px * qt, 3)

        for u in uts:
            bk = _bucket_cle(seance_iso, hr, u)
            b = res[u].get(bk)
            if b is None:
                b = {
                    "ut": u, "bucket": bk, "open": px, "high": px, "low": px, "close": px,
                    "volume": 0.0, "capitaux": 0.0, "qte_ach": 0.0, "qte_ven": 0.0, "qte_neu": 0.0
                }
                res[u][bk] = b
            else:
                if px > b["high"]: b["high"] = px
                if px < b["low"]: b["low"] = px
                b["close"] = px
            b["volume"] += qt
            b["capitaux"] = round(b["capitaux"] + cap, 3)
            if sens == "ACHAT":
                b["qte_ach"] += qt
            elif sens == "VENTE":
                b["qte_ven"] += qt
            else:
                b["qte_neu"] += qt

    out = {}
    for u in uts:
        arr = []
        for bk in sorted(res[u].keys()):
            b = res[u][bk]
            tot = b["qte_ach"] + b["qte_ven"] + b["qte_neu"]
            b["agressivite_pct"] = round((b["qte_ach"] / tot) * 100.0, 1) if tot > 0 else 50.0
            arr.append(b)
        out[u] = arr
    return out

def calculer_quantite_par_cours_poc(ticks_classified):
    """Calcule l'histogramme Volume par niveau de prix et identifie le POC."""
    by_px = {}
    for t in ticks_classified:
        px = round(float(t.get("cours") or 0), 3)
        qt = float(t.get("qte") or 0)
        if px > 0 and qt > 0:
            by_px[px] = by_px.get(px, 0.0) + qt
    if not by_px:
        return {"poc_prix": 0.0, "poc_qte": 0.0, "niveaux": []}
    poc_px = max(by_px.keys(), key=lambda k: by_px[k])
    niveaux = [{"prix": k, "qte": by_px[k], "est_poc": (k == poc_px)} for k in sorted(by_px.keys(), reverse=True)]
    return {"poc_prix": poc_px, "poc_qte": by_px[poc_px], "niveaux": niveaux}

if __name__ == "__main__":
    # Auto-test complet sur une valeur réelle tirée de Neon PostgreSQL
    conn = se.get_pg_conn()
    with conn.cursor() as cur:
        cur.execute("SELECT seance_iso, valeur FROM ticks_intraday_pro ORDER BY seance_iso DESC LIMIT 1;")
        row = cur.fetchone()
        if row:
            s_iso, val = str(row[0]), row[1]
            cur.execute("SELECT heure, cours, qte, sens_lr, nature_op FROM ticks_intraday_pro WHERE seance_iso=%s AND valeur=%s ORDER BY seq_idx ASC;", (s_iso, val))
            tks = [{"heure": r[0], "cours": r[1], "qte": r[2], "sens_lr": r[3], "nature_op": r[4]} for r in cur.fetchall()]
            vags = construire_vagues_chemsi_hafedh(tks)
            ch9 = agreger_chandeliers_3d_9ut(s_iso, tks)
            poc = calculer_quantite_par_cours_poc(tks)
            wobi = calculer_wobi_et_microprice([{"rang":1,"prix":92.79,"qte":50}], [{"rang":1,"prix":93.00,"qte":213}], 87.15, 98.45)
            print(f"[QUANT-OK] Test réel sur {val} ({s_iso}) : {len(tks)} ticks -> {len(vags)} vagues | 9 UT Chandeliers 3D={list(ch9.keys())} | POC={poc['poc_prix']} ({poc['poc_qte']} titres) | WOBI={wobi['wobi_pct']}% µP={wobi['microprice']}")
    conn.close()
