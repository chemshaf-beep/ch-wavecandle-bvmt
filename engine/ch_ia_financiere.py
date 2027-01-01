"""
ch_ia_financiere.py — Moteur d'Intelligence Artificielle Financiere BVMT (CH-IA-QUANT v4.1).
Methode Chemsi Hafedh : Lee-Ready T-1, Vagues Polygonales Natives, Carnet 5 Limites + Repli Cloture,
Processus de Hawkes HFT, 5 Regimes de Markov BVMT, Memoire Walk-Forward 5 ans & Scanner 77 Actions.
"""
import json
import os
import math
import sqlite3
import time
from pathlib import Path
from typing import Any

import numpy as np

from config_adresses import ch_gerer_erreur

REGIMES_BVMT = (
    "ACCUMULATION_SILENCIEUSE",
    "DISTRIBUTION_INSTITUTIONNELLE",
    "IMPULSION_CASSURE",
    "COMPRESSION_ILLIQUIDITE",
    "STRESS_PROXIMITE_SEUIL",
)

def _clamp(val: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, float(val)))

def _sens_tick_lee_ready_t1(row: dict[str, Any]) -> float:
    """Determine le sens acheteur (+1) / vendeur (-1) / neutre (0) selon la regle Lee-Ready sur carnet T-1."""
    nat = str(row.get("nature_operation") or "").upper()
    if "BLOC" in nat or "NEUTRE" in nat:
        return 0.0
    cours = float(row.get("cours") or 0.0)
    t1_a = float(row.get("t1_achat") or 0.0)
    t1_v = float(row.get("t1_vente") or 0.0)
    if t1_v > 0.0 and cours >= t1_v:
        return 1.0
    if t1_a > 0.0 and cours <= t1_a:
        return -1.0
    if t1_a > 0.0 and t1_v > 0.0:
        mid = 0.5 * (t1_a + t1_v)
        return 1.0 if cours > mid else (-1.0 if cours < mid else 0.0)
    var = float(row.get("variation") or 0.0)
    return 1.0 if var > 0 else (-1.0 if var < 0 else 0.0)

def calculer_ofi_multi_niveaux(
    carnet_rows: list[dict[str, Any]],
    fallback_qt_a: float = 0.0,
    fallback_qt_v: float = 0.0,
) -> dict[str, Any]:
    """Calcule l'Order Flow Imbalance (OFI) sur les 5 limites BVMT avec repli sur le carnet de cloture."""
    poids = np.array([1.0, 0.65, 0.42, 0.27, 0.18], dtype=np.float64)
    q_bid = np.zeros(5, dtype=np.float64)
    q_ask = np.zeros(5, dtype=np.float64)
    for r in carnet_rows:
        rg = int(r.get("rang") or 0)
        if 1 <= rg <= 5:
            qte = float(r.get("quantite") or 0.0)
            s = str(r.get("sens") or "").upper()
            if s.startswith("A"):
                q_bid[rg - 1] += qte
            elif s.startswith("V"):
                q_ask[rg - 1] += qte
    source = "CARNET_5L_LIVE"
    if float(np.sum(q_bid) + np.sum(q_ask)) <= 0.0 and (fallback_qt_a > 0.0 or fallback_qt_v > 0.0):
        q_bid[0] = max(0.0, float(fallback_qt_a))
        q_ask[0] = max(0.0, float(fallback_qt_v))
        source = "CARNET_CLOTURE_L1"
    bid_w = float(np.sum(q_bid * poids))
    ask_w = float(np.sum(q_ask * poids))
    tot_w = bid_w + ask_w
    if tot_w <= 0.0:
        return {"ofi_norm": 0.0, "wobi": 0.5, "pression": "NEUTRE", "profondeur_bid": 0.0, "profondeur_ask": 0.0, "source": "VIDE"}
    wobi = bid_w / tot_w
    ofi_norm = float(np.clip((bid_w - ask_w) / tot_w, -1.0, 1.0))
    pression = "ACHETEUSE" if ofi_norm > 0.18 else ("VENDEUSE" if ofi_norm < -0.18 else "EQUILIBREE")
    return {
        "ofi_norm": round(ofi_norm, 4),
        "wobi": round(wobi, 4),
        "pression": pression,
        "profondeur_bid": round(float(np.sum(q_bid)), 2),
        "profondeur_ask": round(float(np.sum(q_ask)), 2),
        "source": source,
    }


