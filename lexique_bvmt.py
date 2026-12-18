from config_adresses import ch_gerer_erreur
# -*- coding: utf-8 -*-
# ====================================================================================================
# LEXIQUE OFFICIEL UNIFIE DE LA STATION CH-WAVECANDLE (BVMT / MAC SA / CBF / SQLITE WAL)
# ====================================================================================================
# Ce module leve definitivement toute ambiguite entre :
#   1. NATURE_EXECUTION    : Direction d'une transaction executee ('ACHAT', 'VENTE', 'NEUTRE')
#   2. SENS_CARNET         : Cote d'une ligne du carnet d'ordres ('ACHAT' = Bid, 'VENTE' = Ask)
#   3. PHASE_REGLEMENTAIRE : Etat horaire officiel de la BVMT (jamais melange avec ACHAT/VENTE)
#   4. TYPE_ORDRE          : Type de prix saisi au carnet ('LIMITE', 'ATP', 'OUV', 'BLOC')
# ====================================================================================================

NATURES_EXECUTION_VALIDES = frozenset({"ACHAT", "VENTE", "NEUTRE"})
SENS_CARNET_VALIDES = frozenset({"ACHAT", "VENTE"})
TYPES_ORDRE_VALIDES = frozenset({"LIMITE", "ATP", "OUV", "BLOC"})

PHASES_REGLEMENTAIRES_VALIDES = frozenset({
    "Pre_Fixing d'ouverture",
    "Ouverture (Fixing)",
    "Ouverture / Fixing (Fix 1)",
    "Seance ordinaire (Negociation)",
    "Pre_Fixing de cloture",
    "Cloture (Fixing)",
    "Second Fixing de cloture",
    "Marche des Blocs (Declaration)",
    "Reservation Volatilite",
    "Marche Ferme",
})

# Correspondances colonnes officielles CSV 42 colonnes <-> SQLite WAL
MAPPING_COLONNES_EXECUTIONS = {
    "ticker": "Ticker",
    "heure_marche": "Heure_Marche",
    "heure_python": "Heure_Python",
    "nature_execution": "Nature_Operation",      # UNIQUEMENT ACHAT / VENTE / NEUTRE
    "delta_qte": "Delta_Qte",
    "prix_execution": "Prix_Execution",
    "delta_vol": "Delta_Vol",
    "phase_reglementaire": "T_Phase_Reglementaire",  # UNIQUEMENT Phase BVMT
    "date_seance": "Date_Seance",
}

MAPPING_COLONNES_CARNET = {
    "ticker": "Ticker",
    "libelle": "Libelle",
    "isin": "ISIN",
    "sens_carnet": "Sens",                       # UNIQUEMENT ACHAT (Demande) / VENTE (Offre)
    "heure": "Heure",
    "ordres": "Ordres",
    "quantite": "Quantite",
    "prix": "Prix",
    "cumul": "Cumul",
}


def normaliser_nature_execution(val_brute, prix_exec=None, prix_ref=None, bid=None, ask=None):
    """
    Garantit qu'une transaction executee recoit STRICTEMENT 'ACHAT', 'VENTE' ou 'NEUTRE'.
    Si val_brute contient par erreur une phase reglementaire (ex: 'Seance ordinaire (Negociation)'),
    deduit la vraie nature par regle Lee-Ready (Bid/Ask) puis Tick-Rule (prix_exec vs prix_ref).
    """
    s = str(val_brute or "").strip().upper()
    if s in ("ACHAT", "BUY", "A", "BID"):
        return "ACHAT"
    if s in ("VENTE", "SELL", "V", "ASK", "OFFRE"):
        return "VENTE"
    if s in ("NEUTRE", "NEUTRAL", "N", "FIXING", "FIX"):
        return "NEUTRE"

    # Repli Lee-Ready si carnet disponible
    try:
        px = float(prix_exec) if prix_exec is not None else 0.0
        b = float(bid) if bid is not None else 0.0
        a = float(ask) if ask is not None else 0.0
        if px > 0 and a > 0 and px >= a - 1e-6:
            return "ACHAT"
        if px > 0 and b > 0 and px <= b + 1e-6:
            return "VENTE"
        if px > 0 and b > 0 and a > b:
            mid = (b + a) * 0.5
            if px > mid + 1e-6:
                return "ACHAT"
            if px < mid - 1e-6:
                return "VENTE"
    except Exception as _ch_err:
        ch_gerer_erreur("lexique_bvmt.py:L84", _ch_err)

    # Repli Tick-Rule par rapport au cours precedent
    try:
        px = float(prix_exec) if prix_exec is not None else 0.0
        pr = float(prix_ref) if prix_ref is not None else 0.0
        if px > 0 and pr > 0:
            if px > pr + 1e-6:
                return "ACHAT"
            if px < pr - 1e-6:
                return "VENTE"
    except Exception as _ch_err:
        ch_gerer_erreur("lexique_bvmt.py:L96", _ch_err)

    return "NEUTRE"


def normaliser_sens_carnet(val_brute):
    """
    Normalise le cote du carnet d'ordres (appele 'Sens' chez MAC SA) en 'ACHAT' ou 'VENTE'.
    """
    s = str(val_brute or "").strip().upper()
    if s in ("ACHAT", "A", "BUY", "BID", "DEMANDE", "1"):
        return "ACHAT"
    if s in ("VENTE", "V", "SELL", "ASK", "OFFRE", "2"):
        return "VENTE"
    return "ACHAT"


def normaliser_phase_reglementaire(val_brute):
    """
    Normalise l'etat horaire BVMT dans un libelle canonique sans accent ambigu.
    """
    s = str(val_brute or "").strip()
    if not s:
        return "Seance ordinaire (Negociation)"
    su = s.lower()
    if "pre_fixing" in su and "ouv" in su:
        return "Pre_Fixing d'ouverture"
    if "fix 1" in su or "ouverture / fixing" in su:
        return "Ouverture / Fixing (Fix 1)"
    if "ouverture" in su and "fix" in su:
        return "Ouverture (Fixing)"
    if "pre_fixing" in su and "clot" in su:
        return "Pre_Fixing de cloture"
    if "second" in su and "clot" in su:
        return "Second Fixing de cloture"
    if "cloture" in su and "fix" in su:
        return "Cloture (Fixing)"
    if "bloc" in su:
        return "Marche des Blocs (Declaration)"
    if "reserv" in su or "volatil" in su:
        return "Reservation Volatilite"
    if "ferm" in su or "closed" in su:
        return "Marche Ferme"
    return "Seance ordinaire (Negociation)"
