from __future__ import annotations

def _ch_log_exc(loc: str, err: Exception):
    import os as _os_e
    import sys as _sys_e
    _sys_e.stderr.write(f"[CH-ERR:{loc}] {type(err).__name__}: {err}\n")
    if _os_e.environ.get("CH_MODE_STATION", "CONSTRUCTION").strip().upper() == "CONSTRUCTION":
        raise

# -*- coding: utf-8 -*-
"""Moteur Quantitatif Dual-Layer : Lee-Ready Carnet Pur + Intelligence Blocs & Capital BVMT."""
import json, os, sqlite3, statistics, threading, time
from pathlib import Path

_REF_LOCK = threading.Lock()
_REF_RAM = {
    "loaded": False,
    "by_val": {},
    "by_isin": {},
    "secteur_fallback": {"med_j1": 0.0, "med_j5": 0.0, "med_j10": 0.0, "prob_h5": 50.0, "seuil_stat": 10000.0},
}

SEUILS_LEGAUX_CMF = (2.0, 5.0, 10.0, 20.0, 33.33, 40.0, 50.0)


def charger_referentiel_capital_ram(db_path: str = "Historique/bvmt_live.db", force: bool = False) -> dict:
    if _REF_RAM["loaded"] and not force:
        return _REF_RAM
    with _REF_LOCK:
        if _REF_RAM["loaded"] and not force:
            return _REF_RAM
        by_isin: dict[str, dict] = {}
        by_val: dict[str, dict] = {}

        def _ensure(iu: str, vu: str = "") -> dict:
            rec = by_isin.get(iu) if iu else (by_val.get(vu) if vu else None)
            if rec is None:
                rec = {
                    "isin": iu, "valeur": vu, "compartiment": "", "cloture_ref": 0.0,
                    "total_titres": 0.0, "flottant_titres": 0.0, "actionnaires": [],
                    "vol_median_5y": 0.0, "seuil_bloc_stat": 10000.0, "nb_blocs_5y": 0,
                    "nb_clean": 0, "med_j1": 0.0, "med_j5": 0.0, "med_j10": 0.0,
                    "prob_h5": 50.0, "prochaine_ost": None,
                }
            if iu:
                by_isin[iu] = rec
            if vu:
                rec["valeur"] = vu
                by_val[vu] = rec
            return rec

        db_p = Path(db_path)
        con = None
        if db_p.is_file():
            _con_chk = sqlite3.connect(f"file:{db_p.as_posix()}?mode=ro", uri=True, timeout=10.0)
            has_ref = _con_chk.execute(
                "SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name IN ('marche_580', 'actionnariat_bvmt', 'operations_titres_ost')"
            ).fetchone()[0] == 3
            if has_ref:
                con = _con_chk
            else:
                _con_chk.close()
        if con is not None:
            for isin, comp, val, cours, payload in con.execute("SELECT isin, compartiment, valeur, cours, payload_json FROM marche_580").fetchall():
                iu = str(isin or "").strip().upper()
                vu = str(val or "").strip().upper()
                rec = _ensure(iu, vu)
                rec["compartiment"] = str(comp or "").strip()
                try:
                    pj = json.loads(payload or "{}")
                    rec["cloture_ref"] = float(pj.get("Clôture préc.") or pj.get("Cloture prec.") or cours or 0.0)
                except Exception as _ch_e_64:
                    _ch_log_exc("engine/ch_blocs_intelligence.py:L64", _ch_e_64)
                    rec["cloture_ref"] = float(cours or 0.0)
            for isin, denom, pct, nbr in con.execute("SELECT isin, denomination, part_pct, nbr_actions FROM actionnariat_bvmt").fetchall():
                iu = str(isin or "").strip().upper()
                if not iu:
                    continue
                rec = _ensure(iu)
                nf = float(nbr or 0.0)
                pf = float(pct or 0.0)
                dn = str(denom or "").strip()
                rec["total_titres"] += nf
                if "PUBLIC" in dn.upper():
                    rec["flottant_titres"] = nf
                else:
                    rec["actionnaires"].append({"nom": dn, "pct": pf, "titres": nf})
            for isin, dt_ost, t_ost, res_ost, mnt in con.execute("SELECT isin, date_ost, type_ost, resume, montant FROM operations_titres_ost ORDER BY date_ost DESC").fetchall():
                iu = str(isin or "").strip().upper()
                if iu in by_isin and by_isin[iu]["prochaine_ost"] is None:
                    by_isin[iu]["prochaine_ost"] = {"date": str(dt_ost or ""), "type": str(t_ost or ""), "resume": str(res_ost or ""), "montant": float(mnt or 0.0)}
            con.close()

        try:
            from engine.ch_turso_sync import TursoClientKA, _charger_env_turso
            u_t, tok_t = _charger_env_turso()
            if u_t and tok_t:
                cli = TursoClientKA()
                try:
                    qs = [("SELECT isin, valeur, compartiment, vol_median_5y, seuil_bloc_stat, nb_blocs_5y, nb_echantillon_ost_clean, rendement_med_j1, rendement_med_j5, rendement_med_j10, proba_hausse_j5, total_titres, flottant_titres FROM profils_blocs_historiques", [])]
                    if not by_val:
                        qs.append(("SELECT isin, compartiment, valeur, cours, payload_json FROM marche_580", []))
                        qs.append(("SELECT isin, denomination, part_pct, nbr_actions FROM actionnariat_bvmt", []))
                    res_b = cli.exec_batch(qs)
                    def _v(c):
                        if c.get("type") == "null": return None
                        if c.get("type") == "integer": return int(c["value"])
                        if c.get("type") == "float": return float(c["value"])
                        return c.get("value")
                    if len(res_b) > 1:
                        for r in res_b[1].get("rows", []):
                            iu, comp, vu, crs, pj_s = _v(r[0]) or "", _v(r[1]) or "", _v(r[2]) or "", _v(r[3]) or 0.0, _v(r[4]) or "{}"
                            rec = _ensure(str(iu).upper(), str(vu).upper())
                            rec["compartiment"] = str(comp)
                            try:
                                pj = json.loads(pj_s)
                                rec["cloture_ref"] = float(pj.get("Clôture préc.") or pj.get("Cloture prec.") or crs or 0.0)
                            except Exception as _ch_e_109:
                                _ch_log_exc("engine/ch_blocs_intelligence.py:L109", _ch_e_109)
                                rec["cloture_ref"] = float(crs or 0.0)
                    if len(res_b) > 2:
                        for r in res_b[2].get("rows", []):
                            iu, dn, pf, nf = str(_v(r[0]) or "").upper(), str(_v(r[1]) or ""), float(_v(r[2]) or 0.0), float(_v(r[3]) or 0.0)
                            if not iu:
                                continue
                            rec = _ensure(iu)
                            rec["total_titres"] += nf
                            if "PUBLIC" in dn.upper():
                                rec["flottant_titres"] = nf
                            else:
                                rec["actionnaires"].append({"nom": dn, "pct": pf, "titres": nf})
                    j1s, j5s, j10s, phs = [], [], [], []
                    for r in res_b[0].get("rows", []):
                        iu, vu, comp = str(_v(r[0]) or "").upper(), str(_v(r[1]) or "").upper(), str(_v(r[2]) or "")
                        rec = _ensure(iu, vu)
                        if comp:
                            rec["compartiment"] = comp
                        rec["vol_median_5y"] = float(_v(r[3]) or 0.0)
                        rec["seuil_bloc_stat"] = float(_v(r[4]) or 10000.0)
                        rec["nb_blocs_5y"] = int(_v(r[5]) or 0)
                        rec["nb_clean"] = int(_v(r[6]) or 0)
                        rec["med_j1"] = float(_v(r[7]) or 0.0)
                        rec["med_j5"] = float(_v(r[8]) or 0.0)
                        rec["med_j10"] = float(_v(r[9]) or 0.0)
                        rec["prob_h5"] = float(_v(r[10]) or 50.0)
                        if float(_v(r[11]) or 0.0) > 0:
                            rec["total_titres"] = float(_v(r[11]))
                        if float(_v(r[12]) or 0.0) > 0:
                            rec["flottant_titres"] = float(_v(r[12]))
                        if rec["nb_clean"] >= 5:
                            j1s.append(rec["med_j1"])
                            j5s.append(rec["med_j5"])
                            j10s.append(rec["med_j10"])
                            phs.append(rec["prob_h5"])
                    if j5s:
                        _REF_RAM["secteur_fallback"] = {
                            "med_j1": round(statistics.median(j1s), 3),
                            "med_j5": round(statistics.median(j5s), 3),
                            "med_j10": round(statistics.median(j10s), 3),
                            "prob_h5": round(statistics.median(phs), 1),
                            "seuil_stat": 10000.0,
                        }
                finally:
                    cli.close()
        except Exception as _ch_e_154:
            _ch_log_exc("engine/ch_blocs_intelligence.py:L154", _ch_e_154)
            pass

        _REF_RAM["by_isin"] = by_isin
        _REF_RAM["by_val"] = by_val
        _REF_RAM["loaded"] = True
        return _REF_RAM


