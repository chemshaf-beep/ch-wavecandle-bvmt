"""Sonde de Controle Automatique Developpeur — Audit Multi-Passages, Invariants BVMT & Encodage UTF-8."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(".").resolve()))
def executer_sonde_controle_ia(db_path: str = "Historique/bvmt_live.db") -> dict:
    import quant_data_server as qds
    from engine.ch_ia_financiere import analyser_valeur_ia_bvmt
    db_p = Path(db_path)
    erreurs: list[str] = list()
    for tk in ("AMEN BANK", "BIAT", "SFBT", "SMART TUNISIE"):
        d1 = analyser_valeur_ia_bvmt(tk, db_p)
        d2 = analyser_valeur_ia_bvmt(tk, db_p, seance_iso="2026-12-29")
        sc2 = d2.get("scenario_quant") or {}
        ap2 = d2.get("alpha_pro") or {}
        px = float(sc2.get("cours_reference") or 0.0)
        if px <= 0.0 or float((d1.get("scenario_quant") or {}).get("cours_reference") or 0.0) <= 0.0:
            erreurs.append(f"{tk}: cours_reference <= 0 au Passage 1 ou 2")
        pas = 0.001 if px < 5.0 else (0.01 if px < 50.0 else 0.02)
        if round(float(sc2.get("objectif_t1") or 0) * 1000) % round(pas * 1000) != 0:
            erreurs.append(f"{tk}: objectif_t1 ne respecte pas le pas BVMT {pas}")
        if sc2.get("prob_hausse_pct") != ap2.get("prob_hausse_pct"):
            erreurs.append(f"{tk}: incoherence prob_hausse_pct entre Clair et Expert")
    opt = json.loads(qds.servir_ia_portefeuille_rpc({"valeurs": "BIAT,AMEN BANK,SFBT,SMART TUNISIE", "capital_tnd": 10000, "poids_max_pct": 35, "profil_risque": "EQUILIBRE", "regime_fiscal": "PEA"}))
    tot_inv = round(float(opt.get("montant_investi_tnd") or 0) + float(opt.get("reliquat_cash_tnd") or 0), 3)
    if not opt.get("ok") or tot_inv != 10000.0:
        erreurs.append(f"Portefeuille PEA: somme Investi+Cash={tot_inv} != 10000.0")
    for fp_str in ("assets/js/ch_ia_quant_panel.js", "quant_data_server.py", "engine/veille_bvmt_cmf.py"):
        fp = Path(fp_str)
        if fp.is_file():
            raw = fp.read_text(encoding="utf-8")
            for bad in ("â”œ", "Ø¸", "ï»¿"):
                if bad in raw:
                    erreurs.append(f"Encodage corrompu ({bad}) detecte dans {fp_str}")
    assert not erreurs, "SONDE DEVELOPPEUR BLOQUANTE : " + " | ".join(erreurs)
    duel_r = json.loads(qds.servir_ia_assistant_chat({"question": "Comparer BIAT et AMEN BANK", "valeur": "AMEN BANK"}))
    if "Comparateur Duel" not in duel_r.get("reponse", ""):
        erreurs.append("Comparateur Duel BIAT vs AMEN BANK non declenche")
    car_r = json.loads(qds.servir_ia_carnet_rpc({"action": "lire", "user_id": "sonde_test"}))
    if not car_r.get("ok"):
        erreurs.append("Carnet positions TND KO")
    assert not erreurs, "SONDE DEVELOPPEUR BLOQUANTE : " + " | ".join(erreurs)
    return {"ok": True, "controles_valides": 6, "erreurs": list()}