def calculer_intensite_hawkes(vagues: list[dict[str, Any]], alpha: float = 0.62, beta: float = 1.35) -> dict[str, Any]:
    """Mesure l'auto-excitation HFT des flux (Processus de Hawkes) sur les vagues polygonales natives."""
    if not vagues:
        return {"intensite_hawkes": 0.0, "ratio_excitation": 0.0, "biais_hawkes": 0.0, "cascade_active": False, "nb_vagues": 0}
    vols = np.array([abs(float(v.get("cumul_vol") or v.get("cumul_qte") or 1.0)) for v in vagues[-30:]], dtype=np.float64)
    sens = np.array([1.0 if str(v.get("sens") or "").upper().startswith(("A", "H", "B")) else (-1.0 if str(v.get("sens") or "").upper().startswith(("V", "B_V")) else 0.0) for v in vagues[-30:]], dtype=np.float64)
    v_med = max(float(np.median(vols)) if len(vols) > 0 else 1.0, 1.0)
    lam = 0.25
    lam_pos = 0.0
    lam_neg = 0.0
    for idx in range(len(vols)):
        imp = min(3.0, vols[idx] / v_med)
        lam = 0.25 + (lam - 0.25) * math.exp(-beta) + alpha * imp
        if sens[idx] > 0:
            lam_pos = lam_pos * math.exp(-beta) + alpha * imp
        elif sens[idx] < 0:
            lam_neg = lam_neg * math.exp(-beta) + alpha * imp
    ratio_exc = _clamp((lam - 0.25) / 2.5)
    biais_hawkes = float(np.clip((lam_pos - lam_neg) / max(lam_pos + lam_neg, 1e-6), -1.0, 1.0))
    return {
        "intensite_hawkes": round(lam, 4),
        "ratio_excitation": round(ratio_exc, 4),
        "biais_hawkes": round(biais_hawkes, 4),
        "cascade_active": bool(ratio_exc >= 0.45),
        "nb_vagues": len(vagues),
    }

def analyser_smart_money_footprint(ticks: list[dict[str, Any]], volume_moyen_20j: float, diff_vol_nette_syn: float = 0.0) -> dict[str, Any]:
    """Segmente l'empreinte des ordres (Retail vs Algo TWAP vs Sweep Institutionnel vs Gros Blocs)."""
    if not ticks:
        return {"score_institutionnel": 0.0, "part_smart_money_pct": 0.0, "ratio_volume_20j": 0.0, "signature": "INACTIVE", "delta_net_tnd": 0.0}
    qtes = np.array([abs(float(t.get("delta_qte") or 0.0)) for t in ticks], dtype=np.float64)
    prix = np.array([float(t.get("cours") or 0.0) for t in ticks], dtype=np.float64)
    sens = np.array([_sens_tick_lee_ready_t1(t) for t in ticks], dtype=np.float64)
    capitaux = qtes * prix
    tot_cap = float(np.sum(capitaux))
    if tot_cap <= 0.0:
        return {"score_institutionnel": 0.0, "part_smart_money_pct": 0.0, "ratio_volume_20j": 0.0, "signature": "INACTIVE", "delta_net_tnd": 0.0}
    cap_inst = float(np.sum(capitaux[capitaux >= 25000.0]))
    part_inst = _clamp(cap_inst / tot_cap)
    delta_net_tnd = float(np.sum(capitaux * sens)) if np.any(sens != 0.0) else float(diff_vol_nette_syn)
    ratio_vol = float(np.sum(qtes)) / max(volume_moyen_20j, 1.0)
    score_inst = _clamp(0.55 * part_inst + 0.45 * _clamp(ratio_vol / 2.2))
    if score_inst >= 0.50 and delta_net_tnd > 0:
        sig = "ACCUMULATION_INSTITUTIONNELLE"
    elif score_inst >= 0.50 and delta_net_tnd < 0:
        sig = "DISTRIBUTION_INSTITUTIONNELLE"
    elif ratio_vol < 0.25:
        sig = "ILLIQUIDITE_RETAIL"
    else:
        sig = "FLUX_MIXTE_EQUILIBRE"
    return {
        "score_institutionnel": round(score_inst, 4),
        "part_smart_money_pct": round(part_inst * 100.0, 2),
        "ratio_volume_20j": round(ratio_vol, 3),
        "signature": sig,
        "delta_net_tnd": round(delta_net_tnd, 2),
    }