def analyser_flux_et_blocs_seance(val_u: str, ticks: list[dict], seance_iso: str = "") -> dict:
    ref_all = charger_referentiel_capital_ram()
    info = ref_all["by_val"].get(val_u, {})
    comp = str(info.get("compartiment") or "")
    comp_u = comp.upper()
    est_indice = "INDICE" in comp_u
    est_oblig = "OBLIG" in comp_u
    est_droit = ("DROIT" in comp_u) or (" DA " in f" {val_u} ") or (" DS " in f" {val_u} ")

    px_ref = float(info.get("cloture_ref") or 0.0)
    if px_ref <= 0.0 and ticks:
        px_ref = float(ticks[0].get("cours") or 0.0)

    seuil_stat = float(info.get("seuil_bloc_stat") or 10000.0)
    q_ach_c = v_ach_c = q_ven_c = v_ven_c = 0.0
    q_bloc_tot = v_bloc_tot = 0.0
    q_bloc_prime = q_bloc_decote = q_bloc_parite = 0.0
    blocs_detectes = []
    vagues_carnet = []
    cur_v = None

    for t in ticks:
        hr = str(t.get("heure") or "")
        px = float(t.get("cours") or 0.0)
        dq = float(t.get("delta_qte") or 0.0)
        cap = float(t.get("capitaux") or round(px * dq, 3))
        nat_u = str(t.get("nature_operation") or "").upper()
        alt_u = str(t.get("alerte_volatilis") or "").upper()
        st_u = str(t.get("statut") or "").upper()

        is_bloc = (not est_indice) and (
            hr >= "14:15:00"
            or "BLOC" in nat_u
            or "BLOC" in alt_u
            or (dq >= max(seuil_stat * 2.0, 50000.0) and cap >= 100000.0)
        )

        if is_bloc:
            q_bloc_tot += dq
            v_bloc_tot += cap
            ecart_pct = round(((px - px_ref) / px_ref) * 100.0, 2) if px_ref > 0 else 0.0
            if est_oblig:
                regime = "BLOC_OBLIGATAIRE_TAUX"
                sens_b = "NEUTRE"
            elif est_droit:
                regime = "ARBITRAGE_DROITS_OST"
                sens_b = "ACHAT" if ecart_pct >= 0 else "VENTE"
            elif ecart_pct > 0.25:
                regime = "BLOC_PRIME"
                sens_b = "ACHAT"
                q_bloc_prime += dq
            elif ecart_pct < -0.25:
                regime = "BLOC_DECOTE"
                sens_b = "VENTE"
                q_bloc_decote += dq
            else:
                regime = "BLOC_GRE_A_GRE"
                sens_b = "NEUTRE"
                q_bloc_parite += dq

            t["statut"] = sens_b
            t["nature_operation"] = regime
            t["alerte_volatilis"] = "GROS_BLOC"
            blocs_detectes.append({
                "heure": hr, "cours": px, "qte": dq, "capitaux": cap,
                "regime": regime, "ecart_ref_pct": ecart_pct,
            })
        else:
            sn = "VENTE" if st_u.startswith("V") else "ACHAT"
            t["statut"] = sn
            if sn == "ACHAT":
                q_ach_c += dq
                v_ach_c += cap
            else:
                q_ven_c += dq
                v_ven_c += cap
            if cur_v is None or cur_v["sens"] != sn:
                if cur_v is not None:
                    vagues_carnet.append(cur_v)
                cur_v = {
                    "vague_idx": len(vagues_carnet) + 1, "sens": sn, "heure_deb": hr, "heure_fin": hr,
                    "prix_deb": px, "prix_fin": px, "prix_haut": px, "prix_bas": px,
                    "cumul_qte": dq, "cumul_vol": cap, "cmp_vague": px,
                    "nb_ticks": 1, "nature_dominante": nat_u or "COTATION",
                    "sommets": [[hr, px, dq]],
                }
            else:
                cur_v["heure_fin"] = hr
                cur_v["prix_fin"] = px
                cur_v["prix_haut"] = max(cur_v["prix_haut"], px)
                cur_v["prix_bas"] = min(cur_v["prix_bas"], px)
                cur_v["cumul_qte"] += dq
                cur_v["cumul_vol"] += cap
                cur_v["cmp_vague"] = round(cur_v["cumul_vol"] / cur_v["cumul_qte"], 3) if cur_v["cumul_qte"] > 0 else px
                cur_v["nb_ticks"] += 1
                cur_v["sommets"].append([hr, px, dq])

    if cur_v is not None:
        vagues_carnet.append(cur_v)
    for v_it in vagues_carnet:
        v_it["sommets_json"] = json.dumps(v_it.pop("sommets"), ensure_ascii=False)

    q_carnet_tot = q_ach_c + q_ven_c
    aggr_carnet_pct = round((q_ach_c / q_carnet_tot) * 100.0, 2) if q_carnet_tot > 0 else 50.0
    vol_global = q_carnet_tot + q_bloc_tot
    part_blocs_pct = round((q_bloc_tot / vol_global) * 100.0, 2) if vol_global > 0 else 0.0

    tot_titres = float(info.get("total_titres") or 0.0)
    flot_titres = float(info.get("flottant_titres") or 0.0)
    pct_capital_bloc = round((q_bloc_tot / tot_titres) * 100.0, 3) if (tot_titres > 0 and not est_oblig and not est_indice) else 0.0
    pct_flottant_bloc = round((q_bloc_tot / flot_titres) * 100.0, 2) if (flot_titres > 0 and not est_oblig and not est_indice) else 0.0
    seuils_franchis = [s for s in SEUILS_LEGAUX_CMF if pct_capital_bloc >= s]

    fb = ref_all["secteur_fallback"]
    use_own = int(info.get("nb_clean") or 0) >= 5
    analogues = {
        "source_calibration": "VALEUR_5ANS" if use_own else "REPLI_COMPARTIMENT",
        "nb_analogues": int(info.get("nb_clean") or 0),
        "med_j1_pct": info.get("med_j1") if use_own else fb["med_j1"],
        "med_j5_pct": info.get("med_j5") if use_own else fb["med_j5"],
        "med_j10_pct": info.get("med_j10") if use_own else fb["med_j10"],
        "proba_hausse_j5_pct": info.get("prob_h5") if use_own else fb["prob_h5"],
    }

    contreparties_probables = []
    if q_bloc_tot > 0 and not est_oblig and not est_indice:
        for act in info.get("actionnaires", []):
            at = float(act.get("titres") or 0.0)
            if at > 0 and abs(at - q_bloc_tot) / at <= 0.15:
                contreparties_probables.append(act)

    pru_bloc = round(v_bloc_tot / q_bloc_tot, 3) if q_bloc_tot > 0 else 0.0
    camembert = {
        "h_deb": ticks[0]["heure"] if ticks else "",
        "h_fin": ticks[-1]["heure"] if ticks else "",
        "qte_ach": q_ach_c, "vol_ach": v_ach_c, "cmp_ach": round(v_ach_c / q_ach_c, 3) if q_ach_c > 0 else 0.0,
        "qte_ven": q_ven_c, "vol_ven": v_ven_c, "cmp_ven": round(v_ven_c / q_ven_c, 3) if q_ven_c > 0 else 0.0,
        "qte_neu": q_bloc_tot, "vol_neu": v_bloc_tot, "cmp_neu": pru_bloc,
        "vol_total": vol_global, "cap_total": v_ach_c + v_ven_c + v_bloc_tot,
        "ticks_total": len(ticks),
        "agressivite_ach_pct": aggr_carnet_pct,
        "part_blocs_pct": part_blocs_pct,
        "nb_vagues": len(vagues_carnet),
    }

    intelligence_blocs = {
        "isin": info.get("isin", ""),
        "compartiment": comp,
        "nb_blocs": len(blocs_detectes),
        "qte_blocs": q_bloc_tot,
        "capitaux_blocs": round(v_bloc_tot, 3),
        "pru_bloc_institutionnel": pru_bloc,
        "part_blocs_seance_pct": part_blocs_pct,
        "pct_capital_impacte": pct_capital_bloc,
        "pct_flottant_impacte": pct_flottant_bloc,
        "seuils_legaux_cmf_franchis": seuils_franchis,
        "repartition_regimes": {"prime": q_bloc_prime, "decote": q_bloc_decote, "gre_a_gre": q_bloc_parite},
        "contreparties_nominatives_proches": contreparties_probables,
        "analogues_5ans": analogues,
        "prochaine_ost": info.get("prochaine_ost"),
        "blocs": blocs_detectes[-20:],
    }
    return {"vagues": vagues_carnet, "camembert": camembert, "intelligence_blocs": intelligence_blocs}