def detecter_regime_markov_bvmt(
    variation_pct: float,
    ofi: dict[str, Any],
    hawkes: dict[str, Any],
    footprint: dict[str, Any],
    seuil_max_pct: float = 6.09,
) -> dict[str, Any]:
    """Infere la distribution de probabilite sur les 5 regimes de Markov propres a la BVMT."""
    dist_seuil = abs(abs(variation_pct) - seuil_max_pct)
    p_stress = _clamp(1.0 - (dist_seuil / 1.5)) if abs(variation_pct) >= (seuil_max_pct - 1.5) else 0.05
    p_impulsion = _clamp(hawkes["ratio_excitation"] * (0.6 + 0.4 * abs(ofi["ofi_norm"])))
    p_accum = _clamp((0.5 + 0.5 * ofi["ofi_norm"]) * (0.4 + 0.6 * footprint["score_institutionnel"]) * (1.0 - min(1.0, abs(variation_pct) / 4.0)))
    p_distrib = _clamp((0.5 - 0.5 * ofi["ofi_norm"]) * (0.4 + 0.6 * footprint["score_institutionnel"]) * (1.0 - min(1.0, abs(variation_pct) / 4.0)))
    p_compress = _clamp(1.0 - max(p_impulsion, p_accum, p_distrib, p_stress))

    raw = np.array([p_accum, p_distrib, p_impulsion, p_compress, p_stress], dtype=np.float64)
    probs = raw / max(float(np.sum(raw)), 1e-9)
    idx_best = int(np.argmax(probs))
    return {
        "regime_dominant": REGIMES_BVMT[idx_best],
        "probabilite_regime": round(float(probs[idx_best]), 4),
        "distribution": {REGIMES_BVMT[i]: round(float(probs[i]), 4) for i in range(len(REGIMES_BVMT))},
    }

def evaluer_memoire_walk_forward(db_path: Path, ticker: str, sens_signal: int) -> dict[str, Any]:
    """Interroge l'historique SQLite WAL pour mesurer le taux de reussite historique reel de la valeur."""
    _use_t_wf = bool((os.environ.get("TURSO_DATABASE_URL") or "").strip())
    if (not db_path.is_file()) and (not _use_t_wf):
        return {"echantillons": 0, "win_rate_historique_pct": 50.0, "gain_moyen_j1_pct": 0.0}
    try:
        if _use_t_wf:
            from engine.ch_fast_cache import _ouvrir_lecture as _ouv_wf_t
            con, _ = _ouv_wf_t(str(db_path))
        else:
            con = sqlite3.connect(str(db_path), timeout=3.0)
        rows = con.execute(
            "SELECT cloture FROM synthese_cloture WHERE valeur = ? ORDER BY seance_iso ASC LIMIT 600",
            (ticker,),
        ).fetchall()
        con.close()
        closes = np.array([float(r[0] or 0.0) for r in rows if float(r[0] or 0.0) > 0.0], dtype=np.float64)
        if len(closes) < 12:
            return {"echantillons": len(closes), "win_rate_historique_pct": 50.0, "gain_moyen_j1_pct": 0.0}
        rets = np.diff(closes) / closes[:-1] * 100.0
        if sens_signal > 0:
            cond = rets[:-1] > 0.25
        elif sens_signal < 0:
            cond = rets[:-1] < -0.25
        else:
            cond = np.abs(rets[:-1]) >= 0.15
        next_rets = rets[1:][cond]
        if len(next_rets) == 0:
            next_rets = rets[1:]
        wins = np.sum(next_rets < 0.0) if sens_signal < 0 else np.sum(next_rets > 0.0)
        return {
            "echantillons": int(len(next_rets)),
            "win_rate_historique_pct": round(float(wins / len(next_rets) * 100.0), 2),
            "gain_moyen_j1_pct": round(float(np.mean(next_rets)), 3),
        }
    except Exception as _ch_err:
        ch_gerer_erreur("ch_ia_financiere.py:evaluer_memoire_walk_forward", _ch_err)
        return {"echantillons": 0, "win_rate_historique_pct": 50.0, "gain_moyen_j1_pct": 0.0}


def analyser_valeur_ia_bvmt(
    ticker: str,
    db_path: Path,
    seance_iso: str = "",
    seuil_max_pct: float = 6.09,
    preload_neon: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Point d'entree unifie CH-IA-QUANT v4.1 : produit un diagnostic quantitatif explicable en < 15 ms."""
    t0 = time.perf_counter()
    ticker_clean = str(ticker or "").strip().upper()
    ticks: list[dict[str, Any]] = []
    vagues: list[dict[str, Any]] = []
    carnet_rows: list[dict[str, Any]] = []
    variation_pct = 0.0
    diff_vol_nette_syn = 0.0
    vol_moy_20j = 5000.0
    fb_qt_a = 0.0
    fb_qt_v = 0.0

    if db_path.is_file() and not (os.environ.get("TURSO_DATABASE_URL") or "").strip():
        try:
            con = sqlite3.connect(str(db_path), timeout=3.0)
            con.row_factory = sqlite3.Row
            if not seance_iso:
                r_dt = con.execute("SELECT MAX(seance_iso) AS d FROM synthese_cloture WHERE valeur = ?", (ticker_clean,)).fetchone()
                seance_iso = str(r_dt["d"] or "") if r_dt else ""
            if seance_iso:
                r_syn = con.execute(
                    "SELECT variation, volume, diff_vol_nette, seuil_s_haut, cloture_veille, qt_a, qt_v FROM synthese_cloture WHERE valeur = ? AND seance_iso = ?",
                    (ticker_clean, seance_iso),
                ).fetchone()
                if r_syn:
                    variation_pct = float(r_syn["variation"] or 0.0)
                    diff_vol_nette_syn = float(r_syn["diff_vol_nette"] or 0.0)
                    fb_qt_a = float(r_syn["qt_a"] or 0.0)
                    fb_qt_v = float(r_syn["qt_v"] or 0.0)
                    cv = float(r_syn["cloture_veille"] or 0.0)
                    sh = float(r_syn["seuil_s_haut"] or 0.0)
                    if cv > 0.0 and sh > cv:
                        seuil_max_pct = round((sh - cv) / cv * 100.0, 2)
                ticks = [
                    dict(r)
                    for r in con.execute(
                        "SELECT cours, delta_qte, variation, nature_operation, t1_achat, t1_vente, t0_qt_a, t0_qt_v FROM ticks_live WHERE valeur = ? AND seance_iso = ? LIMIT 800",
                        (ticker_clean, seance_iso),
                    ).fetchall()
                ]
                if ticks and fb_qt_a <= 0.0 and fb_qt_v <= 0.0:
                    fb_qt_a = float(ticks[-1].get("t0_qt_a") or 0.0)
                    fb_qt_v = float(ticks[-1].get("t0_qt_v") or 0.0)
                vagues = [
                    dict(r)
                    for r in con.execute(
                        "SELECT sens, cumul_qte, cumul_vol, nature_dominante FROM vagues_polygonales WHERE valeur = ? AND seance_iso = ? LIMIT 200",
                        (ticker_clean, seance_iso),
                    ).fetchall()
                ]
                carnet_rows = [
                    dict(r)
                    for r in con.execute(
                        "SELECT sens, rang, quantite, prix FROM carnet_ordres_consolide WHERE ticker = ? ORDER BY rang ASC LIMIT 10",
                        (ticker_clean,),
                    ).fetchall()
                ]
                r_v20 = con.execute(
                    "SELECT AVG(volume) AS vm FROM (SELECT volume FROM synthese_cloture WHERE valeur = ? ORDER BY seance_iso DESC LIMIT 20)",
                    (ticker_clean,),
                ).fetchone()
                if r_v20 and r_v20["vm"]:
                    vol_moy_20j = max(float(r_v20["vm"]), 1.0)
            con.close()
        except Exception as _ch_err:
            ch_gerer_erreur("ch_ia_financiere.py:analyser_valeur_ia_bvmt", _ch_err)

    from engine.vigie_marche_bvmt import obtenir_contexte_vigie
    vigie = obtenir_contexte_vigie(ticker_clean)
    _isin_vigie = str(vigie.get("isin") or "").strip()

    if not ticks:
        try:
            _pg_tks = (preload_neon.get("ticks_by_val", {}).get(ticker_clean) if preload_neon else None)
            _pre_carnet = (preload_neon.get("carnets_by_isin", {}).get(_isin_vigie) if preload_neon and _isin_vigie else None)
            _pre_veille = (preload_neon.get("veille_by_isin", {}).get(_isin_vigie) if preload_neon and _isin_vigie else None)
            if _pg_tks is None:
                from storage_engine import get_pg_conn as _get_pg_ia
                _c_pg = _get_pg_ia()
                if _c_pg:
                    with _c_pg.cursor() as _cur_pg:
                        _dt_pg = seance_iso
                        if not _dt_pg:
                            _cur_pg.execute("SELECT MAX(seance_iso)::text FROM ticks_intraday_pro WHERE UPPER(valeur) = %s", (ticker_clean,))
                            _r_dtp = _cur_pg.fetchone()
                            _dt_pg = str(_r_dtp[0] or "") if _r_dtp else ""
                        if _dt_pg:
                            seance_iso = _dt_pg
                            _cur_pg.execute(
                                "SELECT cours, qte, sens_lr, nature_op, bid_ref, ask_ref, isin FROM ticks_intraday_pro "
                                "WHERE UPPER(valeur) = %s AND seance_iso = %s ORDER BY seq_idx ASC LIMIT 800",
                                (ticker_clean, _dt_pg),
                            )
                            _pg_tks = _cur_pg.fetchall()
                            _isin_live = (_pg_tks[0][6] if _pg_tks and _pg_tks[0][6] else "") or _isin_vigie
                            if _isin_live and not carnet_rows:
                                _cur_pg.execute(
                                    "SELECT sens, rang, qte, prix FROM limites_carnet_live WHERE isin = %s ORDER BY rang ASC LIMIT 10",
                                    (_isin_live,),
                                )
                                carnet_rows = [{"sens": r[0], "rang": r[1], "quantite": r[2], "prix": r[3]} for r in _cur_pg.fetchall()]
                            if _isin_live:
                                _cur_pg.execute(
                                    "SELECT prix_cloture FROM historique_5ans_bvmt WHERE isin = %s AND date_seance < %s ORDER BY date_seance DESC LIMIT 1",
                                    (_isin_live, _dt_pg),
                                )
                                _rv_p = _cur_pg.fetchone()
                                if _rv_p and _rv_p[0]:
                                    _pre_veille = float(_rv_p[0])
                    _c_pg.close()
            else:
                if _pre_carnet and not carnet_rows:
                    carnet_rows = _pre_carnet

            if _pg_tks:
                _px1 = float(_pg_tks[-1][0] or 0.0)
                _px_ref_v = float(_pre_veille or 0.0) or float(_pg_tks[0][0] or 0.0)
                if _px_ref_v > 0 and _px1 > 0:
                    variation_pct = round((_px1 - _px_ref_v) / _px_ref_v * 100.0, 2)
                _v_cur = None
                for _c_px, _c_qt, _c_sn, _c_nt, _c_br, _c_ar, _ in _pg_tks:
                    _sn_u = "ACHAT" if str(_c_sn or "").upper() == "ACHAT" else "VENTE"
                    ticks.append({
                        "cours": float(_c_px or 0.0), "delta_qte": float(_c_qt or 0.0),
                        "variation": variation_pct, "nature_operation": f"{_sn_u}_{_c_nt or 'DIRECT'}",
                        "t1_achat": float(_c_br or 0.0), "t1_vente": float(_c_ar or 0.0),
                        "t0_qt_a": 0.0, "t0_qt_v": 0.0,
                    })
                    if _v_cur is None or _v_cur["sens"] != _sn_u:
                        if _v_cur is not None:
                            vagues.append(_v_cur)
                        _v_cur = {"sens": _sn_u, "cumul_qte": float(_c_qt or 0.0), "cumul_vol": float(_c_px or 0.0) * float(_c_qt or 0.0), "nature_dominante": str(_c_nt or "DIRECT")}
                    else:
                        _v_cur["cumul_qte"] += float(_c_qt or 0.0)
                        _v_cur["cumul_vol"] += float(_c_px or 0.0) * float(_c_qt or 0.0)
                if _v_cur is not None:
                    vagues.append(_v_cur)
        except Exception as _e_pg_ia:
            ch_gerer_erreur("ch_ia_financiere.py:neon_live_fallback", _e_pg_ia)

    ofi = calculer_ofi_multi_niveaux(carnet_rows, fallback_qt_a=fb_qt_a, fallback_qt_v=fb_qt_v)
    hawkes = calculer_intensite_hawkes(vagues)
    footprint = analyser_smart_money_footprint(ticks, vol_moy_20j, diff_vol_nette_syn=diff_vol_nette_syn)
    markov = detecter_regime_markov_bvmt(variation_pct, ofi, hawkes, footprint, seuil_max_pct=seuil_max_pct)

    sc_sante = float(vigie.get("score_sante") or 60.0)
    biais_fond = (sc_sante - 60.0) / 40.0

    score_brut = (
        0.32 * ofi["ofi_norm"]
        + 0.28 * hawkes["biais_hawkes"] * (0.4 + 0.6 * hawkes["ratio_excitation"])
        + 0.30 * (1.0 if footprint["delta_net_tnd"] > 0 else (-1.0 if footprint["delta_net_tnd"] < 0 else 0.0)) * footprint["score_institutionnel"]
        + 0.10 * biais_fond
    )
    score_directionnel = round(float(np.clip(score_brut * 100.0, -100.0, 100.0)), 1)
    sens_sig = 1 if score_directionnel >= 12.0 else (-1 if score_directionnel <= -12.0 else 0)
    wf = evaluer_memoire_walk_forward(db_path, ticker_clean, sens_sig)

    mode_cot = str(vigie.get("mode_cotation") or "CONTINU")
    liquide_ok = (len(ticks) >= 3) or (len(vagues) >= 2) or (ofi["profondeur_bid"] + ofi["profondeur_ask"] > 0)
    if not liquide_ok:
        verdict = "LIQUIDITE_INSUFFISANTE"
        confiance_pct = 25.0
    else:
        verdict = "HAUSSIER_INSTITUTIONNEL" if score_directionnel >= 18.0 else ("BAISSIER_INSTITUTIONNEL" if score_directionnel <= -18.0 else "NEUTRE_OBSERVATION")
        malus_fixing = 10.0 if mode_cot == "FIXING" else 0.0
        confiance_pct = round(float(np.clip(45.0 + 0.35 * abs(score_directionnel) + 0.20 * wf["win_rate_historique_pct"] - malus_fixing, 20.0, 95.0)), 1)

    dernier_px = float(ticks[-1]["cours"]) if ticks else 0.0
    p_hausse = round(float(np.clip(33.0 + 0.42 * score_directionnel, 8.0, 84.0)), 1)
    p_baisse = round(float(np.clip(33.0 - 0.42 * score_directionnel, 8.0, 84.0)), 1)
    p_consol = round(max(5.0, 100.0 - p_hausse - p_baisse), 1)
    pas_px = max(0.01, round(dernier_px * min(seuil_max_pct, 3.0) / 100.0, 3)) if dernier_px > 0 else 0.0
    scenario_quant = {
        "prob_hausse_pct": p_hausse,
        "prob_baisse_pct": p_baisse,
        "prob_consolidation_pct": p_consol,
        "cours_reference": round(dernier_px, 3) if dernier_px > 0 else None,
        "zone_entree": round(dernier_px, 3) if dernier_px > 0 else None,
        "invalidation_stop": round(max(0.01, dernier_px - pas_px), 3) if dernier_px > 0 else None,
        "objectif_t1": round(dernier_px + pas_px * 1.4, 3) if dernier_px > 0 else None,
        "horizon_recommande": "Intrajour / 2-5 seances (Fixing)" if mode_cot == "FIXING" else "Intrajour & Swing 3-10 seances",
    }

    from engine.ch_alpha_bvmt_pro import predire_alpha_bvmt_pro
    # FALLBACK_CLOTURE_REELLE_ZERO : garantir dernier_px > 0 meme avant ouverture 09h00 ou au 2e passage
    if dernier_px <= 0.0 and (db_path.is_file() or bool((os.environ.get("TURSO_DATABASE_URL") or "").strip())):
        if bool((os.environ.get("TURSO_DATABASE_URL") or "").strip()):
            from engine.ch_fast_cache import _ouvrir_lecture as _ouv_fb_t
            con_fb, _ = _ouv_fb_t(str(db_path))
        else:
            con_fb = sqlite3.connect(str(db_path), timeout=3.0)
        row_fb = con_fb.execute(
            "SELECT seance_iso, cloture FROM synthese_cloture WHERE valeur = ? AND cloture > 0 ORDER BY seance_iso DESC LIMIT 1",
            (ticker_clean,),
        ).fetchone()
        con_fb.close()
        if row_fb and float(row_fb[1]) > 0.0:
            seance_iso = str(row_fb[0])
            dernier_px = float(row_fb[1])

    alpha_pro = predire_alpha_bvmt_pro(
        ticker_clean, db_path, seance_iso, dernier_px, variation_pct, ofi["ofi_norm"], hawkes["biais_hawkes"], vigie
    )
    lat_ms = round((time.perf_counter() - t0) * 1000.0, 2)
    return {
        "ok": True,
        "moteur": "CH-IA-QUANT-v5.0-MAX + CH-ALPHA-BVMT-v2.0-PRO",
        "alpha_pro": alpha_pro,
        "methode": "Chemsi Hafedh (Vagues Polygonales + Lee-Ready T-1 + Carnet 5L + Vigie Fondamentale & OST)",
        "valeur": ticker_clean,
        "isin": vigie.get("isin"),
        "mode_cotation": mode_cot,
        "secteur": vigie.get("secteur"),
        "seance_iso": seance_iso,
        "verdict": verdict,
        "variation_pct": variation_pct,
        "score_directionnel": score_directionnel,
        "confiance_pct": confiance_pct,
        "regime_markov": markov,
        "ofi_carnet_5l": ofi,
        "hawkes_hft": hawkes,
        "smart_money": footprint,
        "walk_forward_5ans": wf,
        "vigie_fondamentale": vigie,
        "fiche_metier_bvmt": (json.loads(Path("engine/base_connaissance_bvmt.json").read_text(encoding="utf-8")).get("valeurs") or {}).get(ticker_clean, {}) if Path("engine/base_connaissance_bvmt.json").is_file() else {},
        "scenario_quant": {
            **scenario_quant,
            "cours_reference": round(dernier_px, 3),
            "prob_hausse_pct": alpha_pro.get("prob_hausse_pct", 50.0),
            "prob_baisse_pct": alpha_pro.get("prob_baisse_pct", 50.0),
            "objectif_t1": round(round(round(float(scenario_quant.get("objectif_t1") or dernier_px * 1.03) * 1000) / (1 if dernier_px < 5.0 else (10 if dernier_px < 50.0 else 20))) * (1 if dernier_px < 5.0 else (10 if dernier_px < 50.0 else 20)) / 1000.0, 3),
            "invalidation_stop": round(round(round(float(scenario_quant.get("invalidation_stop") or dernier_px * 0.97) * 1000) / (1 if dernier_px < 5.0 else (10 if dernier_px < 50.0 else 20))) * (1 if dernier_px < 5.0 else (10 if dernier_px < 50.0 else 20)) / 1000.0, 3),
        },  # PAS_COTATION_BVMT_VERROU
        "latence_ms": lat_ms,
    }


def scanner_opportunites_ia_bvmt(db_path: Path, seance_iso: str = "", top_n: int = 8) -> dict[str, Any]:
    """Classe en < 40 ms les actions BVMT actives selon le score institutionnel et les anomalies."""
    t0 = time.perf_counter()
    _use_turso = bool((os.environ.get("TURSO_DATABASE_URL") or "").strip())
    if (not db_path.is_file()) and (not _use_turso):
        return {"ok": False, "erreur": "Base SQLite introuvable", "items": []}
    try:
        if _use_turso:
            from engine.ch_fast_cache import _ouvrir_lecture as _ouv_ia_t
            con, _ = _ouv_ia_t(str(db_path))
            if not seance_iso:
                r_d = con.execute("SELECT MAX(seance_iso) FROM synthese_cloture").fetchone()
                seance_iso = str((r_d[0] if r_d else "") or "")
            raw_r = con.execute(
                "SELECT s.valeur, s.cloture, s.variation, s.volume, s.capitaux FROM synthese_cloture s WHERE s.seance_iso = ? AND s.volume > 0 ORDER BY s.capitaux DESC LIMIT 45",
                (seance_iso,),
            ).fetchall()
            rows = [{"valeur": r[0], "cloture": r[1], "variation": r[2], "volume": r[3], "capitaux": r[4]} for r in raw_r]
        else:
            con = sqlite3.connect(str(db_path), timeout=3.0)
            con.row_factory = sqlite3.Row
            if not seance_iso:
                r_d = con.execute("SELECT MAX(seance_iso) AS d FROM synthese_cloture").fetchone()
                seance_iso = str(r_d["d"] or "") if r_d else ""
            rows = con.execute(
                """
                SELECT s.valeur, s.cloture, s.variation, s.volume, s.capitaux
                FROM synthese_cloture s
                WHERE s.seance_iso = ? AND s.volume > 0 
                ORDER BY s.capitaux DESC LIMIT 45
                """,
                (seance_iso,),
            ).fetchall()
        con.close()

        preload_neon: dict[str, Any] | None = None
        if not rows:
            from storage_engine import get_pg_conn as _get_pg_sc
            _c_sc = _get_pg_sc()
            if _c_sc:
                preload_neon = {"ticks_by_val": {}, "carnets_by_isin": {}, "veille_by_isin": {}}
                with _c_sc.cursor() as _cur_sc:
                    if not seance_iso:
                        _cur_sc.execute("SELECT MAX(seance_iso)::text FROM ticks_intraday_pro")
                        _r_max_sc = _cur_sc.fetchone()
                        seance_iso = str(_r_max_sc[0] or "") if _r_max_sc else ""
                    if seance_iso:
                        _cur_sc.execute(
                            "SELECT UPPER(valeur), cours, qte, sens_lr, nature_op, bid_ref, ask_ref, isin "
                            "FROM ticks_intraday_pro WHERE seance_iso = %s ORDER BY seq_idx ASC",
                            (seance_iso,),
                        )
                    _agg_sc: dict[str, dict[str, Any]] = {}
                    for _v_u, _cx, _qx, _sx, _nx, _bx, _ax, _ix in _cur_sc.fetchall():
                        _vk = str(_v_u or "").strip()
                        if not _vk:
                            continue
                        preload_neon["ticks_by_val"].setdefault(_vk, []).append((_cx, _qx, _sx, _nx, _bx, _ax, _ix))
                        _ag = _agg_sc.setdefault(_vk, {"valeur": _vk, "cloture": 0.0, "volume": 0.0, "capitaux": 0.0})
                        _ag["cloture"] = float(_cx or 0.0)
                        _ag["volume"] += float(_qx or 0.0)
                        _ag["capitaux"] += float(_cx or 0.0) * float(_qx or 0.0)
                    _cur_sc.execute("SELECT isin, sens, rang, qte, prix FROM limites_carnet_live ORDER BY rang ASC")
                    for _is_k, _sn_k, _rg_k, _qt_k, _px_k in _cur_sc.fetchall():
                        preload_neon["carnets_by_isin"].setdefault(str(_is_k or ""), []).append({"sens": _sn_k, "rang": _rg_k, "quantite": _qt_k, "prix": _px_k})
                    _cur_sc.execute(
                        "SELECT DISTINCT ON (isin) isin, prix_cloture FROM historique_5ans_bvmt WHERE date_seance < %s ORDER BY isin, date_seance DESC",
                        (seance_iso,),
                    )
                    for _is_v, _px_v in _cur_sc.fetchall():
                        if _px_v:
                            preload_neon["veille_by_isin"][str(_is_v or "")] = float(_px_v)
                rows = sorted(_agg_sc.values(), key=lambda x: x["capitaux"], reverse=True)[:55]
                _c_sc.close()

        candidats: list[dict[str, Any]] = []
        for r in rows:
            tk = str(r["valeur"] or "").strip().upper()
            if not tk or any(tag in tk for tag in (" DA", "(DA", " DS", "BTA ", "ENAT")):
                continue
            diag = analyser_valeur_ia_bvmt(tk, db_path, seance_iso=seance_iso, preload_neon=preload_neon)
            if diag.get("verdict") == "LIQUIDITE_INSUFFISANTE" or diag.get("mode_cotation") in ("DROITS_DA", "OBLIGATIONS"):
                continue
            vig = diag.get("vigie_fondamentale") or {}
            candidats.append({
                "valeur": tk,
                "isin": diag.get("isin"),
                "mode_cotation": diag.get("mode_cotation", "CONTINU"),
                "cloture": round(float(r["cloture"] or 0.0), 3),
                "variation": round(float(diag.get("variation_pct") if diag.get("variation_pct") is not None else (r.get("variation") or 0.0)), 2),
                "capitaux": round(float(r["capitaux"] or 0.0), 0),
                "verdict": diag["verdict"],
                "score": diag["score_directionnel"],
                "confiance_pct": diag["confiance_pct"],
                "score_sante": vig.get("score_sante", 60.0),
                "regime": diag["regime_markov"]["regime_dominant"],
                "cascade_hft": diag["hawkes_hft"]["cascade_active"],
            })
        candidats.sort(key=lambda x: abs(float(x["score"])) * (float(x["confiance_pct"]) / 100.0), reverse=True)
        lat_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        return {
            "ok": True,
            "seance_iso": seance_iso,
            "total_analyses": len(candidats),
            "items": candidats[:max(1, min(int(top_n), 20))],
            "latence_ms": lat_ms,
        }
    except Exception as _ch_err:
        ch_gerer_erreur("ch_ia_financiere.py:scanner_opportunites_ia_bvmt", _ch_err)
        return {"ok": False, "erreur": str(_ch_err), "items": []}
