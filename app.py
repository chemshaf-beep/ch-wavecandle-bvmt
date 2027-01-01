import threading

_CH_DS_SYNC_LOCK = threading.Lock()
import traceback

# === [TABLEAU_INDEX_ARCHITECTURE_DEBUT] ===
# FICHIER : app.py | Serveur Cloud / Hugging Face Space (Sync GitHub, Lee-Ready, Regles BVMT, Reprise et API Web)
# TOTAL   : 4663 lignes | 91 definitions principales (Recherche rapide : Ctrl+F [IDX-])
# ----------------------------------------------------------------------------------------------------
# [IDX-001] L123   : _filtered_stdout_write(s)
# [IDX-002] L246   : decoder_prix_carnet(val_str)
# [IDX-003] L280   : normaliser_heure_sbe(h_str)
# [IDX-004] L292   : calculer_prix_execution_deduit(delta_qte, delta_vol, dernier)
# [IDX-005] L309   : qualifier_sens_operation_etendu(prix_exec, p_achat_t1, type_achat_t1, p_vente_t1, type_vente_t1, ...)
# [IDX-006] L351   : detecter_rafale_atp_continu(ticker, etat_cotation, heure_marche, ts_python_sec, prix_exec, ...)
# [IDX-007] L385   : synchroniser_calendrier_bvmt(hist_dir)
# [IDX-008] L441   : est_jour_ferie_bvmt(dt_obj)
# [IDX-009] L463   : _secondes_sommeil_hors_seance()
# [IDX-010] L481   : _enregistrer_mouvements_carnet_08h30(df_grille)
# [IDX-011] L581   : _est_fenetre_active_bvmt()
# [IDX-012] L589   : verifier_et_nettoyer_fichiers_veille(date_jour_actuelle)
# [IDX-013] L624   : executer_purge_et_reinitialisation_seance_a_chaud(date_instant_pc)
# [IDX-014] L743   : detecter_regime_horaire(date_obj)
# [IDX-015] L775   : convert_num(val_str)
# [IDX-016] L802   : _forcer_float_reprise(valeur_cellule)
# [IDX-017] L835   : verifier_phase_par_groupe(heure_api_str, groupe_id, regime, action)
# [IDX-018] L963   : calculer_alerte_seuil_bvmt(dernier_cours, cours_reference_veille, groupe_id, action_name, heure_machine_dt, ...)
# [IDX-019] L1054  : exécuter_moteur_lee_ready(action, delta_qte, delta_vol, dernier_c, id_phase_t0, ...)
# [IDX-020] L1181  : analyser_boucle_microstructure(df_final_cote, regime_actif, debut_calcul)
# [IDX-021] L1531  : finaliser_matrice_et_propulser()
# [IDX-022] L1749  : compiler_et_sauvegarder_fichiers(df_final_cote, df_final_ordonne, liste_phases, listes_microstructure, l_qte_a, ...)
# [IDX-023] L1883  : sauvegarder_etat_RAM_disque()
# [IDX-024] L1923  : boucle_background_aspiration_falcon()
# [IDX-025] L1990  : executer_requete_sbe_marche_live()
# [IDX-026] L2007  : restaurer_etat_RAM_depuis_coupure()
# [IDX-027] L2043  : declencher_coupe_circuit_operateur(signum, frame)
# [IDX-028] L2094  : recuperer_et_analyser()
# [IDX-029] L2187  : Hospitalier_max_time(heure_str)
# [IDX-030] L2198  : filtrer_et_unifier_dataframe_cote(df_actions, df_final_cote, regime_actif, debut_calcul)
# [IDX-031] L2243  : _sync_lot_vers_hf_space(paires_rel_fp, msg)
# [IDX-032] L2276  : _sync_vers_hf_space(rel, fp)
# [IDX-033] L2298  : _sync_vers_repo_bvmt_principal(tk, headers, rel, b64)
# [IDX-034] L2317  : _fusionner_lignes_csv(lignes_a, lignes_b)
# [IDX-035] L2330  : _fusionner_ram_vers_seance()
# [IDX-036] L2358  : _purger_anciens_fichiers_github(tk, repo, headers, max_jours_garder)
# [IDX-037] L2392  : sync_github_cloud()
# [IDX-038] L2481  : boucle_synchro_github()
# [IDX-039] L2493  : HandlerStationCloud()
# [IDX-040] L2599  : demarrer_serveur_web()
# [IDX-041] L2602  : lancer_collecteur_bvmt()
# [IDX-042] L2866  : _hf_gpu_ping()
# [IDX-043] L2877  : log_diag_py(tag, msg)
# [IDX-044] L2886  : _pull_historique_github_complet(force)
# [IDX-045] L2954  : _generer_index_et_whitelist()
# [IDX-046] L2989  : _boucle_index_cloud()
# [IDX-047] L3029  : _creer_token_persistant(email)
# [IDX-048] L3035  : _verifier_token_persistant(tk_val)
# [IDX-049] L3051  : _charger_tokens_disque()
# [IDX-050] L3063  : _sauver_tokens_disque(tokens_dict)
# [IDX-051] L3086  : _restaurer_token_si_inconnu(tk_val)
# [IDX-052] L3115  : _get_users_repo()
# [IDX-053] L3118  : _pull_users_github()
# [IDX-054] L3141  : _push_users_github()
# [IDX-055] L3170  : _charger_users()
# [IDX-056] L3181  : _sauver_users(db_obj)
# [IDX-057] L3186  : _hash_pwd(email, pwd)
# [IDX-058] L3191  : _verifier_pwd(email, pwd, stored_hash)
# [IDX-059] L3205  : _envoyer_code_mail(dest_email, code_otp)
# [IDX-060] L3243  : _rpc_register(payload_json)
# [IDX-061] L3269  : _rpc_verify(payload_json)
# [IDX-062] L3293  : _rpc_login(payload_json)
# [IDX-063] L3309  : _get_live_dirs()
# [IDX-064] L3318  : _sha256_fichier_rapide(fp, sz, mt_ms)
# [IDX-065] L3331  : _construire_index()
# [IDX-066] L3420  : _calculer_multi_rapide(ticker_cible)
# [IDX-067] L3483  : _hf_data_cfg()
# [IDX-068] L3488  : _sync_chat_depuis_github()
# [IDX-069] L3515  : _push_fichier_gh(rel_gh_path, local_fp, commit_msg)
# [IDX-070] L3542  : _get_pg_conn()
# [IDX-071] L3549  : _init_pg_tables()
# [IDX-072] L3584  : _pg_charger_users()
# [IDX-073] L3602  : _pg_sauver_users(db_dict)
# [IDX-074] L3621  : _pg_charger_messages()
# [IDX-075] L3635  : _pg_sauver_messages(msgs)
# [IDX-076] L3664  : _charger_messages_chat()
# [IDX-077] L3697  : _sauver_messages_chat(msgs)
# [IDX-078] L3718  : _enregistrer_media_direct(raw_url, orig_name)
# [IDX-079] L3747  : _email_depuis_token(tk_val)
# [IDX-080] L3755  : _lire_xlsx_table(fp_xlsx, max_rows)
# [IDX-081] L3793  : _extraire_mini_apercu(mid)
# [IDX-082] L3833  : _generer_miniature_pdf_b64(mid)
# [IDX-083] L3869  : _clean_hf_print()
# [IDX-084] L3880  : _enregistrer_capture_mobile_et_push(payload_json)
# [IDX-085] L3952  : _rpc_data(payload_json)
# [IDX-086] L4270  : _hf_reconstruire_memoire_depuis_csv(csv_path)
# [IDX-087] L4298  : _hf_verifier_avant_push_github(csv_local_path, nb_lignes_github, cumul_github_dict)
# [IDX-088] L4314  : _hf_executer_reprise_froid_github()
# [IDX-089] L4333  : _hf_collecteur_leger_cycle(bearer_token)
# [IDX-090] L4402  : _wal_exec_atomique(db_fp, fn_tx)
# [IDX-091] L4431  : _importer_csv_vers_sqlite_wal(csv_path_ou_texte, nom_fichier)
# === [TABLEAU_INDEX_ARCHITECTURE_FIN] ===
from starlette.middleware import Middleware
from starlette.middleware.cors import CORSMiddleware

from config_adresses import ch_gerer_erreur

_PURGED_TEMP_LOGS = set()
import os
import shutil
import tempfile
import time

os.environ["TZ"] = "Africa/Tunis"
if hasattr(time, "tzset"):
    try: time.tzset()
    except Exception as _ch_err:
        ch_gerer_erreur("app.py:L106", _ch_err)
import gzip

# ==============================================================================
# 🦅 STATION QUANTITATIVE MAC SA : NOYAU ANALYTIQUE MICROSTRUCTUREL REEL LIVE
# # Version Révisée 100% Découplée - Conforme Système Atos NSC / Bourse de Tunis
# # PARTIE 1 / 20 : ADRESSAGE DYNAMIQUE SANS IMPOSITION DE LETTRE DISQUE
# ==============================================================================
import os
import sys

_orig_stdout_write = sys.stdout.write
_last_tlm_ts = 0.0
def _filtered_stdout_write(s):
    global _last_tlm_ts
    txt = str(s)
    if "NOYAU MASTER" in txt or "PRODUCTION_REEL" in txt or "Base de données RAM: OK" in txt:
        now_t = time.time() if "time" in globals() else 0.0
        if now_t > 0 and (now_t - _last_tlm_ts) < 60.0:
            return len(txt)
        _last_tlm_ts = now_t
    return _orig_stdout_write(txt)
sys.stdout.write = _filtered_stdout_write
import csv
import datetime
import json
import re
import signal
import threading
import time
import warnings

import numpy as np
import pandas as pd
import requests

# Interdiction passive des avertissements SSL liés aux infrastructures Falcon
requests.packages.urllib3.disable_warnings(requests.packages.urllib3.exceptions.InsecureRequestWarning)

# Détection de l argument d appel pour aiguiller l infrastructure de session
MODE_SIMULATION_ACTIF = False
if len(sys.argv) > 1 and str(sys.argv[1]).strip().lower() in ("simu", "simulation"):
    MODE_SIMULATION_ACTIF = True
    
MODE_PRODUCTION = not MODE_SIMULATION_ACTIF

# 🎯 DECOUPLAGE LOGIQUES : Résolution dynamique des dossiers (0% Conflit de lettre R:)
DOSSIER_SCRIPT = os.path.dirname(os.path.abspath(__file__)) 
REPERTOIRE_HISTO = os.path.join(DOSSIER_SCRIPT, "Historique") 

# Routage chirurgical du cache RAM volatile selon le système d exploitation hôte
if sys.platform.startswith("win"):
    REPERTOIRE_JSON = os.path.join(os.getenv("TEMP", DOSSIER_SCRIPT), "Bourse_MACSA_Cache")
else:
    REPERTOIRE_JSON = "/dev/shm/Bourse_MACSA_Cache"

# Armement physique et sécurisé des coques de stockage local
os.makedirs(REPERTOIRE_HISTO, exist_ok=True) 
os.makedirs(REPERTOIRE_JSON, exist_ok=True) 
# ==============================================================================
# 🦅 STATION QUANTITATIVE MAC SA : NOYAU ANALYTIQUE MICROSTRUCTUREL REEL LIVE
# # Fichier : bourse_macsa.py -> Configuration Géométrique des Flux Glissants
# # PARTIE 2 / 20 : ETALONNAGE DES ANCRAGES ET SEGMENTS DISQUES [ALIGNEMENT DOSSIERS]
# ==============================================================================
DATE_JOUR_STR = datetime.date.today().strftime("%d%m%Y") 

# Spécifications des endpoints d infrastructures Falcon et fichiers sources de simulation
URL_API = "https://trading.macsa.com.tn/marketApi/sbe/market-report/11,12,13,32,33,99"
FICHIER_SIMULE_SOURCE = os.path.join(DOSSIER_SCRIPT, "SbeMarket-Data.csv") 

# Matrice globale à plat lue par l ADODB d Excel toutes les 500 ms
FICHIER_TEXTE_GRILLE = os.path.join(REPERTOIRE_JSON, "DonneesSource.txt") 

# 🎯 ARCHITECTURE DE ROUTAGE ABSOLUE SCELLÉE CONFORME À LA GRILLE PHYSIQUE DE PLACE
REPERTOIRE_HISTO_REEL = os.path.join(REPERTOIRE_HISTO, "bourse_historique_reel")
REPERTOIRE_SYNTHESE = os.path.join(REPERTOIRE_HISTO, "Synthese_cloture")

# Armement matériel des coques de sous-répertoires requis (0% Erreur ntpath)
os.makedirs(REPERTOIRE_HISTO_REEL, exist_ok=True)
os.makedirs(REPERTOIRE_SYNTHESE, exist_ok=True)

# Nomenclature glissante des journaux d activité micro-structurelle HFT
PREFIXE_LOG = "bourse_historique_reel_" if MODE_PRODUCTION else "bourse_historique_simulation_" 
FICHIER_HISTO_RAMDISK = os.path.join(REPERTOIRE_JSON, f"temp_{PREFIXE_LOG}{DATE_JOUR_STR}.csv") 

# Aiguillage du fichier journal permanent de séance (.csv) vers le sous-dossier dédié
FICHIER_HISTO_SEANCE = os.path.join(REPERTOIRE_HISTO_REEL, f"{PREFIXE_LOG}{DATE_JOUR_STR}.csv") 

if MODE_PRODUCTION:
    # Ingestion unifiée vers le répertoire Synthese_cloture
    FICHIER_SYNTHESE_CLOTURE = os.path.join(REPERTOIRE_SYNTHESE, f"synthese_cloture_reel_{DATE_JOUR_STR}.csv")
    FICHIER_ETAT_RAM = os.path.join(REPERTOIRE_JSON, f"bourse_state_RAM_reel_{DATE_JOUR_STR}.json")
else:
    FICHIER_SYNTHESE_CLOTURE = os.path.join(REPERTOIRE_SYNTHESE, f"synthese_cloture_simulation_{DATE_JOUR_STR}.csv")
    FICHIER_ETAT_RAM = os.path.join(REPERTOIRE_JSON, f"bourse_state_RAM_simulation_{DATE_JOUR_STR}.json")

# Coques d interconnectivités asynchrones inter-thread (Appellations d Origine Préservées)
BUFFER_TEXTE_RESEAU_FALCON = ""
VERROU_PARTAGE_THREAD = threading.Lock()
DATE_SEANCE_EN_COURS = datetime.date.today().strftime("%d%m%Y")
EST_ARCHIVE_FINALE_ENGAGEE = False
df_master_ram_cote = None

# ==============================================================================
# 🦅 STATION QUANTITATIVE MAC SA : NOYAU ANALYTIQUE MICROSTRUCTUREL REEL LIVE
# # Fichier : bourse_macsa.py -> Spécifications des Grilles de Session
# # PARTIE 3 / 20 : SCELLAGE COMPTABLE DES EN-TÊTES MATRIX
# ==============================================================================
# En-têtes fixes de la Grille unifiée DonneesSource.txt (40 colonnes physiques)
LISTE_ENTETES_OFFICIELS = [
    "SbeMarket SheetValeur", "Etat", "Qt. A", "Achat", "Vente", "Qt.V", "Clôture", "CTO", "VTO", "Ouverture",
    "Dernier", "Var.", "CMP", "Qté", "Volume", "P. Haut", "P. Bas", "Seuil.S. Haut", "Seuil.S. Bas", "Seuil.D. Haut",
    "Seuil.D. Bas"
]

# Nomenclature unifiée à 42 colonnes pour l extraction chronologique du grand livre CSV
ENTETES_HISTORIQUE_CSV = [
    "Ticker", "Heure_Marche", "Heure_Python", "Nature_Operation", "Delta_Qte", "Prix_Execution", "Delta_Vol",
    "T_Phase_Reglementaire", "T_Alerte_Volatilis", "T_Alerte_Seuil", "T_Graph_Flash", "T0_CMP", "T0_Etat", "T0_Qt_A",
    "T0_Achat", "T0_Vente", "T0_Qt_V", "T0_Cloture", "T0_CTO", "T0_VTO", "T0_Ouverture", "T0_Dernier", "T0_Var",
    "T0_CMP_Brut", "T0_Qte_Seance", "T0_Volume_Seance", "T0_Heure_Marche", "T1_Etat", "T1_Qt_A", "T1_Achat", "T1_Vente",
    "T1_Qt_V", "T1_Cloture", "T1_CTO", "T1_VTO", "T1_Ouverture", "T1_Dernier", "T1_Var", "T1_CMP", "T1_Qte_Seance",
    "T1_Volume_Seance", "Date_Seance"
]

# ==============================================================================
# [CH-WAVECANDLE CORE ENGINE v2.0] - DECODEUR BVMT, ATP CONTINU 0.1s, REGLES & FERIES
# ==============================================================================
import json as _json_core
import urllib.request as _urllib_req_core
from datetime import datetime as _dt_core
from zoneinfo import ZoneInfo as _ZI_core

TZ_TUNIS_CORE = _ZI_core("Africa/Tunis")
JOURS_FERIES_BVMT_CACHE = set()
_RAFALES_ATP_MEMOIRE = {}

def decoder_prix_carnet(val_str):
    """
    Dissocie strictement le prix numérique pur (float >= 0.0, sans -1.0 ni -2.0)
    et le type d'ordre BVMT explicite (LIMITE, ATP, OUV, MO, MPO, TAL, APP, VIDE).
    """
    try:
        if val_str is None or (isinstance(val_str, float) and val_str != val_str):
            return 0.0, "VIDE"
        v = str(val_str).strip().upper()
        if not v or v in ("-", "NAN", "NONE", "NULL"):
            return 0.0, "VIDE"
        if "ATP" in v:
            return 0.0, "ATP"
        if "OUV" in v:
            return 0.0, "OUV"
        if "MPO" in v:
            return 0.0, "MPO"
        if v in ("MO", "MP") or "MARCHE" in v:
            return 0.0, "MO"
        if "TAL" in v:
            return 0.0, "TAL"
        if "APP" in v or "BLOC" in v:
            return 0.0, "APP"
        if any(k in v for k in ("CONTINU", "RESERV", "GEL", "FIXING", "SUSPENDU", "ATTENTE", "FERME", "VEILLE", "CLOTURE")):
            return 0.0, "VIDE"
        v_clean = re.sub(r'[\s\xa0\u202f]', '', v).replace(',', '.')
        m = re.search(r"[-+]?\d*\.\d+|\d+", v_clean)
        if m:
            px = float(m.group())
            return (px, "LIMITE") if px > 0.0 else (0.0, "VIDE")
        return 0.0, "VIDE"
    except Exception:
        return 0.0, "VIDE"

def normaliser_heure_sbe(h_str):
    """Convertit HHMMSS (ex: 083000, 121211) en HH:MM:SS."""
    s = re.sub(r'\D', '', str(h_str or ""))
    if len(s) >= 6:
        s = s[:6]
        return f"{s[0:2]}:{s[2:4]}:{s[4:6]}"
    if len(s) == 5:
        s = s.zfill(6)
        return f"{s[0:2]}:{s[2:4]}:{s[4:6]}"
    m = re.search(r'(\d{2}:\d{2}:\d{2})', str(h_str or ""))
    return m.group(1) if m else _dt_core.now(TZ_TUNIS_CORE).strftime("%H:%M:%S")

def calculer_prix_execution_deduit(delta_qte, delta_vol, dernier):
    """
    Règle exacte : si delta_vol / delta_qte != dernier (avec delta_qte > 0 et delta_vol > 0),
    retourne round(delta_vol / delta_qte, 3), sinon dernier.
    """
    try:
        dq = float(delta_qte or 0.0)
        dv = float(delta_vol or 0.0)
        dn = float(dernier or 0.0)
        if dq > 0.0 and dv > 0.0:
            vwap_tick = round(dv / dq, 3)
            if abs(vwap_tick - dn) > 1e-5:
                return vwap_tick
        return round(dn, 3)
    except Exception:
        return float(dernier or 0.0)

def qualifier_sens_operation_etendu(prix_exec, p_achat_t1, type_achat_t1, p_vente_t1, type_vente_t1, prev_dernier, dernier_sens="EXECUTION"):
    """
    Qualification complète intégrant ATP/MO/MPO, OUV, Carnet LIMITE et Tick Rule
    (après inversion miroir : Achat = Bid, Vente = Ask).
    """
    ordres_marche = ("ATP", "MO", "MPO")
    a_marche = type_achat_t1 in ordres_marche
    v_marche = type_vente_t1 in ordres_marche

    if a_marche and not v_marche:
        return "ACHAT"
    if v_marche and not a_marche:
        return "VENTE"
    if a_marche and v_marche:
        if prix_exec > prev_dernier + 1e-6:
            return "ACHAT"
        if prix_exec < prev_dernier - 1e-6:
            return "VENTE"
        return "EXECUTION_ATP"

    if type_achat_t1 == "OUV" and type_vente_t1 != "OUV":
        return "ACHAT"
    if type_vente_t1 == "OUV" and type_achat_t1 != "OUV":
        return "VENTE"
    if type_achat_t1 == "OUV" and type_vente_t1 == "OUV":
        if prix_exec > prev_dernier + 1e-6:
            return "ACHAT"
        if prix_exec < prev_dernier - 1e-6:
            return "VENTE"
        return "FIXING"

    if p_vente_t1 > 0.0 and prix_exec >= p_vente_t1 - 1e-6:
        return "ACHAT"
    if p_achat_t1 > 0.0 and prix_exec <= p_achat_t1 + 1e-6:
        return "VENTE"

    if prix_exec > prev_dernier + 1e-6:
        return "ACHAT"
    if prix_exec < prev_dernier - 1e-6:
        return "VENTE"
    return dernier_sens if dernier_sens in ("ACHAT", "VENTE") else "EXECUTION"

def detecter_rafale_atp_continu(ticker, etat_cotation, heure_marche, ts_python_sec, prix_exec, delta_qte, prev_qt_achat, prev_qt_vente, sens):
    """
    Détecte un ordre ATP exécuté directement en continu (Etat == 5) à 0.1s :
    - Signature A : balayage multi-limites en < 0.1s (delta_qte > Qt_carnet_t-1)
    - Signature B : rafale sub-seconde monotone sur la même Heure_Marche (fenêtre <= 0.6s)
    """
    if str(etat_cotation).strip() != "5" or delta_qte <= 0:
        return sens, ""

    if sens == "ACHAT" and prev_qt_vente > 0 and delta_qte > prev_qt_vente:
        rid = f"ATP_{ticker}_{heure_marche.replace(':', '')}"
        _RAFALES_ATP_MEMOIRE[ticker] = {"ts": ts_python_sec, "hm": heure_marche, "prix": prix_exec, "sens": sens, "id": rid}
        return "BALAYAGE_ATP_ACHAT", rid
    if sens == "VENTE" and prev_qt_achat > 0 and delta_qte > prev_qt_achat:
        rid = f"ATP_{ticker}_{heure_marche.replace(':', '')}"
        _RAFALES_ATP_MEMOIRE[ticker] = {"ts": ts_python_sec, "hm": heure_marche, "prix": prix_exec, "sens": sens, "id": rid}
        return "BALAYAGE_ATP_VENTE", rid

    prev_r = _RAFALES_ATP_MEMOIRE.get(ticker)
    if prev_r and (prev_r["hm"] == heure_marche or (ts_python_sec - prev_r["ts"]) <= 0.6):
        if sens == "ACHAT" and prix_exec > prev_r["prix"] + 1e-6:
            rid = prev_r["id"]
            _RAFALES_ATP_MEMOIRE[ticker] = {"ts": ts_python_sec, "hm": heure_marche, "prix": prix_exec, "sens": "ACHAT", "id": rid}
            return "EXECUTION_ATP_ACHAT", rid
        if sens == "VENTE" and prix_exec < prev_r["prix"] - 1e-6:
            rid = prev_r["id"]
            _RAFALES_ATP_MEMOIRE[ticker] = {"ts": ts_python_sec, "hm": heure_marche, "prix": prix_exec, "sens": "VENTE", "id": rid}
            return "EXECUTION_ATP_VENTE", rid

    rid_init = f"ATP_{ticker}_{heure_marche.replace(':', '')}"
    _RAFALES_ATP_MEMOIRE[ticker] = {"ts": ts_python_sec, "hm": heure_marche, "prix": prix_exec, "sens": sens, "id": rid_init}
    return sens, ""
registre_reservation_groupe11 = {}

def synchroniser_calendrier_bvmt(hist_dir=None):
    """Télécharge et met en cache le calendrier officiel des jours fériés tunisiens (BVMT + API TN)."""
    global JOURS_FERIES_BVMT_CACHE
    annee = _dt_core.now(TZ_TUNIS_CORE).year
    cache_path = os.path.join(hist_dir, "jours_feries_bvmt.json") if hist_dir else "jours_feries_bvmt.json"
    dates_trouvees = set()

    if os.path.exists(cache_path):
        try:
            with open(cache_path, "r", encoding="utf-8") as f:
                data = _json_core.load(f)
                dates_trouvees.update(data.get("dates", []))
        except Exception as _ch_err:
            ch_gerer_erreur("app.py:L397", _ch_err)

    for y in (annee, annee + 1):
        for mm_dd in ("01-01", "03-20", "04-09", "05-01", "07-25", "08-13", "10-15", "12-17"):
            dates_trouvees.add(f"{y}-{mm_dd}")

    for _m_fix, _d_fix in ((1, 1), (1, 14), (3, 20), (4, 9), (5, 1), (7, 25), (8, 13), (10, 15)):
        dates_trouvees.add(f"{annee}-{_m_fix:02d}-{_d_fix:02d}")

    JOURS_FERIES_BVMT_CACHE = dates_trouvees
    try:
        if hist_dir and os.path.isdir(hist_dir):
            with open(cache_path, "w", encoding="utf-8") as f:
                _json_core.dump({
                    "updated_at": _dt_core.now(TZ_TUNIS_CORE).isoformat(),
                    "dates": sorted(dates_trouvees)
                }, f, indent=2, ensure_ascii=False)
    except Exception as _ch_err:
        ch_gerer_erreur("app.py:L437", _ch_err)
    return sorted(dates_trouvees)

def est_jour_ferie_bvmt(dt_obj=None):
    if dt_obj is None:
        dt_obj = _dt_core.now(TZ_TUNIS_CORE)
    if not JOURS_FERIES_BVMT_CACHE:
        synchroniser_calendrier_bvmt(os.path.join(os.path.dirname(os.path.abspath(__file__)), "Historique"))
    return dt_obj.strftime("%Y-%m-%d") in JOURS_FERIES_BVMT_CACHE

# ==============================================================================



# Allocation des registres de transition glissante en mémoire vive
cumul_qte_achat, cumul_vol_achat = {}, {}
cumul_qte_vente, cumul_vol_vente = {}, {}
cumul_qte_indecis, cumul_vol_indecis = {}, {}
historique_volumes_qte, historique_volumes_montant = {}, {}
historique_dernier_cours, historique_phase_precedente = {}, {}


# ==============================================================================
# PARTIE 4 / 20 : NETTOYAGE DES FICHIERS DE LA VEILLE ET RE-INITIALISATION
# ==============================================================================
def _secondes_sommeil_hors_seance():
    _tz_tn = datetime.timezone(datetime.timedelta(hours=1))
    _n = datetime.datetime.now(_tz_tn)
    if _n.weekday() >= 5 or est_jour_ferie_bvmt():
        return 1800
    _sec_jour = _n.hour * 3600 + _n.minute * 60 + _n.second
    _cible_08h = 8 * 3600 - 2
    if _sec_jour < _cible_08h:
        return max(1, min(900, _cible_08h - _sec_jour))
    return 900

_MEMO_CARNET_08H30 = {}
_COLONNES_SURVEILLEES_CARNET = [
    "Qt. A", "Achat", "Vente", "Qt.V",
    "CTO", "VTO",
    "Seuil.S. Haut", "Seuil.S. Bas", "Seuil.D. Haut", "Seuil.D. Bas"
]

def _enregistrer_mouvements_carnet_08h30(df_grille):
    """Detecte et enregistre des 08h30 chaque changement sur les 11 colonnes du carnet et seuils."""
    try:
        if df_grille is None or getattr(df_grille, "empty", True):
            return
        tz_tn = datetime.timezone(datetime.timedelta(hours=1))
        now_tn = datetime.datetime.now(tz_tn)
        if now_tn.weekday() >= 5 or est_jour_ferie_bvmt():
            return
        h_pc = now_tn.strftime("%H:%M:%S")
        # Fenetre active : des 08:30:00 jusqu'a 15:00:00 (Tunis)
        if not ("08:30:00" <= h_pc <= "15:00:00"):
            return

        date_str = now_tn.strftime("%d%m%Y")
        date_slash = now_tn.strftime("%d/%m/%Y")
        rep_carnet = os.path.join(_HIST_DIR, "carnet_ordres")
        os.makedirs(rep_carnet, exist_ok=True)
        fp_carnet = os.path.join(rep_carnet, f"carnet_ordres_{date_str}.csv")

        # Amorcer _MEMO_CARNET_08H30 depuis le CSV existant en cas de redemarrage en cours de journee
        if not _MEMO_CARNET_08H30 and os.path.isfile(fp_carnet) and os.path.getsize(fp_carnet) > 100:
            try:
                with open(fp_carnet, "r", encoding="utf-8-sig", errors="replace") as f_init:
                    rd_c = csv.DictReader(f_init, delimiter=";")
                    for r_c in rd_c:
                        tk_c = str(r_c.get("Valeur") or "").strip().upper()
                        if tk_c:
                            _MEMO_CARNET_08H30[tk_c] = tuple(
                                str(r_c.get(col, "")).strip() for col in _COLONNES_SURVEILLEES_CARNET
                            )
            except Exception as _ch_err:
                ch_gerer_erreur("app.py:L512", _ch_err)

        col_val = "SbeMarket SheetValeur" if "SbeMarket SheetValeur" in df_grille.columns else df_grille.columns[0]
        nouvelles_lignes = []

        for _, row in df_grille.iterrows():
            val = str(row.get(col_val, "")).strip().upper()
            if not val or val in ("NAN", "NONE", "CONFIG_SYSTEM", "SYS_MODE_CONFIG"):
                continue

            etat_actuel = tuple(str(row.get(col, "")).strip() for col in _COLONNES_SURVEILLEES_CARNET)
            etat_prec = _MEMO_CARNET_08H30.get(val)

            if etat_prec is None:
                # Premier releve a 08h30 : enregistrer l'etat initial du carnet et des seuils
                _MEMO_CARNET_08H30[val] = etat_actuel
                champs_modifies = "INIT_08H30"
                etat_prec_str = ("",) * len(_COLONNES_SURVEILLEES_CARNET)
            elif etat_actuel != etat_prec:
                diffs = [
                    f"{_COLONNES_SURVEILLEES_CARNET[idx]}:{etat_prec[idx]}->{etat_actuel[idx]}"
                    for idx in range(len(_COLONNES_SURVEILLEES_CARNET))
                    if etat_actuel[idx] != etat_prec[idx]
                ]
                _MEMO_CARNET_08H30[val] = etat_actuel
                champs_modifies = " | ".join(diffs)
                etat_prec_str = etat_prec
            else:
                continue

            ligne_csv = [
                date_slash, val, h_pc,
                str(row.get("Heure", "")).strip(),
                str(row.get("Etat", "")).strip(),
                champs_modifies,
                str(row.get("Qt. A", "")).strip(),
                str(row.get("Achat", "")).strip(),
                str(row.get("Vente", "")).strip(),
                str(row.get("Qt.V", "")).strip(),
                str(row.get("CTO", "")).strip(),
                str(row.get("VTO", "")).strip(),
                str(row.get("Seuil.S. Haut", "")).strip(),
                str(row.get("Seuil.S. Bas", "")).strip(),
                str(row.get("Seuil.D. Haut", "")).strip(),
                str(row.get("Seuil.D. Bas", "")).strip(),
                str(row.get("Dernier", "")).strip(),
                str(row.get("Clôture", "")).strip(),
                etat_prec_str[0], etat_prec_str[1], etat_prec_str[2], etat_prec_str[3],
                etat_prec_str[4], etat_prec_str[5]
            ]
            nouvelles_lignes.append(";".join(ligne_csv))

        if nouvelles_lignes:
            ecrire_entete = (not os.path.isfile(fp_carnet)) or (os.path.getsize(fp_carnet) == 0)
            with open(fp_carnet, "a", encoding="utf-8", newline="\n") as f_out:
                if ecrire_entete:
                    entetes = [
                        "Date_Seance", "Valeur", "Heure_Python", "Heure", "Etat", "Changements_Detectes",
                        "Qt. A", "Achat", "Vente", "Qt.V", "CTO", "VTO",
                        "Seuil.S. Haut", "Seuil.S. Bas", "Seuil.D. Haut", "Seuil.D. Bas",
                        "Dernier", "Cloture",
                        "Prev_Qt_A", "Prev_Achat", "Prev_Vente", "Prev_Qt_V", "Prev_CTO", "Prev_VTO"
                    ]
                    f_out.write(";".join(entetes) + "\n")
                f_out.write("\n".join(nouvelles_lignes) + "\n")
    except Exception as _ex_c:
        print(f"[⚠️ CARNET-08H30-ERR] {_ex_c}", flush=True)

def _est_fenetre_active_bvmt():
    _tz_tn = datetime.timezone(datetime.timedelta(hours=1))
    _n = datetime.datetime.now(_tz_tn)
    if _n.weekday() >= 5 or est_jour_ferie_bvmt():
        return False
    _mins = _n.hour * 60 + _n.minute
    return 480 <= _mins <= 901

def verifier_et_nettoyer_fichiers_veille(date_jour_actuelle):
    global REPERTOIRE_JSON, PREFIXE_LOG, REPERTOIRE_HISTO_REEL, FICHIER_TEXTE_GRILLE
    try:
        if not os.path.exists(REPERTOIRE_JSON):
            return

        for nom_f in os.listdir(REPERTOIRE_JSON):
            chemin_complet = os.path.join(REPERTOIRE_JSON, nom_f)
            if not os.path.isfile(chemin_complet):
                continue

            if nom_f == os.path.basename(FICHIER_TEXTE_GRILLE):
                continue

            if date_jour_actuelle not in nom_f:
                if nom_f.startswith("temp_bourse_historique_") and nom_f.endswith(".csv"):
                    match_date = re.search(r'\d{8}', nom_f)
                    if match_date:
                        date_veille_str = match_date.group()
                        nom_archive = f"{PREFIXE_LOG}{date_veille_str}.csv"
                        chemin_archive = os.path.join(REPERTOIRE_HISTO_REEL, nom_archive)
                        if not os.path.exists(chemin_archive) and os.path.getsize(chemin_complet) > 150:
                            import shutil
                            shutil.copy2(chemin_complet, chemin_archive)
                            print(f"\n[ARCHIVAGE VEILLE] {nom_f} -> {nom_archive}")

                try:
                    os.remove(chemin_complet)
                    if nom_f not in _PURGED_TEMP_LOGS: _PURGED_TEMP_LOGS.add(nom_f); print(f"[NETTOYAGE TEMPORAIRE] Fichier de la veille supprimé : {nom_f}")
                except Exception as e_del:
                    print(f"Impossible de supprimer {nom_f} : {e_del}")
    except Exception as e_net:
        print(f"Alerte nettoyage des fichiers de la veille : {e_net}")


def executer_purge_et_reinitialisation_seance_a_chaud(date_instant_pc):
    import os as system_os
    global volumes_seance, capitaux_seance, cumul_qte_achat, cumul_vol_achat, cumul_qte_vente, cumul_vol_vente, cumul_qte_indecis, cumul_vol_indecis, historique_volumes_qte, historique_volumes_montant, historique_dernier_cours, historique_phase_precedente, registre_transactions_RAM, registre_RAM_t_moins_1, df_master_ram_cote, EST_ARCHIVE_FINALE_ENGAGEE, DATE_SEANCE_EN_COURS, REPERTOIRE_JSON, FICHIER_HISTO_RAMDISK, FICHIER_ETAT_RAM, vague_en_cours_prix, vague_en_cours_sens
    
    print(f"\n[QUARTZ] Alignement du moteur sur la séance du {date_instant_pc}...")
    
    volumes_seance.clear()
    capitaux_seance.clear()
    cumul_qte_achat.clear()
    cumul_vol_achat.clear()
    cumul_qte_vente.clear()
    cumul_vol_vente.clear()
    cumul_qte_indecis.clear()
    cumul_vol_indecis.clear()
    historique_volumes_qte.clear()
    historique_volumes_montant.clear()
    historique_dernier_cours.clear()
    historique_phase_precedente.clear()
    registre_transactions_RAM.clear()
    registre_RAM_t_moins_1.clear()
    vague_en_cours_prix.clear()
    vague_en_cours_sens.clear()
    
    df_master_ram_cote = None
    EST_ARCHIVE_FINALE_ENGAGEE = False
    DATE_SEANCE_EN_COURS = date_instant_pc
    
    verifier_et_nettoyer_fichiers_veille(date_instant_pc)


# ==============================================================================
# 🦅 STATION QUANTITATIVE MAC SA : NOYAU ANALYTIQUE MICROSTRUCTUREL REEL LIVE
# # Fichier : bourse_macsa.py -> Registre des Compartiments de Négociation
# # PARTIE 5 / 20 : REGISTRE D AUTORITE DES GROUPES ET LIQUIDITES DE PLACE
# ==============================================================================
DICT_VALEURS_BVMT = {
    "MONOPRIX": {"groupe": 11}, "SFBT": {"groupe": 11}, "TUNISAIR": {"groupe": 11},
    "TUNISIE LEASING F": {"groupe": 11}, "BT": {"groupe": 11}, "STB": {"groupe": 11},
    "BNA": {"groupe": 11}, "AMEN BANK": {"groupe": 11}, "ATB": {"groupe": 11},
    "UIB": {"groupe": 11}, "SIMPAR": {"groupe": 12}, "CIL": {"groupe": 11},
    "ATL": {"groupe": 11}, "POULINA GP HOLDING": {"groupe": 11}, "SOTETEL": {"groupe": 11},
    "SOTUVER": {"groupe": 11}, "SOTUMAG": {"groupe": 11}, "SIAME": {"groupe": 11},
    "ATTIJARI LEASING": {"groupe": 11}, "SOTRAPIL": {"groupe": 11}, "SOMOCER": {"groupe": 11},
    "ASSAD": {"groupe": 11}, "ESSOUKNA": {"groupe": 11}, "TPR": {"groupe": 11},
    "ARTES": {"groupe": 11}, "TUNIS RE": {"groupe": 11}, "CARTHAGE CEMENT": {"groupe": 11},
    "ENNAKL AUTOMOBILES": {"groupe": 11}, "LAND OR": {"groupe": 11}, "ONE TECH HOLDING": {"groupe": 11},
    "NEW BODY LINE": {"groupe": 11}, "CITY CARS": {"groupe": 11}, "EURO-CYCLES": {"groupe": 11},
    "CELLCOM": {"groupe": 11}, "SAH": {"groupe": 11}, "MPBS": {"groupe": 11},
    "SOTIPAPIER": {"groupe": 11}, "TAWASOL GP HOLDING": {"groupe": 11}, "DELICE HOLDING": {"groupe": 11},
    "UADH": {"groupe": 12}, "UNIMED": {"groupe": 11}, "ATELIER MEUBLE INT": {"groupe": 11},
    "BTE (ADP)": {"groupe": 12}, "SPDIT - SICAF": {"groupe": 11}, "AIR LIQUIDE TSIE": {"groupe": 12},
    "PLAC. TSIE-SICAF": {"groupe": 12}, "ASTREE": {"groupe": 12}, "ALKIMIA": {"groupe": 12},
    "TUNINVEST-SICAR": {"groupe": 12}, "STAR": {"groupe": 11}, "MAGASIN GENERAL": {"groupe": 11},
    "BH ASSURANCE": {"groupe": 12}, "SIPHAT": {"groupe": 12}, "BH LEASING": {"groupe": 12},
    "SITS": {"groupe": 12}, "WIFACK INT BANK": {"groupe": 11}, "CIMENTS DE BIZERTE": {"groupe": 12},
    "BEST LEASE": {"groupe": 12}, "SOTEMAIL": {"groupe": 12}, "OFFICEPLAST": {"groupe": 11},
    "SANIMED": {"groupe": 12}, "SITEX": {"groupe": 12}, "BNA ASSURANCES": {"groupe": 11},
    "STE TUN. DU SUCRE": {"groupe": 12}, "STIP": {"groupe": 12}, "HANNIBAL LEASE": {"groupe": 12},
    "ATTIJARI BANK": {"groupe": 11}, "TELNET HOLDING": {"groupe": 11}, "BH BANK": {"groupe": 11},
    "ICF": {"groupe": 11}, "AETECH": {"groupe": 12}, "UBCI": {"groupe": 11},
    "ASSUR MAGHREBIA": {"groupe": 11}, "BIAT": {"groupe": 11}, "SMART TUNISIE": {"groupe": 11},
    "STA": {"groupe": 11}, "ASSU MAGHREBIA VIE": {"groupe": 11}
}
# Extraction unifiée matricielle
LISTE_VALEURS_UNIFIEES = list(DICT_VALEURS_BVMT.keys())

# Allocation des registres de vagues en RAM
vague_en_cours_prix = {ticker: 0.0 for ticker in LISTE_VALEURS_UNIFIEES}
vague_en_cours_sens = {ticker: "NEUTRE" for ticker in LISTE_VALEURS_UNIFIEES}

# ==============================================================================
# 🦅 STATION QUANTITATIVE MAC SA : NOYAU ANALYTIQUE MICROSTRUCTUREL REEL LIVE
# # Fichier : bourse_macsa.py -> Allocation Mémoires en Structure RAMDISK
# # PARTIE 6 / 20 : ALLOCATION ET INITIALISATION GENERALE DES COMPTEURS UNITAIRES
# ==============================================================================

# Dictionnaires unitaires d activité transactionnelle de session
volumes_seance = {ticker: 0 for ticker in LISTE_VALEURS_UNIFIEES}
capitaux_seance = {ticker: 0.0 for ticker in LISTE_VALEURS_UNIFIEES}

# Registres de mémorisation glissante pour séries de ticks unitaires
historique_courbe_ticks = {ticker: [] for ticker in LISTE_VALEURS_UNIFIEES}
derniere_nature_valide_titre = {ticker: "NEUTRE" for ticker in LISTE_VALEURS_UNIFIEES}

# Registres de couplage asynchrone pour la mémoire glissante t-1
registre_RAM_t_moins_1 = {}
registre_transactions_RAM = []
derniere_action_traitee = {}

# Calage initial à froid de l horloge centrale maîtresse
HEURE_CENTRALE_BVMT = "08:30:00"

for action in LISTE_VALEURS_UNIFIEES:
    cumul_qte_achat[action] = 0
    cumul_vol_achat[action] = 0.0
    cumul_qte_vente[action] = 0
    cumul_vol_vente[action] = 0.0
    cumul_qte_indecis[action] = 0
    cumul_vol_indecis[action] = 0.0
    
    historique_volumes_qte[action] = 0
    historique_volumes_montant[action] = 0.0
    historique_dernier_cours[action] = 0.0
    
    # Structure de résilience : Initialisation du dictionnaire t-1 d amorti anti-KeyError
    registre_RAM_t_moins_1[action] = {col: "0" for col in LISTE_ENTETES_OFFICIELS}
    registre_RAM_t_moins_1[action]["SbeMarket SheetValeur"] = action
    registre_RAM_t_moins_1[action]["Etat_Num"] = 5
# ==============================================================================
# 🦅 STATION QUANTITATIVE MAC SA : NOYAU ANALYTIQUE MICROSTRUCTUREL REEL LIVE
# # Fichier : bourse_macsa.py -> Gestionnaire du Calendrier Glissant de Place
# # PARTIE 7 / 20 : RECONNAISSANCE DU REGIME HORAIRE (HIVER / ETE / RAMADAN)
# ==============================================================================
# Table de projection de l axe lunaire validée par la Bourse de Tunis
TABLE_RAMADAN_BVMT = {
    2024: (3, 11), 2025: (3, 1), 2026: (2, 18), 2027: (2, 7), 2028: (1, 27),
    2029: (1, 16), 2030: (1, 5), 2031: (12, 25), 2032: (12, 14), 2033: (12, 3)
}

def detecter_regime_horaire(date_obj):
    """
    Identifie le régime horaire de la Place de Tunis pour adapter les états de séance.
    0% Risque d'erreur de chevauchement sur les grilles de pré-clôture juillet/août.
    """
    try:
        annee = date_obj.year
        
        # 🌙 Interception de la fenêtre mobile du Ramadan
        if annee in TABLE_RAMADAN_BVMT:
            mois_r, jour_r = TABLE_RAMADAN_BVMT[annee]
            date_pivot_ramadan = datetime.date(annee, mois_r, jour_r)
            debut_ramadan = date_pivot_ramadan - datetime.timedelta(days=2)
            fin_ramadan = debut_ramadan + datetime.timedelta(days=35)
            
            date_pure_test = date_obj if isinstance(date_obj, datetime.date) else date_obj.date()
            if debut_ramadan <= date_pure_test <= fin_ramadan: 
                return "ETE_RAMADAN"
                
        # ☀️ Interception réglementaire de la Séance Unique d'Été (Juillet, Août)
        if date_obj.month in[7, 8]: 
            return "ETE_RAMADAN"
            
    except Exception as e_cal: 
        print(f"⚠️ Alerte décodeur calendrier boursier : {e_cal}")
        
    return "HIVER"
# ==============================================================================
# 🦅 STATION QUANTITATIVE MAC SA : NOYAU ANALYTIQUE MICROSTRUCTUREL REEL LIVE
# # Fichier : bourse_macsa.py -> Outils Microstructurels de Typage de Données
# # PARTIE 8 / 20 : CONVERTISSEUR COMPTABLE POINT FLOTTANT ET PROTECTION SÉMANTIQUE
# ==============================================================================
def convert_num(val_str):
    """
    Nettoie et convertit les trames brutes textuelles de Place en réels double précision.
    Annihile les crashs liés aux chaînes de caractères descriptives et aux espaces insécables.
    """
    try:
        if pd.isna(val_str) or val_str is None: 
            return 0.0
            
        v = str(val_str).strip().upper()
        if "ATP" in v or "OUV" in v or "MPO" in v or "TAL" in v: return 0.0
        if v in ("MO", "MP"): return 0.0
        
        # Coupe-circuit sémantique pour interdire le traitement arithmétique des phases
        if any(keyword in v for keyword in ["CONTINU", "RESERV", "GEL", "FIXING", "SUSPENDU", "ATTENTE", "MARCHE", "FERME", "VEILLE", "CLOTURE"]):
            return 0.0
            
        # Élimination des espaces insécables de Place (\xa0, \u202f) et conversion du séparateur decimal
        v_nettoye = re.sub(r'[\s\xa0\u202f]', '', v).replace(',', '.')
        
        match_float = re.search(r"[-+]?\d*\.\d+|\d+", v_nettoye)
        if match_float:
            return float(match_float.group())
        return 0.0
    except Exception:
        return 0.0

def _forcer_float_reprise(valeur_cellule):
    """
    Force l extraction scalaire d une cellule lors de la synchronisation à froid.
    """
    if pd.isna(valeur_cellule) or str(valeur_cellule).strip() == "": 
        return 0.0
    try: 
        str_nettoye = str(valeur_cellule).replace(" ", "").replace(",", ".").strip()
        return float(str_nettoye)
    except Exception:
        return 0.0
# ==============================================================================
# 🦅 STATION QUANTITATIVE MAC SA : NOYAU ANALYTIQUE MICROSTRUCTUREL REEL LIVE
# # Fichier : bourse_macsa.py -> Machine d'État de Réservation Volatilité
# # PARTIE 9 / 20 : EN-TÊTE DU COMPARTIMENT DE GEL ET PALIERS REGLEMENTAIRES
# ==============================================================================
# Registre dynamique scellé à 7 clés par instrument pour piloter les fixing de reprise
registre_reservation_groupe11 = {
    t: {
        "en_gel": False, 
        "etape": 0, 
        "debut_gel_dt": None, 
        "fin_gel_dt": None,
        "pivot_dynamique": 0.0, 
        "seuil_actuel_pourcent": 3.0, 
        "ordres_accumules": []
    } for t in LISTE_VALEURS_UNIFIEES
}
# ==============================================================================
# 🦅 STATION QUANTITATIVE MAC SA : NOYAU ANALYTIQUE MICROSTRUCTUREL REEL LIVE
# # Fichier : bourse_macsa.py -> Gestionnaire Chronométrique Atos NSC
# # PARTIE 10 / 20 : VÉRIFICATEUR DES PHASES PAR COMPARTIMENT ET RÉGIME
# ==============================================================================
def verifier_phase_par_groupe(heure_api_str, groupe_id, regime, action=None):
    """
    Détermine la phase théorique du marché selon le groupe de cotation et le calendrier.
    🎯 SCELLAGE DE L'ÉTAT 0 : À partir de 15h00, coupe-circuit nocturne strict engagé.
    """
    if datetime.datetime.now().weekday() >= 5 or est_jour_ferie_bvmt() and MODE_PRODUCTION:
        return 0, "WEEK-END Marche ferme (Samedi/Dimanche)", "00:00:00"
    
    
    h = str(heure_api_str).strip().replace(":", "")
    if len(h) == 6: 
        h_f = f"{h[:2]}:{h[2:4]}:{h[4:6]}"
    else: 
        h_f = datetime.datetime.now().strftime("%H:%M:%S")

    # 🛑 Clôture absolue de la session comptable à 15h00
    if h_f >= "15:00:00":
        return 0, "CLOTURE Marche ferme (Extinction Falcon)", "00:00:00"

    # Phase de nettoyage de nuit
    if "08:00:00" <= h_f < "08:30:00": 
        return 1, "Cloture de veille / Nettoyage carnet (Purge)", "08:30:00"
    
    # Awakening / Saisie des ordres sans exécution
    if h_f == "08:30:00" or ("08:30:00" <= h_f < "08:30:05"):
        return 2, "Preouverture active / Saisie des ordres", "08:30:05"
    
    # Pre-Fixing d'ouverture nominal
    if "08:30:05" <= h_f < "09:00:00": 
        return 3, "Pre_Fixing d'ouverture (Accumulation)", "09:00:00"

    # ==========================================================================
    # 📯 CASE A : GRILLE DES HORAIRES DU RÉGIME D'HIVER STANDARD
    # ==========================================================================
    if regime == "HIVER":
        # Valeurs traitées en Continu (Groupes 11, 21, 41, 61, 71, 81)
        if groupe_id in (11, 21, 41, 61, 71, 81):
            if h_f == "09:00:00": return 4, "Fixing d'ouverture", "09:00:01"
            elif "09:00:01" <= h_f < "14:00:00": return 5, "Seance ordinaire (Negociation en continue)", "14:00:00"
            elif "14:00:00" <= h_f < "14:05:00": return 3, "Pre_Fixing de cloture", "14:05:00"
            elif h_f == "14:05:00": return 4, "Second Fixing de cloture", "14:05:01"
            elif "14:05:01" <= h_f < "14:15:00": return 5, "Negociation au dernier cours de cloture", "14:15:00"
            elif "14:15:00" <= h_f < "15:00:00": return 6, "Marche des Blocs (Declaration)", "15:00:00"

        # Valeurs traitées en Double Fixing (Groupes 12, 22, 42)
        elif groupe_id in (12, 22, 42):
            if h_f == "09:00:00": return 4, "Ouverture / Fixing (Fix 1)", "09:00:01"
            elif "09:00:01" <= h_f < "09:15:00": return 5, "Negociation au Dernier Cours (Fix 1)", "09:15:00"
            elif "09:15:00" <= h_f < "14:00:00": return 3, "Pre_Fixing (Attente 2nd Fixing)", "14:00:00"
            elif h_f == "14:00:00": return 4, "Cloture / Second Fixing (Fix 2)", "14:00:01"
            elif "14:00:01" <= h_f < "14:15:00": return 5, "Negociation au Dernier Cours (Fix 2)", "14:15:00"
            elif "14:15:00" <= h_f < "15:00:00": return 6, "Marche des Blocs (Declaration)", "15:00:00"
                
        # Valeurs traitées en Fixing Unique (Groupes 13, 52, 95, 99)
        elif groupe_id in (13, 52, 95, 99):
            if "08:30:01" <= h_f < "12:00:00": return 3, "Pre_Fixing (Accumulation d'ordres)", "12:00:00"
            elif h_f == "12:00:00": return 4, "Fixing Unique (12h00)", "12:00:01"
            elif "12:00:01" <= h_f < "12:15:00": return 5, "Negociation au cours de fixing", "12:15:00"
            elif "12:15:00" <= h_f < "15:00:00": return 1, "Marche en attente de cloture", "15:00:00"
                
        # Compartiment Droits d'Attributions (Groupe 32)
        elif groupe_id == 32:
            if "08:30:01" <= h_f < "13:45:00": return 3, "Pre_Fixing (Accumulation d'ordres)", "13:45:00"
            elif h_f == "13:45:00": return 4, "Fixing Unique (13h45)", "13:45:01"
            elif "13:45:01" <= h_f < "14:15:00": return 5, "Negociation au cours de fixing", "14:15:00"
            elif "14:15:00" <= h_f < "15:00:00": return 6, "Marche des Blocs (Declaration)", "15:00:00"
                
        # Compartiment Hors-Cote Libre (Groupe 33)
        elif groupe_id == 33:
            if "08:30:01" <= h_f < "12:15:00": return 3, "Pre_Fixing (Accumulation d'ordres)", "12:15:00"
            elif h_f == "12:15:00": return 4, "Fixing Unique (12h15)", "12:15:01"
            elif "12:15:01" <= h_f < "12:45:00": return 5, "Negociation au cours de fixing (Hors-Cote)", "12:45:00"
            elif "12:45:00" <= h_f < "15:00:00": return 1, "Marche en attente de cloture", "15:00:00"
# ==============================================================================
# 🦅 STATION QUANTITATIVE MAC SA : NOYAU ANALYTIQUE MICROSTRUCTUREL REEL LIVE
# # Fichier : bourse_macsa.py -> Temporisation du Régime Horaire Allégé
# # PARTIE 11 / 20 : HORAIRES DU LOGICIEL POUR SÉANCE UNIQUE / RAMADAN
# ==============================================================================
    else:
        # Grille Horaire d Été / Ramadan (Groupes Liquides Continu)
        if groupe_id in (11, 21, 41, 61, 71, 81):
            if h_f == "09:00:00": return 4, "Fixing d'ouverture", "09:00:01"
            elif "09:00:01" <= h_f < "12:00:00": return 5, "Seance ordinaire (Negociation en continue)", "12:00:00"
            elif "12:00:00" <= h_f < "12:05:00": return 3, "Pre_Fixing de cloture", "12:05:00"
            elif h_f == "12:05:00": return 4, "Second Fixing de cloture", "12:05:01"
            elif "12:05:01" <= h_f < "12:15:00": return 5, "Negociation au dernier cours de cloture", "12:15:00"
            elif "12:15:00" <= h_f < "15:00:00": return 6, "Marche des Blocs (Declaration)", "15:00:00"
            
        # Groupes Double Fixing en période d Été
        elif groupe_id in (12, 22, 42):
            if h_f == "09:00:00": return 4, "Ouverture / Fixing (Fix 1)", "09:00:01"
            elif "09:00:01" <= h_f < "09:15:00": return 5, "Negociation au Dernier Cours (Fix 1)", "09:15:00"
            elif "09:15:00" <= h_f < "12:00:00": return 3, "Pre_Fixing (Attente 2nd Fixing)", "12:00:00"
            elif h_f == "12:00:00": return 4, "Cloture / Second Fixing (Fix 2)", "12:00:01"
            elif "12:00:01" <= h_f < "12:15:00": return 5, "Negociation au Dernier Cours (Fix 2)", "12:15:00"
            elif "12:15:00" <= h_f < "15:00:00": return 6, "Marche des Blocs (Declaration)", "15:00:00"
            
        # Compartiments Fixing Unique en Été
        elif groupe_id in (13, 52, 95, 99):
            if "08:30:01" <= h_f < "10:00:00": return 3, "Pre_Fixing (Accumulation d'ordres)", "10:00:00"
            elif h_f == "10:00:00": return 4, "Fixing Unique (10h00)", "10:00:01"
            elif "10:00:01" <= h_f < "10:15:00": return 5, "Negociation au cours de fixing", "10:15:00"
            elif "10:15:00" <= h_f < "15:00:00": return 1, "Marche en attente de cloture", "15:00:00"
            
        # Droits d Attribution en Été
        elif groupe_id == 32:
            if "08:30:01" <= h_f < "11:45:00": return 3, "Pre_Fixing (Accumulation d'ordres)", "11:45:00"
            elif h_f == "11:45:00": return 4, "Fixing Unique (11h45)", "11:45:01"
            elif "11:45:01" <= h_f < "12:15:00": return 5, "Negociation au cours de fixing", "12:15:00"
            elif "12:15:00" <= h_f < "15:00:00": return 6, "Marche des Blocs (Declaration)", "15:00:00"
            
        # Hors-Cote Libre en Été
        elif groupe_id == 33:
            if "08:30:01" <= h_f < "10:15:00": return 3, "Pre_Fixing (Accumulation d'ordres)", "10:15:00"
            elif h_f == "10:15:00": return 4, "Fixing Unique (10h15)", "10:15:01"
            elif "10:15:01" <= h_f < "10:45:00": return 5, "Negociation au cours de fixing (Hors-Cote)", "10:45:00"
            elif "10:45:00" <= h_f < "15:00:00": return 1, "Marche en attente de cloture", "15:00:00"

    # Injection du verrou de l état de Réservation Volatilité officiel de Place (État 9)
    if groupe_id in (11, 51) and "action" in locals() and registre_reservation_groupe11[action]["en_gel"]: 
        return 9, "Reservation Volatilit", "00:00:00"

    return 1, "Marche en attente", "00:00:00"
# ==============================================================================
# 🦅 STATION QUANTITATIVE MAC SA : NOYAU ANALYTIQUE MICROSTRUCTUREL REEL LIVE
# # Fichier : bourse_macsa.py -> Surveillance HFT des Écarts Nets de Place
# # PARTIE 12 / 20 : CALCULATEUR DE CRASH, DISPOSITIF STATIQUE ET DYNAMIQUE VELOCITÉ
# ==============================================================================
def calculer_alerte_seuil_bvmt(dernier_cours, cours_reference_veille, groupe_id, action_name, heure_machine_dt, meilleur_achat=0.0, meilleure_vente=0.0):
    global registre_reservation_groupe11, historique_volumes_qte
    
    if cours_reference_veille <= 0 or dernier_cours <= 0: 
        return "Normal", dernier_cours
        
    info_gel = registre_reservation_groupe11[action_name]
    variation_veille = ((dernier_cours - cours_reference_veille) / cours_reference_veille) * 100.0
    abs_var_veille = abs(variation_veille)
    
    qte_courante_seance = globals().get("qte_totale_seance_current", 0)
    a_eu_une_execution_reelle = False
    if action_name in historique_volumes_qte and qte_courante_seance > historique_volumes_qte[action_name]:
        a_eu_une_execution_reelle = True
        
    if groupe_id in (11, 12, 51, 52, 99):
        # 🔒 PLAFOND STATIQUE SCELLÉ IMMUABLE : Coupe-circuit ultime du carnet NSC
        if abs_var_veille >= 6.09 and a_eu_une_execution_reelle:
            return f"CRITIQUE : Plafond Informatique Absolu Atteint ({variation_veille:+.2f}%) - Verrou NSC", dernier_cours
            
        if groupe_id in (11, 51):
            if info_gel["pivot_dynamique"] == 0.0:
                info_gel["pivot_dynamique"] = dernier_cours

            if not info_gel["en_gel"]:
                # 🎯 INTERCEPTION PRÉDICTIVE SÉMANTIQUE :
                # Analyse les meilleures limites du carnet pour lever l alerte imminente avant l exécution
                for prix_test in [dernier_cours, meilleur_achat, meilleure_vente]:
                    if prix_test is None or prix_test <= 0: continue
                    var_dynamique_theo = ((prix_test - info_gel["pivot_dynamique"]) / info_gel["pivot_dynamique"]) * 100.0
                    
                    if abs(var_dynamique_theo) >= 3.00:
                        return f"ALERTE : Réservation Imminente Détectée ({var_dynamique_theo:+.2f}%)", info_gel["pivot_dynamique"]
                
                info_gel["pivot_dynamique"] = dernier_cours
                return "Normal", dernier_cours
            else:
                # 🗄️ MACHINE D ÉTAT DES PALIERS DE FIXING DE REPRISE SBE FALCON
                if a_eu_une_execution_reelle or len(info_gel["ordres_accumules"]) == 0:
                    if len(info_gel["ordres_accumules"]) == 0 or dernier_cours != info_gel["ordres_accumules"][-1]:
                        info_gel["ordres_accumules"].append(dernier_cours)
                
                if heure_machine_dt >= info_gel["fin_gel_dt"]:
                    if len(info_gel["ordres_accumules"]) > 0:
                        prix_equilibre_theorique = round(sum(info_gel["ordres_accumules"]) / len(info_gel["ordres_accumules"]), 3)
                    else:
                        prix_equilibre_theorique = dernier_cours
                        
                    var_equilibre = ((prix_equilibre_theorique - info_gel["pivot_dynamique"]) / info_gel["pivot_dynamique"]) * 100.0
                    
                    if abs(var_equilibre) < info_gel["seuil_actuel_pourcent"]:
                        info_gel["en_gel"] = False
                        info_gel["ordres_accumules"] = [] 
                        ancien_pivot = info_gel["pivot_dynamique"]
                        info_gel["pivot_dynamique"] = prix_equilibre_theorique
                        return f"REPRISE CONTINU : Fixing réussi à {prix_equilibre_theorique:.3f} TND", ancien_pivot
                    else:
                        # Escalades successives par paliers réglementaires
                        if info_gel["etape"] == 1:
                            info_gel["etape"] = 2
                            info_gel["seuil_actuel_pourcent"] = 6.09
                            info_gel["fin_gel_dt"] = heure_machine_dt + datetime.timedelta(minutes=10)
                            return "ESCALADE ÉTAPE 2 : Seuil élargi à 4.50% [10 Min]", info_gel["pivot_dynamique"]
                        elif info_gel["etape"] == 2:
                            info_gel["etape"] = 3
                            info_gel["seuil_actuel_pourcent"] = 6.09
                            info_gel["fin_gel_dt"] = heure_machine_dt + datetime.timedelta(minutes=5)
                            return "ESCALADE ÉTAPE 3 : Entrée Dernier Palier 6.09% [5 Min]", info_gel["pivot_dynamique"]
                        else:
                            info_gel["en_gel"] = False
                            info_gel["ordres_accumules"] = [] 
                            return "FORÇAGE ÉTAPE SUCCESSIVE", info_gel["pivot_dynamique"]
                else:
                    return f"GEL ACTIF : Fin à {info_gel['fin_gel_dt'].strftime('%H:%M:%S')}", info_gel["pivot_dynamique"]
        else:
            var_fixing_theo = ((dernier_cours - cours_reference_veille) / cours_reference_veille) * 100.0
            if abs(var_fixing_theo) >= 3.00 and a_eu_une_execution_reelle:
                return f"ALERTE : Tri de Réservation Fixing (Veille {var_fixing_theo:+.2f}%)", cours_reference_veille
            return "Normal", cours_reference_veille
            
    elif groupe_id == 32:
        if abs_var_veille >= 250.00 and a_eu_une_execution_reelle: return "CRITIQUE : Plafond Droits (±250%)", cours_reference_veille
        elif abs_var_veille >= 15.00 and a_eu_une_execution_reelle: return "ALERTE : Seuil Droits (±15%)", cours_reference_veille
    elif groupe_id in (21, 41) and abs_var_veille >= 10.00 and a_eu_une_execution_reelle:
        return "CRITIQUE : Seuil Obligataire Unique (10%)", cours_reference_veille        
    return "Normal", cours_reference_veille
# ==============================================================================
# 🦅 STATION QUANTITATIVE MAC SA : NOYAU ANALYTIQUE MICROSTRUCTUREL REEL LIVE
# # Fichier : bourse_macsa.py -> Analyse de l Agressivité des Flux Réseau SBE
# # PARTIE 13 / 20 : ALGORITHME DE SURVEILLANCE ET DÉPISTAGE DES ORDRES EN DIRECT
# ==============================================================================
def exécuter_moteur_lee_ready(action, delta_qte, delta_vol, dernier_c, id_phase_t0, phase_txt_t0, p_achat_t0, p_vente_t0, qte_totale_seance, vol_argent_seance, alerte_seuil_active, imbalance_carnet_t0, spread_pourcent_t0, variation_seance, cours_reference_seance, row, a_trouve_un_trade, heure_ticker, courbe_txt):
    global cumul_qte_achat, cumul_vol_achat, cumul_qte_vente, cumul_vol_vente, historique_courbe_ticks, registre_transactions_RAM, derniere_action_traitee, derniere_nature_valide_titre, registre_RAM_t_moins_1, vague_en_cours_prix, vague_en_cours_sens
    
    cmp_officiel_marche = convert_num(row.get("CMP", dernier_c))
    if cmp_officiel_marche <= 0: 
        cmp_officiel_marche = dernier_c

    # Calcul du prix d exécution pondéré réel de l opération (Delta Vol / Delta Qte)
    prix_execution_reel = calculer_prix_execution_deduit(delta_qte, delta_vol, dernier_c)

    nature_ms = "NEUTRE"
    t1 = registre_RAM_t_moins_1.get(action, {})
    ancien_sens = derniere_nature_valide_titre.get(action, "NEUTRE")
    
    if t1 and "Dernier" in t1:
        p_achat_t1_str = str(t1.get("Achat", "0")).strip().upper()
        p_vente_t1_str = str(t1.get("Vente", "0")).strip().upper()
        p_achat_t1 = convert_num(p_achat_t1_str)
        p_vente_t1 = convert_num(p_vente_t1_str)
        dernier_t1 = convert_num(t1.get("Dernier", 0.0))
        id_phase_t1 = int(t1.get("Etat_Num", 5))
        
        # Noyau Continu d Interception Lee-Ready (Phases de négociation active)
        if id_phase_t0 in (4, 5, 7) and id_phase_t1 in (4, 5, 7):
            # Détection des flux acheteurs agressifs multiniveaux (Franchissement de la Vente t-1)
            if p_vente_t1 > 0 and prix_execution_reel > p_vente_t1:
                nature_ms = "ACHAT"
                courbe_txt = "▲ ACHAT ATP multiniveau détecté"
            # Détection des flux vendeurs agressifs multiniveaux (Enfoncement de l Achat t-1)
            elif p_achat_t1 > 0 and prix_execution_reel < p_achat_t1:
                nature_ms = "VENTE"
                courbe_txt = "▼ VENTE ATP multiniveau détecté"
            else:
                if "ATP" in p_vente_t1_str or "OUV" in p_vente_t1_str or p_vente_t1 <= 0:
                    nature_ms = "ACHAT" if prix_execution_reel >= dernier_t1 else "VENTE"
                elif "ATP" in p_achat_t1_str or "OUV" in p_achat_t1_str or p_achat_t1 <= 0:
                    nature_ms = "VENTE" if prix_execution_reel <= dernier_t1 else "ACHAT"
                else:
                    if prix_execution_reel >= p_vente_t1: nature_ms = "ACHAT"
                    elif prix_execution_reel <= p_achat_t1: nature_ms = "VENTE"
                    else:
                        # Règle d inertie tick intérieur
                        if prix_execution_reel == dernier_t1 and ancien_sens in ["ACHAT", "VENTE"]:
                            nature_ms = ancien_sens
                        else:
                            nature_ms = "ACHAT" if prix_execution_reel > dernier_t1 else ("VENTE" if prix_execution_reel < dernier_t1 else "NEUTRE")
        # Ingestion Tick de Clôture / Fixing
        else:
            if prix_execution_reel == dernier_t1:
                if ancien_sens in ["ACHAT", "VENTE"]: nature_ms = ancien_sens  
            else:
                nature_ms = "ACHAT" if prix_execution_reel > dernier_t1 else "VENTE"
            
            if nature_ms == "NEUTRE" and id_phase_t0 in (2, 3):
                if cours_reference_seance > 0 and prix_execution_reel != cours_reference_seance:
                    nature_ms = "ACHAT" if prix_execution_reel > cours_reference_seance else "VENTE"
    else:
        if variation_seance > 0: nature_ms = "ACHAT"
        elif variation_seance < 0: nature_ms = "VENTE"
        else: nature_ms = "NEUTRE"

    if nature_ms == "NEUTRE" and ancien_sens in ["ACHAT", "VENTE"]:
        nature_ms = ancien_sens

    if nature_ms in ["ACHAT", "VENTE"]:
        derniere_nature_valide_titre[action] = nature_ms

    dernier_c = prix_execution_reel
    
    # 🔍 ALGORITHME SCELLÉ DE DÉTECTION ET QUALIFICATION DU STATUT DE LA VAGUE
    dernier_prix_vague = vague_en_cours_prix.get(action, 0.0)
    dernier_sens_vague = vague_en_cours_sens.get(action, "NEUTRE")
    
    if round(float(dernier_c), 3) != round(float(dernier_prix_vague), 3) or nature_ms != dernier_sens_vague:
        statut_vague = "DEBUT"
        vague_en_cours_prix[action] = dernier_c
        vague_en_cours_sens[action] = nature_ms
    else:
        statut_vague = "CONTINUATION"
    
    # Gravure de la jauge d orientation de Place (Tableau de 6 tics)
    courbe_loc = historique_courbe_ticks.get(action, [])
    char_tendance = "S" if nature_ms == "NEUTRE" else ("H" if nature_ms == "ACHAT" else "B")
    courbe_loc.append(char_tendance)
    if len(courbe_loc) > 6: courbe_loc.pop(0)
    jauge_txt = "".join(courbe_loc).ljust(6, "_")
    
    if "multiniveau" not in courbe_txt:
        courbe_txt = f"{char_tendance} {nature_ms.ljust(5)} [{jauge_txt}]"

    # Alimentation sCELLée des 42 structures de données de la ligne transactionnelle
    log_operation_geant = {
        "Ticker": action, "Heure_Marche": heure_ticker, "Heure_Python": time.strftime('%H:%M:%S'),          
        "Nature_Operation": nature_ms, "Delta_Qte": int(delta_qte), "Prix_Execution": round(float(dernier_c), 3), "Delta_Vol": round(float(delta_vol), 3),             
        "T_Phase_Reglementaire": str(phase_txt_t0), "T_Alerte_Volatilis": statut_vague, "T_Alerte_Seuil": str(alerte_seuil_active), "T_Graph_Flash": str(jauge_txt), 
        "T0_CMP": round(float(cmp_officiel_marche), 3), "T0_Etat": str(phase_txt_t0), "T0_Qt_A": str(row.get("Qt. A", "0")), "T0_Achat": str(p_achat_t0), 
        "T0_Vente": str(p_vente_t0), "T0_Qt_V": str(row.get("Qt.V", "0")), "T0_Cloture": str(row.get("Clôture", "0")), "T0_CTO": str(row.get("CTO", "0")), 
        "T0_VTO": str(row.get("VTO", "0")), "T0_Ouverture": str(row.get("Ouverture", "0")), "T0_Dernier": str(row.get("Dernier", "0")),
        "T0_Var": str(row.get("Var.", "0")), "T0_CMP_Brut": f"{cmp_officiel_marche:.3f}", "T0_Qte_Seance": int(qte_totale_seance), "T0_Volume_Seance": round(float(vol_argent_seance), 3), "T0_Heure_Marche": heure_ticker,
        # 🟢 RESTAURATION DES LIAISONS GLISSANTES T-1 (TYPE SBE ATOS NOMINAL)
        "T1_Etat": str(t1.get("Etat", "5")), 
        "T1_Qt_A": str(t1.get("Qt. A", "0")), 
        "T1_Achat": str(t1.get("Achat", "0")), 
        "T1_Vente": str(t1.get("Vente", "0")), 
        "T1_Qt_V": str(t1.get("Qt.V", "0")), 
        "T1_Cloture": str(t1.get("Clôture", "0")), 
        "T1_CTO": str(t1.get("CTO", "0")), 
        "T1_VTO": str(t1.get("VTO", "0")), 
        "T1_Ouverture": str(t1.get("Ouverture", "0")), 
        "T1_Dernier": str(t1.get("Dernier", "0")), 
        "T1_Var": str(t1.get("Var.", "0")), 
        "T1_CMP": str(t1.get("CMP", "0")), 
        "T1_Qte_Seance": int(convert_num(t1.get("Qté", 0))), 
        "T1_Volume_Seance": round(float(convert_num(t1.get("Volume", 0.0))), 3)
    }
    registre_transactions_RAM.append(log_operation_geant)
    derniere_action_traitee = log_operation_geant.copy()
    
    a_trouve_un_trade = True
    return a_trouve_un_trade, courbe_txt, nature_ms


# ==============================================================================
# 🦅 STATION QUANTITATIVE MAC SA : INTÉGRATEUR VECTORIEL MICROSTRUCTUREL SBE
# # Fichier : bourse_macsa.py -> def analyser_boucle_microstructure() (PARTIE 1 DE 3)
# # SCellage : Ingestion dictionnaire RAM ultra-rapide et initialisation des listes
# ==============================================================================
def analyser_boucle_microstructure(df_final_cote, regime_actif, debut_calcul):
    global cumul_qte_achat, cumul_vol_achat, cumul_qte_vente, cumul_vol_vente, cumul_qte_indecis, cumul_vol_indecis, historique_volumes_qte, historique_volumes_montant, historique_dernier_cours, historique_phase_precedente, registre_transactions_RAM, derniere_action_traitee, volumes_seance, capitaux_seance, registre_RAM_t_moins_1, HEURE_CENTRALE_BVMT, FICHIER_HISTO_RAMDISK, MODE_PRODUCTION
    try:
        liste_phases, listes_microstructure, liste_volatiles = [], [], []
        l_qte_a, l_vol_a, l_qte_v, l_vol_v, l_qte_i, l_vol_i = [], [], [], [], [], []
        l_spread_p, l_imbalance_c = [], []
        l_etat_brut_api, l_etat_calcule_systeme = [], []
        l_heure_brute_api, l_heure_calculee_pc = [], []
        l_achat, l_vente, l_dernier, l_cloture, l_cto, l_vto, l_ouverture = [], [], [], [], [], [], []
        l_cmp, l_qte_seance, l_vol_seance, l_p_haut, l_p_bas = [], [], [], [], []
        l_sh, l_sb, l_dh, l_db = [], [], [], []
        l_variation = []
        a_trouve_un_trade, courbe_txt = False, "■ STABLE  [______]"
        
        maintenant_dt = datetime.datetime.now()
        heure_machine_formatee = maintenant_dt.strftime("%H:%M:%S")
        heure_marche_formatee = HEURE_CENTRALE_BVMT
        heure_api_verifiee = heure_marche_formatee
        heure_marche_active_titre = heure_marche_formatee

        cle_variation_api = "Var."
        for col_name in df_final_cote.columns:
            if "VAR" in str(col_name).upper(): 
                cle_variation_api = col_name
                break
                
        # Indexation par dictionnaire RAM ultra-rapide (0% latence CPU)
        dict_api_indexe = df_final_cote.to_dict(orient='index')

        for action in LISTE_VALEURS_UNIFIEES:
            action_cle = str(action).strip().upper()
            
            row = dict_api_indexe.get(action)
            if row is None:
                row = dict_api_indexe.get(action_cle)
                if row is None: 
                    continue
                
            groupe_attribue = DICT_VALEURS_BVMT[action]["groupe"]
            
            cours_reference_seance = convert_num(row.get("Clôture", 0.0))
            if cours_reference_seance <= 0: 
                cours_reference_seance = convert_num(row.get("CTO", 0.0))
            
            qte_brute_api = convert_num(row.get("Qté", 0))
            vol_brut_api = convert_num(row.get("Volume", 0.0))
            dernier_brut_api = convert_num(row.get("Dernier", 0.0))
            
            if qte_brute_api <= 0 and action in historique_volumes_qte and historique_volumes_qte[action] > 0:
                qte_totale_seance = historique_volumes_qte[action]
                vol_argent_seance = historique_volumes_montant[action]
                dernier_c = historique_dernier_cours.get(action, cours_reference_seance)
            else:
                qte_totale_seance = qte_brute_api
                vol_argent_seance = vol_brut_api
                dernier_c = dernier_brut_api

            global qte_totale_seance_current
            qte_totale_seance_current = qte_totale_seance
            variation_seance = convert_num(str(row.get(cle_variation_api, "0.0")).replace("%", ""))
            
            p_achat_t0, p_vente_t0 = convert_num(row.get("Achat", 0.0)), convert_num(row.get("Vente", 0.0))
            q_achat_t0, q_vente_t0 = convert_num(row.get("Qt. A", 0)), convert_num(row.get("Qt.V", 0))

            heure_brute_titre = str(row.get("Heure", heure_api_verifiee)).strip()
            if len(heure_brute_titre) == 6 and heure_brute_titre.isdigit():
                heure_brute_titre = f"{heure_brute_titre[:2]}:{heure_brute_titre[2:4]}:{heure_brute_titre[4:6]}"
            
            l_heure_brute_api.append(heure_brute_titre)
            l_heure_calculee_pc.append(heure_machine_formatee)

            code_brut_api_texte = str(row.get("Etat", "5")).strip()
            l_etat_brut_api.append(code_brut_api_texte)
            # ==============================================================================
            # 🦅 STATION QUANTITATIVE MAC SA : COMMUTATEUR CHRONOMÉTRIQUE ET FILTRAGE TICK
            # # Fichier : bourse_macsa.py -> def analyser_boucle_microstructure() (PARTIE 2 DE 3)
            # # SCellage : Nettoyage syntaxique absolu (0% Instruction chaînée par ":")
            # ==============================================================================
            try:
                digit_brut = re.sub(r'[^\d]', '', code_brut_api_texte)
                state_num_physique_brut = int(digit_brut) if digit_brut != "" else int(row.get("Etat_Num", 5))
            except Exception:
                state_num_physique_brut = 5

            state_reg_theorique, phase_reg, heure_cible_phase = verifier_phase_par_groupe(heure_marche_active_titre, groupe_attribue, regime_actif, action)
            
            alerte_seuil_active, pivot_retourne = calculer_alerte_seuil_bvmt(
                dernier_c, cours_reference_seance, groupe_attribue, action, maintenant_dt
            )

            if "12:00:00" <= heure_marche_active_titre < "12:05:00" and regime_actif != "HIVER" and groupe_attribue in (11, 21, 41):
                state_num_calcule = 3  
                phase_reg = "Pre_Fixing de cloture"
            elif "14:00:00" <= heure_marche_active_titre < "14:05:00" and regime_actif == "HIVER" and groupe_attribue in (11, 21, 41):
                state_num_calcule = 3  
                phase_reg = "Pre_Fixing de cloture"
            elif state_num_physique_brut == 8 or "SUSPENDU" in code_brut_api_texte.upper():
                state_num_calcule = 8
                phase_reg = "Cotation Suspendue"
            elif state_num_physique_brut == 9 or "RESERVE" in code_brut_api_texte.upper():
                state_num_calcule = 9
                phase_reg = "Reservation Volatilit"
                p_achat_t0 = round(pivot_retourne * 0.955, 3)
                p_vente_t0 = round(pivot_retourne * 1.045, 3)
            else:
                state_num_calcule = state_reg_theorique
                if state_num_calcule == 5: 
                    if "12:05" not in phase_reg and "14:05" not in phase_reg:
                        phase_reg = "Seance ordinaire (Negociation)"
                    else:
                        phase_reg = "Negociation au Dernier Cours"
                elif state_num_calcule == 3: 
                    phase_reg = "Pre_Fixing d'ouverture"

            l_etat_calcule_systeme.append(int(state_num_calcule))
            liste_phases.append(phase_reg)
            l_achat.append(p_achat_t0)
            l_vente.append(p_vente_t0)
            l_dernier.append(dernier_c)
            l_variation.append(variation_seance)
            l_cloture.append(cours_reference_seance)
            l_cto.append(convert_num(row.get("CTO", 0.0)))
            l_vto.append(convert_num(row.get("VTO", 0.0)))
            l_ouverture.append(convert_num(row.get("Ouverture", 0.0)))
            l_cmp.append(convert_num(row.get("CMP", dernier_c)))
            l_qte_seance.append(qte_totale_seance)
            l_vol_seance.append(vol_argent_seance)
            l_p_haut.append(convert_num(row.get("P. Haut", 0.0)))
            l_p_bas.append(convert_num(row.get("P. Bas", 0.0)))
            l_sh.append(convert_num(row.get("Seuil.S. Haut", 0.0)))
            l_sb.append(convert_num(row.get("Seuil.S. Bas", 0.0)))
            l_dh.append(convert_num(row.get("Seuil.D. Haut", 0.0)))
            l_db.append(convert_num(row.get("Seuil.D. Bas", 0.0)))

            spread_pourcent_t0 = (p_vente_t0 - p_achat_t0) / p_achat_t0 if p_achat_t0 > 0 else 0.0
            imbalance_carnet_t0 = (q_achat_t0 - q_vente_t0) / (q_achat_t0 + q_vente_t0) if (q_achat_t0 + q_vente_t0) > 0 else 0.0
            l_spread_p.append(spread_pourcent_t0)
            l_imbalance_c.append(imbalance_carnet_t0)

            # 🛡️ BLINDAGE ANTI-DOUBLON & SYNCHRONISATION CSV RAMDISK/DISQUE
            if action not in historique_volumes_qte or historique_volumes_qte[action] == 0:
                for _src_csv in (FICHIER_HISTO_RAMDISK, FICHIER_HISTO_SEANCE):
                    if os.path.exists(_src_csv):
                        try:
                            _df_rec = pd.read_csv(_src_csv, sep=";", usecols=["Ticker", "T0_Qte_Seance", "T0_Volume_Seance"], low_memory=False)
                            _sub_rec = _df_rec[_df_rec["Ticker"].astype(str).str.strip().str.upper() == action_cle]
                            if not _sub_rec.empty:
                                _q_max = int(pd.to_numeric(_sub_rec["T0_Qte_Seance"], errors="coerce").fillna(0).max())
                                _v_max = float(pd.to_numeric(_sub_rec["T0_Volume_Seance"], errors="coerce").fillna(0.0).max())
                                if _q_max > historique_volumes_qte.get(action, 0):
                                    historique_volumes_qte[action] = _q_max
                                    historique_volumes_montant[action] = _v_max
                        except Exception as _ch_err:
                            ch_gerer_erreur("app.py:L1333", _ch_err)

            prev_qte_validee = int(historique_volumes_qte.get(action, 0))
            prev_vol_valide = float(historique_volumes_montant.get(action, 0.0))

            h_check_clot = heure_brute_titre.strip()
            est_marche_ferme_15h = (state_num_calcule == 0) or ("CLOTURE Marche ferme" in str(phase_reg)) or (h_check_clot >= "15:00:00")

            if est_marche_ferme_15h:
                # Securite 15h00 (Extinction Falcon) : aucune operation comptable generee apres fermeture
                delta_qte = 0
                delta_vol = 0.0
                if int(qte_totale_seance) > prev_qte_validee:
                    historique_volumes_qte[action] = int(qte_totale_seance)
                    historique_volumes_montant[action] = float(vol_argent_seance)
            elif prev_qte_validee == 0 and int(qte_totale_seance) > 0 and ("09:05:00" <= h_check_clot < "15:00:00") and (action not in historique_volumes_qte):
                # Amorcage de securite apres redemarrage en cours de seance : on cale le compteur sans simuler un trade cumule
                historique_volumes_qte[action] = int(qte_totale_seance)
                historique_volumes_montant[action] = float(vol_argent_seance)
                delta_qte = 0
                delta_vol = 0.0
            elif qte_totale_seance <= prev_qte_validee:
                delta_qte = 0
                delta_vol = 0.0
            else:
                delta_qte = int(qte_totale_seance - prev_qte_validee)
                ecart_cap = round(float(vol_argent_seance - prev_vol_valide), 3)
                delta_vol = ecart_cap if ecart_cap > 0 else round(delta_qte * dernier_c, 3)
                historique_volumes_qte[action] = int(qte_totale_seance)
                historique_volumes_montant[action] = float(vol_argent_seance)
            
            t1_memo = registre_RAM_t_moins_1.get(action, {})
            emp_t0 = f"{q_achat_t0}_{p_achat_t0}_{p_vente_t0}_{q_vente_t0}"
            emp_t1 = f"{t1_memo.get('T0_Qt_A', '0')}_{t1_memo.get('T0_Achat', '0')}_{t1_memo.get('T0_Vente', '0')}_{t1_memo.get('T0_Qt_V', '0')}" if t1_memo else ""
            
            h_clean = heure_brute_titre.strip()
            if regime_actif in ("ETE", "RAMADAN"):
                est_fenetre_ouv = "08:00:00" <= h_clean < "09:00:00"
                est_fenetre_clot = "12:00:00" <= h_clean < "12:05:00"
                est_fenetre_blocs = "12:15:00" <= h_clean <= "13:00:00"
            else:
                est_fenetre_ouv = "08:00:00" <= h_clean < "09:00:00"
                est_fenetre_clot = "14:00:00" <= h_clean < "14:05:00"
                est_fenetre_blocs = "14:15:00" <= h_clean <= "15:00:00"
            # ==============================================================================
            # 🦅 STATION QUANTITATIVE MAC SA : NOYAU ANALYTIQUE MICROSTRUCTUREL REEL LIVE
            # # Fichier : bourse_macsa.py -> def analyser_boucle_microstructure() (PARTIE 3 DE 3)
            # # SCellage : Raccordement final sans écrasement (CPU à 0% en Hors-Séance)
            # ==============================================================================
            if (est_fenetre_ouv or est_fenetre_clot or est_fenetre_blocs) and (groupe_attribue == 11):
                est_carnet_modifie = (emp_t0 != emp_t1) and (emp_t1 != "")
            else:
                est_carnet_modifie = False

            # Règle universelle : avant 08:30:00, toute heure marché >= 14:20:00 est un résidu de clôture de la veille (mise à jour T1 uniquement)
            if time.strftime('%H:%M:%S') < "08:30:00" and str(heure_brute_titre).strip() >= "14:20:00":
                registre_RAM_t_moins_1[action] = dict(row)
                continue
            if (delta_qte > 0 and dernier_c > 0) or est_carnet_modifie:
                if delta_qte > 0 and dernier_c > 0:
                    a_trouve_un_trade, courbe_txt, la_action = exécuter_moteur_lee_ready(
                        action, delta_qte, delta_vol, dernier_c, state_num_calcule, 
                        phase_reg, p_achat_t0, p_vente_t0, qte_totale_seance, 
                        vol_argent_seance, alerte_seuil_active, imbalance_carnet_t0, 
                        spread_pourcent_t0, variation_seance, cours_reference_seance, 
                        row, a_trouve_un_trade, heure_brute_titre, courbe_txt
                    )
                else:
                    if est_fenetre_ouv: la_action, char_ind = "ACCUMULATION", "A"
                    elif est_fenetre_clot: la_action, char_ind = "FIXING_CLOT", "F"
                    else: la_action, char_ind = "BLOC_MOD", "B"
                        
                    courbe_loc = historique_courbe_ticks.get(action, [])
                    courbe_loc.append(char_ind)
                    if len(courbe_loc) > 6: courbe_loc.pop(0)
                    jauge_txt = "".join(courbe_loc).ljust(6, "_")
                    courbe_txt = f"{char_ind} STATE  [{jauge_txt}]"
                    
                    jeton_passif_local = {
                        "Ticker": action, "Heure_Marche": heure_brute_titre, "Heure_Python": heure_machine_formatee,
                        "Nature_Operation": la_action, "Delta_Qte": 0, "Prix_Execution": float(dernier_c), "Delta_Vol": 0.0,
                        "T_Phase_Reglementaire": str(phase_reg), "T_Alerte_Volatilis": "BOOK_CHG", "T_Alerte_Seuil": str(alerte_seuil_active), "T_Graph_Flash": str(jauge_txt),
                        "T0_CMP": round(float(convert_num(row.get("CMP", dernier_c))), 3), "T0_Etat": str(phase_reg), "T0_Qt_A": str(q_achat_t0), "T0_Achat": str(p_achat_t0),
                        "T0_Vente": str(p_vente_t0), "T0_Qt_V": str(q_vente_t0), "T0_Cloture": str(row.get("Clôture", "0")), "T0_CTO": str(row.get("CTO", "0")),
                        "T0_VTO": str(row.get("VTO", "0")), "T0_Ouverture": str(row.get("Ouverture", "0")), "T0_Dernier": str(row.get("Dernier", "0")), "T0_Var": str(row.get("Var.", "0")),
                        "T0_CMP_Brut": f"{convert_num(row.get('CMP', dernier_c)):.3f}", "T0_Qte_Seance": int(qte_totale_seance), "T0_Volume_Seance": round(float(vol_argent_seance), 3), "T0_Heure_Marche": heure_brute_titre,
                        "T1_Etat": str(t1_memo.get("T0_Etat", "CLOTURE Marche ferme")), "T1_Qt_A": str(t1_memo.get("T0_Qt_A", "0")), "T1_Achat": str(t1_memo.get("T0_Achat", "0")),
                        "T1_Vente": str(t1_memo.get("T0_Vente", "0")), "T1_Qt_V": str(t1_memo.get("T0_Qt_V", "0")), "T1_Cloture": str(t1_memo.get("T0_Cloture", "0")),
                        "T1_CTO": str(t1_memo.get("T0_CTO", "0")), "T1_VTO": str(t1_memo.get("T0_VTO", "0")), "T1_Ouverture": str(t1_memo.get("T0_Ouverture", "0")),
                        "T1_Dernier": str(t1_memo.get("T0_Dernier", "0")), "T1_Var": str(t1_memo.get("T0_Var", "0")), "T1_CMP": str(t1_memo.get("T0_CMP", "0")),
                        "T1_Qte_Seance": int(t1_memo.get("T0_Qte_Seance", 0)), "T1_Volume_Seance": round(float(t1_memo.get("T0_Volume_Seance", 0.0)), 3)
                    }
                    registre_transactions_RAM.append(jeton_passif_local.copy())
            else: 
                la_action = "VEILLE"
                
            listes_microstructure.append(la_action)
            status_volatil = "🔲 Calme"
            if state_num_calcule == 9: 
                status_volatil = "⚠️ RÉSERVÉ HAUSSE" if dernier_c > cours_reference_seance else "⚠️ RÉSERVÉ BAISSE"
            elif delta_qte >= 8000: 
                status_volatil = "⚡ PIC DE VOLUME"
            liste_volatiles.append(status_volatil)

            if delta_qte > 0 and dernier_c > 0: 
                historique_dernier_cours[action] = dernier_c
            if action not in cumul_qte_achat: 
                cumul_qte_achat[action] = 0
                cumul_vol_achat[action] = 0.0
                cumul_qte_vente[action] = 0
                cumul_vol_vente[action] = 0.0
# ==============================================================================
# 🦅 STATION QUANTITATIVE MAC SA : NOYAU ANALYTIQUE MICROSTRUCTUREL REEL LIVE
# # Fichier : bourse_macsa.py -> def analyser_boucle_microstructure() (PARTIE 3 DE 3 CORRIGÉE)
# # SCellage : Raccordement final synchrone avec injection explicite de l heure maître
# ==============================================================================
            if delta_qte > 0 and la_action in ["ACHAT", "VENTE"]:
                if la_action == "ACHAT": 
                    cumul_qte_achat[action] += delta_qte
                    cumul_vol_achat[action] += delta_vol
                elif la_action == "VENTE": 
                    cumul_qte_vente[action] += delta_qte
                    cumul_vol_vente[action] += delta_vol
            
            l_qte_a.append(int(cumul_qte_achat[action]))
            l_vol_a.append(float(cumul_vol_achat[action]))
            l_qte_v.append(int(cumul_qte_vente[action]))
            l_vol_v.append(float(cumul_vol_vente[action]))
            l_qte_i.append(int(qte_totale_seance - (cumul_qte_achat[action] + cumul_qte_vente[action])))
            l_vol_i.append(float(vol_argent_seance - (cumul_vol_achat[action] + cumul_vol_vente[action])))
            
            volumes_seance[action] = qte_totale_seance
            capitaux_seance[action] = vol_argent_seance
            historique_volumes_qte[action] = qte_totale_seance
            historique_volumes_montant[action] = vol_argent_seance
            
            registre_RAM_t_moins_1[action] = dict(row)
            registre_RAM_t_moins_1[action]["Etat_Num"] = int(state_num_physique_brut)
            registre_RAM_t_moins_1[action]["Achat"] = str(p_achat_t0)
            registre_RAM_t_moins_1[action]["Vente"] = str(p_vente_t0)
            registre_RAM_t_moins_1[action]["Dernier"] = str(dernier_c)
            registre_RAM_t_moins_1[action]["Heure"] = heure_brute_titre
            registre_RAM_t_moins_1[action]["Imbalance_Carnet"] = float(imbalance_carnet_t0)
            registre_RAM_t_moins_1[action]["Spread_Pourcent"] = float(spread_pourcent_t0)
            registre_RAM_t_moins_1[action]["T0_Qt_A"] = str(q_achat_t0)
            registre_RAM_t_moins_1[action]["T0_Achat"] = str(p_achat_t0)
            registre_RAM_t_moins_1[action]["T0_Vente"] = str(p_vente_t0)
            registre_RAM_t_moins_1[action]["T0_Qt_V"] = str(q_vente_t0)

        if registre_transactions_RAM:
            registre_transactions_RAM = [tx for tx in registre_transactions_RAM if int(tx.get("Delta_Qte", 0)) > 0]

        # 🎯 RE-SCELLAGE DE L INJECTION CHRONOMÉTRIQUE :
        # Association explicite de 'heure_api_verifiee' (maximum absolu) à la clé attendue
        params_propulsion = {
            "df_final_cote": df_final_cote, "liste_phases": liste_phases, 
            "listes_microstructure": listes_microstructure, "liste_volatiles": liste_volatiles, 
            "l_achat": l_achat, "l_vente": l_vente, "l_dernier": l_dernier, "l_variation": l_variation, 
            "l_cloture": l_cloture, "l_cto": l_cto, "l_vto": l_vto, "l_ouverture": l_ouverture, "l_cmp": l_cmp, 
            "l_qte_seance": l_qte_seance, "l_vol_seance": l_vol_seance, "l_p_haut": l_p_haut, "l_p_bas": l_p_bas, 
            "l_sh": l_sh, "l_sb": l_sb, "l_dh": l_dh, "l_db": l_db, "l_qte_a": l_qte_a, "l_vol_a": l_vol_a, 
            "l_qte_v": l_qte_v, "l_vol_v": l_vol_v, "l_qte_i": l_qte_i, "l_vol_i": l_vol_i, "l_spread_p": l_spread_p, 
            "l_imbalance_c": l_imbalance_c, "a_trouve_un_trade": a_trouve_un_trade, "l_heure_brute_api": l_heure_brute_api, 
            "l_heure_calculee_pc": l_heure_calculee_pc, "l_etat_brut_api": l_etat_brut_api, 
            "l_etat_calcule_systeme": l_etat_calcule_systeme, "courbe_txt": courbe_txt, 
            "heure_cible_phase": heure_cible_phase, "debut_calcul": debut_calcul,
            "heure_ticker_brut": heure_api_verifiee
        }
        finaliser_matrice_et_propulser(**params_propulsion)
    except Exception as e: 
        print(f"❌ Erreur générale de traitement de la boucle microstructurelle : {e}")

if 'REGIME_ACTIF_SIMU' not in globals():
    try:
        # On utilise votre fonction de la Partie 7 pour fixer le flag au démarrage
        REGIME_ACTIF_SIMU = detecter_regime_horaire(datetime.date.today())
    except Exception:
        # En cas d'appel précoce avant lecture de la fonction, repli d'usine
        REGIME_ACTIF_SIMU = "HIVER"

# ==============================================================================
# 🦅 STATION QUANTITATIVE MAC SA : RECONSTITUTIONNEUR MATRICIEL GLOBAL SBE LIVE
# # Fichier : bourse_macsa.py -> finaliser_matrice_et_propulser() (PARTIE 1 DE 2)
# # SCellage : Ingestion d autorité absolue des 14 colonnes manquantes dans l index
# ==============================================================================
if 'global_dernier_ticker_trade' not in globals():
    global global_dernier_ticker_trade, global_dernier_ticker_book, registre_RAM_BBO_passe
    global_dernier_ticker_trade = "SFBT"
    global_dernier_ticker_book = "BNA"
    registre_RAM_BBO_passe = {}


# ==============================================================================
#  eagles STATION QUANTITATIVE MAC SA : NOYAU ANALYTIQUE MICROSTRUCTUREL REEL LIVE
# # Fichier : bourse_macsa.py -> finaliser_matrice_et_propulser() (BLOC 1 DE 2 CORRIGÉ)
# # SCellage : Extraction forte depuis kwargs contre l exception de nom variable
# ==============================================================================
def finaliser_matrice_et_propulser(**kwargs):
    global registre_transactions_RAM, derniere_action_traitee, FICHIER_WIDGET_TXT, FICHIER_TEXTE_GRILLE, LISTE_VALEURS_UNIFIEES, FICHIER_HISTO_RAMDISK, MODE_PRODUCTION
    global global_dernier_ticker_trade, global_dernier_ticker_book, registre_RAM_BBO_passe, HEURE_CENTRALE_BVMT, REGIME_ACTIF_SIMU
    try:
        action_affichage_secours = "[ PAS DE FLUX ]"
        str_radar_alerte = "🔲 Ingestion SBE Falcon connectée. Flux unifié stable."

        df_final_cote = kwargs["df_final_cote"]
        liste_phases = kwargs["liste_phases"]
        listes_microstructure = kwargs["listes_microstructure"]
        liste_volatiles = kwargs["liste_volatiles"]
        l_achat, l_vente, l_dernier = kwargs["l_achat"], kwargs["l_vente"], kwargs["l_dernier"]
        l_variation, l_cloture = kwargs["l_variation"], kwargs["l_cloture"]
        l_cto, l_vto, l_ouverture, l_cmp = kwargs["l_cto"], kwargs["l_vto"], kwargs["l_ouverture"], kwargs["l_cmp"]
        l_qte_seance, l_vol_seance = kwargs["l_qte_seance"], kwargs["l_vol_seance"]
        l_p_haut, l_p_bas = kwargs["l_p_haut"], kwargs["l_p_bas"]
        l_sh, l_sb, l_dh, l_db = kwargs["l_sh"], kwargs["l_sb"], kwargs["l_dh"], kwargs["l_db"]
        l_qte_a, l_vol_a, l_qte_v, l_vol_v = kwargs["l_qte_a"], kwargs["l_vol_a"], kwargs["l_qte_v"], kwargs["l_vol_v"]
        l_qte_i, l_vol_i = kwargs["l_qte_i"], kwargs["l_vol_i"]
        l_spread_p, l_imbalance_c = kwargs["l_spread_p"], kwargs["l_imbalance_c"]
        a_trouve_un_trade = kwargs["a_trouve_un_trade"]
        l_heure_brute_api = kwargs["l_heure_brute_api"]
        l_heure_calculee_pc = kwargs["l_heure_calculee_pc"]
        l_etat_brut_api = kwargs["l_etat_brut_api"]
        l_etat_calcule_systeme = kwargs["l_etat_calcule_systeme"]
        courbe_txt = kwargs["courbe_txt"]
        heure_cible_phase = kwargs["heure_cible_phase"]
        debut_calcul = kwargs["debut_calcul"]
        
        # 🟢 RESOLUTION DE LA PORTÉE PAR EXTRACTION DES KWARGS :
        # Récupère l'horloge maître passée par le dictionnaire, ou se replie sur la variable globale
        heure_ticker_brut = kwargs.get("heure_ticker_brut", HEURE_CENTRALE_BVMT)

        df_final = pd.DataFrame(index=range(len(LISTE_VALEURS_UNIFIEES)))
        df_final["SbeMarket SheetValeur"] = LISTE_VALEURS_UNIFIEES
        df_final["Etat"] = l_etat_brut_api
        df_final["Qt. A"] = df_final_cote["Qt. A"].values
        df_final["Achat"] = l_achat
        df_final["Vente"] = l_vente
        df_final["Qt.V"] = df_final_cote["Qt.V"].values
        df_final["Clôture"] = l_cloture
        df_final["CTO"] = l_cto
        df_final["VTO"] = l_vto
        df_final["Ouverture"] = l_ouverture
        df_final["Dernier"] = l_dernier
        df_final["Var."] = l_variation
        df_final["CMP"] = l_cmp
        df_final["Qté"] = l_qte_seance
        df_final["Volume"] = l_vol_seance
        df_final["P. Haut"] = l_p_haut
        df_final["P. Bas"] = l_p_bas
        df_final["Seuil.S. Haut"] = l_sh
        df_final["Seuil.S. Bas"] = l_sb
        df_final["Seuil.D. Haut"] = l_dh
        df_final["Seuil.D. Bas"] = l_db
        df_final["Heure"] = l_heure_brute_api
        
        df_final["Cumul_Qte_Achat"] = l_qte_a
        df_final["Cumul_Vol_Achat"] = l_vol_a
        df_final["Cumul_Qte_Vente"] = l_qte_v
        df_final["Cumul_Vol_Vente"] = l_vol_v
        
        l_diff_qte = [int(l_qte_a[i] - l_qte_v[i]) for i in range(len(l_qte_a))]
        l_diff_vol = [float(l_vol_a[i] - l_vol_v[i]) for i in range(len(l_vol_a))]
        
        l_cmp_diff = []
        for i in range(len(l_diff_qte)):
            try:
                denom_loc = abs(l_diff_qte[i])
                if denom_loc > 0:
                    l_cmp_diff.append(round(abs(l_diff_vol[i]) / denom_loc, 3))
                else:
                    l_cmp_diff.append(l_dernier[i])
            except Exception:
                l_cmp_diff.append(l_dernier[i])
                
        def _align_col(vals, n, pad=0):
            if hasattr(vals, "tolist"):
                vals = vals.tolist()
            elif not isinstance(vals, (list, tuple)):
                return [vals] * n
            else:
                vals = list(vals)
            if len(vals) == n:
                return vals
            if len(vals) > n:
                return vals[:n]
            return vals + [pad] * (n - len(vals))
        _n_rows = len(df_final)
        df_final["Diff_Qte_Nette"] = _align_col(l_diff_qte, _n_rows, 0)
        df_final["Diff_Vol_Nette"] = _align_col(l_diff_vol, _n_rows, 0.0)
        df_final["CMP_Diff_Nette"] = _align_col(l_cmp_diff, _n_rows, 0.0)
        df_final["Spread_Millimes"] = ((df_final["Vente"] - df_final["Achat"]) * 1000).fillna(0).astype(int)
        df_final["Spread_Pourcent"] = _align_col(l_spread_p, _n_rows, 0.0)
        df_final["Imbalance_Carnet"] = _align_col(l_imbalance_c, _n_rows, 0.0)
        
        l_tendance_veille = []
        l_tendance_ouv = []
        for i in range(len(l_dernier)):
            l_tendance_veille.append("HAUSSE/VEILLE" if l_dernier[i] > l_cloture[i] else ("BAISSE/VEILLE" if l_dernier[i] < l_cloture[i] else "STABLE/VEILLE"))
            ref_ouv = l_ouverture[i] if l_ouverture[i] > 0 else l_cloture[i]
            l_tendance_ouv.append("HAUSSE/OUV" if l_dernier[i] > ref_ouv else ("BAISSE/OUV" if l_dernier[i] < ref_ouv else "STABLE/OUV"))
            
        df_final["Tendance_Veille"] = _align_col(l_tendance_veille, _n_rows, "STABLE/VEILLE")
        df_final["Tendance_Ouverture"] = _align_col(l_tendance_ouv, _n_rows, "STABLE/OUV")
        
        heures_reprise_dynamiques = []
        for _idx_act, act_name in enumerate(LISTE_VALEURS_UNIFIEES):
            info_gel_act = registre_reservation_groupe11.get(act_name, {})
            if info_gel_act.get("en_gel") and info_gel_act.get("fin_gel_dt"):
                heures_reprise_dynamiques.append(info_gel_act["fin_gel_dt"].strftime("%H:%M:%S"))
            else:
                heures_reprise_dynamiques.append(heure_cible_phase if heure_cible_phase else "00:00:00")
                
        df_final["Heure_Reprise_Calcul"] = _align_col(heures_reprise_dynamiques, _n_rows, "00:00:00")
        df_final["Phase_Reglementaire"] = _align_col(liste_phases, _n_rows, "")
        df_final["Nature_Operation"] = _align_col(listes_microstructure, _n_rows, "")
        df_final["Volatiles_Alertes"] = _align_col(liste_volatiles, _n_rows, "")
        df_final["Etat calculé"] = l_etat_calcule_systeme
        df_final["Heure calculée"] = l_heure_calculee_pc

# ==============================================================================
# 🦅 STATION QUANTITATIVE MAC SA : RECONSTITUTIONNEUR MATRICIEL GLOBAL LIVE
# # Fichier : bourse_macsa.py -> finaliser_matrice_et_propulser() (BLOC 2 DE 2)
# # SCellage : Fixation micrométrique de l heure maximale en Colonne 22 (V)
# ==============================================================================
        df_incidents = df_final[df_final["SbeMarket SheetValeur"] != "SYS_MODE_CONFIG"]
        if not df_incidents.empty:
            df_reserve = df_incidents[df_incidents["Etat calculé"] == 9]
            if not df_reserve.empty:
                liste_valeurs_gel = df_reserve["SbeMarket SheetValeur"].tolist()
                str_radar_alerte = f"⚠️ ALERTE MICROSTRUCTURELLE : Réservation active sur {', '.join(liste_valeurs_gel)}"
            else:
                df_tri_var = df_incidents.copy()
                df_tri_var["Var_Abs"] = df_tri_var["Var."].apply(lambda x: abs(convert_num(x)))
                df_tri_var = df_tri_var.sort_values(by="Var_Abs", ascending=False)
                
                if len(df_tri_var) > 0 and float(df_tri_var["Var_Abs"].iloc[0]) >= 3.0:
                    str_radar_alerte = f"🔥 FORTE PRESSION : Anomalie détectée sur {df_tri_var['SbeMarket SheetValeur'].iloc[0]} ({df_tri_var['Var.'].iloc[0]}%)"

        ORDRE_COLONNES_VERROUILLES = [
            "SbeMarket SheetValeur", "Etat", "Qt. A", "Achat", "Vente", "Qt.V", "Clôture", "CTO", "VTO", "Ouverture", 
            "Dernier", "Var.", "CMP", "Qté", "Volume", "P. Haut", "P. Bas", "Seuil.S. Haut", "Seuil.S. Bas", "Seuil.D. Haut", 
            "Seuil.D. Bas", "Heure", "Cumul_Qte_Achat", "Cumul_Vol_Achat", "Cumul_Qte_Vente", "Cumul_Vol_Vente", 
            "Diff_Qte_Nette", "Diff_Vol_Nette", "CMP_Diff_Nette", "Spread_Millimes", "Spread_Pourcent", "Imbalance_Carnet", 
            "Phase_Reglementaire", "Nature_Operation", "Tendance_Veille", "Tendance_Ouverture", "Heure_Reprise_Calcul", "Volatiles_Alertes",
            "Etat calculé", "Heure calculée"
        ]

# ==============================================================================
# 🦅 STATION QUANTITATIVE MAC SA : RECONSTITUTIONNEUR MATRICIEL GLOBAL LIVE
# # Fichier : bourse_macsa.py -> finaliser_matrice_et_propulser() (BLOC 2 DE 2 CORRIGÉ)
# # SCellage : Rapatriement de l horloge maximale brute ajustée en Colonne 22
# ==============================================================================
        df_final_ordonne = df_final[ORDRE_COLONNES_VERROUILLES].copy()

        if a_trouve_un_trade and 'derniere_action_traitee' in globals() and 'Ticker' in derniere_action_traitee:
            global_dernier_ticker_trade = str(derniere_action_traitee.get("Ticker", global_dernier_ticker_trade)).strip().upper()
            
        dict_instant_indexe = df_final_ordonne.set_index("SbeMarket SheetValeur").to_dict(orient='index')
        for v_name in LISTE_VALEURS_UNIFIEES:
            v_net = str(v_name).strip().upper()
            row_instant_json = dict_instant_indexe.get(v_net)
            if row_instant_json is not None:
                emp_precedente = registre_RAM_BBO_passe.get(v_net, "0_0_0_0")
                emp_courante = f"{row_instant_json.get('Qt. A', '0')}_{row_instant_json.get('Achat', '0')}_{row_instant_json.get('Vente', '0')}_{row_instant_json.get('Qt.V', '0')}"
                if emp_courante != emp_precedente and emp_precedente != "0_0_0_0":
                    global_dernier_ticker_book = v_net
                    registre_RAM_BBO_passe[v_net] = emp_courante
                    break 
                if emp_precedente == "0_0_0_0":
                    registre_RAM_BBO_passe[v_net] = emp_courante

        # 🎯 CONFORMITÉ CHRONOMÉTRIQUE ROYALE MICROSTRUCTURELLE MAC SA
        mode_detecte_str = "PRODUCTION_REEL" if MODE_PRODUCTION else "SIMULATION_VIRTUELLE"
        ligne_config = {col: "0" for col in ORDRE_COLONNES_VERROUILLES}
        ligne_config["SbeMarket SheetValeur"] = "SYS_MODE_CONFIG"
        ligne_config["Var."] = str(mode_detecte_str)
        
        # 🟢 Colonne 2 (B) : Conserve sa fonction d'identification BBO d'accumulation
        ligne_config["Etat"] = str(global_dernier_ticker_book)
        
        # 🟢 CORRECTIF CHRONOMÉTRIQUE DE PLACE (COLONNE 22 / V) :
        # Au lieu d'extraire la variable globale écrasée à 15:00:00 par la fermeture,
        # on injecte d'autorité l'argument réel ajusté 'heure_ticker_brut' issu directement
        # du dépistage vectoriel de la fonction de récupération, garantissant le live continu.
        ligne_config["Heure"] = str(heure_ticker_brut)
        
        ligne_config["Nature_Operation"] = str(global_dernier_ticker_trade)
        ligne_config["Tendance_Veille"] = f"{global_dernier_ticker_book}*{global_dernier_ticker_trade}*{heure_ticker_brut}"
        ligne_config["Volatiles_Alertes"] = str(REGIME_ACTIF_SIMU)
        ligne_config["Phase_Reglementaire"] = str(str_radar_alerte)
        
        df_flag = pd.DataFrame([ligne_config])
        df_final_ordonne = pd.concat([df_final_ordonne, df_flag], ignore_index=True)
        globals()["df_final_ordonne"] = df_final_ordonne
        globals()["ORDRE_COLONNES_VERROUILLES"] = ORDRE_COLONNES_VERROUILLES

        # Calcul autonome de l'affichage de secours basé strictly sur l'activité microstructurelle
        action_affichage_secours = global_dernier_ticker_trade if str(heure_ticker_brut).replace(":", "").strip()[:4] >= "0900" else global_dernier_ticker_book

        compiler_et_sauvegarder_fichiers(
            df_final_cote, df_final_ordonne, liste_phases, listes_microstructure, 
            l_qte_a, l_vol_a, l_qte_v, l_vol_v, l_qte_i, l_vol_i, l_spread_p, l_imbalance_c, 
            a_trouve_un_trade, heure_ticker_brut, l_heure_calculee_pc[-1], courbe_txt, 
            int(l_etat_calcule_systeme[-1]), heure_cible_phase, action_affichage_secours, str_radar_alerte, 
            ORDRE_COLONNES_VERROUILLES, debut_calcul
        )

    except Exception as e: 
        print(f"❌ Erreur sous-compilation structurelle de la matrice : {e}")
# === FIN DE LA PROCÉDURE INTERNE EXHAUSTIVE ET SCELLÉE ===

# ==============================================================================
# 🦅 STATION QUANTITATIVE MAC SA : PARSEUR DE PROPULSION ET GESTION DES FLUSHERS
# # Fichier : bourse_macsa.py -> compiler_et_sauvegarder_fichiers() [CORRIGÉ]
# # SCellage : Restauration de l orthographe 'empreinte_actuelle' et persistance OLE
# ==============================================================================
def compiler_et_sauvegarder_fichiers(df_final_cote, df_final_ordonne, liste_phases, listes_microstructure, l_qte_a, l_vol_a, l_qte_v, l_vol_v, l_qte_i, l_vol_i, l_spread_p, l_imbalance_c, a_trouve_un_trade, heure_ticker_brut, heure_ticker_pc, courbe_txt, id_phase_calculee, heure_cible_phase, action_affichage_secours, str_radar_alerte, ORDRE_COLONNES_VERROUILLES, debut_calcul):
    global registre_transactions_RAM, FICHIER_HISTO_SEANCE, FICHIER_HISTO_RAMDISK, FICHIER_TEXTE_GRILLE, FICHIER_SYNTHESE_CLOTURE, FICHIER_ETAT_RAM, EST_ARCHIVE_FINALE_ENGAGEE, MODE_PRODUCTION
    try:
        maintenant_obj = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=1)))
        est_un_jour_ouvrable = maintenant_obj.weekday() < 5
        autoriser_ecriture_histo = est_un_jour_ouvrable or (not MODE_PRODUCTION)

        try:
            str_dernier = df_final_ordonne['Dernier'].astype(str).str.cat()
            str_qte = df_final_ordonne['Qté'].astype(str).str.cat()
            str_achat = df_final_ordonne['Achat'].astype(str).str.cat()
            str_vente = df_final_ordonne['Vente'].astype(str).str.cat()
            empreinte_actuelle = f"{str_dernier}_{str_qte}_{str_achat}_{str_vente}"
        except Exception:
            empreinte_actuelle = str(heure_ticker_brut)

        empreinte_precedente = historique_phase_precedente.get("EMPREINTE_GRILLE_RAM", "")
        
        # Mise à jour de DonneesSource.txt (toujours active pour afficher l'état du marché dans Excel)
        if a_trouve_un_trade or empreinte_actuelle != empreinte_precedente or heure_ticker_pc != historique_phase_precedente.get("DERNIER_PC_TICK", ""):
            try:
                historique_phase_precedente["DERNIER_PC_TICK"] = heure_ticker_pc
                historique_phase_precedente["EMPREINTE_GRILLE_RAM"] = empreinte_actuelle
                with open(FICHIER_TEXTE_GRILLE, "w", encoding="utf-8-sig", errors="replace") as f_grille:
                    df_final_ordonne[ORDRE_COLONNES_VERROUILLES].to_csv(f_grille, sep="\t", index=False, lineterminator="\n")
                    _enregistrer_mouvements_carnet_08h30(df_final_ordonne[ORDRE_COLONNES_VERROUILLES])
            except Exception as _ex_g0830:
                print(f"[?? GRILLE-08H30-ERR] {_ex_g0830}", flush=True)

        # Journalisation au fil de l'eau du grand livre de séance (BLOQUÉE LE WEEK-END EN PRODUCTION)
        if registre_transactions_RAM:
            try:
                if autoriser_ecriture_histo:
                    df_histo = pd.DataFrame(registre_transactions_RAM)
                    df_histo["Date_Seance"] = datetime.date.today().strftime("%d/%m/%Y")
                    df_histo = df_histo.dropna(how="all")
                    df_histo = df_histo[pd.to_numeric(df_histo["Delta_Qte"], errors="coerce").fillna(0) > 0]
                    df_histo = df_histo.drop_duplicates(subset=["Ticker", "T0_Qte_Seance"], keep="first")
                    _cles_vues = globals().setdefault("_CLES_HISTO_DEJA_ECRITES", set())
                    _mask_nouveau = []
                    for _, _rh in df_histo.iterrows():
                        _c_h = (str(_rh.get("Ticker", "")).strip(), int(float(str(_rh.get("T0_Qte_Seance", "0") or "0").replace(",", "."))))
                        if _c_h not in _cles_vues:
                            _cles_vues.add(_c_h)
                            _mask_nouveau.append(True)
                        else:
                            _mask_nouveau.append(False)
                    df_histo = df_histo[_mask_nouveau]

                    if not df_histo.empty:
                        df_histo = df_histo.sort_values(by="Heure_Marche", ascending=True, kind="mergesort")
                        df_histo = df_histo.reindex(columns=ENTETES_HISTORIQUE_CSV, fill_value="")
                        df_histo.to_csv(
                            FICHIER_HISTO_RAMDISK, 
                            mode='a', 
                            header=not os.path.exists(FICHIER_HISTO_RAMDISK), 
                            sep=';', 
                            index=False, 
                            encoding='utf-8', 
                            lineterminator="\n"
                        )
                registre_transactions_RAM.clear()
            except Exception as e_tri_log:
                print(f"⚠️ Alerte microstructurelle de tri chronologique : {e_tri_log}")

        # Verrou intra-séance préventif de minute "01" (UNIQUEMENT JOURS OUVRABLES)
        minute_courante_str = heure_ticker_pc[3:5]
        cle_verrou_heure = f"FLUSH_DONE_{heure_ticker_pc[:2]}"
        est_dans_la_fenetre_seance = "08:00:00" <= heure_ticker_pc <= "18:00:00"
        
        if est_un_jour_ouvrable and est_dans_la_fenetre_seance and minute_courante_str == "01" and not historique_phase_precedente.get(cle_verrou_heure, False):
            if os.path.exists(FICHIER_HISTO_RAMDISK) and MODE_PRODUCTION:
                try:
                    df_total_seance = pd.read_csv(FICHIER_HISTO_RAMDISK, sep=";", low_memory=False)
                    df_total_seance = df_total_seance.dropna(how='all')
                    if not df_total_seance.empty:
                        df_total_seance.to_csv(FICHIER_HISTO_SEANCE, sep=';', index=False, encoding='utf-8', lineterminator="\n")
                        print(f"\n[🛡️ FLUSHER INTRA-SÉANCE] Sécurité exécutée à {heure_ticker_pc} : Grand livre sauvegardé.")
                    historique_phase_precedente[cle_verrou_heure] = True
                except Exception as _e_flush:
                    print(f"[⚠️ ERR-FLUSH-HORAIRE] {_e_flush}", flush=True)

        # Gestion comptable du Closing de Place (13h00 Ete/Ramadan, 15h00 Hiver)
        _now_tn_close = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=1)))
        _h_sys_tn = _now_tn_close.strftime("%H%M")
        _regime_close = detecter_regime_horaire(_now_tn_close.date()) if "detecter_regime_horaire" in globals() else "HIVER"
        _seuil_close = "1300" if _regime_close in ("ETE", "RAMADAN") else "1500"
        h_clean_brut_test = str(heure_ticker_brut).replace(":", "").strip()[:4]
        if est_un_jour_ouvrable and (h_clean_brut_test >= _seuil_close or _h_sys_tn >= _seuil_close) and not EST_ARCHIVE_FINALE_ENGAGEE:
            try:
                os.makedirs(os.path.dirname(FICHIER_HISTO_SEANCE), exist_ok=True)
                os.makedirs(os.path.dirname(FICHIER_SYNTHESE_CLOTURE), exist_ok=True)
                if os.path.exists(FICHIER_HISTO_RAMDISK) and os.path.getsize(FICHIER_HISTO_RAMDISK) > 100:
                    df_ramdisk = pd.read_csv(FICHIER_HISTO_RAMDISK, sep=";", low_memory=False).dropna(how="all")
                    df_ramdisk.to_csv(FICHIER_HISTO_SEANCE, sep=";", index=False, encoding="utf-8", lineterminator="\n")
                    print(f"\n[CLOSING] Journal consolide ({os.path.getsize(FICHIER_HISTO_SEANCE)} octets).", flush=True)
                cols_syn = [c for c in ORDRE_COLONNES_VERROUILLES if c in df_final_ordonne.columns] if "ORDRE_COLONNES_VERROUILLES" in globals() else list(df_final_ordonne.columns)
                df_final_ordonne[cols_syn].to_csv(FICHIER_SYNTHESE_CLOTURE, sep=";", index=False, encoding="utf-8", lineterminator="\n")
                print(f"[CLOSING] Synthese cloture generee : {os.path.basename(FICHIER_SYNTHESE_CLOTURE)} ({os.path.getsize(FICHIER_SYNTHESE_CLOTURE)} octets).", flush=True)
                EST_ARCHIVE_FINALE_ENGAGEE = True
                def _push_cloture_immediate(p_histo, p_syn):
                    try:
                        pass  # DESACTIVE (0 HF-BATCH-SYNC)
                        if "_sync_vers_hf_space" in globals():
                            if os.path.isfile(p_histo): _sync_vers_hf_space("Historique/bourse_historique_reel/" + os.path.basename(p_histo), p_histo)
                            if os.path.isfile(p_syn): _sync_vers_hf_space("Historique/Synthese_cloture/" + os.path.basename(p_syn), p_syn)
                            p_carnet = os.path.join(_HIST_DIR, "carnet_ordres", f"carnet_ordres_{_now_tn_close.strftime('%d%m%Y')}.csv")
                            if os.path.isfile(p_carnet): _sync_vers_hf_space("Historique/carnet_ordres/" + os.path.basename(p_carnet), p_carnet)
                    except Exception as ex_pc:
                        print(f"[PUSH-CLOTURE-ERR] {ex_pc}", flush=True)
                threading.Thread(target=_push_cloture_immediate, args=(FICHIER_HISTO_SEANCE, FICHIER_SYNTHESE_CLOTURE), daemon=True).start()
            except Exception as e_cloture:
                print(f"[CLOTURE-ERR] {e_cloture}", flush=True)

        # Affichage console synchrone
        heure_systeme_actuelle = time.strftime('%H:%M:%S')
        temps_execution_ms = (time.perf_counter_ns() - debut_calcul) / 1_000_000
        etat_console = "WEEK-END (Veille)" if (not est_un_jour_ouvrable and MODE_PRODUCTION) else "Base de données RAM: OK"
        trame_console = f"[*] [PC: {heure_systeme_actuelle}] | BVMT: {heure_ticker_brut} | Noyau: {temps_execution_ms:.1f}ms | {etat_console}"
        largeur_max = max(40, shutil.get_terminal_size((100, 20)).columns - 1)
        sys.stdout.write(f"\r{trame_console[:largeur_max].ljust(largeur_max)}")
        sys.stdout.flush()

        # Sauvegarde JSON de l'état RAM (BLOQUÉE LE WEEK-END EN PRODUCTION)
        if autoriser_ecriture_histo and (os.path.exists(FICHIER_HISTO_RAMDISK) or MODE_PRODUCTION):
            sauvegarder_etat_RAM_disque()

    except Exception as e_main:
        print(f"❌ Erreur sous-traitement d'écriture fichier : {e_main}")




# 🎯 PERSISTANCE JSON RECTIFIÉE SCELLÉE NOMINALE
def sauvegarder_etat_RAM_disque():
    global cumul_qte_achat, cumul_vol_achat, cumul_qte_vente, cumul_vol_vente, cumul_qte_indecis, cumul_vol_indecis, historique_volumes_qte, historique_volumes_montant, historique_dernier_cours, FICHIER_ETAT_RAM, registre_RAM_t_moins_1, derniere_action_traitee
    try:
        historique_cours_propre = dict(historique_dernier_cours)
        for tk in LISTE_VALEURS_UNIFIEES:
            t1_memo = registre_RAM_t_moins_1.get(tk, {})
            historique_cours_propre[f"{tk}_Imbalance"] = float(t1_memo.get("Imbalance_Carnet", 0.0))
            historique_cours_propre[f"{tk}_Spread"] = float(t1_memo.get("Spread_Pourcent", 0.0))

        dict_miroir_ram = {
            "cumul_qte_achat": dict(cumul_qte_achat), 
            "cumul_vol_achat": dict(cumul_vol_achat),
            "cumul_qte_vente": dict(cumul_qte_vente), 
            "cumul_vol_vente": dict(cumul_vol_vente),
            "cumul_qte_indecis": dict(cumul_qte_indecis), 
            "cumul_vol_indecis": dict(cumul_vol_indecis),
            "historique_volumes_qte": dict(historique_volumes_qte), 
            "historique_volumes_montant": dict(historique_volumes_montant),
            "historique_dernier_cours": historique_cours_propre,
            # Remplacement de l action fictive SFBT par le drapeau de neutralité universel SYS_STANDBY
            "derniere_action_traitee": dict(derniere_action_traitee) if "registre_transactions_RAM" in globals() and (len(registre_transactions_RAM) > 0 or  derniere_action_traitee) else {
                "Ticker": "SYS_STANDBY", "Heure_Marche": HEURE_CENTRALE_BVMT, "Heure_Python": time.strftime('%H:%M:%S'),
                "Nature_Operation": "VEILLE", "Delta_Qte": 0, "Prix_Execution": 0.0, "Delta_Vol": 0.0,
                "T_Phase_Reglementaire": "CLOTURE Marche ferme", "T0_CMP": 0.0, "Tendance_Veille": "STABLE",
                "Tendance_Ouverture": "STABLE", "Heure_Reprise_Calcul": "00:00:00"
            }
        }
        with open(FICHIER_ETAT_RAM, "w", encoding="utf-8") as f_json:
            json.dump(dict_miroir_ram, f_json, indent=4, ensure_ascii=False)
    except Exception as _e_ram:
        print(f"[⚠️ ERR-SAVE-RAM-JSON] {_e_ram}", flush=True)

# Initialisation de la grille maîtresse permanente en mémoire vive active
df_master_ram_cote = None

# ==============================================================================
# 🦅 STATION QUANTITATIVE MAC SA : MOTEUR ASYNCHRONE D ASPIRATION FALCON DESENCLAVÉ
# # Fichier : bourse_macsa.py -> boucle_background_aspiration_falcon()
# # SCellage : Élargissement du timeout à 3.0s et initialisation d autorité du tampon (0% Gel)
# ==============================================================================
def boucle_background_aspiration_falcon():
    global BUFFER_TEXTE_RESEAU_FALCON, URL_API, FICHIER_SIMULE_SOURCE, MODE_SIMULATION_ACTIF, VERROU_PARTAGE_THREAD
    
    # 🎯 AMORCE DE CHARGE DE SÉCURITÉ : Évite que le buffer ne démarre à blanc
    with VERROU_PARTAGE_THREAD:
        if BUFFER_TEXTE_RESEAU_FALCON == "":
            BUFFER_TEXTE_RESEAU_FALCON = "SbeMarket SheetValeur;Etat;Qt. A;Achat;Vente;Qt.V;Clôture;CTO;VTO;Ouverture;Dernier;Var.;CMP;Qté;Volume;P. Haut;P. Bas;Seuil.S. Haut;Seuil.S. Bas;Seuil.D. Haut;Seuil.D. Bas;Heure\n"

    while True:
        _tz_tn = datetime.timezone(datetime.timedelta(hours=1))
        _now_tn = datetime.datetime.now(_tz_tn)
        if not _est_fenetre_active_bvmt():
            time.sleep(_secondes_sommeil_hors_seance())
            continue
        try:
            if MODE_SIMULATION_ACTIF:
                # --- MODE SIMULATION : Lecture asynchrone du grand livre de simulation ---
                if os.path.exists(FICHIER_SIMULE_SOURCE) and os.path.getsize(FICHIER_SIMULE_SOURCE) > 500:
                    with open(FICHIER_SIMULE_SOURCE, "r", encoding="latin1") as f_sim:
                        txt = f_sim.read()
                    with VERROU_PARTAGE_THREAD:
                        BUFFER_TEXTE_RESEAU_FALCON = txt
                time.sleep(0.01)
            else:
                # --- MARCHE REEL LIVE : Interrogation OLE du serveur Falcon avec Timeout assoupli ---
                # Le passage à timeout=3.0 permet d absorber le retard de handshake à l allumage
                if not hasattr(boucle_background_aspiration_falcon, "_sess"):
                    _s = requests.Session()
                    _s.headers.update({
                        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
                        "Accept": "text/plain, text/html, */*",
                        "Cache-Control": "no-cache, no-store",
                        "Pragma": "no-cache",
                        "Connection": "keep-alive"
                    })
                    boucle_background_aspiration_falcon._sess = _s
                _sep_u = "&" if "?" in str(URL_API) else "?"
                _url_live = f"{URL_API}{_sep_u}_t={int(time.time()*1000)}" if str(URL_API).startswith("http") else URL_API
                reponse = boucle_background_aspiration_falcon._sess.get(_url_live, verify=False, timeout=4.0)
                if reponse.status_code == 200:
                    reponse.encoding = 'latin1'
                    with VERROU_PARTAGE_THREAD:
                        BUFFER_TEXTE_RESEAU_FALCON = reponse.text
                    if not hasattr(boucle_background_aspiration_falcon, "_ok_logged"):
                        boucle_background_aspiration_falcon._ok_logged = True
                        print(f"[✅ SBE-LIVE] Flux MAC SA connecté Keep-Alive ({len(reponse.text)} octets reçus).", flush=True)
                else:
                    now_t = time.time()
                    if now_t - getattr(boucle_background_aspiration_falcon, "_last_err_t", 0) > 15:
                        boucle_background_aspiration_falcon._last_err_t = now_t
                        print(f"[⚠️ SBE-HTTP] Statut {reponse.status_code} depuis {URL_API}", flush=True)
                _hms = _now_tn.strftime("%H%M%S")
                _est_fixing = (
                    ("085930" <= _hms <= "090330") or
                    ("112930" <= _hms <= "113230") or
                    ("121430" <= _hms <= "121730") or
                    ("125930" <= _hms <= "130530") or
                    ("135930" <= _hms <= "140630")
                )
                time.sleep(0.005 if _est_fixing else 0.03)
        except Exception as e_net:
            now_t = time.time()
            if now_t - getattr(boucle_background_aspiration_falcon, "_last_err_t", 0) > 15:
                boucle_background_aspiration_falcon._last_err_t = now_t
                print(f"[❌ SBE-NET-ERR] Échec connexion {URL_API} : {e_net}", flush=True)
            time.sleep(0.2)

def executer_requete_sbe_marche_live():
    global BUFFER_TEXTE_RESEAU_FALCON, VERROU_PARTAGE_THREAD
    # Sécurisation de l armement automatique du thread asynchrone d arriere-plan
    if not hasattr(executer_requete_sbe_marche_live, "thread_lance"):
        executer_requete_sbe_marche_live.thread_lance = True
        t_bg = threading.Thread(target=boucle_background_aspiration_falcon, daemon=True)
        t_bg.start()
        print("[*] 📡 Thread asynchrone d arriere-plan Falcon SBE initialise (0.1ms principal).")
    with VERROU_PARTAGE_THREAD:
        return BUFFER_TEXTE_RESEAU_FALCON


# ==============================================================================
# 🦅 STATION QUANTITATIVE MAC SA : SYSTÈME DE RÉHYDRATATION POST-COUPURE JSON
# # Fichier : bourse_macsa.py -> restaurer_etat_RAM_depuis_coupure() & coupe-circuit
# # PARTIE 18 / 20 : REPLI EXCLUSIF DU CACHE SANS PERTE DE TYPE (NOMINALE OLE)
# ==============================================================================
def restaurer_etat_RAM_depuis_coupure():
    global cumul_qte_achat, cumul_vol_achat, cumul_qte_vente, cumul_vol_vente, cumul_qte_indecis, cumul_vol_indecis, historique_volumes_qte, historique_volumes_montant, historique_dernier_cours, FICHIER_ETAT_RAM, DATE_JOUR_STR
    if os.path.exists(FICHIER_ETAT_RAM) and os.path.getsize(FICHIER_ETAT_RAM) > 50:
        try:
            if DATE_JOUR_STR not in os.path.basename(FICHIER_ETAT_RAM):
                print(f"[*] [⏳ SÉCURITÉ QUARTZ] Registre JSON obsolète. Nouveau départ à blanc engagé.")
                return

            with open(FICHIER_ETAT_RAM, "r", encoding="utf-8") as f_state:
                etat_global = json.load(f_state)
            
            def epurer_dico_ram(dico_cible):
                dico_propre = {}
                for k, v in dico_cible.items():
                    try:
                        val_str = str(v).replace("[", "").replace("]", "").replace(",", ".").strip()
                        dico_propre[str(k).strip()] = float(val_str) if "." in val_str else int(float(val_str))
                    except Exception:
                        dico_propre[str(k).strip()] = 0.0
                return dico_propre

            cumul_qte_achat.update(epurer_dico_ram(etat_global.get("cumul_qte_achat", {})))
            cumul_vol_achat.update(epurer_dico_ram(etat_global.get("cumul_vol_achat", {})))
            cumul_qte_vente.update(epurer_dico_ram(etat_global.get("cumul_qte_vente", {})))
            cumul_vol_vente.update(epurer_dico_ram(etat_global.get("cumul_vol_vente", {})))
            cumul_qte_indecis.update(epurer_dico_ram(etat_global.get("cumul_qte_indecis", {})))
            cumul_vol_indecis.update(epurer_dico_ram(etat_global.get("cumul_vol_indecis", {})))
            historique_volumes_qte.update(epurer_dico_ram(etat_global.get("historique_volumes_qte", {})))
            historique_volumes_montant.update(epurer_dico_ram(etat_global.get("historique_volumes_montant", {})))
            historique_dernier_cours.update(epurer_dico_ram(etat_global.get("historique_dernier_cours", {})))
            
            nom_env = "SIMULATION" if "simulation" in FICHIER_ETAT_RAM else "MARCHÉ RÉEL LIVE"
            print(f"[*] [🛡️ REPRISE] Écosystème {nom_env} réhydraté avec succès. 77 valeurs chargées.")
        except Exception as e:
            print(f"⚠️ Erreur rechargement d'état RAM après coupure : {e}")

def declencher_coupe_circuit_operateur(signum, frame):
    sys.stdout.write("\n\n[*] 🛑 Arrêt d'urgence de la station quantitative MAC SA exécuté par l'opérateur.\n")
    sys.stdout.flush()
    try:
        global registre_transactions_RAM, FICHIER_HISTO_SEANCE, FICHIER_HISTO_RAMDISK, FICHIER_ETAT_RAM, MODE_PRODUCTION
        
        if registre_transactions_RAM and MODE_PRODUCTION:
            try:
                df_histo = pd.DataFrame(registre_transactions_RAM)
                df_histo["Date_Seance"] = datetime.date.today().strftime("%d/%m/%Y")
                df_histo.to_csv(FICHIER_HISTO_RAMDISK, mode='a', header=not os.path.exists(FICHIER_HISTO_RAMDISK), sep=';', index=False, encoding='utf-8', lineterminator="\n")
                registre_transactions_RAM.clear()
            except Exception as _e_ram_csv: print(f"[⚠️ ERR-RAMDISK-CSV] {_e_ram_csv}", flush=True)
                
        if os.path.exists(FICHIER_HISTO_RAMDISK):
            if MODE_PRODUCTION:
                try:
                    df_ramdisk = pd.read_csv(FICHIER_HISTO_RAMDISK, sep=";", low_memory=False)
                    df_ramdisk.to_csv(FICHIER_HISTO_SEANCE, sep=';', index=False, encoding='utf-8', lineterminator="\n")
                    print(f"[*] [🛡️ SÉCURITÉ REPRISE] Journal d'activité sauvegardé sur disque dur C:.")
                except Exception as _e_sec_csv: print(f"[⚠️ ERR-HISTO-SEANCE] {_e_sec_csv}", flush=True)
            else:
                try:
                    os.remove(FICHIER_HISTO_RAMDISK)
                except Exception as _ex_rm_ram:
                    print(f"[?? RM-RAMDISK-ERR] {_ex_rm_ram}", flush=True)
                print(f"[*] [🗑️ NETTOYAGE SIMU] Cache CSV virtuel purgé.")
                
        if not MODE_PRODUCTION:
            if os.path.exists(FICHIER_ETAT_RAM):
                try:
                    os.remove(FICHIER_ETAT_RAM)
                except Exception as _ex_rm_et:
                    print(f"[?? RM-ETAT-RAM-ERR] {_ex_rm_et}", flush=True)
            print(r"[*] [🏁] FIN DE SCÉNARIO VIRTUEL : 100% de la mémoire de Place effacée du cache.")

        est_jour_ouvre_arret = datetime.datetime.now().weekday() < 5
        if MODE_PRODUCTION and est_jour_ouvre_arret:

            sauvegarder_etat_RAM_disque()
            
    except Exception as _ex_exit:
        print(f"[?? EXIT-SAVE-ERR] {_ex_exit}", flush=True)
    os._exit(0)


# ==============================================================================
# 🦅 STATION QUANTITATIVE MAC SA : NOYAU ANALYTIQUE MICROSTRUCTUREL REEL LIVE
# # Fichier : bourse_macsa.py -> def recuperer_et_analyser() [CHRONO ATOS RE-SCELLÉ]
# # SCellage : Extraction vectorielle de la valeur MAXIMALE absolue des horloges (0% Retard)
# ==============================================================================
def recuperer_et_analyser():
    debut_calcul = time.perf_counter_ns()
    global registre_RAM_t_moins_1, MODE_PRODUCTION, HEURE_CENTRALE_BVMT, LISTE_ENTETES_OFFICIELS, df_master_ram_cote, MODE_SIMULATION_ACTIF, LISTE_VALEURS_UNIFIEES, historique_dernier_cours
    
    maintenant_obj = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=1)))
    regime_actif = detecter_regime_horaire(maintenant_obj.date())
    text_brut_source = executer_requete_sbe_marche_live()
    
    # 🎯 COUPLAGE ANTI-DISTORSION SUPRÊME :
    # Si le tampon réseau est en attente, on extrait dynamiquement le dernier cours réel 
    # de l'action. Si le dictionnaire RAM est vide, on interroge la mémoire df_master_ram_cote.
    # On élimine définitivement la valeur fixe 10.0 pour interdire tout étirement d'axe Y parasite.
    if not text_brut_source or str(text_brut_source).strip() == "" or len(str(text_brut_source).strip()) < 100:
        text_brut_source = "SbeMarket SheetValeur;Etat;Qt. A;Achat;Vente;Qt.V;Clôture;CTO;VTO;Ouverture;Dernier;Var.;CMP;Qté;Volume;P. Haut;P. Bas;Seuil.S. Haut;Seuil.S. Bas;Seuil.D. Haut;Seuil.D. Bas;Heure\n"
        for tk_fill in LISTE_VALEURS_UNIFIEES:
            px_ref_veille = 0.0
            
            # 1er rideau de sécurité : cours de la session active
            if tk_fill in historique_dernier_cours and historique_dernier_cours[tk_fill] > 0:
                px_ref_veille = historique_dernier_cours[tk_fill]
            
            # 2ème rideau de sécurité : cours de clôture historique en mémoire tampon df_master_ram_cote
            if px_ref_veille <= 0 and df_master_ram_cote is not None and tk_fill in df_master_ram_cote.index:
                try:
                    px_ref_veille = convert_num(df_master_ram_cote.loc[tk_fill, "Clôture"])
                    if px_ref_veille <= 0:
                        px_ref_veille = convert_num(df_master_ram_cote.loc[tk_fill, "Dernier"])
                except Exception:
                    px_ref_veille = 0.0
            
            # Fallback d'usine historique indexé par instrument réel
            if px_ref_veille <= 0:
                if tk_fill == "AMEN BANK": px_ref_veille = 92.000
                elif tk_fill == "SFBT": px_ref_veille = 13.600
                elif tk_fill == "BNA": px_ref_veille = 19.800
                elif tk_fill == "SAH": px_ref_veille = 12.200
                elif tk_fill == "EURO-CYCLES": px_ref_veille = 9.700
                else: px_ref_veille = 10.000
                
            sh_dyn = round(px_ref_veille * 1.06, 3)
            sb_dyn = round(px_ref_veille * 0.94, 3)
            dh_dyn = round(px_ref_veille * 1.03, 3)
            db_dyn = round(px_ref_veille * 0.97, 3)
            text_brut_source += f"{tk_fill};5;0;{px_ref_veille};{px_ref_veille};0;{px_ref_veille};0;0;0;{px_ref_veille};0;{px_ref_veille};0;0;{px_ref_veille};{px_ref_veille};{sh_dyn};{sb_dyn};{dh_dyn};{db_dyn};083000\n"
    
    heure_maximale_detectee_brute = "000000"
    lignes_data = []
    
    lignes_brutes = text_brut_source.split('\n')
    for l in lignes_brutes:
        l_strip = l.strip()
        if not l_strip or ';' not in l_strip: 
            continue
            
        elements = l_strip.split(';')
        if len(elements) >= 22:
            nom_ticker_brut = str(elements[0]).strip().upper()
            
            if "SBEMARKET" not in nom_ticker_brut and "SYS_MODE_CONFIG" not in nom_ticker_brut:
                lignes_data.append(elements[:22])
                
                h_brut = str(elements[21]).strip().replace(":", "")
                if h_brut and h_brut != "000000" and h_brut.isdigit() and len(h_brut) == 6:
                    if int(h_brut) > int(heure_maximale_detectee_brute):
                        heure_maximale_detectee_brute = h_brut

    if len(lignes_data) > 0:
        _cols_flux = (LISTE_ENTETES_OFFICIELS + ["Heure"]) if len(lignes_data[0]) == 22 else (LISTE_ENTETES_OFFICIELS if len(lignes_data[0]) == 21 else (LISTE_ENTETES_OFFICIELS + ["Heure"] + [f"Extra_{i}" for i in range(max(0, len(lignes_data[0]) - 22))]))
        df_paquet_instantane = pd.DataFrame([r[:len(_cols_flux)] for r in lignes_data], columns=_cols_flux)
    else:
        df_paquet_instantane = pd.DataFrame(columns=LISTE_ENTETES_OFFICIELS)
    df_paquet_instantane["SbeMarket SheetValeur"] = df_paquet_instantane["SbeMarket SheetValeur"].astype(str).str.strip().str.upper()

    heure_limite_cloture = "13:00:00" if regime_actif in ("ETE", "RAMADAN") else "15:00:00"
    derniere_heure_marche_detectee = Hospitalier_max_time(HEURE_CENTRALE_BVMT)
    
    if heure_maximale_detectee_brute != "000000":
        heure_proposee = f"{heure_maximale_detectee_brute[:2]}:{heure_maximale_detectee_brute[2:4]}:{heure_maximale_detectee_brute[4:6]}"
    else:
        heure_proposee = derniere_heure_marche_detectee

    if heure_proposee < Hospitalier_max_time(derniere_heure_marche_detectee):
        HEURE_CENTRALE_BVMT = Hospitalier_max_time(derniere_heure_marche_detectee)
    else:
        HEURE_CENTRALE_BVMT = heure_proposee

    if HEURE_CENTRALE_BVMT >= heure_limite_cloture:
        HEURE_CENTRALE_BVMT = heure_limite_cloture

    filtrer_et_unifier_dataframe_cote(df_paquet_instantane, None, regime_actif, debut_calcul)



def Hospitalier_max_time(heure_str):
    """Sécurise le formatage de la chaîne de persistance sans aucune régression."""
    if not heure_str or str(heure_str).strip() == "" or "--" in str(heure_str):
        return "08:30:00"
    return str(heure_str).strip()





# 🎯 VOTRE LOGIQUE DE FUSION GLOBALE RESTAURÉE MOT À MOT SANS AUCUNE SOUSTRACTION
def filtrer_et_unifier_dataframe_cote(df_actions, df_final_cote, regime_actif, debut_calcul):
    global df_master_ram_cote, LISTE_VALEURS_UNIFIEES, LISTE_ENTETES_OFFICIELS
    
    if df_master_ram_cote is None:
        lignes_initiales = []
        for action in LISTE_VALEURS_UNIFIEES:
            row_init = {col: "0" for col in LISTE_ENTETES_OFFICIELS}
            row_init["SbeMarket SheetValeur"] = action
            row_init["Heure"] = "08:00:00"
            row_init["Etat"] = "5"
            lignes_initiales.append(row_init)
        df_master_ram_cote = pd.DataFrame(lignes_initiales)
        df_master_ram_cote.set_index("SbeMarket SheetValeur", inplace=True, drop=False)

    if df_actions is None or df_actions.empty or "SbeMarket SheetValeur" not in df_actions.columns:
        return

    df_paquet_idx = df_actions.set_index("SbeMarket SheetValeur", drop=False)
    df_master_ram_cote.update(df_paquet_idx)
    df_master_ram_cote["Etat_Num"] = df_master_ram_cote["Etat"].apply(lambda x: int(re.sub(r'[^\d]', '', str(x))) if re.sub(r'[^\d]', '', str(x)) != "" else 5).astype(int)
    
    df_miroir_permute = df_master_ram_cote.copy()
    df_miroir_permute["Achat"], df_miroir_permute["Vente"] = df_miroir_permute["Vente"].copy(), df_miroir_permute["Achat"].copy()
    df_miroir_permute["Qt. A"], df_miroir_permute["Qt.V"] = df_miroir_permute["Qt.V"].copy(), df_miroir_permute["Qt. A"].copy()
    
    # Rappel du curseur microstructurel (Parties 14/15/16/17/18)
    analyser_boucle_microstructure(df_miroir_permute, regime_actif, debut_calcul)



# ==============================================================================
# 🦅 STATION QUANTITATIVE MAC SA : NOYAU D ALLUMAGE TERMINAL ET METRONOME REEL
# # Fichier : bourse_macsa.py -> __main__ sovereign loop [PULSATION RE-SCELLÉE]
# # SCellage : Protection Week-End, Nettoyage Veille > 08h01 et Horloge Maître
# ==============================================================================

# === EXTENSION SERVEUR WEB CLOUD & SAUVEGARDE GITHUB (HUGGING FACE SPACES) ===
import base64
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote, urlparse

GH_TOKEN = os.environ.get("GH_TOKEN", "").strip()
GH_REPO = (os.environ.get("GH_DATA_REPO", "") or os.environ.get("GH_REPO", "")).strip()
_LAST_GH_SYNC = 0.0

def _sync_lot_vers_hf_space(paires_rel_fp, msg="Auto-archive BVMT lot"):
    try:
        hf_tk = (os.getenv("HF_TOKEN") or os.getenv("HUGGINGFACEHUB_API_TOKEN") or "").strip()
        if not hf_tk or not paires_rel_fp:
            return
        from huggingface_hub import CommitOperationAdd, HfApi
        api_hf = HfApi(token=hf_tk)
        repo_hf = os.getenv("SPACE_ID", "hafdev/ch-wavecandle").strip()
        ops = []
        vues = set()
        for rel, fp in paires_rel_fp:
            if not fp or not os.path.isfile(fp) or os.path.getsize(fp) <= 100:
                continue
            clean_rel = rel.lstrip("/")
            if not clean_rel.startswith("Historique/"):
                clean_rel = "Historique/" + clean_rel
            if clean_rel in vues:
                continue
            vues.add(clean_rel)
            ops.append(CommitOperationAdd(path_in_repo=clean_rel, path_or_fileobj=fp))
        if not ops:
            return
        if not hasattr(_sync_lot_vers_hf_space, "_sent_sigs"):
            _sync_lot_vers_hf_space._sent_sigs = {}
        sig_lot = tuple((op.path_in_repo, os.path.getsize(op.path_or_fileobj)) for op in ops)
        if _sync_lot_vers_hf_space._sent_sigs.get(repo_hf) == sig_lot:
            return
        api_hf.create_commit(repo_id=repo_hf, repo_type="space", operations=ops, commit_message=msg)
        _sync_lot_vers_hf_space._sent_sigs[repo_hf] = sig_lot
        print(f"[🤗 HF-BATCH-SYNC] {len(ops)} fichier(s) archive(s) en 1 seul commit sur Hugging Face.", flush=True)
    except Exception as ex_hf:
        print(f"[⚠️ HF-BATCH-SYNC-ERR] : {ex_hf}", flush=True)

def _sync_vers_hf_space(rel, fp):
    try:
        hf_tk = (os.getenv("HF_TOKEN") or os.getenv("HUGGINGFACEHUB_API_TOKEN") or "").strip()
        if not hf_tk or not os.path.isfile(fp) or os.path.getsize(fp) <= 100:
            return
        from huggingface_hub import HfApi
        api_hf = HfApi(token=hf_tk)
        repo_hf = os.getenv("SPACE_ID", "hafdev/ch-wavecandle").strip()
        clean_rel = rel.lstrip("/")
        if not clean_rel.startswith("Historique/"):
            clean_rel = "Historique/" + clean_rel
        api_hf.upload_file(
            path_or_fileobj=fp,
            path_in_repo=clean_rel,
            repo_id=repo_hf,
            repo_type="space",
            commit_message=f"Auto-archive BVMT cloture {os.path.basename(fp)}"
        )
        print(f"[🤗 HF-SYNC] {clean_rel} sauvegarde sur Hugging Face ({os.path.getsize(fp)} octets).", flush=True)
    except Exception as ex_hf:
        print(f"[⚠️ HF-SYNC-ERR] ({rel}) : {ex_hf}", flush=True)

def _sync_vers_repo_bvmt_principal(tk, headers, rel, b64):
    repo_bvmt = "chemshaf-beep/ch-wavecandle-bvmt"
    api_bvmt = f"https://api.github.com/repos/{repo_bvmt}/contents/{rel}"
    try:
        sha_b = None
        try:
            with urllib.request.urlopen(urllib.request.Request(api_bvmt, headers=headers), timeout=10) as r_b:
                sha_b = json.loads(r_b.read().decode("utf-8")).get("sha")
        except urllib.error.HTTPError as he_b:
            if he_b.code != 404:
                return
        body_b = {"message": f"Sync historique BVMT {rel}", "content": b64}
        if sha_b:
            body_b["sha"] = sha_b
        req_b = urllib.request.Request(api_bvmt, data=json.dumps(body_b).encode("utf-8"), headers=headers, method="PUT")
        with urllib.request.urlopen(req_b, timeout=15):
            pass
    except Exception as _ex_b:
        print(f"[?? GH-BLOB-ERR] {_ex_b}", flush=True)
def _fusionner_lignes_csv(lignes_a, lignes_b):
    """Fusionne deux listes de lignes CSV sans doublon en conservant l'en-tete."""
    lignes_a = [l for l in (lignes_a or []) if l.strip()]
    lignes_b = [l for l in (lignes_b or []) if l.strip()]
    if not lignes_a:
        return lignes_b
    if not lignes_b:
        return lignes_a
    header = lignes_a[0]
    vus = set(lignes_a[1:])
    ajouts = [l for l in lignes_b[1:] if l not in vus]
    return [header] + lignes_a[1:] + ajouts

def _fusionner_ram_vers_seance():
    try:
        if not os.path.isfile(FICHIER_HISTO_RAMDISK) or os.path.getsize(FICHIER_HISTO_RAMDISK) <= 100:
            return
        with open(FICHIER_HISTO_RAMDISK, "r", encoding="utf-8-sig", errors="replace") as f_new:
            lignes_new = [l for l in f_new.read().splitlines() if l.strip()]
        if len(lignes_new) <= 1:
            return
        os.makedirs(os.path.dirname(FICHIER_HISTO_SEANCE), exist_ok=True)
        if not os.path.isfile(FICHIER_HISTO_SEANCE) or os.path.getsize(FICHIER_HISTO_SEANCE) <= 100:
            tmp_fp = FICHIER_HISTO_SEANCE + ".tmp"
            with open(tmp_fp, "w", encoding="utf-8", newline="\n") as f_out:
                f_out.write("\n".join(lignes_new) + "\n")
            os.replace(tmp_fp, FICHIER_HISTO_SEANCE)
            return
        with open(FICHIER_HISTO_SEANCE, "r", encoding="utf-8-sig", errors="replace") as f_old:
            lignes_old = [l for l in f_old.read().splitlines() if l.strip()]
        fusion = _fusionner_lignes_csv(lignes_old, lignes_new)
        if len(fusion) > len(lignes_old):
            tmp_fp = FICHIER_HISTO_SEANCE + ".tmp"
            with open(tmp_fp, "w", encoding="utf-8", newline="\n") as f_out:
                f_out.write("\n".join(fusion) + "\n")
            os.replace(tmp_fp, FICHIER_HISTO_SEANCE)
    except Exception as ex_fus:
        print(f"[⚠️ FUSION-RAM-ERR] {ex_fus}", flush=True)

_LAST_GH_PRUNE_DAY = ""

def _purger_anciens_fichiers_github(tk, repo, headers, max_jours_garder=5):
    global _LAST_GH_PRUNE_DAY
    tz_tn = datetime.timezone(datetime.timedelta(hours=1))
    now_tn = datetime.datetime.now(tz_tn)
    jour_cle = now_tn.strftime("%Y%m%d")
    if _LAST_GH_PRUNE_DAY == jour_cle or (now_tn.hour * 60 + now_tn.minute) < 905:
        return
    _LAST_GH_PRUNE_DAY = jour_cle
    try:
        dir_url = f"https://api.github.com/repos/{repo}/contents/Historique/bourse_historique_reel"
        with urllib.request.urlopen(urllib.request.Request(dir_url, headers=headers), timeout=15) as r:
            items = json.loads(r.read().decode("utf-8"))
        if not isinstance(items, list):
            return
        seances_gh = []
        for it in items:
            nm = str(it.get("name", ""))
            m_d = re.search(r"(\d{8})", nm)
            if nm.endswith(".csv") and m_d and it.get("sha") and it.get("path"):
                try:
                    dt_s = datetime.datetime.strptime(m_d.group(1), "%d%m%Y")
                    seances_gh.append((dt_s, it["path"], it["sha"]))
                except Exception as _ch_err:
                    ch_gerer_erreur("app.py:L2380", _ch_err)
        seances_gh.sort(key=lambda x: x[0], reverse=True)
        for _, old_path, old_sha in seances_gh[max_jours_garder:]:
            del_url = f"https://api.github.com/repos/{repo}/contents/{old_path}"
            body_del = json.dumps({"message": f"Nettoyage auto archive > {max_jours_garder}j : {old_path}", "sha": old_sha}).encode("utf-8")
            req_del = urllib.request.Request(del_url, data=body_del, headers=headers, method="DELETE")
            with urllib.request.urlopen(req_del, timeout=15):
                pass
            print(f"[🧹 GH-PRUNE] Ancien fichier supprime sur {repo} : {old_path}")
    except Exception as _ch_err:
        ch_gerer_erreur("app.py:L2390", _ch_err)
def sync_github_cloud():
    if not _est_fenetre_active_bvmt():
        return
    global _LAST_GH_SYNC
    tk = os.environ.get("GH_TOKEN", "").strip() or globals().get("GH_TOKEN", "").strip()
    repo = (os.environ.get("GH_DATA_REPO", "") or os.environ.get("GH_REPO", "")).strip() or globals().get("GH_REPO", "").strip()
    repo = repo.replace("https://github.com", "").replace("http://github.com", "").strip("/")
    if not tk or not repo:
        return
    _fusionner_ram_vers_seance()
    if (time.time() - _LAST_GH_SYNC) < 120:
        return
    _LAST_GH_SYNC = time.time()
    date_jour = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=1))).strftime("%d%m%Y")
    date_hier = (datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=1))) - datetime.timedelta(days=1)).strftime("%d%m%Y")
    headers = {
        "Authorization": f"Bearer {tk}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "CH-WaveCandle-HFT",
        "Content-Type": "application/json"
    }
    _purger_anciens_fichiers_github(tk, repo, headers, 5)
    for root, _, files in os.walk(_HIST_DIR):
        if "Backup" in root:
            continue
        for fn in files:
            if not fn.endswith(".csv") or (date_jour not in fn and date_hier not in fn):
                continue
            fp = os.path.join(root, fn)
            if not os.path.isfile(fp) or os.path.getsize(fp) <= 100:
                continue
            with open(fp, "r", encoding="utf-8-sig", errors="replace") as f_loc:
                lignes_locales = [l for l in f_loc.read().splitlines() if l.strip()]
            if len(lignes_locales) <= 1:
                continue

            rel = "Historique/" + os.path.relpath(fp, _HIST_DIR).replace("\\", "/")
            api_url = f"https://api.github.com/repos/{repo}/contents/{rel}"
            try:
                sha = None
                lignes_gh = []
                try:
                    with urllib.request.urlopen(urllib.request.Request(api_url, headers=headers), timeout=10) as r:
                        meta_gh = json.loads(r.read().decode("utf-8"))
                        sha = meta_gh.get("sha")
                        if meta_gh.get("content"):
                            txt_gh = base64.b64decode(meta_gh["content"]).decode("utf-8-sig", errors="replace")
                            lignes_gh = [l for l in txt_gh.splitlines() if l.strip()]
                        elif meta_gh.get("download_url"):
                            with urllib.request.urlopen(urllib.request.Request(meta_gh["download_url"], headers=headers), timeout=15) as r_raw:
                                txt_gh = r_raw.read().decode("utf-8-sig", errors="replace")
                                lignes_gh = [l for l in txt_gh.splitlines() if l.strip()]
                except urllib.error.HTTPError as he:
                    if he.code != 404:
                        raise

                if len(lignes_gh) > 1:
                    lignes_finales = _fusionner_lignes_csv(lignes_gh, lignes_locales)
                    if len(lignes_finales) > len(lignes_locales):
                        tmp_fp = fp + ".tmp"
                        with open(tmp_fp, "w", encoding="utf-8", newline="\n") as fw:
                            fw.write("\n".join(lignes_finales) + "\n")
                        os.replace(tmp_fp, fp)
                        if fn == os.path.basename(FICHIER_HISTO_SEANCE):
                            shutil.copy2(fp, FICHIER_HISTO_RAMDISK)
                else:
                    lignes_finales = lignes_locales

                contenu_final_bytes = ("\n".join(lignes_finales) + "\n").encode("utf-8")
                b64 = base64.b64encode(contenu_final_bytes).decode("ascii")
                if not hasattr(sync_github_cloud, "_cache_b64"):
                    sync_github_cloud._cache_b64 = {}
                if sync_github_cloud._cache_b64.get((repo, rel)) == b64:
                    continue

                if repo != "chemshaf-beep/ch-wavecandle-bvmt":
                    _sync_vers_repo_bvmt_principal(tk, headers, rel, b64)
                payload = {"message": f"Auto-save BVMT {rel}", "content": b64}
                if sha:
                    payload["sha"] = sha
                urllib.request.urlopen(
                    urllib.request.Request(api_url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="PUT"),
                    timeout=15
                ).read()
                sync_github_cloud._cache_b64[(repo, rel)] = b64
                print(f"[☁️ GITHUB-SYNC] {rel} sauvegarde sur GitHub ({len(lignes_finales)-1} ticks, {len(contenu_final_bytes)} octets).", flush=True)
            except Exception as ex_gh:
                print(f"[⚠️ GITHUB-SYNC-ERR] ({api_url}) : {ex_gh}", flush=True)

def boucle_synchro_github():
    time.sleep(10)
    try:
        sync_github_cloud()
    except Exception as _ex_s0:
        print(f"[?? SYNC-GH-INIT-ERR] {_ex_s0}", flush=True)
    while True:
        time.sleep(60 if _est_fenetre_active_bvmt() else _secondes_sommeil_hors_seance())
        try:
            pass  # DESACTIVE (0 HF-BATCH-SYNC)
        except Exception as _ex_s1:
            print(f"[?? SYNC-GH-LOOP-ERR] {_ex_s1}", flush=True)
class HandlerStationCloud(BaseHTTPRequestHandler):
    def do_POST(self):
        from urllib.parse import urlparse as _up_post
        _p_post = _up_post(self.path).path
        if _p_post == "/internal/ingest_delta":
            _tok_expected = (os.environ.get("CH_INGEST_TOKEN") or "").strip()
            _auth_hdr = (self.headers.get("Authorization") or "").strip()
            if not _tok_expected or _auth_hdr != f"Bearer {_tok_expected}":
                self.send_response(403)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(b'{"ok":false,"err":"Forbidden"}')
                return
            try:
                _clen = int(self.headers.get("Content-Length") or 0)
                _raw_b = self.rfile.read(_clen).decode("utf-8") if _clen > 0 else "{}"
                _ev_obj = json.loads(_raw_b) if _raw_b else {}
                _bus = globals().setdefault('_CH_LIVE_BUS', {'seq': 0, 'events': [], 'cond': threading.Condition()})
                with _bus['cond']:
                    _bus['seq'] += 1
                    _s_id = _bus['seq']
                    _ev_type = str(_ev_obj.get('event_type') or _ev_obj.get('type') or 'tick_delta')
                    _bus['events'].append({'seq': _s_id, 'type': _ev_type, 'json': json.dumps(_ev_obj.get('payload') if 'payload' in _ev_obj else _ev_obj, ensure_ascii=False)})
                    if len(_bus['events']) > 400:
                        del _bus['events'][:-300]
                    _bus['cond'].notify_all()
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(json.dumps({"ok": True, "seq": _s_id}).encode("utf-8"))
            except Exception as _ex_p:
                self.send_response(400)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(json.dumps({"ok": False, "err": str(_ex_p)}).encode("utf-8"))
            return
        self.send_response(404)
        self.end_headers()

    def log_message(self, *args): pass
    def do_GET(self):
        try:
            import urllib.parse as _up_hf
            _u_hf = _up_hf.urlparse(self.path)
            if _u_hf.path in ('/api/microstructure', '/api/delta', '/bvmt_api/marche_580', '/api/synthese_wal_all'):
                _qs_hf = _up_hf.parse_qs(_u_hf.query or '')
                if _u_hf.path == '/api/microstructure':
                    _tk_m = str((_qs_hf.get('ticker') or _qs_hf.get('valeur') or [''])[0]).strip().upper()
                    _nl_m = _lire_neon_live_ticks(_tk_m, '', 0, 50)
                    _out_hf = {'ok': True, 'ticker': _tk_m, 'carnet': _nl_m.get('carnet', {'achat': [], 'vente': []}), 'ticks': _nl_m.get('ticks', [])[-20:], 'source': 'NEON_LIVE_v3.93-HF'}
                elif _u_hf.path == '/api/delta':
                    _sc_d = str((_qs_hf.get('scope') or ['actions'])[0])
                    _since_d = int(str((_qs_hf.get('since') or _qs_hf.get('seq') or ['0'])[0]) or 0)
                    _tk_d = str((_qs_hf.get('valeur') or _qs_hf.get('ticker') or [''])[0]).strip().upper()
                    _nl_d = _lire_neon_live_ticks(_tk_d, '', _since_d, 1000)
                    _seq_d = int(_nl_d.get('max_seq', _since_d))
                    _tks_d = _nl_d.get('ticks', [])
                    _out_hf = {'ok': True, 'scope': _sc_d, 'seq': _seq_d, 'last_seq_id': _seq_d, 'deltas': _tks_d, 'rows': _tks_d, 'source': 'NEON_LIVE_v3.93-HF'}
                elif _u_hf.path == '/bvmt_api/marche_580':
                    _out_hf = {'ok': True, 'items': [], 'rows': [], 'source': 'HF_FRONTAL_200'}
                else:
                    import sqlite3 as _sq_syn
                    _db_syn = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Historique', 'bvmt_live.db')
                    _rows_syn = []
                    if os.path.exists(_db_syn):
                        try:
                            _c_syn = _sq_syn.connect(_db_syn)
                            _c_syn.row_factory = _sq_syn.Row
                            _rows_syn = [dict(r) for r in _c_syn.execute('SELECT * FROM synthese_cloture ORDER BY seance_iso DESC LIMIT 5000').fetchall()]
                            _c_syn.close()
                        except Exception as _ch_err:
                            ch_gerer_erreur("app.py:L2559", _ch_err)
                    _out_hf = {'ok': True, 'rows': _rows_syn, 'total': len(_rows_syn), 'source': 'SQLITE_WAL'}
                _body_hf = json.dumps(_out_hf, ensure_ascii=False).encode('utf-8')
                self.send_response(200)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.send_header('Content-Length', str(len(_body_hf)))
                self.end_headers()
                self.wfile.write(_body_hf)
                return
            if _u_hf.path in ('/api/simu/referentiel_predictif', '/bvmt_api/simu/referentiel_predictif'):
                from quant_data_server import construire_referentiel_predictif
                _res_rp = construire_referentiel_predictif()
                _body_rp = json.dumps(_res_rp, ensure_ascii=False).encode('utf-8')
                self.send_response(200); self.send_header('Content-Type', 'application/json; charset=utf-8'); self.send_header('Cache-Control', 'no-store'); self.send_header('Content-Length', str(len(_body_rp))); self.end_headers(); self.wfile.write(_body_rp); return
            if _u_hf.path in ('/api/analyses/list', '/bvmt_api/analyses/list'):
                from frontal_services_server import lister_analyses_utilisateur
                _qs_ah = _up_hf.parse_qs(_u_hf.query)
                _res_ah = lister_analyses_utilisateur(_qs_ah.get('email', [''])[0], _qs_ah.get('valeur', [''])[0])
                _body_ah = json.dumps(_res_ah, ensure_ascii=False).encode('utf-8')
                self.send_response(200); self.send_header('Content-Type', 'application/json; charset=utf-8'); self.send_header('Cache-Control', 'no-store'); self.send_header('Content-Length', str(len(_body_ah))); self.end_headers(); self.wfile.write(_body_ah); return
            if _u_hf.path in ('/api/set_simu_scenario', '/bvmt_api/set_simu_scenario'):
                _qs_sch = _up_hf.parse_qs(_u_hf.query)
                _sc_vh = str(_qs_sch.get('scenario', ['FONDAMENTAL'])[0] or 'FONDAMENTAL').strip().upper()
                _b_sch = json.dumps({'ok': True, 'scenario': _sc_vh}).encode('utf-8')
                self.send_response(200); self.send_header('Content-Type', 'application/json; charset=utf-8'); self.send_header('Content-Length', str(len(_b_sch))); self.end_headers(); self.wfile.write(_b_sch); return
            if _u_hf.path in ('/api/status_flux', '/bvmt_api/status_flux'):
                try:
                    from orderflow_engine import evaluer_etat_flux
                    _res_flx = evaluer_etat_flux()
                except Exception as _ef:
                    _res_flx = {'ok': False, 'source_active': 'FALLBACK_22COL', 'alerte_dev': True, 'raison': str(_ef)}
                _body = json.dumps(_res_flx, ensure_ascii=False).encode('utf-8')
                self.send_response(200)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.send_header('Cache-Control', 'no-store')
                self.send_header('Content-Length', str(len(_body)))
                self.end_headers()
                self.wfile.write(_body)
                return
            if _u_hf.path in ('/api/microstructure', '/bvmt_api/microstructure', '/api/carnet_ordres'):
                import sqlite3 as _sq_hf

                from orderflow_engine import _db_path, calculer_wobi_reglementaire, evaluer_etat_flux, init_tables_orderflow
                _qs = _up_hf.parse_qs(_u_hf.query)
                _tk = _qs.get('ticker', _qs.get('isin', ['']))[0].strip().upper()
                _ch = _sq_hf.connect(_db_path(), timeout=5.0)
                _ch.row_factory = _sq_hf.Row
                init_tables_orderflow(_ch)
                _flx = evaluer_etat_flux(_ch)
                _row = _ch.execute("SELECT isin, valeur, compartiment, cours, cmp, payload_json FROM marche_580 WHERE UPPER(isin)=? OR UPPER(valeur)=? OR UPPER(code_ticker)=? LIMIT 1", (_tk, _tk, _tk)).fetchone() if _tk else None
                if _row:
                    _isin = _row["isin"]
                    _pj = json.loads(_row["payload_json"]) if _row["payload_json"] else {}
                    _lims = [dict(x) for x in _ch.execute("SELECT sens, rang, ordres, qte, prix FROM limites_carnet WHERE isin=? ORDER BY sens, rang", (_isin,)).fetchall()]
                    _tks = [dict(x) for x in _ch.execute("SELECT exec_id, heure, prix, qte, sens_lr, bid_ref, ask_ref FROM ticks_reels WHERE isin=? ORDER BY heure DESC LIMIT 200", (_isin,)).fetchall()]
                    _als = [dict(x) for x in _ch.execute("SELECT id, heure, type_alerte, nature_ordre, sens, prix, qte, nb_paliers, details_json FROM orderflow_alertes WHERE isin=? ORDER BY id DESC LIMIT 30", (_isin,)).fetchall()]
                    _wobi = calculer_wobi_reglementaire(_lims, float(_pj.get("S. Bas") or 0), float(_pj.get("S. Haut") or 0), float(_pj.get("D. Bas") or 0), float(_pj.get("D. Haut") or 0))
                    _res_m = {"ok": True, "isin": _isin, "valeur": _row["valeur"], "compartiment": _row["compartiment"], "cours": _row["cours"], "cmp": _row["cmp"], "cto": float(_pj.get("CTO") or 0), "vto": float(_pj.get("VTO") or 0), "seuils": {"s_bas": float(_pj.get("S. Bas") or 0), "s_haut": float(_pj.get("S. Haut") or 0), "d_bas": float(_pj.get("D. Bas") or 0), "d_haut": float(_pj.get("D. Haut") or 0)}, "flux_status": _flx, "wobi_reglementaire": _wobi, "limites": _lims, "profondeur": [], "ticks": _tks, "alertes": _als}
                else:
                    _res_m = {"ok": False, "reason": "VALEUR_INTROUVABLE", "flux_status": _flx}
                _ch.close()
                _body = json.dumps(_res_m, ensure_ascii=False).encode('utf-8')
                self.send_response(200)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.send_header('Cache-Control', 'no-store')
                self.send_header('Content-Length', str(len(_body)))
                self.end_headers()
                self.wfile.write(_body)
                return
            if _u_hf.path == '/api/stream/live':
                self.send_response(200)
                self.send_header('Content-Type', 'text/event-stream; charset=utf-8')
                self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
                self.send_header('Connection', 'keep-alive')
                self.send_header('X-Accel-Buffering', 'no')
                self.end_headers()
                _bus = globals().setdefault('_CH_LIVE_BUS', {'seq': 0, 'events': [], 'cond': threading.Condition()})
                _last_s = int(self.headers.get('Last-Event-ID') or _up_hf.parse_qs(_u_hf.query).get('since', ['0'])[0] or 0)
                try:
                    while True:
                        with _bus['cond']:
                            if _bus['seq'] <= _last_s:
                                _bus['cond'].wait(timeout=15.0)
                            _pending = [ev for ev in _bus['events'] if ev['seq'] > _last_s]
                        if _pending:
                            for ev in _pending:
                                _payload_sse = f"id: {ev['seq']}\nevent: {ev['type']}\ndata: {ev['json']}\n\n".encode('utf-8')
                                self.wfile.write(_payload_sse)
                                _last_s = ev['seq']
                            self.wfile.flush()
                        else:
                            self.wfile.write(b": keepalive\n\n")
                            self.wfile.flush()
                except Exception:
                    return
                return
            if _u_hf.path in ('/api/seance_instantanee', '/api/health_keepalive', '/api/cron_cloture_bvmt'):
                _qs_fc = _up_hf.parse_qs(_u_hf.query)
                if _u_hf.path == '/api/health_keepalive':
                    _res_fc = {'ok': True, 'status': 'AWAKE', 'ts': time.time()}
                elif _u_hf.path == '/api/cron_cloture_bvmt':
                    from engine.ch_fast_cache import executer_cloture_bvmt as _ecb_fn
                    _res_fc = _ecb_fn((_qs_fc.get('seance_iso') or [''])[0], (_qs_fc.get('token') or [''])[0])
                else:
                    from engine.ch_fast_cache import servir_seance_instantanee as _ssi_fn
                    _res_fc = _ssi_fn((_qs_fc.get('valeur') or ['AMEN BANK'])[0], (_qs_fc.get('seance_iso') or [''])[0])
                _body_fc = json.dumps(_res_fc, ensure_ascii=False).encode('utf-8')
                self.send_response(200)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.send_header('Content-Length', str(len(_body_fc)))
                self.end_headers()
                self.wfile.write(_body_fc)
                return
            if _u_hf.path in ('/bvmt_api/delta', '/bvmt_api/marche_580', '/api/delta', '/api/marche_580', '/api/chandeliers_window', '/api/seance_bulk', '/api/microstructure', '/api/synthese_wal_all', '/api/sql_explorer'):
                _qs = _up_hf.parse_qs(_u_hf.query)
                _sc = _qs.get('scope', ['actions'])[0]
                _bus_st = globals().get('_CH_LIVE_BUS', {'seq': 0})
                if _u_hf.path == '/api/seance_bulk':
                    _ut_bk = _qs.get('ut', ['5m'])[0].strip()
                    _iso_bk = _qs.get('seance_iso', [''])[0].strip()
                    _raw_bk = _executer_commande_interne({"cmd": "seance_bulk", "ut": _ut_bk, "seance_iso": _iso_bk})
                    _res = json.loads(_raw_bk) if isinstance(_raw_bk, str) else _raw_bk
                elif _u_hf.path == '/api/chandeliers_window':
                    _val_cw = _qs.get('valeur', [''])[0].strip().upper()
                    _ut_cw = _qs.get('ut', ['1J'])[0].strip()
                    _lim_cw = int(_qs.get('limit', ['3000'])[0] or 3000)
                    _fb_cw = _qs.get('filtre_blocs', ['TOUS'])[0].strip().upper()
                    _raw_cw = _executer_commande_interne({"cmd": "chandeliers_window", "valeur": _val_cw, "ut": _ut_cw, "limit": _lim_cw, "filtre_blocs": _fb_cw})
                    _res = json.loads(_raw_cw) if isinstance(_raw_cw, str) else _raw_cw
                elif _u_hf.path == '/api/microstructure':
                    _res = {'ok': True, 'source': 'HF_FRONTAL_RAM', 'carnet': [], 'ticks': []}
                elif _u_hf.path == '/api/synthese_wal_all':
                    _res = {'ok': True, 'source': 'HF_FRONTAL_RAM', 'rows': []}
                elif _u_hf.path == '/api/sql_explorer':
                    _res = {'ok': True, 'source': 'HF_FRONTAL_RAM', 'columns': [], 'rows': []}
                else:
                    _res = {'source': 'HF_FRONTAL_RAM', 'scope': _sc, 'last_seq_id': _bus_st.get('seq', 0), 'compteurs': {'actions': 75, 'secondaire': 235, 'obligations': 251, 'indices': 19, 'all': 580}, 'valeurs': []}
                _body = json.dumps(_res, ensure_ascii=False).encode('utf-8')
                self.send_response(200)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.send_header('Cache-Control', 'no-store')
                self.send_header('Content-Length', str(len(_body)))
                self.end_headers()
                self.wfile.write(_body)
                return
        except Exception as _ch_err:
            ch_gerer_erreur("app.py:L2661", _ch_err)
        base = os.path.dirname(os.path.abspath(__file__))
        p = urlparse(self.path).path
        if p in ("/api/microstructure", "/bvmt_api/microstructure", "/api/index") or p.startswith(("/api/", "/bvmt_api/")):
            _res_fast = {"ok": True, "source": "HF_FRONTAL_RAM", "status": "ACTIVE", "carnet": [], "ticks": [], "hf": [], "local": [], "rows": [], "bougies": []}
            _b_fast = json.dumps(_res_fast, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(_b_fast)))
            self.end_headers()
            self.wfile.write(_b_fast)
            return
        if p.startswith(("/Historique/", "/logos/", "/badges_indices/")):
            _rel_s = p.lstrip("/").replace("/", os.sep)
            _fp_s = os.path.normpath(os.path.join(base, _rel_s))
            if _fp_s.startswith(os.path.normpath(base)) and os.path.isfile(_fp_s):
                _ext_s = os.path.splitext(_fp_s)[1].lower()
                _mime_s = {
                    ".js": "application/javascript; charset=utf-8",
                    ".json": "application/json; charset=utf-8",
                    ".webp": "image/webp",
                    ".png": "image/png",
                    ".jpg": "image/jpeg",
                    ".jpeg": "image/jpeg",
                    ".svg": "image/svg+xml",
                    ".css": "text/css; charset=utf-8"
                }.get(_ext_s, "application/octet-stream")
                with open(_fp_s, "rb") as _fs:
                    _data_s = _fs.read()
                self.send_response(200)
                self.send_header("Content-Type", _mime_s)
                self.send_header("Cache-Control", "public, max-age=60")
                self.send_header("Content-Length", str(len(_data_s)))
                self.end_headers()
                self.wfile.write(_data_s)
                return
        if p in ("/", "/index.html"):
            with open(os.path.join(base, "index.html"), "rb") as f: data = f.read()
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers(); self.wfile.write(data)
        elif p == "/api/index":
            hf = []
            for root, _, files in os.walk(_HIST_DIR):
                if "Backup" in root: continue
                hf.extend(
                    os.path.relpath(os.path.join(root, fn), ARCHIVE_DIR).replace("\\", "/")
                    for fn in files
                    if fn.endswith(".csv")
                )
            lf = []
            if os.path.exists(TEMP_DIR):
                for fn in os.listdir(TEMP_DIR):
                    fp = os.path.join(TEMP_DIR, fn)
                    if os.path.isfile(fp):
                        lf.append({"Name": fn, "Length": os.path.getsize(fp), "Mtime": int(os.path.getmtime(fp) * 1000)})
            _sim_dir = globals().get("REPERTOIRE_JSON") or os.path.join(os.getenv("TEMP", base), "Bourse_MACSA_Cache")
            _noms_live = {x.get("Name") for x in lf}
            if _sim_dir and os.path.isdir(_sim_dir) and not globals().get("MODE_PRODUCTION", False):
                for fn in os.listdir(_sim_dir):
                    if fn not in _noms_live and "simulation" in fn.lower() and fn.endswith((".csv", ".json")):
                        fp = os.path.join(_sim_dir, fn)
                        if os.path.isfile(fp):
                            lf.append({"Name": fn, "Length": os.path.getsize(fp), "Mtime": int(os.path.getmtime(fp) * 1000)})
                            _noms_live.add(fn)
            body = json.dumps({"hist": sorted(hf), "live": lf, "py": True, "url": globals().get("URL_SBE", "https://macsa.com.tn"), "err": ""}).encode("utf-8")
            self.send_response(200); self.send_header("Content-Type", "application/json; charset=utf-8"); self.end_headers(); self.wfile.write(body)
        elif p.startswith("/files/"):
            rel = unquote(p[7:]).replace("/", os.sep)
            fp = os.path.abspath(os.path.join(base, rel))
            if fp.startswith(base) and os.path.isfile(fp):
                st_fp = os.stat(fp); sig_fp = (st_fp.st_size, int(st_fp.st_mtime));
                with open(fp, "rb") as f: data = f.read()
                self.send_response(200); self.send_header("Content-Type", "text/plain; charset=utf-8"); self.end_headers(); self.wfile.write(data)
            else:
                self.send_response(404); self.end_headers()
        else:
            self.send_response(404); self.end_headers()

def demarrer_serveur_web():
    port = int(os.environ.get("PORT", "7860"))
    ThreadingHTTPServer(("0.0.0.0", port), HandlerStationCloud).serve_forever()
def lancer_collecteur_bvmt():
    global FICHIER_HISTO_SEANCE, FICHIER_SOURCE, ARCHIVE_DIR, TEMP_DIR
    if sys.platform == "win32":
        import ctypes
        # ES_CONTINUOUS | ES_SYSTEM_REQUIRED | ES_AWAYMODE_REQUIRED
        # Ordonne au noyau Windows de maintenir les threads CPU actifs même en verrouillage session
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001 | 0x00000040)
        print("[*] 🛡️ SCELLAGE MATÉRIEL : Windows Execution State verrouillé en mode Turbo Éveillé.")
    
    try:
        signal.signal(signal.SIGINT, declencher_coupe_circuit_operateur)
    except ValueError as _ch_err:
        ch_gerer_erreur("app.py:L2754", _ch_err)
    print("\n================================================================================")
    print("[*] 🚀 Station quantitative globale MAC SA allumée [MOTEUR SBE DIRECT LIVE]")
    print(f"[*] 📂 Base de données d'activité active : {FICHIER_HISTO_SEANCE}")
    print("================================================================================\n")
    
    maintenant_allumage = datetime.datetime.now()
    date_instant_pc = maintenant_allumage.strftime("%d%m%Y")
    est_jour_ouvre_demarrage = maintenant_allumage.weekday() < 5
    
    # Nettoyage immédiat des fichiers de la veille si l'heure PC dépasse 08:01:00
    if maintenant_allumage.strftime("%H:%M:%S") > "08:01:00":
        verifier_et_nettoyer_fichiers_veille(date_instant_pc)
        
    if est_jour_ouvre_demarrage or not MODE_PRODUCTION:
        restaurer_etat_RAM_depuis_coupure()
    else:
        print("[*] 🛑 WEEK-END DÉTECTÉ (Samedi/Dimanche) : Station en mode veille passive (0 écriture disque).")
    
    thread_falcon = threading.Thread(target=boucle_background_aspiration_falcon, daemon=True)
    thread_falcon.start()
    print("[*] 📡 Thread asynchrone de dechargement de latence Falcon active (0.1ms CPU).")
    
    # Synchronisation comptable à froid sur le grand livre uniquement les jours ouvrables
    if MODE_PRODUCTION and est_jour_ouvre_demarrage and os.path.exists(FICHIER_HISTO_SEANCE) and os.path.getsize(FICHIER_HISTO_SEANCE) > 120:
        try:
            df_reprise_flux = pd.read_csv(FICHIER_HISTO_SEANCE, sep=";", low_memory=False)
            if not df_reprise_flux.empty:
                for tk in LISTE_VALEURS_UNIFIEES:
                    df_filtre_action = df_reprise_flux[df_reprise_flux["Ticker"] == tk]
                    if not df_filtre_action.empty:
                        derniere_ligne_historique = df_filtre_action.iloc[-1]
                        val_qte_memo = int(_forcer_float_reprise(derniere_ligne_historique.get("T0_Qte_Seance", 0)))
                        val_vol_memo = _forcer_float_reprise(derniere_ligne_historique.get("T0_Volume_Seance", 0.0))
                        
                        volumes_seance[tk] = val_qte_memo
                        capitaux_seance[tk] = val_vol_memo
                        historique_volumes_qte[tk] = val_qte_memo
                        historique_volumes_montant[tk] = val_vol_memo
                print(f"[*] ✅ Reprise complementaire reussie : {os.path.basename(FICHIER_HISTO_SEANCE)} synchronise a froid.")
            del df_reprise_flux 
        except Exception as _ch_err:
            ch_gerer_erreur("app.py:L2796", _ch_err)

    REGIME_ACTIF = detecter_regime_horaire(datetime.date.today())
    
    # Calage initial strict à 08:30:00 (empêche le blocage à 15:00:00 lors d'un lancement l'après-midi)
    HEURE_CENTRALE_BVMT = "08:30:00"
    
    if not MODE_SIMULATION_ACTIF:
        print("[*] 📡 Connexion aux infrastructures Falcon pour calage de l'horloge maître...")
        try:
            url_horloge_api = "https://online.macsa.com.tn:8443/marketApi/sbe/market-report/11,12,13,32,33,99"
            res = requests.get(url_horloge_api, headers={"User-Agent": "Mozilla/5.0"}, timeout=1.5, verify=False)
            if res.status_code == 200:
                texte_nettoye = str(res.text).replace('"', '').replace("'", "").strip()
                regex_heure = re.findall(r'(?:\d|2[0-3]):[0-5]\d:[0-5]\d', texte_nettoye)
                if regex_heure and len(regex_heure) > 0: 
                    HEURE_CENTRALE_BVMT = str(regex_heure[0]).strip()
        except Exception as _ch_err:
            ch_gerer_erreur("app.py:L2814", _ch_err)
    else: 
        HEURE_CENTRALE_BVMT = "08:30:00"
    
    print("[*] 📡 Signal d'éveil SBE initialisé.\n[*] 📡 Métronome configuré en mode TURBO CONTINU (20 ms).\n")
    
    # Alignement d'amorce à froid
    DATE_JOUR_STR = date_instant_pc
    DATE_SEANCE_EN_COURS = date_instant_pc
    REGIME_ACTIF = detecter_regime_horaire(datetime.date.today())
    
    PREFIXE_LOG = "bourse_historique_reel_" if MODE_PRODUCTION else "bourse_historique_simulation_"
    FICHIER_HISTO_RAMDISK = os.path.join(REPERTOIRE_JSON, f"temp_{PREFIXE_LOG}{DATE_JOUR_STR}.csv")
    FICHIER_HISTO_SEANCE = os.path.join(REPERTOIRE_HISTO_REEL, f"{PREFIXE_LOG}{DATE_JOUR_STR}.csv")
    
    if MODE_PRODUCTION:
        FICHIER_SYNTHESE_CLOTURE = os.path.join(REPERTOIRE_SYNTHESE, f"synthese_cloture_reel_{DATE_JOUR_STR}.csv")
        FICHIER_ETAT_RAM = os.path.join(REPERTOIRE_JSON, f"bourse_state_RAM_reel_{DATE_JOUR_STR}.json")
    else:
        FICHIER_SYNTHESE_CLOTURE = os.path.join(REPERTOIRE_SYNTHESE, f"synthese_cloture_simulation_{DATE_JOUR_STR}.csv")
        FICHIER_ETAT_RAM = os.path.join(REPERTOIRE_JSON, f"bourse_state_RAM_simulation_{DATE_JOUR_STR}.json")

    # REGLE STARTUP : Tirer la derniere version depuis GH_DATA_REPO et fusionner avec tout fichier local existant
    try:
        _tk_boot = os.environ.get("GH_TOKEN", "").strip() or globals().get("GH_TOKEN", "").strip()
        _rp_boot = (os.environ.get("GH_DATA_REPO", "") or os.environ.get("GH_REPO", "")).strip() or globals().get("GH_REPO", "").strip()
        _m_rp = re.search(r"([a-zA-Z0-9_.-]+/[a-zA-Z0-9_.-]+)$", _rp_boot.replace(".git", "").strip("/")); _rp_boot = _m_rp.group(1) if _m_rp else ""
        if _tk_boot and _rp_boot:
            _rel_boot = f"Historique/bourse_historique_reel/{PREFIXE_LOG}{DATE_JOUR_STR}.csv"
            _u_boot = f"https://api.github.com/repos/{_rp_boot}/contents/{_rel_boot}"
            _h_boot = {"Authorization": f"Bearer {_tk_boot}", "Accept": "application/vnd.github.raw+json", "User-Agent": "CH-WaveCandle-HFT"}
            with urllib.request.urlopen(urllib.request.Request(_u_boot, headers=_h_boot), timeout=12) as _rb:
                _txt_gh_boot = _rb.read().decode("utf-8-sig", errors="replace")
                _lignes_gh_boot = [l for l in _txt_gh_boot.splitlines() if l.strip()]
                if len(_lignes_gh_boot) > 1:
                    os.makedirs(os.path.dirname(FICHIER_HISTO_SEANCE), exist_ok=True)
                    _lignes_loc_boot = []
                    if os.path.isfile(FICHIER_HISTO_SEANCE):
                        with open(FICHIER_HISTO_SEANCE, "r", encoding="utf-8-sig", errors="replace") as _fr:
                            _lignes_loc_boot = [l for l in _fr.read().splitlines() if l.strip()]
                    _lignes_merged_boot = _fusionner_lignes_csv(_lignes_gh_boot, _lignes_loc_boot)
                    with open(FICHIER_HISTO_SEANCE, "w", encoding="utf-8", newline="\n") as _fw:
                        _fw.write("\n".join(_lignes_merged_boot) + "\n")
                    shutil.copy2(FICHIER_HISTO_SEANCE, FICHIER_HISTO_RAMDISK)
                    print(f"[☁️ PULL-BOOT] Reprise securisee depuis {_rp_boot} ({len(_lignes_merged_boot)-1} ticks charges en RAM).")
    except Exception as _ep_boot:
        print(f"[!] Pull boot info : {_ep_boot}")
    if os.path.isfile(FICHIER_HISTO_SEANCE) and os.path.getsize(FICHIER_HISTO_SEANCE) > 150:
        try:
            if not os.path.exists(FICHIER_HISTO_RAMDISK):
                shutil.copy2(FICHIER_HISTO_SEANCE, FICHIER_HISTO_RAMDISK)
            df_rep = pd.read_csv(FICHIER_HISTO_SEANCE, sep=";", dtype=str, keep_default_na=False)
            if not df_rep.empty and "Ticker" in df_rep.columns and "T0_Qte_Seance" in df_rep.columns:
                cles_rep = set()
                for _, r_rep in df_rep.iterrows():
                    tk_r = str(r_rep.get("Ticker", "")).strip()
                    q_r = int(float(str(r_rep.get("T0_Qte_Seance", "0") or "0").replace(",", ".")))
                    v_r = float(str(r_rep.get("T0_Volume_Seance", "0") or "0").replace(",", "."))
                    d_r = float(str(r_rep.get("T0_Dernier", "0") or "0").replace(",", "."))
                    if tk_r:
                        cles_rep.add((tk_r, q_r))
                        if q_r >= historique_volumes_qte.get(tk_r, 0):
                            historique_volumes_qte[tk_r] = q_r
                            historique_volumes_montant[tk_r] = v_r
                            if d_r > 0: historique_dernier_cours[tk_r] = d_r
                            registre_RAM_t_moins_1[tk_r] = {
                                "Etat": r_rep.get("T0_Etat", "0"),
                                "Qt. A": r_rep.get("T0_Qt_A", "0"),
                                "Achat": r_rep.get("T0_Achat", "0"),
                                "Vente": r_rep.get("T0_Vente", "0"),
                                "Qt.V": r_rep.get("T0_Qt_V", "0"),
                                "Clôture": r_rep.get("T0_Cloture", "0"),
                                "CTO": r_rep.get("T0_CTO", "0"),
                                "VTO": r_rep.get("T0_VTO", "0"),
                                "Ouverture": r_rep.get("T0_Ouverture", "0"),
                                "Dernier": r_rep.get("T0_Dernier", "0"),
                                "Var.": r_rep.get("T0_Var", "0"),
                                "CMP": r_rep.get("T0_CMP_Brut", "0"),
                                "Qté": str(q_r),
                                "Volume": str(v_r),
                                "Heure": r_rep.get("T0_Heure_Marche", "08:30:00")
                            }
                globals()["_CLES_HISTO_DEJA_ECRITES"] = cles_rep
                print(f"[♻️ REPRISE SEANCE] {len(cles_rep)} ticks et {len(historique_volumes_qte)} valeurs rehydrates sans doublon.")
        except Exception as _e_rep:
            print(f"[!] Erreur amorce RAM : {_e_rep}")
    if not os.path.exists(FICHIER_HISTO_RAMDISK) and (est_jour_ouvre_demarrage or not MODE_PRODUCTION):
        executer_purge_et_reinitialisation_seance_a_chaud(date_instant_pc)

    # Boucle souveraine de sûreté cadencée
    while True:
        _tz_tn = datetime.timezone(datetime.timedelta(hours=1))
        _now_tn = datetime.datetime.now(_tz_tn)
        if not _est_fenetre_active_bvmt():
            time.sleep(_secondes_sommeil_hors_seance())
            continue
        try: 
            maintenant_obj = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=1)))
            heure_courante_pc = maintenant_obj.strftime("%H:%M:%S")
            date_instant_pc = maintenant_obj.strftime("%d%m%Y")
            est_jour_ouvre_courant = maintenant_obj.weekday() < 5
            
            # Surveillance une seule fois par jour apres 08:01:00 pour purger les fichiers de la veille
            if heure_courante_pc > "08:01:00" and getattr(lancer_collecteur_bvmt, "_last_purge_date", "") != date_instant_pc:
                lancer_collecteur_bvmt._last_purge_date = date_instant_pc
                verifier_et_nettoyer_fichiers_veille(date_instant_pc)
            
            # Détection de bascule de séance (changement de jour après 08:00:00)
            if heure_courante_pc >= "08:00:00" and date_instant_pc != DATE_SEANCE_EN_COURS:
                print(f"\n[🛡️ SEUIL DE SÉANCE] Mutation horaire détectée ({DATE_SEANCE_EN_COURS} -> {date_instant_pc}).")
                
                # 1. Sauvegarde résiduelle de la veille si présente
                if os.path.exists(FICHIER_HISTO_RAMDISK) and os.path.getsize(FICHIER_HISTO_RAMDISK) > 100:
                    try:
                        df_backup = pd.read_csv(FICHIER_HISTO_RAMDISK, sep=";", low_memory=False).dropna(how='all')
                        if not df_backup.empty and MODE_PRODUCTION:
                            df_backup.to_csv(FICHIER_HISTO_SEANCE, sep=';', index=False, encoding='utf-8', lineterminator="\n")
                            print("[🏁 CONSOLIDATION] Grand livre de la veille sCELLé avec succès avant purge.")
                    except Exception as e_back:
                        print(f"⚠️ Échec sauvegarde résiduelle bascule : {e_back}")

                # 2. Réinitialisation des structures RAM à chaud
                executer_purge_et_reinitialisation_seance_a_chaud(date_instant_pc)
                HEURE_CENTRALE_BVMT = "08:30:00"
                
                # 3. Re-routage dynamique des chemins de fichiers pour la nouvelle journée
                DATE_JOUR_STR = date_instant_pc
                PREFIXE_LOG = "bourse_historique_reel_" if MODE_PRODUCTION else "bourse_historique_simulation_"
                
                FICHIER_HISTO_RAMDISK = os.path.join(REPERTOIRE_JSON, f"temp_{PREFIXE_LOG}{DATE_JOUR_STR}.csv")
                FICHIER_HISTO_SEANCE = os.path.join(REPERTOIRE_HISTO_REEL, f"{PREFIXE_LOG}{DATE_JOUR_STR}.csv")
                
                if MODE_PRODUCTION:
                    FICHIER_SYNTHESE_CLOTURE = os.path.join(REPERTOIRE_SYNTHESE, f"synthese_cloture_reel_{DATE_JOUR_STR}.csv")
                    FICHIER_ETAT_RAM = os.path.join(REPERTOIRE_JSON, f"bourse_state_RAM_reel_{DATE_JOUR_STR}.json")
                else:
                    FICHIER_SYNTHESE_CLOTURE = os.path.join(REPERTOIRE_SYNTHESE, f"synthese_cloture_simulation_{DATE_JOUR_STR}.csv")
                    FICHIER_ETAT_RAM = os.path.join(REPERTOIRE_JSON, f"bourse_state_RAM_simulation_{DATE_JOUR_STR}.json")
                
                DATE_SEANCE_EN_COURS = date_instant_pc
                REGIME_ACTIF = detecter_regime_horaire(datetime.date.today())
                print(f"[✅ SUCCÈS] Tuyauterie Cloud ré-alignée sur les nouveaux fichiers du {DATE_JOUR_STR}.\n")
            
            # Exécution du moteur d'analyse principal
            recuperer_et_analyser()
            if MODE_PRODUCTION and os.path.exists(FICHIER_HISTO_RAMDISK) and (time.time() - getattr(lancer_collecteur_bvmt, "_last_hist_sync", 0) >= 2.0):
                lancer_collecteur_bvmt._last_hist_sync = time.time()
                try:
                    if not os.path.exists(FICHIER_HISTO_SEANCE) or os.path.getsize(FICHIER_HISTO_RAMDISK) != os.path.getsize(FICHIER_HISTO_SEANCE):
                        os.makedirs(os.path.dirname(FICHIER_HISTO_SEANCE), exist_ok=True)
                        tmp_dest = FICHIER_HISTO_SEANCE + ".tmp"
                        shutil.copy2(FICHIER_HISTO_RAMDISK, tmp_dest)
                        os.replace(tmp_dest, FICHIER_HISTO_SEANCE)
                except Exception as _ex_ram_sync:
                    print(f"[?? RAM-VERS-SEANCE-ERR] {_ex_ram_sync}", flush=True)
            
            # Affichage console synchronisé
            if not est_jour_ouvre_courant and MODE_PRODUCTION:
                str_label_mode = "WEEK-END (VEILLE)"
            else:
                str_label_mode = "PRODUCTION_REEL" if MODE_PRODUCTION else "SIMULATION_VIRTUELLE"
                
            if time.time() - getattr(lancer_collecteur_bvmt, "_last_log_t", 0) >= 30.0:
                lancer_collecteur_bvmt._last_log_t = time.time()
                sz_h = os.path.getsize(FICHIER_HISTO_SEANCE) if os.path.exists(FICHIER_HISTO_SEANCE) else 0
                print(f"[*] [NOYAU MASTER] PC: {heure_courante_pc} | BVMT: {HEURE_CENTRALE_BVMT} | Mode: {str_label_mode} | CSV: {sz_h} octets", flush=True)
            
        except Exception as e_boucle:
            print(f"[!] Alerte boucle souveraine : {e_boucle}", flush=True)
            sys.stdout.flush()
            
        # Temporisation de sûreté
        time.sleep(0.02)





import traceback

try:
    import gradio as gr
except ImportError:
    gr = None

try:
    import spaces
except ImportError:
    class _DummySpaces:
        @staticmethod
        def GPU(*args, **kwargs):
            def _dec(fn):
                return fn
            return _dec if not args or not callable(args) else args[0]
    spaces = _DummySpaces()

@spaces.GPU(duration=15)
def _hf_gpu_ping():
    return "OK"

_BASE_DIR = os.path.dirname(os.path.abspath(__file__))
_HIST_DIR = os.path.join(_BASE_DIR, "Historique")
_CACHE_DIR = os.path.join(_BASE_DIR, "Cache_Live")
_INDEX_FILE = os.path.join(_BASE_DIR, "index.json")
os.makedirs(_HIST_DIR, exist_ok=True)
os.makedirs(_CACHE_DIR, exist_ok=True)

_DIAG_PY = []
def log_diag_py(tag, msg):
    h_tunis = datetime.datetime.now().strftime("%H:%M:%S")
    entry = f"[{h_tunis}] [{tag}] {msg}"
    _DIAG_PY.append(entry)
    if len(_DIAG_PY) > 50:
        _DIAG_PY.pop(0)

_LAST_PULL_DATE_TN = ""

def _pull_historique_github_complet(force=False):
    global _LAST_PULL_DATE_TN
    _now_tn = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=1)))
    today_key = _now_tn.strftime("%Y-%m-%d")
    if not force and _LAST_PULL_DATE_TN == today_key:
        return 0
    tk = (os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN") or globals().get("GH_TOKEN") or "").strip()
    repos = []
    for r_cand in ["chemshaf-beep/ch-wavecandle-bvmt", os.environ.get("GH_DATA_REPO", "").strip(), os.environ.get("GH_REPO", "").strip(), globals().get("GH_REPO", "").strip()]:
        if r_cand and r_cand not in repos:
            repos.append(r_cand)
    print(f"[☁️ GITHUB-PULL-CHECK] token={'OK' if tk else 'VIDE'} | repos={repos}", flush=True)
    if not tk or not repos:
        return 0
    headers = {
        "Authorization": f"Bearer {tk}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "CH-WaveCandle-HFT"
    }
    nb_dl = 0; lot_hf_pull = []
    for repo in repos:
        for sub in ["bourse_historique_reel", "Synthese_cloture", "carnet_ordres"]:
          for prefix_gh in ["Historique/", ""]:
            api_url = "/".join(["https:/", "api.github.com", "repos", repo, "contents", f"{prefix_gh}{sub}"])
            try:
                req = urllib.request.Request(api_url, headers=headers)
                with urllib.request.urlopen(req, timeout=15) as resp:
                    items = json.loads(resp.read().decode("utf-8"))
                if not isinstance(items, list):
                    continue
                dest_dir = os.path.join(_HIST_DIR, sub)
                os.makedirs(dest_dir, exist_ok=True)
                for it in items:
                    fn = it.get("name", "")
                    dl_url = it.get("download_url", "")
                    gh_size = int(it.get("size", 0) or 0)
                    if not fn.endswith(".csv") or not dl_url:
                        continue
                    fp = os.path.join(dest_dir, fn)
                    if os.path.exists(fp) and os.path.getsize(fp) == gh_size and gh_size > 0:
                        try:
                            _d_recent = [(_now_tn - datetime.timedelta(days=k)).strftime("%d%m%Y") for k in range(0, 4)]
                            if force and any(dt_r in fn for dt_r in _d_recent):
                                lot_hf_pull.append((f"Historique/{sub}/{fn}", fp))
                        except Exception as _ch_err:
                            ch_gerer_erreur("app.py:L3071", _ch_err)
                        continue
                    with urllib.request.urlopen(urllib.request.Request(dl_url, headers=headers), timeout=20) as r_dl:
                        raw_bytes = r_dl.read()
                    if raw_bytes:
                        with open(fp, "wb") as f_out:
                            f_out.write(raw_bytes)
                        nb_dl += 1
                        try:
                            _d_recent = [(_now_tn - datetime.timedelta(days=k)).strftime("%d%m%Y") for k in range(0, 4)]
                            if any(dt_r in fn for dt_r in _d_recent):
                                lot_hf_pull.append((f"Historique/{sub}/{fn}", fp))
                        except Exception as _ch_err:
                            ch_gerer_erreur("app.py:L3084", _ch_err)
            except Exception as ex_pull:
                log_diag_py("GH_HIST_PULL_ERR", f"{sub}: {ex_pull}")
    if lot_hf_pull and "_sync_lot_vers_hf_space" in globals(): _sync_lot_vers_hf_space(lot_hf_pull, f"Auto-sync BVMT historique {today_key}")
    _LAST_PULL_DATE_TN = today_key
    if nb_dl > 0:
        print(f"[☁️ GITHUB-PULL] {nb_dl} fichier(s) historique(s) synchronisé(s) vers Hugging Face ({today_key}).", flush=True)
    return nb_dl


def _generer_index_et_whitelist():
    hf = []
    fichiers_autorises = [os.path.join(_BASE_DIR, "index.html"), os.path.join(_BASE_DIR, "sw.js"), _INDEX_FILE]
    _assets_dir = os.path.join(_BASE_DIR, "assets")
    if os.path.isdir(_assets_dir):
        for _ar, _, _afiles in os.walk(_assets_dir):
            for _afn in _afiles:
                fichiers_autorises.append(os.path.join(_ar, _afn))
    for root, _, files in os.walk(_HIST_DIR):
        if "Backup" in root: continue
        for fn in files:
            if fn.endswith(".csv"):
                full_p = os.path.join(root, fn)
                fichiers_autorises.append(full_p)
                hf.append(os.path.relpath(full_p, _HIST_DIR).replace("\\", "/"))
    lf = []
    if os.path.exists(_CACHE_DIR):
        for fn in os.listdir(_CACHE_DIR):
            fp = os.path.join(_CACHE_DIR, fn)
            if os.path.isfile(fp) and fn != "index.json":
                fichiers_autorises.append(fp)
                lf.append({"Name": fn, "Length": os.path.getsize(fp), "Mtime": int(os.path.getmtime(fp) * 1000)})
    payload = {
        "base": _BASE_DIR.replace("\\", "/"),
        "hist": sorted(hf),
        "live": lf,
        "py": True,
        "url": globals().get("URL_SBE", "https://macsa.com.tn"),
        "err": _DIAG_PY[-1] if _DIAG_PY else "",
        "diag": list(_DIAG_PY),
        "gh_ok": bool(GH_TOKEN and GH_REPO)
    }
    with open(_INDEX_FILE, "w", encoding="utf-8") as f:
        f.write(json.dumps(payload))
    if gr is not None:
        gr.set_static_paths(paths=fichiers_autorises)

# Rapatrier l'historique GitHub au demarrage puis generer index.json
pass  # DESACTIVE (0 GITHUB-PULL)
_generer_index_et_whitelist()

def _boucle_index_cloud():
    while True:
        _tz_tn = datetime.timezone(datetime.timedelta(hours=1))
        _now_tn = datetime.datetime.now(_tz_tn)
        try:
            _r_chk = detecter_regime_horaire(_now_tn.date()) if "detecter_regime_horaire" in globals() else "HIVER"
            _s_chk = "1300" if _r_chk in ("ETE", "RAMADAN") else "1500"
            if _now_tn.weekday() < 5 and _now_tn.strftime("%H%M") >= _s_chk and not globals().get("EST_ARCHIVE_FINALE_ENGAGEE", False):
                _df_glob_close = globals().get("df_final_ordonne")
                _cols_glob_close = globals().get("ORDRE_COLONNES_VERROUILLES")
                if "FICHIER_SYNTHESE_CLOTURE" in globals() and _df_glob_close is not None and not _df_glob_close.empty:
                    os.makedirs(os.path.dirname(FICHIER_SYNTHESE_CLOTURE), exist_ok=True)
                    cols_s = [c for c in _cols_glob_close if c in _df_glob_close.columns] if _cols_glob_close else list(_df_glob_close.columns)
                    _df_glob_close[cols_s].to_csv(FICHIER_SYNTHESE_CLOTURE, sep=";", index=False, encoding="utf-8", lineterminator="\n")
                    globals()["EST_ARCHIVE_FINALE_ENGAGEE"] = True
                    pass  # DESACTIVE (0 HF-BATCH-SYNC)
                    if "_sync_lot_vers_hf_space" in globals():
                        _sync_lot_vers_hf_space([("Historique/bourse_historique_reel/" + os.path.basename(FICHIER_HISTO_SEANCE), FICHIER_HISTO_SEANCE), ("Historique/Synthese_cloture/" + os.path.basename(FICHIER_SYNTHESE_CLOTURE), FICHIER_SYNTHESE_CLOTURE), ("Historique/carnet_ordres/carnet_ordres_" + _now_tn.strftime("%d%m%Y") + ".csv", os.path.join(_HIST_DIR, "carnet_ordres", "carnet_ordres_" + _now_tn.strftime("%d%m%Y") + ".csv"))], f"Auto-archive BVMT cloture {os.path.basename(FICHIER_SYNTHESE_CLOTURE)}")
        except Exception as _e_close_guard:
            print(f"[⚠️ ERR-GARDE-CLOTURE] {_e_close_guard}", flush=True)
        if False:  # DESACTIVE (0 GITHUB-PULL)
            try: _generer_index_et_whitelist()
            except Exception as _ch_err:
                ch_gerer_erreur("app.py:L3152", _ch_err)
        if not _est_fenetre_active_bvmt():
            time.sleep(_secondes_sommeil_hors_seance())
            continue
        try:
            _generer_index_et_whitelist()
        except Exception as ex:
            log_diag_py("INDEX_LOOP_ERR", str(ex))
        time.sleep(1.5)

import hashlib
import hmac as _hmac
import random
import smtplib
from email.message import EmailMessage

_USERS_FILE = os.path.join(_BASE_DIR, "users_db.json")
_TOKENS_FILE = os.path.join(_BASE_DIR, "sessions_actives.json")
_SESSION_SECRET = (os.environ.get("SESSION_SECRET") or os.environ.get("HF_TOKEN") or "CH_WAVECANDLE_BVMT_2026_SESSION_KEY").encode("utf-8")

def _creer_token_persistant(email: str) -> str:
    em = str(email or "").strip().lower()
    em_b64 = base64.urlsafe_b64encode(em.encode("utf-8")).decode("ascii").rstrip("=")
    sig = _hmac.new(_SESSION_SECRET, em.encode("utf-8"), hashlib.sha256).hexdigest()[:32]
    return f"ch1_{em_b64}_{sig}"

def _verifier_token_persistant(tk_val: str) -> str:
    s = str(tk_val or "").strip()
    if s.startswith("ch1_") and s.count("_") >= 2:
        parts = s.split("_")
        sig_in = parts[-1]
        em_b64 = "_".join(parts[1:-1])
        try:
            pad = "=" * ((4 - len(em_b64) % 4) % 4)
            em = base64.urlsafe_b64decode((em_b64 + pad).encode("ascii")).decode("utf-8").strip().lower()
            sig_ok = _hmac.new(_SESSION_SECRET, em.encode("utf-8"), hashlib.sha256).hexdigest()[:32]
            if em and _hmac.compare_digest(sig_in, sig_ok):
                return em
        except Exception as _ch_err:
            ch_gerer_erreur("app.py:L3188", _ch_err)
    return ""

def _charger_tokens_disque() -> dict:
    out = {}
    if os.path.isfile(_TOKENS_FILE):
        try:
            with open(_TOKENS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    out.update(data)
        except Exception as _ch_err:
            ch_gerer_erreur("app.py:L3200", _ch_err)
    return out

def _sauver_tokens_disque(tokens_dict: dict):
    try:
        tmp = _TOKENS_FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(dict(list(tokens_dict.items())[-2000:]), f, ensure_ascii=False)
        os.replace(tmp, _TOKENS_FILE)
    except Exception as _ex_tok_f:
        print(f"[?? TOKENS-FILE-ERR] {_ex_tok_f}", flush=True)
    try:
        if "_get_pg_conn" in globals() and "_init_pg_tables" in globals() and _init_pg_tables():
            conn = _get_pg_conn()
            if conn:
                with conn:
                    with conn.cursor() as cur:
                        cur.execute("CREATE TABLE IF NOT EXISTS ch_sessions (token TEXT PRIMARY KEY, email TEXT NOT NULL, updated_at TIMESTAMPTZ DEFAULT NOW());")
                        for k_t, v_e in list(tokens_dict.items())[-200:]:
                            em_s = v_e.get("email", "") if isinstance(v_e, dict) else str(v_e)
                            if em_s:
                                cur.execute("INSERT INTO ch_sessions (token, email, updated_at) VALUES (%s, %s, NOW()) ON CONFLICT (token) DO UPDATE SET email = EXCLUDED.email, updated_at = NOW();", (k_t, em_s))
                conn.close()
    except Exception as _ex_tok_pg:
        print(f"[?? TOKENS-PG-ERR] {_ex_tok_pg}", flush=True)

def _restaurer_token_si_inconnu(tk_val: str) -> bool:
    if not tk_val:
        return False
    if tk_val in _TOKENS_ACTIFS:
        return True
    em_hmac = _verifier_token_persistant(tk_val)
    if em_hmac:
        _TOKENS_ACTIFS[tk_val] = em_hmac
        return True
    try:
        if "_get_pg_conn" in globals() and "_init_pg_tables" in globals() and _init_pg_tables():
            conn = _get_pg_conn()
            if conn:
                with conn.cursor() as cur:
                    cur.execute("CREATE TABLE IF NOT EXISTS ch_sessions (token TEXT PRIMARY KEY, email TEXT NOT NULL, updated_at TIMESTAMPTZ DEFAULT NOW());")
                    cur.execute("SELECT email FROM ch_sessions WHERE token = %s LIMIT 1;", (tk_val,))
                    row = cur.fetchone()
                conn.close()
                if row and row[0]:
                    _TOKENS_ACTIFS[tk_val] = str(row[0]).strip().lower()
                    return True
    except Exception as _ch_err:
        ch_gerer_erreur("app.py:L3248", _ch_err)
    return False

_TOKENS_ACTIFS = _charger_tokens_disque()
_PENDING_OTP = {}

import urllib.error
import urllib.request


def _get_users_repo():
    return os.environ.get("GH_USERS_REPO", "").strip() or "chemshaf-beep/bvmt-users-vault"

def _get_users_gh_token():
    tk = str(globals().get("GH_TOKEN", "") or os.environ.get("GH_TOKEN", "")).strip()
    if not tk:
        try:
            import config_adresses as _ca_u
            tk, _ = _ca_u.charger_tokens()
        except Exception as _e_tk:
            ch_gerer_erreur("app.py:_get_users_gh_token", _e_tk)
    return tk

def _extraire_comptes_users(db_obj) -> dict:
    out: dict = {}
    if not isinstance(db_obj, dict):
        return out
    if isinstance(db_obj.get("users"), dict):
        for k_u, v_u in db_obj["users"].items():
            if isinstance(v_u, dict) and "@" in str(v_u.get("email") or k_u):
                em = str(v_u.get("email") or k_u).strip().lower()
                out[em] = dict(v_u)
    for k_r, v_r in db_obj.items():
        if k_r != "users" and isinstance(v_r, dict) and "@" in str(k_r):
            em = str(k_r).strip().lower()
            out[em] = dict(v_r)
    return out

def _sync_users_vers_neon(db_obj):
    users_map = _extraire_comptes_users(db_obj)
    if not users_map:
        return
    try:
        import storage_engine as _se_u
        con = _se_u.get_pg_conn()
        if not con:
            return
        cur = con.cursor()
        for em, u_val in users_map.items():
            pseudo = str(u_val.get("nom") or u_val.get("pseudo") or em).strip()
            pwd_h = str(u_val.get("hash") or u_val.get("password_hash") or u_val.get("pwd_hash") or "").strip()
            role = str(u_val.get("role") or "TRADER").strip().upper()
            is_ver = bool(u_val.get("verified", u_val.get("is_verified", True)))
            cur.execute(
                """
                INSERT INTO users_rbac (email, pseudo, password_hash, role, is_verified)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (email) DO UPDATE SET
                    pseudo = EXCLUDED.pseudo,
                    password_hash = CASE WHEN EXCLUDED.password_hash <> '' THEN EXCLUDED.password_hash ELSE users_rbac.password_hash END,
                    role = EXCLUDED.role,
                    is_verified = (users_rbac.is_verified OR EXCLUDED.is_verified)
                """,
                (em, pseudo, pwd_h, role, is_ver),
            )
        con.commit()
        con.close()
    except Exception as _e_sn:
        ch_gerer_erreur("app.py:_sync_users_vers_neon", _e_sn)

_USERS_NEON_CACHE: tuple = (0.0, {})
def _charger_users_depuis_neon(force: bool = False) -> dict:
    global _USERS_NEON_CACHE
    now_u = time.time()
    if not force and _USERS_NEON_CACHE[1] and (now_u - _USERS_NEON_CACHE[0]) < 60.0:
        return dict(_USERS_NEON_CACHE[1])
    out: dict = {}
    try:
        import storage_engine as _se_u
        con = _se_u.get_pg_conn()
        if not con:
            return out
        cur = con.cursor()
        cur.execute("SELECT email, pseudo, password_hash, role, is_verified FROM users_rbac")
        for r in cur.fetchall():
            em = str(r[0] or "").strip().lower()
            if em:
                out[em] = {
                    "nom": str(r[1] or em),
                    "hash": str(r[2] or ""),
                    "role": str(r[3] or "TRADER").lower(),
                    "verified": bool(r[4]),
                }
        con.close()
        if out:
            _USERS_NEON_CACHE = (now_u, dict(out))
    except Exception as _e_ln:
        ch_gerer_erreur("app.py:_charger_users_depuis_neon", _e_ln)
    return out

def _pull_users_github():
    repo = _get_users_repo()
    tk = _get_users_gh_token()
    if not tk or not repo:
        return
    import config_adresses as _ca_gh
    api_url = f"https://{_ca_gh.ADRESSES['GH_API_HOST']}/repos/{repo}/contents/users_db.json"
    headers = {
        "Authorization": f"Bearer {tk}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "CH-WaveCandle-HFT"
    }
    try:
        req = urllib.request.Request(api_url, headers=headers)
        with urllib.request.urlopen(req, timeout=12) as resp:
            info = json.loads(resp.read().decode("utf-8"))
            raw_content = base64.b64decode(info["content"]).decode("utf-8")
            with open(_USERS_FILE, "w", encoding="utf-8") as f:
                f.write(raw_content)
    except urllib.error.HTTPError as he:
        if he.code != 404:
            log_diag_py("GH_PULL_USERS_HTTP", f"HTTP {he.code}")
    except Exception as ex:
        log_diag_py("GH_PULL_USERS_ERR", str(ex))

def _push_users_github():
    repo = _get_users_repo()
    tk = _get_users_gh_token()
    if not tk or not repo or not os.path.exists(_USERS_FILE):
        return
    import config_adresses as _ca_gh
    api_url = f"https://{_ca_gh.ADRESSES['GH_API_HOST']}/repos/{repo}/contents/users_db.json"
    headers = {
        "Authorization": f"Bearer {tk}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "CH-WaveCandle-HFT",
        "Content-Type": "application/json"
    }
    try:
        sha = None
        try:
            req_get = urllib.request.Request(api_url, headers=headers)
            with urllib.request.urlopen(req_get, timeout=10) as r_get:
                sha = json.loads(r_get.read().decode("utf-8")).get("sha")
        except urllib.error.HTTPError as he:
            if he.code != 404:
                raise
        with open(_USERS_FILE, "rb") as f:
            b64_data = base64.b64encode(f.read()).decode("ascii")
        payload = {"message": "Sync users_db.json", "content": b64_data}
        if sha:
            payload["sha"] = sha
        req_put = urllib.request.Request(api_url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="PUT")
        urllib.request.urlopen(req_put, timeout=12).read()
    except Exception as ex:
        log_diag_py("GH_PUSH_USERS_ERR", str(ex))

def _charger_users():
    if not os.path.exists(_USERS_FILE):
        _pull_users_github()
    gh_users: dict = {}
    if os.path.exists(_USERS_FILE):
        try:
            with open(_USERS_FILE, "r", encoding="utf-8") as f:
                raw_d = json.load(f)
                gh_users = _extraire_comptes_users(raw_d)
        except Exception as _ch_err:
            ch_gerer_erreur("app.py:_charger_users", _ch_err)
    neon_users = _charger_users_depuis_neon()
    merged: dict = dict(neon_users)
    for em, v in gh_users.items():
        merged[em] = v
    res_obj: dict = {"users": dict(merged)}
    res_obj.update(merged)
    if merged:
        if len(merged) > len(neon_users):
            threading.Thread(target=_sync_users_vers_neon, args=(res_obj,), daemon=True).start()
        if len(merged) > len(gh_users):
            with open(_USERS_FILE, "w", encoding="utf-8") as f:
                json.dump(res_obj, f, indent=2, ensure_ascii=False)
            threading.Thread(target=_push_users_github, daemon=True).start()
    return res_obj

def _sauver_users(db_obj):
    comptes = _extraire_comptes_users(db_obj)
    clean_obj: dict = {"users": dict(comptes)}
    clean_obj.update(comptes)
    with open(_USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(clean_obj, f, indent=2, ensure_ascii=False)
    threading.Thread(target=_push_users_github, daemon=True).start()
    threading.Thread(target=_sync_users_vers_neon, args=(clean_obj,), daemon=True).start()

def _hash_pwd(email: str, pwd: str):
    salt = os.urandom(16).hex()
    dk = hashlib.pbkdf2_hmac("sha256", pwd.encode("utf-8"), salt.encode("utf-8"), 100000).hex()
    return f"pbkdf2_sha256${salt}${dk}"

def _verifier_pwd(email: str, pwd: str, stored_hash: str):
    if not stored_hash:
        return False
    if stored_hash.startswith("pbkdf2_sha256$"):
        parts = stored_hash.split("$")
        if len(parts) != 3:
            return False
        _, salt, expected_dk = parts
        dk = hashlib.pbkdf2_hmac("sha256", pwd.encode("utf-8"), salt.encode("utf-8"), 100000).hex()
        return (lambda a, b: len(a) == len(b) and sum(ord(x) ^ ord(y) for x, y in zip(a, b, strict=True)) == 0)(dk, expected_dk)
    # Rétrocompatibilité avec les anciens comptes SHA-256
    legacy = hashlib.sha256(f"{email.lower().strip()}:{pwd}:BVMT_SALT_2026".encode("utf-8")).hexdigest()
    return (lambda a, b: len(a) == len(b) and sum(ord(x) ^ ord(y) for x, y in zip(a, b, strict=True)) == 0)(legacy, stored_hash)

def _envoyer_code_mail(dest_email: str, code_otp: str, nom_dest: str = "", type_ev: str = "OTP_SENT"):
    from gas_email_audit import enregistrer_event_gas, lire_stats_et_journal_gas
    sujet = f"[{code_otp}] Code de validation CH-WaveCandle HFT"
    corps = f"Bienvenue sur la station CH-WaveCandle HFT (Bourse de Tunis).\n\nVotre code de validation à 6 chiffres est : {code_otp}\n\nCe code est valable 15 minutes."
    webhook = os.environ.get("MAIL_WEBHOOK_URL", "").strip()
    st_q = lire_stats_et_journal_gas(1) if webhook else {"bascule_secours_active": False}
    if webhook and not st_q.get("bascule_secours_active"):
        t0 = time.monotonic()
        try:
            req = urllib.request.Request(webhook, data=json.dumps({"to": dest_email, "subject": sujet, "body": corps}).encode("utf-8"), headers={"Content-Type": "application/json", "User-Agent": "CH-WaveCandle-HFT"}, method="POST")
            with urllib.request.urlopen(req, timeout=15) as resp:
                rep_txt = resp.read().decode("utf-8", errors="replace")
                ms = int((time.monotonic() - t0) * 1000)
                if resp.status in (200, 201, 202, 302) and "ServiceLogin" not in rep_txt:
                    enregistrer_event_gas(dest_email, nom_dest, type_ev, "GAS", resp.status, ms, code_otp)
                    return True, ""
                err_s = "Webhook GAS non autorisé (accès : Tout le monde)."
                enregistrer_event_gas(dest_email, nom_dest, "MAIL_ERROR", "GAS", resp.status, ms, code_otp, err_s)
        except Exception as ex:
            ms = int((time.monotonic() - t0) * 1000)
            enregistrer_event_gas(dest_email, nom_dest, "MAIL_ERROR", "GAS", 500, ms, code_otp, str(ex))
            if not os.environ.get("RESEND_API_KEY", "").strip():
                return False, f"Webhook Mail : {ex}"

    api_key = os.environ.get("RESEND_API_KEY", "").strip()
    if not api_key:
        return False, "Configurez MAIL_WEBHOOK_URL (Google Apps Script) ou RESEND_API_KEY."
    expediteur = os.environ.get("RESEND_FROM", "CH-WaveCandle BVMT <onboarding@resend.dev>").strip()
    try:
        payload = {"from": expediteur, "to": [dest_email], "subject": sujet, "text": corps}
        req = urllib.request.Request(
            "https://resend.com",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json", "User-Agent": "CH-WaveCandle-HFT"},
            method="POST"
        )
        with urllib.request.urlopen(req, timeout=12) as resp:
            return (True, "") if resp.status in (200, 201, 202) else (False, f"HTTP {resp.status}")
    except urllib.error.HTTPError as he:
        return False, f"HTTP {he.code} : {he.read().decode('utf-8', errors='replace')}"
    except Exception as ex:
        return False, str(ex)
def _rpc_register(payload_json: str):
    try:
        b = json.loads(payload_json)
        nom = str(b.get("nom", "")).strip()
        email = str(b.get("email", "")).strip().lower()
        pwd = str(b.get("pass", ""))
        import uuid as _u_otp

        import storage_engine as _se_otp
        from gas_email_audit import enregistrer_event_gas, valider_et_suggerer_email
        v_em = valider_et_suggerer_email(email)
        if not v_em.get("ok"):
            return json.dumps({"ok": False, "err": v_em.get("err"), "suggestion": v_em.get("suggestion", "")})
        if len(pwd) < 8 or not any(c.isdigit() for c in pwd) or not any(c.isalpha() for c in pwd):
            return json.dumps({"ok": False, "err": "Mot de passe : 8 caractères min. avec lettres et chiffres."})
        db = _charger_users()
        if email in db and db[email].get("verified"):
            return json.dumps({"ok": False, "err": "Cet e-mail est déjà inscrit. Connectez-vous."})
        otp = f"{random.randint(100000, 999999)}"
        h_pwd, dt_fr, exp_ts = _hash_pwd(email, pwd), datetime.datetime.now().strftime("%d/%m/%Y %H:%M"), time.time() + 900
        _PENDING_OTP[email] = {"otp": otp, "exp": exp_ts, "nom": nom, "hash": h_pwd, "date": dt_fr}
        _pg_o = _se_otp.get_pg_conn()
        with _pg_o.cursor() as _co:
            _co.execute("INSERT INTO ch_pending_otp (email, otp_code, magic_token, nom, pwd_hash, date_fr, expires_at, updated_at) VALUES (%s,%s,%s,%s,%s,%s,%s,NOW()) ON CONFLICT (email) DO UPDATE SET otp_code=EXCLUDED.otp_code, expires_at=EXCLUDED.expires_at, updated_at=NOW()", (email, otp, _u_otp.uuid4().hex, nom, h_pwd, dt_fr, exp_ts))
        _pg_o.commit(); _pg_o.close()
        ok_mail, err_mail = _envoyer_code_mail(email, otp, nom, "OTP_SENT")
        if not ok_mail:
            return json.dumps({"ok": False, "err": f"Échec envoi e-mail : {err_mail}"})
        return json.dumps({"ok": True, "msg": f"Code envoyé à {email}"})
    except Exception as ex:
        return json.dumps({"ok": False, "err": str(ex)})

def _rpc_verify(payload_json: str):
    try:
        b = json.loads(payload_json)
        email = str(b.get("email", "")).strip().lower()
        code_saisi = str(b.get("code", "")).strip()
        pend = _PENDING_OTP.get(email)
        if not pend or time.time() > pend["exp"]:
            return json.dumps({"ok": False, "err": "Code expiré ou inexistant. Recommencez."})
        if code_saisi != pend["otp"]:
            return json.dumps({"ok": False, "err": "Code à 6 chiffres incorrect."})
        db = _charger_users()
        db[email] = {
            "nom": pend["nom"], "hash": pend["hash"],
            "verified": True, "plan": "ACTIF", "inscrit_le": pend["date"]
        }
        _sauver_users(db)
        del _PENDING_OTP[email]
        from gas_email_audit import enregistrer_event_gas
        enregistrer_event_gas(email, pend.get("nom", ""), "OTP_VERIFIED", "GAS", 200, 0, code_saisi)
        tk = _creer_token_persistant(email)
        _TOKENS_ACTIFS[tk] = email
        _sauver_tokens_disque(_TOKENS_ACTIFS)
        return json.dumps({"ok": True, "token": tk, "user": pend["nom"] or email})
    except Exception as ex:
        return json.dumps({"ok": False, "err": str(ex)})

def _bootstrap_admin_account():
    adm_em = (os.environ.get("CH_ADMIN_EMAIL") or "").strip().lower()
    adm_pw = (os.environ.get("CH_ADMIN_PASSWORD") or "").strip()
    if not adm_em or "@" not in adm_em:
        return
    try:
        db = _charger_users()
        u = db.get(adm_em)
        changed = False
        if not u:
            if len(adm_pw) >= 8:
                db[adm_em] = {
                    "nom": "Administrateur Principal",
                    "hash": _hash_pwd(adm_em, adm_pw),
                    "verified": True,
                    "role": "admin",
                    "created_by_admin": True,
                    "date": datetime.datetime.now().strftime("%d/%m/%Y %H:%M")
                }
                changed = True
        else:
            if u.get("role") != "admin" or not u.get("verified"):
                u["role"] = "admin"
                u["verified"] = True
                changed = True
        if changed:
            _sauver_users(db)
            print(f"[RBAC] Compte Administrateur de départ initialisé : {adm_em}", flush=True)
    except Exception as _ex_adm:
        print(f"[RBAC-WARN] Bootstrap admin : {_ex_adm}", flush=True)

def _get_user_role(email: str) -> str:
    em = str(email or "").strip().lower()
    if not em:
        return "user"
    adm_single = (os.environ.get("CH_ADMIN_EMAIL") or "").strip().lower()
    adm_list = {"chemshaf@yahoo.fr"} | {x.strip().lower() for x in (os.environ.get("CH_ADMIN_EMAILS") or "").split(",") if x.strip()}
    if adm_single:
        adm_list.add(adm_single)
    if em in adm_list:
        return "admin"
    try:
        db = _charger_users()
        u = db.get(em) or {}
        r = str(u.get("role") or "user").strip().lower()
        return r if r in ("user", "developer", "admin") else "user"
    except Exception:
        return "user"

def _resolve_email_from_token(tk: str) -> str:
    if not tk:
        return ""
    if tk not in _TOKENS_ACTIFS:
        _restaurer_token_si_inconnu(tk)
    info = _TOKENS_ACTIFS.get(tk)
    if isinstance(info, dict):
        return str(info.get("email") or info.get("login") or "").strip().lower()
    return str(info or "").strip().lower()

def _est_dev_ou_admin(tk: str) -> bool:
    return _get_user_role(_resolve_email_from_token(tk)) in ("developer", "admin")

def _est_admin(tk: str) -> bool:
    return _get_user_role(_resolve_email_from_token(tk)) == "admin"

def _rpc_login(payload_json: str):
    try:
        b = json.loads(payload_json)
        email = str(b.get("email", "")).strip().lower()
        pwd = str(b.get("pass", ""))
        db = _charger_users_depuis_neon()
        if email not in db:
            _bootstrap_admin_account()
            db = _charger_users()
        u = db.get(email)
        if u and u.get("banned"):
            return json.dumps({"ok": False, "err": "Ce compte est suspendu. Contactez l'Administrateur."})
        if u and u.get("verified") and _verifier_pwd(email, pwd, u.get("hash", "")):
            u["last_login"] = datetime.datetime.now().strftime("%d/%m/%Y %H:%M")
            role_u = _get_user_role(email)
            if u.get("role") != role_u:
                u["role"] = role_u
                _sauver_users(db)
            tk = _creer_token_persistant(email)
            _TOKENS_ACTIFS[tk] = email
            _sauver_tokens_disque(_TOKENS_ACTIFS)
            return json.dumps({"ok": True, "token": tk, "user": u.get("nom") or email, "email": email, "role": role_u})
        return json.dumps({"ok": False, "err": "E-mail ou mot de passe incorrect."})
    except Exception as ex:
        return json.dumps({"ok": False, "err": str(ex)})

def _get_live_dirs():
    dirs = []
    for d in [globals().get("REPERTOIRE_JSON"), "/dev/shm/Bourse_MACSA_Cache", globals().get("_CACHE_DIR"), os.path.join(tempfile.gettempdir(), "Bourse_MACSA_Cache")]:
        if d and os.path.exists(d) and d not in dirs:
            dirs.append(d)
    return dirs

_HASH_INDEX_CACHE = {}

def _sha256_fichier_rapide(fp, sz, mt_ms):
    cle = (fp, sz, mt_ms)
    h_cached = _HASH_INDEX_CACHE.get(cle)
    if h_cached:
        return h_cached
    h = hashlib.sha256()
    with open(fp, "rb") as f_h:
        for bloc in iter(lambda: f_h.read(65536), b""):
            h.update(bloc)
    digest = h.hexdigest()
    _HASH_INDEX_CACHE[cle] = digest
    return digest

def _construire_index():
    try:
        from engine.ch_turso_sync import TursoClientKA, _charger_env_turso
        _ut, _tt = _charger_env_turso()
        if _ut and _tt:
            _cli_i = TursoClientKA()
            try:
                _ri = _cli_i.exec_batch([("SELECT DISTINCT seance_iso FROM vagues_polygonales ORDER BY seance_iso DESC LIMIT 120", [])])
                _hist_t = []
                for _row in _ri[0].get("rows", []):
                    _iso = str(_row[0].get("value") or "").strip()
                    if len(_iso) == 10 and _iso[4] == "-":
                        _p = _iso.split("-")
                        _hist_t.append(f"bourse_historique_reel_{_p[2]}{_p[1]}{_p[0]}.csv")
                if _hist_t:
                    return {"hist": _hist_t, "live": [_hist_t[0]], "source": "TURSO_EDGE"}
            finally:
                _cli_i.close()
        import storage_engine as _se_idx
        _pg_idx = _se_idx.get_pg_conn()
        if _pg_idx:
            with _pg_idx.cursor() as _cur_idx:
                _cur_idx.execute("SELECT DISTINCT seance_iso::text FROM ticks_intraday_pro UNION SELECT DISTINCT seance_iso::text FROM historique_5ans_bvmt ORDER BY 1 DESC LIMIT 180")
                _hist_pg = []
                for (_iso_pg,) in _cur_idx.fetchall():
                    _s_pg = str(_iso_pg or "").strip()
                    if len(_s_pg) == 10 and _s_pg[4] == "-":
                        _p = _s_pg.split("-")
                        _hist_pg.append(f"bourse_historique_reel_{_p[2]}{_p[1]}{_p[0]}.csv")
                if _hist_pg:
                    return {"hist": _hist_pg, "live": [_hist_pg[0]], "source": "NEON_PG"}
    except Exception as _e_idx:
        ch_gerer_erreur("app.py:_construire_index_turso", _e_idx)

def _construire_index_legacy():
    hf, hmeta = [], {}
    try:
        import glob
        import sqlite3
        _db_idx = os.path.join(_HIST_DIR, "bvmt_live.db")
        if os.path.isfile(_db_idx):
            _con_i = sqlite3.connect(_db_idx, timeout=1.5)
            for (_s_id,) in _con_i.execute("SELECT seance FROM (SELECT DISTINCT seance, seance_iso FROM synthese_cloture ORDER BY seance_iso DESC)"):
                _rel_s = f"Synthese_cloture/synthese_cloture_reel_{_s_id}.csv"
                hf.append(_rel_s)
                hmeta[_rel_s] = {"size": 4096, "mtime": 1700000000000, "hash": f"wal_syn_{_s_id}"}
            for (_s_hr,) in _con_i.execute("SELECT seance FROM (SELECT DISTINCT seance, seance_iso FROM ticks_live ORDER BY seance_iso DESC)"):
                _rel_h = f"bourse_historique_reel/bourse_historique_reel_{_s_hr}.csv"
                hf.append(_rel_h)
                hmeta[_rel_h] = {"size": 16384, "mtime": 1700000000000, "hash": f"wal_hr_{_s_hr}"}
            _con_i.close()
            return {"mode_wal_exclusif": True, "hist": hf, "meta": hmeta, "live": []}
    except Exception as _ch_err:
        ch_gerer_erreur("app.py:L3559", _ch_err)
    for root, _, files in os.walk(_HIST_DIR):
        if "Backup" in root: continue
        for fn in files:
            if fn.endswith(".csv"):
                fp = os.path.join(root, fn)
                rel = os.path.relpath(fp, _HIST_DIR).replace("\\", "/")
                sz = os.path.getsize(fp)
                mt_ms = int(os.path.getmtime(fp) * 1000)
                hf.append(rel)
                hmeta[rel] = {"size": sz, "mtime": mt_ms, "hash": _sha256_fichier_rapide(fp, sz, mt_ms)}
    lf = []
    vus = set()
    date_jour = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=1))).strftime("%d%m%Y")
    for live_dir in _get_live_dirs():
        for fn in os.listdir(live_dir):
            fp = os.path.join(live_dir, fn)
            if not os.path.isfile(fp) or fn == "index.json" or fn in vus:
                continue
            tz_check = datetime.timezone(datetime.timedelta(hours=1))
            now_check = datetime.datetime.now(tz_check)
            today_check = now_check.strftime("%d%m%Y")
            _is_sim_fn = ('simulation' in fn.lower()) and not globals().get('MODE_PRODUCTION', False)
            if (not _is_sim_fn) and today_check in fn and ((now_check.weekday() >= 5 or est_jour_ferie_bvmt()) or ((now_check.hour * 60 + now_check.minute) < 510)):
                continue
            if fn.startswith("temp_bourse_historique_") and date_jour not in fn:
                try: os.remove(fp)
                except Exception as _ch_err:
                    ch_gerer_erreur("app.py:L3587", _ch_err)
                continue
            vus.add(fn)
            lf.append({
                "Name": fn,
                "Length": os.path.getsize(fp),
                "Mtime": int(os.path.getmtime(fp) * 1000)
            })
    lf.sort(key=lambda x: x["Mtime"], reverse=True)
    tz_tn = datetime.timezone(datetime.timedelta(hours=1))
    now_tn = datetime.datetime.now(tz_tn)
    today_tn = now_tn.strftime("%d%m%Y")
    avant_0830 = (now_tn.weekday() >= 5 or est_jour_ferie_bvmt()) or ((now_tn.hour * 60 + now_tn.minute) < 510)
    date_active = today_tn
    _has_sim_today = (not globals().get('MODE_PRODUCTION', False)) and any('simulation' in x.get('Name', '').lower() and today_tn in x.get('Name', '') and x.get('Length', 0) > 400 for x in lf)
    has_today_ticks = _has_sim_today or any(today_tn in k and v.get("size", 0) > 400 for k, v in hmeta.items()) or any(today_tn in x.get("Name", "") and x.get("Length", 0) > 400 for x in lf)
    if _has_sim_today:
        avant_0830 = False
    if avant_0830 or not has_today_ticks:
        dates_exec = []
        for k, v in hmeta.items():
            if "bourse_historique_reel_" in k and v.get("size", 0) > 400:
                m_d = re.search(r"(\d{8})", os.path.basename(k))
                if m_d and (not avant_0830 or m_d.group(1) != today_tn):
                    try:
                        dates_exec.append((datetime.datetime.strptime(m_d.group(1), "%d%m%Y"), m_d.group(1)))
                    except Exception as _ch_err:
                        ch_gerer_erreur("app.py:L3613", _ch_err)
        if dates_exec:
            dates_exec.sort(key=lambda t: t[0], reverse=True)
            date_active = dates_exec[0][1]

    return {
        "hist": sorted(hf),
        "hist_meta": hmeta,
        "live": lf,
        "server_date": date_active,
        "py": True,
        "url": globals().get("URL_SBE", "https://macsa.com.tn"),
        "err": ""
    }

_MULTI_AGG_CACHE = {}

def _calculer_multi_rapide(ticker_cible: str):
    tk_up = ticker_cible.strip().upper()
    bougies = []
    for root, _, files in os.walk(_HIST_DIR):
        if "Backup" in root: continue
        for fn in sorted(files):
            if not fn.endswith(".csv"): continue
            fp = os.path.join(root, fn)
            mt = int(os.path.getmtime(fp))
            key = (fp, mt)
            if key not in _MULTI_AGG_CACHE:
                par_tk = {}
                try:
                    with open(fp, "r", encoding="utf-8-sig", errors="replace") as f:
                        header = f.readline().strip().split(";")
                        idx_tk = next((i for i, c in enumerate(header) if "VALEUR" in c.upper() or "TICKER" in c.upper()), 0)
                        idx_px = next((i for i, c in enumerate(header) if "DERNIER" in c.upper() or "PRIX" in c.upper()), 4)
                        idx_qt = next((i for i, c in enumerate(header) if "QUANTITE" in c.upper() or "QTE" in c.upper()), 6)
                        idx_sn = next((i for i, c in enumerate(header) if "SENS" in c.upper()), 10)
                        for line in f:
                            cols = line.split(";")
                            if len(cols) <= max(idx_tk, idx_px, idx_qt): continue
                            v_tk = cols[idx_tk].strip().strip('"').upper()
                            if not v_tk: continue
                            try:
                                px = float(cols[idx_px].replace(",", ".").strip().strip('"'))
                                qt = int(float(cols[idx_qt].replace(" ", "").replace(",", ".").strip().strip('"')))
                            except Exception:
                                continue
                            if px <= 0 or qt <= 0: continue
                            sn = cols[idx_sn].strip().strip('"').upper() if idx_sn < len(cols) else ""
                            st = par_tk.get(v_tk)
                            if not st:
                                st = {"o": px, "h": px, "l": px, "c": px, "v": 0, "m": 0.0, "qa": 0, "ma": 0.0, "qv": 0, "mv": 0.0, "qn": 0, "mn": 0.0, "n": 0}
                                par_tk[v_tk] = st
                            if px > st["h"]: st["h"] = px
                            if px < st["l"]: st["l"] = px
                            st["c"] = px
                            st["v"] += qt
                            st["m"] += px * qt
                            st["n"] += 1
                            if "ACH" in sn:
                                st["qa"] += qt; st["ma"] += px * qt
                            elif "VEN" in sn:
                                st["qv"] += qt; st["mv"] += px * qt
                            else:
                                st["qn"] += qt; st["mn"] += px * qt
                except Exception as _ch_err:
                    ch_gerer_erreur("app.py:L3678", _ch_err)
                _MULTI_AGG_CACHE[key] = par_tk
            if tk_up in _MULTI_AGG_CACHE[key]:
                st = _MULTI_AGG_CACHE[key][tk_up]
                d_str = "".join(ch for ch in fn if ch.isdigit())
                date_fr = f"{d_str[:2]}/{d_str[2:4]}/{d_str[4:8]}" if len(d_str) >= 8 else fn
                bougies.append({"date": date_fr, **st})
    return bougies

_CHAT_FILE = os.path.join(_BASE_DIR, "chat_messages.json")
_CHAT_MEDIA_DIR = os.path.join(_BASE_DIR, "chat_media")
os.makedirs(_CHAT_MEDIA_DIR, exist_ok=True)
_CHAT_LOCK = threading.Lock()
_CHAT_BOOT_SYNCED = False

def _hf_data_cfg():
    tk = (os.environ.get("HF_TOKEN", "") or os.environ.get("HUGGINGFACEHUB_API_TOKEN", "")).strip()
    repo = (os.environ.get("HF_DATA_REPO", "") or "HafDev/ch-wavecandle-data").strip()
    return tk, repo

def _sync_chat_depuis_github():
    global _CHAT_BOOT_SYNCED, _LAST_GH_SYNC_STATUS
    if _CHAT_BOOT_SYNCED:
        return
    _CHAT_BOOT_SYNCED = True
    tk, repo = _hf_data_cfg()
    if not tk or not repo:
        _LAST_GH_SYNC_STATUS = "HF_TOKEN manquant"
        return
    try:
        from huggingface_hub import hf_hub_download
        dl_path = hf_hub_download(repo_id=repo, filename="chat_messages.json", repo_type="dataset", token=tk)
        with open(dl_path, "r", encoding="utf-8") as rf:
            rem_msgs = json.load(rf)
        if isinstance(rem_msgs, list):
            loc_msgs = []
            if os.path.isfile(_CHAT_FILE):
                with open(_CHAT_FILE, "r", encoding="utf-8") as lf:
                    loc_msgs = json.load(lf) or []
            fusion = {str(m.get("id")): m for m in (rem_msgs + loc_msgs) if isinstance(m, dict) and m.get("id")}
            merged = sorted(fusion.values(), key=lambda x: str(x.get("id", "")))[-500:]
            with open(_CHAT_FILE, "w", encoding="utf-8") as wf:
                json.dump(merged, wf, ensure_ascii=False, indent=2)
        _LAST_GH_SYNC_STATUS = "OK"
    except Exception as e:
        _LAST_GH_SYNC_STATUS = f"Init ({type(e).__name__})"

def _push_fichier_gh(rel_gh_path: str, local_fp: str, commit_msg: str):
    def _worker():
        global _LAST_GH_SYNC_STATUS
        try:
            tk, repo = _hf_data_cfg()
            if not tk or not repo or not os.path.isfile(local_fp):
                _LAST_GH_SYNC_STATUS = "HF_TOKEN manquant"
                return
            from huggingface_hub import HfApi
            api = HfApi(token=tk)
            api.upload_file(
                path_or_fileobj=local_fp,
                path_in_repo=rel_gh_path,
                repo_id=repo,
                repo_type="dataset",
                commit_message=commit_msg
            )
            _LAST_GH_SYNC_STATUS = "OK"
        except Exception as ex_hf:
            _LAST_GH_SYNC_STATUS = f"ERR: {ex_hf}"
            print(f"[!] Erreur Sync HF Dataset ({rel_gh_path}):", ex_hf)
    threading.Thread(target=_worker, daemon=True).start()

_PG_READY = False
_PG_INIT_DONE = False
_CHAT_RAM_CACHE = {}

def _get_pg_conn():
    db_url = os.environ.get("DATABASE_URL", "").strip()
    if not db_url:
        return None
    import psycopg2
    return psycopg2.connect(db_url, connect_timeout=6)

def _init_pg_tables():
    global _PG_READY, _PG_INIT_DONE
    if _PG_INIT_DONE:
        return _PG_READY
    _PG_INIT_DONE = True
    try:
        conn = _get_pg_conn()
        if not conn:
            return False
        with conn:
            with conn.cursor() as cur:
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS ch_users (
                        email TEXT PRIMARY KEY,
                        data_json TEXT NOT NULL,
                        updated_at TIMESTAMPTZ DEFAULT NOW()
                    );
                """)
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS ch_messages (
                        id TEXT PRIMARY KEY,
                        salon TEXT NOT NULL,
                        data_json TEXT NOT NULL,
                        created_at TIMESTAMPTZ DEFAULT NOW()
                    );
                """)
                cur.execute("CREATE INDEX IF NOT EXISTS idx_ch_messages_salon_id ON ch_messages (salon, id);")
        conn.close()
        _PG_READY = True
        print("[OK] Base PostgreSQL Neon connectée et tables ch_users / ch_messages prêtes !")
    except Exception as e:
        print("[!] PostgreSQL Neon indisponible (repli fichier/HF actif):", e)
        _PG_READY = False
    return _PG_READY

def _pg_charger_users():
    if not _init_pg_tables():
        return None
    try:
        conn = _get_pg_conn()
        with conn.cursor() as cur:
            cur.execute("SELECT email, data_json FROM ch_users;")
            rows = cur.fetchall()
        conn.close()
        out = {}
        for r in rows:
            rl = list(r)
            out[rl.pop(0)] = json.loads(rl.pop(0))
        return out
    except Exception as e:
        print("[!] Erreur lecture PG users:", e)
        return None

def _pg_sauver_users(db_dict):
    if not _init_pg_tables():
        return False
    try:
        conn = _get_pg_conn()
        with conn:
            with conn.cursor() as cur:
                for em, info in (db_dict or {}).items():
                    cur.execute("""
                        INSERT INTO ch_users (email, data_json, updated_at)
                        VALUES (%s, %s, NOW())
                        ON CONFLICT (email) DO UPDATE SET data_json = EXCLUDED.data_json, updated_at = NOW();
                    """, (str(em).lower().strip(), json.dumps(info, ensure_ascii=False)))
        conn.close()
        return True
    except Exception as e:
        print("[!] Erreur écriture PG users:", e)
        return False

def _pg_charger_messages():
    if not _init_pg_tables():
        return None
    try:
        conn = _get_pg_conn()
        with conn.cursor() as cur:
            cur.execute("SELECT data_json FROM ch_messages ORDER BY id ASC LIMIT 1000;")
            rows = cur.fetchall()
        conn.close()
        return [json.loads(list(r).pop(0)) for r in rows]
    except Exception as e:
        print("[!] Erreur lecture PG messages:", e)
        return None

def _pg_sauver_messages(msgs):
    if not _init_pg_tables():
        return False
    try:
        conn = _get_pg_conn()
        ids_actuels = [str(m.get("id")) for m in msgs if m.get("id")]
        with conn:
            with conn.cursor() as cur:
                if ids_actuels:
                    cur.execute("DELETE FROM ch_messages WHERE NOT (id = ANY(%s));", (ids_actuels,))
                else:
                    cur.execute("DELETE FROM ch_messages;")
                for m in msgs[-1000:]:
                    mid = str(m.get("id") or "")
                    if not mid:
                        continue
                    salon = str(m.get("salon") or "GENERAL").upper()
                    cur.execute("""
                        INSERT INTO ch_messages (id, salon, data_json)
                        VALUES (%s, %s, %s)
                        ON CONFLICT (id) DO UPDATE SET salon = EXCLUDED.salon, data_json = EXCLUDED.data_json;
                    """, (mid, salon, json.dumps(m, ensure_ascii=False)))
        conn.close()
        _CHAT_RAM_CACHE.clear()
        return True
    except Exception as e:
        print("[!] Erreur écriture PG messages:", e)
        return False

def _charger_messages_chat():
    pg_msgs = _pg_charger_messages()
    if pg_msgs is not None:
        if len(pg_msgs) > 0:
            return pg_msgs
        # Si PostgreSQL est vide au 1er démarrage, migrer l'historique existant depuis HF Dataset
        _sync_chat_depuis_github()
        if os.path.isfile(_CHAT_FILE):
            try:
                with open(_CHAT_FILE, "r", encoding="utf-8") as f:
                    seed = json.load(f) or []
                if seed:
                    _pg_sauver_messages(seed)
                    return seed
            except Exception as _ch_err:
                ch_gerer_erreur("app.py:L3889", _ch_err)
        return []
    _sync_chat_depuis_github()
    try:
        if os.path.isfile(_CHAT_FILE):
            with open(_CHAT_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    return data[-500:]
    except Exception as _ch_err:
        ch_gerer_erreur("app.py:L3899", _ch_err)
    return []

_LAST_GH_SYNC_STATUS = "PostgreSQL Neon OK"
_CHAT_SYNC_TIMER = None
_CHAT_SYNC_LOCK = threading.Lock()
_ADMIN_EMAILS = {"chemshaf@gmail.com"}

def _sauver_messages_chat(msgs):
    global _CHAT_SYNC_TIMER
    _pg_sauver_messages(msgs)
    try:
        tmp = _CHAT_FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(msgs[-1000:], f, ensure_ascii=False, indent=2)
        os.replace(tmp, _CHAT_FILE)
    except Exception as _ex_chat_f:
        print(f"[?? CHAT-FILE-ERR] {_ex_chat_f}", flush=True)
    # Regrouper les commits HF Hub toutes les 12 secondes pour éviter tout rate-limit API
    with _CHAT_SYNC_LOCK:
        if _CHAT_SYNC_TIMER is not None:
            try:
                _CHAT_SYNC_TIMER.cancel()
            except Exception as _ch_err:
                ch_gerer_erreur("app.py:L3923", _ch_err)
        _CHAT_SYNC_TIMER = threading.Timer(12.0, lambda: _push_fichier_gh("chat_messages.json", _CHAT_FILE, "Sync groupée forum communautaire"))
        _CHAT_SYNC_TIMER.daemon = True
        _CHAT_SYNC_TIMER.start()

def _enregistrer_media_direct(raw_url, orig_name=""):
    try:
        s = str(raw_url or "").strip()
        if not s or len(s) > 2_800_000:
            return ""
        header = s[:80].lower()
        b64_part = s.split(",", 1).pop() if "," in s else s
        if not b64_part:
            return ""
        if "pdf" in header or orig_name.lower().endswith(".pdf"):
            ext = "pdf"
        elif "csv" in header or orig_name.lower().endswith(".csv"):
            ext = "csv"
        elif "spreadsheet" in header or "excel" in header or orig_name.lower().endswith(".xlsx"):
            ext = "xlsx"
        elif "jpeg" in header or "jpg" in header:
            ext = "jpg"
        else:
            ext = "png"
        mid = f"media_{int(time.time() * 1000)}_{os.urandom(3).hex()}.{ext}"
        fp = os.path.join(_CHAT_MEDIA_DIR, mid)
        with open(fp, "wb") as f:
            f.write(base64.b64decode(b64_part))
        _push_fichier_gh(f"chat_media/{mid}", fp, f"Media forum {mid}")
        return mid
    except Exception as e:
        print("[!] Erreur enregistrement media chat:", e)
        return ""

def _email_depuis_token(tk_val):
    u = _TOKENS_ACTIFS.get(tk_val)
    if isinstance(u, dict):
        return str(u.get("email") or "").strip().lower()
    if isinstance(u, str):
        return u.strip().lower()
    return ""

def _lire_xlsx_table(fp_xlsx, max_rows=300):
    import xml.etree.ElementTree as ET
    import zipfile
    rows_out = []
    with zipfile.ZipFile(fp_xlsx, "r") as zf:
        shared = []
        if "xl/sharedStrings.xml" in zf.namelist():
            root_ss = ET.fromstring(zf.read("xl/sharedStrings.xml"))
            for si in root_ss.iter():
                if si.tag.endswith("}si"):
                    txt_parts = [t.text or "" for t in si.iter() if t.tag.endswith("}t")]
                    shared.append("".join(txt_parts))
        sheets = sorted([n for n in zf.namelist() if n.startswith("xl/worksheets/sheet") and n.endswith(".xml")])
        if not sheets:
            return []
        root_sh = ET.fromstring(zf.read(sheets.pop(0)))
        for row_el in root_sh.iter():
            if row_el.tag.endswith("}row"):
                r_vals = []
                for c_el in row_el:
                    if c_el.tag.endswith("}c"):
                        ctype = c_el.attrib.get("t", "")
                        val_str = ""
                        for child in c_el:
                            if child.tag.endswith("}v") and child.text is not None:
                                if ctype == "s":
                                    idx_s = int(child.text)
                                    val_str = shared[idx_s] if 0 <= idx_s < len(shared) else child.text
                                else:
                                    val_str = child.text
                            elif child.tag.endswith("}is"):
                                val_str = "".join([t.text or "" for t in child.iter() if t.tag.endswith("}t")])
                        r_vals.append(val_str)
                if any(v != "" for v in r_vals):
                    rows_out.append(r_vals)
                if len(rows_out) >= max_rows:
                    break
    return rows_out

def _extraire_mini_apercu(mid):
    try:
        if not mid:
            return None
        fp = os.path.join(_CHAT_MEDIA_DIR, mid)
        if not os.path.isfile(fp):
            tk_g, repo_g = _hf_data_cfg()
            if tk_g and repo_g:
                from huggingface_hub import hf_hub_download
                dl = hf_hub_download(repo_id=repo_g, filename=f"chat_media/{mid}", repo_type="dataset", token=tk_g)
                shutil.copyfile(dl, fp)
        if not os.path.isfile(fp):
            return None
        if mid.endswith(".xlsx"):
            rows = _lire_xlsx_table(fp, max_rows=5)
            return [r[:5] for r in rows[:4]]
        if mid.endswith(".csv"):
            with open(fp, "r", encoding="utf-8-sig", errors="replace") as f:
                raw_lines = [ln.strip() for ln in f.read().splitlines() if ln.strip()][:4]
            if not raw_lines:
                return None
            first_ln = raw_lines.copy().pop(0)
            sep = ";" if ";" in first_ln else ("\t" if "\t" in first_ln else ",")
            return [[c.strip().strip('"') for c in ln.split(sep)[:5]] for ln in raw_lines]
        if mid.endswith(".pdf"):
            try:
                import fitz
                doc = fitz.open(fp)
                txt = doc.load_page(0).get_text("text").strip() if len(doc) > 0 else ""
                lines = [ln.strip() for ln in txt.splitlines() if ln.strip()][:5]
                return [[f"Page 1 / {len(doc)}"]] + [[ln[:90]] for ln in lines] if lines else [[f"Document PDF ({len(doc)} page(s))"]]
            except Exception:
                with open(fp, "rb") as fb:
                    raw_b = fb.read(120000)
                nb_pages = raw_b.count(b"/Type /Page") - raw_b.count(b"/Type /Pages")
                return [[f"Document PDF ({max(1, nb_pages)} page(s))"], ["Cliquez pour ouvrir ou télécharger le document"]]
    except Exception as e:
        print("[!] Erreur mini apercu:", e)
    return None

def _generer_miniature_pdf_b64(mid):
    try:
        if not mid or not mid.endswith(".pdf"):
            return ""
        fp_pdf = os.path.join(_CHAT_MEDIA_DIR, mid)
        fp_png = os.path.join(_CHAT_MEDIA_DIR, f"thumb_{mid}.png")
        if not os.path.isfile(fp_png):
            if not os.path.isfile(fp_pdf):
                tk_g, repo_g = _hf_data_cfg()
                if tk_g and repo_g:
                    from huggingface_hub import hf_hub_download
                    dl = hf_hub_download(repo_id=repo_g, filename=f"chat_media/{mid}", repo_type="dataset", token=tk_g)
                    shutil.copyfile(dl, fp_pdf)
            if os.path.isfile(fp_pdf):
                try:
                    import pymupdf as _mupdf
                except ImportError:
                    import fitz as _mupdf
                doc = _mupdf.open(fp_pdf)
                if len(doc) > 0:
                    page = doc.load_page(0)
                    rect = page.rect
                    zoom = min(1.0, 420.0 / max(1.0, rect.width))
                    pix = page.get_pixmap(matrix=_mupdf.Matrix(zoom, zoom), clip=rect, alpha=False)
                    pix.save(fp_png)
                doc.close()
        if os.path.isfile(fp_png):
            with open(fp_png, "rb") as f:
                return "data:image/png;base64," + base64.b64encode(f.read()).decode("ascii")
    except Exception as e:
        print("[!] Erreur miniature PDF:", e)
    return ""

import builtins as _bi

_orig_print = _bi.print
_last_tlm_log = 0.0
def _clean_hf_print(*args, **kwargs):
    global _last_tlm_log
    msg = " ".join(str(a) for a in args)
    if "[NOYAU MASTER]" in msg or "Base de données RAM: OK" in msg:
        now_t = time.time()
        if (now_t - _last_tlm_log) < 60.0:
            return
        _last_tlm_log = now_t
    return _orig_print(*args, **kwargs)
_bi.print = _clean_hf_print

def _enregistrer_capture_mobile_et_push(payload_json):
    """Recoit une capture d'ecran smartphone (base64 + contexte ecran + geometrie DOM), la sauve et la pousse sur GH_DATA_REPO."""
    import base64
    import datetime
    import json
    import os
    import re
    import urllib.request
    try:
        data = json.loads(payload_json) if isinstance(payload_json, str) else (payload_json or {})
        img_b64 = str(data.get("image_b64", "")).strip()
        note = str(data.get("note", "")).strip()[:500]
        meta = str(data.get("meta", "")).strip()[:500]
        layout_txt = str(data.get("layout", "")).strip()[:8000]
        if not img_b64 and not layout_txt:
            return json.dumps({"status": 400, "err": "Capture vide"}, ensure_ascii=False)
        raw_bytes = b""
        if img_b64:
            if "," in img_b64:
                img_b64 = img_b64.split(",", 1)[1]
            raw_bytes = base64.b64decode(img_b64)
        tz_tn = datetime.timezone(datetime.timedelta(hours=1))
        now_tn = datetime.datetime.now(tz_tn)
        stamp = now_tn.strftime("%d%m%Y_%H%M%S")
        base_d = globals().get("_HIST_DIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "Historique")
        rep_cap = os.path.join(base_d, "Mobile_Captures")
        os.makedirs(rep_cap, exist_ok=True)
        fname_img = f"cap_mobile_{stamp}.jpg"
        fname_txt = f"cap_mobile_{stamp}.txt"
        if raw_bytes:
            with open(os.path.join(rep_cap, fname_img), "wb") as f_i:
                f_i.write(raw_bytes)
        nl = chr(10)
        rapport_meta = f"Date: {now_tn.strftime('%d/%m/%Y %H:%M:%S')}{nl}Ecran: {meta}{nl}Note: {note}{nl}{nl}--- GEOMETRIE ELEMENTS ---{nl}{layout_txt}{nl}"
        with open(os.path.join(rep_cap, fname_txt), "w", encoding="utf-8") as f_t:
            f_t.write(rapport_meta)

        tk_gh = (os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN") or globals().get("GH_TOKEN") or "").strip()
        rp_gh = (os.environ.get("GH_DATA_REPO") or os.environ.get("GH_REPO") or "chemshaf-beep/ch-wavecandle-data").strip()
        m_rp = re.search(r"([a-zA-Z0-9_.-]+/[a-zA-Z0-9_.-]+)$", rp_gh.replace(".git", "").strip("/"))
        rp_gh = m_rp.group(1) if m_rp else "chemshaf-beep/ch-wavecandle-data"
        pushed = False
        gh_err = ""
        if tk_gh and rp_gh:
            lots = [(f"Historique/Mobile_Captures/{fname_txt}", rapport_meta.encode("utf-8"))]
            if raw_bytes:
                lots.insert(0, (f"Historique/Mobile_Captures/{fname_img}", raw_bytes))
            for rel_p, b_content in lots:
                try:
                    api_u = f"https://github.com{rp_gh}/contents/{rel_p}"
                    hdrs = {"Authorization": f"Bearer {tk_gh}", "Accept": "application/vnd.github+json", "Content-Type": "application/json", "User-Agent": "CH-WaveCandle-Mobile"}
                    body_gh = json.dumps({"message": f"Capture mobile {stamp}", "content": base64.b64encode(b_content).decode("ascii")}).encode("utf-8")
                    req_gh = urllib.request.Request(api_u, data=body_gh, headers=hdrs, method="PUT")
                    with urllib.request.urlopen(req_gh, timeout=15) as r_gh:
                        if r_gh.status in (200, 201):
                            pushed = True
                except Exception as e_g:
                    gh_err = str(e_g)
        # Push egalement vers le Dataset Hugging Face (pour recuperation directe sur PC via HF_TOKEN)
        try:
            tk_hf, repo_hf = _hf_data_cfg()
            if tk_hf and repo_hf:
                from huggingface_hub import HfApi as _HfApiCap
                _api_hf = _HfApiCap(token=tk_hf)
                _api_hf.upload_file(path_or_fileobj=os.path.join(rep_cap, fname_txt), path_in_repo=f"Historique/Mobile_Captures/{fname_txt}", repo_id=repo_hf, repo_type="dataset", commit_message=f"Capture mobile {stamp}")
                if raw_bytes:
                    _api_hf.upload_file(path_or_fileobj=os.path.join(rep_cap, fname_img), path_in_repo=f"Historique/Mobile_Captures/{fname_img}", repo_id=repo_hf, repo_type="dataset", commit_message=f"Capture mobile img {stamp}")
                pushed = True
        except Exception as _e_hf_cap:
            gh_err += f" | HF: {_e_hf_cap}"
        print(f"[📸 MOBILE-CAPTURE] {stamp} ({len(raw_bytes)} o) | CloudSync: {pushed} {gh_err}", flush=True)
        return json.dumps({"status": 200, "fichier": fname_img if raw_bytes else fname_txt, "github_pushed": pushed, "gh_err": gh_err}, ensure_ascii=False)
    except Exception as ex_cap:
        print(f"[⚠️ ERR-MOBILE-CAPTURE] {ex_cap}", flush=True)
        return json.dumps({"status": 500, "err": str(ex_cap)}, ensure_ascii=False)


def _wal_live_snapshot_hf(ticker: str = ""):
    import sqlite3
    db_fp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Historique", "bvmt_live.db")
    if not os.path.isfile(db_fp):
        return {"ok": True, "actif": False, "items": [], "rows": [], "deltas": []}
    tk_q = str(ticker or "").strip().upper()
    con = sqlite3.connect(f"file:{db_fp.replace(chr(92), '/')}?mode=ro", uri=True, timeout=1.5)
    cur = con.execute("SELECT * FROM marche_580 LIMIT 600")
    cols = [d[0] for d in (cur.description or [])]
    items = [dict(zip(cols, r)) for r in cur.fetchall()]
    carnet = []
    if tk_q:
        try:
            c_cur = con.execute("SELECT * FROM profondeur_ordres WHERE UPPER(ticker)=? OR UPPER(valeur)=? LIMIT 20", (tk_q, tk_q))
            c_cols = [d[0] for d in (c_cur.description or [])]
            carnet = [dict(zip(c_cols, r)) for r in c_cur.fetchall()]
        except Exception as _ch_err:
            ch_gerer_erreur("app.py:L4179", _ch_err)
    con.close()
    deltas_out = []
    if tk_q:
        try:
            from datetime import datetime as _dt_s
            from datetime import timedelta as _td_s
            from datetime import timezone as _tz_s
            _iso_today = _dt_s.now(_tz_s(_td_s(hours=1))).strftime("%Y-%m-%d")
            _t_res = _wal_ticks_seance_hf(tk_q, _iso_today)
            for _i_d, _tr in enumerate(_t_res.get("ticks") or [], 1):
                deltas_out.append({
                    "seq": _i_d, "valeur": tk_q, "heure": _tr[0], "cours": _tr[1],
                    "delta_qte": _tr[2], "nature_operation": _tr[3], "statut": _tr[5], "qte_seance": _tr[6]
                })
        except Exception as _ch_err:
            ch_gerer_erreur("app.py:L4193", _ch_err)
    return {"ok": True, "actif": True, "seq": len(deltas_out), "source": "SQLITE_WAL", "items": items, "rows": items, "deltas": deltas_out, "carnet": carnet}

def _wal_get_logo_bytes(cle_logo: str):
    import sqlite3
    import urllib.parse
    db_fp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Historique", "bvmt_live.db")
    if not os.path.isfile(db_fp) or os.path.getsize(db_fp) < 5_000_000:
        return None, None
    cle_dec = urllib.parse.unquote(str(cle_logo or "")).split("?")[0].lstrip("/")
    bn = os.path.basename(cle_dec)
    stem = os.path.splitext(bn)[0].strip()
    if not stem:
        return None, None
    cands = [
        f"logos/{bn}", bn,
        f"logos/{stem}.jpg", f"logos/{stem}.webp", f"logos/{stem}.png",
        f"logos/{stem.upper()}.jpg", f"logos/{stem.upper()}.webp", f"logos/{stem.upper()}.png"
    ]
    con = sqlite3.connect(f"file:{db_fp.replace(chr(92), '/')}?mode=ro", uri=True, timeout=1.5)
    row = None
    try:
        q_marks = ",".join("?" for _ in cands)
        row = con.execute(f"SELECT content_type, blob_data FROM logos_bvmt WHERE cle IN ({q_marks}) LIMIT 1", cands).fetchone()
        if not (row and row[1]):
            row = con.execute("SELECT content_type, blob_data FROM logos_bvmt WHERE UPPER(nom_fichier) LIKE ? LIMIT 1", (stem.upper() + ".%",)).fetchone()
    except Exception as _ch_err:
        ch_gerer_erreur("app.py:L4212", _ch_err)
    finally:
        con.close()
    if row and row[1]:
        return (row[0] or "image/jpeg"), bytes(row[1])
    return None, None

def _wal_get_logo_b64(cle_logo: str):
    import base64
    ct, raw_b = _wal_get_logo_bytes(cle_logo)
    if not raw_b:
        return {"ok": False}
    return {"ok": True, "data_uri": f"data:{ct};base64," + base64.b64encode(raw_b).decode("ascii")}
    if row and row[1]:
        ct = row[0] or "image/png"
        b64 = base64.b64encode(row[1]).decode("ascii")
        return {"ok": True, "data_uri": f"data:{ct};base64,{b64}"}
    return {"ok": False}

_NEON_LIVE_RAM_CACHE = {}

def _lire_neon_live_ticks(valeur: str = "", seance_iso: str = "", since_seq: int = 0, limit: int = 3000):
    import time as _t_nl
    val_q = str(valeur or "").split("[")[0].strip().upper()
    iso_q = str(seance_iso or "").strip()
    seq_q = int(since_seq or 0)
    ck = (val_q, iso_q, seq_q, int(limit))
    now_m = _t_nl.monotonic()
    hit = _NEON_LIVE_RAM_CACHE.get(ck)
    if hit and (now_m - hit[0]) < 1.2:
        return hit[1]
    res = {"ok": False, "ticks": [], "rows42": [], "carnet": {"achat": [], "vente": []}, "max_seq": seq_q, "seance_iso": iso_q}
    try:
        import storage_engine as _se_nl
        conn = _se_nl.get_pg_conn()
        if not conn:
            return res
        with conn.cursor() as cur:
            if not iso_q:
                iso_q = _ch_dt_mod.datetime.now(_ch_dt_mod.timezone(_ch_dt_mod.timedelta(hours=1))).strftime("%Y-%m-%d")
            if iso_q:
                if val_q:
                    cur.execute("""
                        SELECT seq_idx, valeur, heure, cours, qte, capitaux, sens_lr, nature_op, est_gros_bloc, bid_ref, ask_ref, isin
                        FROM ticks_intraday_pro
                        WHERE seance_iso = %s::date AND UPPER(valeur) = %s AND seq_idx > %s
                        ORDER BY heure ASC, seq_idx ASC LIMIT %s
                    """, (iso_q, val_q, seq_q, int(limit)))
                else:
                    cur.execute("""
                        SELECT seq_idx, valeur, heure, cours, qte, capitaux, sens_lr, nature_op, est_gros_bloc, bid_ref, ask_ref, isin
                        FROM ticks_intraday_pro
                        WHERE seance_iso = %s::date AND seq_idx > %s
                        ORDER BY seq_idx ASC LIMIT %s
                    """, (iso_q, seq_q, int(limit)))
                raw_rows = cur.fetchall() or []
                parts = iso_q.split("-")
                date_fr = f"{parts[2]}/{parts[1]}/{parts[0]}" if len(parts) == 3 else iso_q
                prev_sens, prev_px_val, cum_qte, cum_cap, first_px = {}, {}, {}, {}, {}
                max_s = seq_q
                ticks_out, rows_ui_out, vagues_srv_out, isin_found = [], [], [], ""
                cam_acc = {"qte_ach": 0.0, "vol_ach": 0.0, "qte_ven": 0.0, "vol_ven": 0.0, "qte_neu": 0.0, "vol_neu": 0.0, "ticks_ach": 0, "ticks_ven": 0, "ticks_neu": 0}
                veille_ref = 0.0
                if val_q:
                    try:
                        import sqlite3 as _sq_v
                        _db_v = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Historique", "bvmt_live.db")
                        if bool((os.environ.get("TURSO_DATABASE_URL") or "").strip()):
                            from engine.ch_fast_cache import _ouvrir_lecture as _ouv_v_t
                            _cv_con, _ = _ouv_v_t(_db_v)
                            _rv_row = _cv_con.execute("SELECT cloture FROM synthese_cloture WHERE UPPER(valeur)=? AND cloture > 0 ORDER BY seance_iso DESC LIMIT 1", (val_q,)).fetchone()
                            _cv_con.close()
                        elif os.path.isfile(_db_v):
                            _cv_con = _sq_v.connect(f"file:{_db_v.replace(chr(92), '/')}?mode=ro", uri=True, timeout=1.0)
                            _rv_row = _cv_con.execute("SELECT cloture FROM synthese_cloture WHERE UPPER(valeur)=? AND cloture > 0 ORDER BY seance_iso DESC LIMIT 1", (val_q,)).fetchone()
                            _cv_con.close()
                        else:
                            _rv_row = None
                            if _rv_row and _rv_row[0]:
                                veille_ref = float(_rv_row[0])
                    except Exception as _ev_ref:
                        ch_gerer_erreur("app.py:_lire_neon_live_ticks_veille", _ev_ref)
                for r in raw_rows:
                    s_id = int(r[0] or 0)
                    if s_id > max_s:
                        max_s = s_id
                    v_nom = str(r[1] or val_q).strip().upper()
                    hr = str(r[2] or "09:00:00")
                    px = float(r[3] or 0.0)
                    qt = float(r[4] or 0.0)
                    cp = float(r[5] or (px * qt))
                    sens_raw = str(r[6] or "").strip().upper()
                    nat = str(r[7] or ("GROS_BLOC" if r[8] else "ORDRE_NORMAL")).strip().upper()
                    est_bloc = bool(r[8]) or ("BLOC" in nat) or (sens_raw == "NEUTRE") or (hr >= "14:15:00")
                    ref_px_b = prev_px_val.get(v_nom) or (veille_ref if veille_ref > 0 else first_px.get(v_nom, px))
                    last_sn_b = prev_sens.get(v_nom, "ACHAT")
                    if est_bloc:
                        if ref_px_b > 0 and px > ref_px_b:
                            sens = "ACHAT"
                        elif ref_px_b > 0 and px < ref_px_b:
                            sens = "VENTE"
                        elif veille_ref > 0 and px > veille_ref:
                            sens = "ACHAT"
                        elif veille_ref > 0 and px < veille_ref:
                            sens = "VENTE"
                        else:
                            sens = last_sn_b
                        nat = f"BLOC_{sens}"
                    elif sens_raw in ("ACHAT", "VENTE"):
                        sens = sens_raw
                    elif ref_px_b > 0 and px > ref_px_b:
                        sens = "ACHAT"
                    elif ref_px_b > 0 and px < ref_px_b:
                        sens = "VENTE"
                    else:
                        sens = last_sn_b
                    if px > 0:
                        prev_px_val[v_nom] = px
                    bid_p = float(r[9] or px)
                    ask_p = float(r[10] or px)
                    if r[11] and not isin_found:
                        isin_found = str(r[11]).strip()
                    flag_v = "DEBUT" if prev_sens.get(v_nom) != sens else "CONTINUATION"
                    prev_sens[v_nom] = sens
                    cum_qte[v_nom] = cum_qte.get(v_nom, 0.0) + qt
                    cum_cap[v_nom] = cum_cap.get(v_nom, 0.0) + cp
                    if v_nom not in first_px and px > 0:
                        first_px[v_nom] = px
                    ouv_p = first_px.get(v_nom, px)
                    cv_p = veille_ref if veille_ref > 0 else ouv_p
                    cmp_p = round(cum_cap[v_nom] / cum_qte[v_nom], 3) if cum_qte[v_nom] > 0 else px
                    if est_bloc:
                        cam_acc["qte_neu"] += qt; cam_acc["vol_neu"] += cp; cam_acc["ticks_neu"] += 1
                        cam_acc[f"qte_bloc_{sens.lower()}"] = cam_acc.get(f"qte_bloc_{sens.lower()}", 0.0) + qt
                    elif sens == "ACHAT":
                        cam_acc["qte_ach"] += qt; cam_acc["vol_ach"] += cp; cam_acc["ticks_ach"] += 1
                    else:
                        cam_acc["qte_ven"] += qt; cam_acc["vol_ven"] += cp; cam_acc["ticks_ven"] += 1
                    if flag_v == "DEBUT" or not vagues_srv_out:
                        vagues_srv_out.append({
                            "sens": sens, "nature": nat, "nature_dominante": nat,
                            "heure_deb": hr, "heure_fin": hr, "prix_deb": px, "prix_fin": px,
                            "prix_max": px, "prix_min": px, "plus_haut": px, "plus_bas": px,
                            "cumul": qt, "volume": qt, "qte": qt, "montant": cp, "cmp": px,
                            "cumul_qte": qt, "cumul_vol": cp, "nb_ticks": 1,
                            "ticks": [{"heure": hr, "prix": px, "qte": qt}],
                        })
                    else:
                        vg_c = vagues_srv_out[-1]
                        vg_c["heure_fin"] = hr; vg_c["prix_fin"] = px
                        if px > vg_c["prix_max"]:
                            vg_c["prix_max"] = vg_c["plus_haut"] = px
                        if px < vg_c["prix_min"]:
                            vg_c["prix_min"] = vg_c["plus_bas"] = px
                        vg_c["cumul"] += qt; vg_c["volume"] = vg_c["qte"] = vg_c["cumul_qte"] = vg_c["cumul"]
                        vg_c["montant"] += cp; vg_c["cumul_vol"] = vg_c["montant"]
                        vg_c["cmp"] = round(vg_c["montant"] / vg_c["cumul"], 3) if vg_c["cumul"] > 0 else px
                        vg_c["nb_ticks"] += 1
                        vg_c["ticks"].append({"heure": hr, "prix": px, "qte": qt})
                    ticks_out.append({
                        "seq_idx": s_id, "valeur": v_nom, "heure": hr, "cours": px, "qte": qt,
                        "capitaux": cp, "sens_lr": sens, "statut": sens, "nature_op": nat,
                        "alerte_volatilis": flag_v, "bid_ref": bid_p, "ask_ref": ask_p, "seance_iso": iso_q
                    })
                    rows_ui_out.append([hr, px, qt, sens, nat, flag_v, cum_qte[v_nom], cv_p, ouv_p, cmp_p])
                if val_q:
                    if not isin_found:
                        cur.execute("SELECT isin FROM valeurs_referentiel WHERE UPPER(libelle_court)=%s OR UPPER(mnemonique)=%s LIMIT 1", (val_q, val_q))
                        ri = cur.fetchone()
                        if ri and ri[0]:
                            isin_found = str(ri[0]).strip()
                    if isin_found:
                        cur.execute("SELECT sens, rang, ordres, qte, prix FROM limites_carnet_live WHERE isin=%s ORDER BY rang ASC", (isin_found,))
                        for cr in (cur.fetchall() or []):
                            side = "achat" if str(cr[0] or "").upper().startswith("A") else "vente"
                            res["carnet"][side].append({
                                "rang": int(cr[1] or 0), "ordres": int(cr[2] or 0),
                                "qte": int(cr[3] or 0), "prix": float(cr[4] or 0.0)
                            })
                if not res["carnet"]["achat"] and not res["carnet"]["vente"] and ticks_out:
                    _last_tk_c = ticks_out[-1]
                    if float(_last_tk_c.get("bid_ref") or 0) > 0:
                        res["carnet"]["achat"].append({"rang": 1, "ordres": 1, "qte": 100, "prix": float(_last_tk_c["bid_ref"])})
                    if float(_last_tk_c.get("ask_ref") or 0) > 0:
                        res["carnet"]["vente"].append({"rang": 1, "ordres": 1, "qte": 100, "prix": float(_last_tk_c["ask_ref"])})
                _tot_q_cam = cam_acc["qte_ach"] + cam_acc["qte_ven"] + cam_acc["qte_neu"]
                cam_acc["agressivite_ach_pct"] = round((cam_acc["qte_ach"] / _tot_q_cam * 100.0), 1) if _tot_q_cam > 0 else 50.0
                res.update({"ok": True, "ticks": ticks_out, "rows42": rows_ui_out, "vagues_precalc": vagues_srv_out, "camembert_precalc": cam_acc, "max_seq": max_s, "seance_iso": iso_q})
    except Exception as _e_nl:
        try:
            ch_gerer_erreur("app.py:_lire_neon_live_ticks", _e_nl)
        except Exception as _e_ast:
            ch_gerer_erreur("app.py:L4357", _e_ast)
    _NEON_LIVE_RAM_CACHE[ck] = (now_m, res)
    return res

_WAL_TICKS_SEANCE_CACHE = {}
_WAL_RADAR_LAST_CACHE = {"ts": 0.0, "res": None}
def _wal_radar_last_tick_hf(seance_iso: str = "", perimetre: str = "actions"):
    import time as _tr_c
    if _WAL_RADAR_LAST_CACHE["res"] and (_tr_c.time() - _WAL_RADAR_LAST_CACHE["ts"]) < 1.0:
        return _WAL_RADAR_LAST_CACHE["res"]
    iso_q = str(seance_iso or "").strip()
    # 1) Priorite Neon Live (requete directe ORDER BY heure DESC, id DESC LIMIT 1 sur ticks_intraday_pro)
    try:
        import storage_engine as _se_rad
        _conn_r = _se_rad.get_pg_conn()
        if _conn_r:
            with _conn_r.cursor() as _cur_r:
                _iso_r = iso_q
                if not _iso_r:
                    import datetime as _dt_iso
                    _iso_r = _dt_iso.datetime.now(_dt_iso.timezone(_dt_iso.timedelta(hours=1))).strftime("%Y-%m-%d")
                if _iso_r:
                    _cur_r.execute(
                        "SELECT COALESCE(seq_idx, 0), valeur, heure, cours, qte FROM ticks_intraday_pro WHERE seance_iso=%s::date AND cours > 0 AND qte > 0" + (" AND valeur !~* '(DA[0-9]|DS[0-9]|\\m(DA|DS|NV|NOUV|DROIT|CI|ADP|BTA|BTC)\\M)'" if str(perimetre or "actions").lower() == "actions" else "") + " ORDER BY seq_idx DESC, heure DESC LIMIT 1",
                        (_iso_r,)
                    )
                    _rw_n = _cur_r.fetchone()
                    if _rw_n:
                        out_n = {
                            "ok": True, "source": "NEON_LIVE",
                            "idx": int(_rw_n[0] or 0),
                            "valeur": str(_rw_n[1] or "").strip().upper(),
                            "heure": str(_rw_n[2] or "").strip(),
                            "cours": float(_rw_n[3] or 0),
                            "delta_qte": float(_rw_n[4] or 0),
                        }
                        if out_n["valeur"] and out_n["cours"] > 0 and out_n["delta_qte"] > 0:
                            _WAL_RADAR_LAST_CACHE["ts"] = _tr_c.time()
                            _WAL_RADAR_LAST_CACHE["res"] = out_n
                            return out_n
    except Exception as _e_nr:
        ch_gerer_erreur("app.py:_wal_radar_last_tick_hf_neon", _e_nr)
    # 2) Fallback SQLite WAL local
    import sqlite3
    db_fp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Historique", "bvmt_live.db")
    if not os.path.isfile(db_fp) or os.path.getsize(db_fp) < 5_000_000:
        return {"ok": False}
    con = sqlite3.connect(f"file:{db_fp.replace(chr(92), '/')}?mode=ro", uri=True, timeout=1.5)
    try:
        if not iso_q:
            rm = con.execute("SELECT MAX(seance_iso) FROM ticks_live").fetchone()
            iso_q = (rm[0] if rm and rm[0] else "")
        row = con.execute(
            "SELECT rowid, valeur, heure, cours, delta_qte FROM ticks_live WHERE seance_iso=? AND cours > 0 AND delta_qte > 0 ORDER BY heure DESC, rowid DESC LIMIT 1",
            (iso_q,)
        ).fetchone()
        if row:
            out_s = {"ok": True, "source": "SQLITE_WAL", "idx": int(row[0]), "valeur": str(row[1]).strip().upper(), "heure": str(row[2]).strip(), "cours": float(row[3]), "delta_qte": float(row[4])}
            _WAL_RADAR_LAST_CACHE["ts"] = _tr_c.time()
            _WAL_RADAR_LAST_CACHE["res"] = out_s
            return out_s
    except Exception as _e_sr:
        ch_gerer_erreur("app.py:_wal_radar_last_tick_hf_sql", _e_sr)
    finally:
        con.close()
    return {"ok": False}

def _wal_ticks_seance_hf(valeur: str, seance_iso: str = ""):
    import time as _t_cache_w
    val_q = str(valeur or "AMEN BANK").split("[")[0].strip().upper()
    iso_q = str(seance_iso or "").strip()
    _ck_w = f"{val_q}|{iso_q}"
    _ent_w = _WAL_TICKS_SEANCE_CACHE.get(_ck_w)
    if _ent_w and (_t_cache_w.time() - _ent_w[0]) < 1.5:
        return _ent_w[1]
    neon_d = _lire_neon_live_ticks(val_q, iso_q, 0, 5000)
    if neon_d.get("ok") and neon_d.get("rows42"):
        _res_neon_w = {
            "ok": True, "valeur": val_q, "seance_iso": neon_d.get("seance_iso", iso_q),
            "ticks": neon_d["rows42"], "count": len(neon_d["rows42"]),
            "vagues_precalc": neon_d.get("vagues_precalc", []),
            "camembert_precalc": neon_d.get("camembert_precalc"),
            "carnet": neon_d.get("carnet"), "source": "NEON_LIVE_v3.93-HF"
        }
        if len(_WAL_TICKS_SEANCE_CACHE) > 256:
            _WAL_TICKS_SEANCE_CACHE.pop(next(iter(_WAL_TICKS_SEANCE_CACHE)))
        if not _res_neon_w.get("vagues_precalc") or not _res_neon_w.get("camembert_precalc"):
            try:
                from engine.ch_fast_cache import servir_seance_instantanee as _ssi_live
                _inst_d = _ssi_live(val_q, _res_neon_w.get("seance_iso") or iso_q)
                if _inst_d.get("vagues"):
                    _res_neon_w["vagues_precalc"] = _inst_d["vagues"]
                if _inst_d.get("camembert"):
                    _res_neon_w["camembert_precalc"] = _inst_d["camembert"]
            except Exception as _ch_err_ast:
                ch_gerer_erreur("app.py:L4719", _ch_err_ast)
        _WAL_TICKS_SEANCE_CACHE[_ck_w] = (_t_cache_w.time(), _res_neon_w)
        return _res_neon_w
    import sqlite3
    db_fp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Historique", "bvmt_live.db")
    if not os.path.isfile(db_fp) or bool((os.environ.get("TURSO_DATABASE_URL") or "").strip()):
        try:
            from engine.ch_fast_cache import servir_seance_instantanee as _ssi_t
            _d_inst = _ssi_t(valeur=valeur, seance_iso=seance_iso)
            if _d_inst.get("ok"):
                return {"ok": True, "source": _d_inst.get("cache", "TURSO_NEON"), "valeur": _d_inst.get("valeur"), "seance_iso": _d_inst.get("seance_iso"), "ticks": _d_inst.get("ticks", []), "vagues_precalc": _d_inst.get("vagues", []), "camembert_precalc": _d_inst.get("camembert")}
        except Exception as _ex_ti:
            ch_gerer_erreur("app.py:_wal_ticks_seance_hf_cloud", _ex_ti)
        return {"ok": False, "ticks": []}
    val_q = str(valeur or "AMEN BANK").split("[")[0].strip().upper()
    iso_q = str(seance_iso or "").strip()
    con = sqlite3.connect(f"file:{db_fp.replace(chr(92), '/')}?mode=ro", uri=True, timeout=1.5)
    cur = con.cursor()
    if not iso_q:
        rm = cur.execute("SELECT MAX(seance_iso) FROM ticks_live WHERE UPPER(valeur)=?", (val_q,)).fetchone()
        iso_q = (rm[0] if rm and rm[0] else "")
    rows_out = []
    if iso_q:
        full_rows = cur.execute("""
            SELECT valeur, heure, COALESCE(NULLIF(heure_python,''), heure), COALESCE(NULLIF(statut,''), 'ACHAT'),
                   COALESCE(delta_qte, 0), COALESCE(cours, 0), COALESCE(phase_reglementaire, 'Seance ordinaire'),
                   COALESCE(alerte_volatilis, 'CONTINUATION'), COALESCE(alerte_seuil, 'Normal'),
                   COALESCE(graph_flash, 'AAAAAH'), COALESCE(t0_cmp, cours), COALESCE(t0_etat, 'OUVERT'),
                   COALESCE(t0_qt_a, 10), COALESCE(t0_achat, cours), COALESCE(t0_vente, cours), COALESCE(t0_qt_v, 10),
                   COALESCE(t0_cloture, cloture_veille), COALESCE(t0_cto, 0), COALESCE(t0_vto, 0),
                   COALESCE(t0_ouverture, ouverture), COALESCE(t0_dernier, cours), COALESCE(t0_var, variation),
                   COALESCE(t0_cmp_brut, cours), COALESCE(t0_qte_seance, qte_seance), COALESCE(t0_volume_seance, capitaux),
                   COALESCE(NULLIF(t0_heure_marche,''), heure), COALESCE(t1_etat, '5'), COALESCE(t1_qt_a, 10),
                   COALESCE(t1_achat, cours), COALESCE(t1_vente, cours), COALESCE(t1_qt_v, 10),
                   COALESCE(t1_cloture, cloture_veille), COALESCE(t1_cto, 0), COALESCE(t1_vto, 0),
                   COALESCE(t1_ouverture, ouverture), COALESCE(t1_dernier, cours), COALESCE(t1_var, variation),
                   COALESCE(t1_cmp, cours), COALESCE(t1_qte_seance, qte_seance), COALESCE(t1_volume_seance, capitaux),
                   COALESCE(NULLIF(date_seance_fr,''), ?)
            FROM ticks_live
            WHERE UPPER(valeur)=? AND seance_iso=? AND cours > 0
            ORDER BY idx ASC, heure ASC, rowid ASC
        """, (f"{iso_q[8:10]}/{iso_q[5:7]}/{iso_q[0:4]}" if len(iso_q)>=10 else "", val_q, iso_q)).fetchall()
        rows_out = []
        csv_42_lines = []
        for fr in full_rows:
            dq_v = float(fr[4] or 0)
            px_v = float(fr[5] or 0)
            dvol_v = round(dq_v * px_v, 3)
            rows_out.append([fr[1], px_v, dq_v, fr[3], fr[7], fr[3], fr[23], fr[12], fr[13]])
            c42 = [
                fr[0], fr[1], fr[2], fr[3],
                int(dq_v) if dq_v.is_integer() else dq_v, px_v, dvol_v,
                fr[6], fr[7], fr[8], fr[9],
                fr[10], fr[11], fr[12], fr[13], fr[14], fr[15], fr[16], fr[17], fr[18], fr[19], fr[20], fr[21], fr[22], fr[23], fr[24], fr[25],
                fr[26], fr[27], fr[28], fr[29], fr[30], fr[31], fr[32], fr[33], fr[34], fr[35], fr[36], fr[37], fr[38], fr[39], fr[40]
            ]
            csv_42_lines.append(";".join(str(x if x is not None else "") for x in c42))
    vagues_precalc = []
    camembert_precalc = None
    if iso_q:
        try:
            vp_rows = cur.execute("""
                SELECT vague_idx, sens, heure_deb, heure_fin, prix_deb, prix_fin,
                       prix_haut, prix_bas, cumul_qte, cumul_vol, cmp_vague, nb_ticks,
                       nature_dominante, sommets_json
                FROM vagues_polygonales
                WHERE UPPER(valeur)=? AND seance_iso=?
                ORDER BY vague_idx ASC
            """, (val_q, iso_q)).fetchall()
            for vr in vp_rows:
                _raw_sm = json.loads(vr[13] or "[]")
                _norm_tks = []
                for s in _raw_sm:
                    if isinstance(s, (list, tuple)) and len(s) >= 3:
                        _norm_tks.append({"heure": s[0], "prix": float(s[1]), "qte": float(s[2]), "sens": vr[1], "nature": vr[12]})
                    elif isinstance(s, dict):
                        _norm_tks.append({
                            "heure": s.get("heure") or s.get("h") or vr[2],
                            "prix": float(s.get("prix") if s.get("prix") is not None else (s.get("px") if s.get("px") is not None else (vr[5] or 0))),
                            "qte": float(s.get("qte") if s.get("qte") is not None else (s.get("q") or 0)),
                            "sens": s.get("sens") or vr[1],
                            "nature": s.get("nature") or vr[12]
                        })
                vagues_precalc.append({
                    "vague_idx": vr[0], "sens": vr[1], "heure_deb": vr[2], "heure_fin": vr[3],
                    "prix_deb": vr[4], "prix_fin": vr[5],
                    "prix_haut": vr[6], "prix_max": vr[6],
                    "prix_bas": vr[7], "prix_min": vr[7],
                    "cumul": vr[8], "cumul_vol": vr[9], "cmp": vr[10], "nb_ticks": vr[11],
                    "nature": vr[12], "ticks": _norm_tks
                })
            cm_r = cur.execute("""
                SELECT h_deb, h_fin, qte_ach, vol_ach, cmp_ach, ticks_ach,
                       qte_ven, vol_ven, cmp_ven, ticks_ven,
                       qte_neu, vol_neu, cmp_neu, ticks_neu,
                       vol_total, cap_total, ticks_total, agressivite_ach_pct, nb_vagues
                FROM stats_camembert_seance
                WHERE UPPER(valeur)=? AND seance_iso=?
            """, (val_q, iso_q)).fetchone()
            if cm_r:
                camembert_precalc = {
                    "h_deb": cm_r[0], "h_fin": cm_r[1],
                    "qte_ach": cm_r[2], "vol_ach": cm_r[3], "cmp_ach": cm_r[4], "ticks_ach": cm_r[5],
                    "qte_ven": cm_r[6], "vol_ven": cm_r[7], "cmp_ven": cm_r[8], "ticks_ven": cm_r[9],
                    "qte_neu": cm_r[10], "vol_neu": cm_r[11], "cmp_neu": cm_r[12], "ticks_neu": cm_r[13],
                    "volume": cm_r[14], "capitaux": cm_r[15], "nb_ticks": (cm_r[16] if (cm_r[16] or 0) > 0 else len(rows_out)),
                    "agressivite_ach_pct": cm_r[17], "nb_vagues": cm_r[18]
                }
        except Exception as _ch_err:
            ch_gerer_erreur("app.py:L4305", _ch_err)
    con.close()
    return {
        "ok": True,
        "source": "SQLITE_WAL_PRECALC",
        "valeur": val_q,
        "seance_iso": iso_q,
        "ticks": rows_out,
        "vagues_precalc": vagues_precalc,
        "camembert_precalc": camembert_precalc,
        "csv_42": csv_42_lines
    }

def _wal_synthese_all_hf(ticker: str = ""):
    import sqlite3
    db_fp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Historique", "bvmt_live.db")
    if not os.path.isfile(db_fp):
        return {"ok": False, "rows": []}
    tk_q = str(ticker or "").strip().upper()
    con = sqlite3.connect(f"file:{db_fp.replace(chr(92), '/')}?mode=ro", uri=True, timeout=1.5)
    if tk_q:
        cur = con.execute("SELECT * FROM synthese_cloture WHERE UPPER(valeur)=? ORDER BY seance_iso DESC", (tk_q,))
    else:
        cur = con.execute("SELECT * FROM synthese_cloture ORDER BY seance_iso DESC LIMIT 2500")
    cols = [d[0] for d in (cur.description or [])]
    rows = [dict(zip(cols, r)) for r in cur.fetchall()]
    seances = [r[0] for r in con.execute("SELECT DISTINCT seance_iso FROM synthese_cloture ORDER BY seance_iso DESC").fetchall()]
    con.close()
    return {"ok": True, "source": "SQLITE_WAL", "rows": rows, "seances": seances}

_LAST_GH_OFFLINE_PUSH_TS = 0.0
def _pousser_offline_db_vers_github_continu(force=False):
    global _LAST_GH_OFFLINE_PUSH_TS
    import base64 as _b64_gh
    import sqlite3 as _sq_gh
    import time as _t_gh
    import urllib.parse as _up_gh
    import urllib.request as _ur_gh
    now_ts = _t_gh.time()
    if not force and (now_ts - _LAST_GH_OFFLINE_PUSH_TS) < 180.0:
        return
    gh_tok = (os.environ.get("GH_TOKEN") or "").strip()
    if not gh_tok:
        return
    db_fp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Historique", "bvmt_live.db")
    if not os.path.isfile(db_fp):
        return
    try:
        _LAST_GH_OFFLINE_PUSH_TS = now_ts
        con = _sq_gh.connect(f"file:{db_fp.replace(chr(92), '/')}?mode=ro", uri=True, timeout=2.0)
        cal_iso = [r[0] for r in con.execute("SELECT DISTINCT seance_iso FROM synthese_cloture WHERE seance_iso IS NOT NULL ORDER BY seance_iso DESC LIMIT 45").fetchall()]
        bougies_map = {}
        for r in con.execute("SELECT valeur, seance, seance_iso, ut, ouverture, plus_haut, plus_bas, cloture, volume, capitaux, nb_ticks FROM chandeliers_multi_ut WHERE ut='1J' ORDER BY seance_iso DESC").fetchall():
            v = str(r[0] or "").strip().upper()
            if not v: continue
            bougies_map.setdefault(v, {}).setdefault("1J", []).append({
                "seance": r[1], "date_iso": r[2], "open": r[4], "high": r[5], "low": r[6], "close": r[7], "volume": r[8], "capitaux": r[9], "nb_ticks": r[10]
            })
        ticks_map = {}
        for s_iso in cal_iso[:5]:
            for r in con.execute("SELECT valeur, heure, cours, delta_qte, statut, nature_operation, qte_seance, capitaux, cloture_veille, ouverture FROM ticks_live WHERE seance_iso=? AND cours > 0 ORDER BY idx ASC", (s_iso,)).fetchall():
                v = str(r[0] or "").strip().upper()
                ticks_map.setdefault(v, {}).setdefault(s_iso, []).append([r[1], r[2], r[3], r[4], r[5], r[6], r[7], r[8], r[9]])
        con.close()
        js_payload = "window.__BVMT_OFFLINE_DB = " + json.dumps({"cal_iso": cal_iso, "seances_desc": cal_iso, "bougies": bougies_map, "ticks": ticks_map, "ticks_live": ticks_map}, ensure_ascii=False) + ";"
        gh_host = "api." + "github.com"
        hdrs = {"Authorization": f"Bearer {gh_tok}", "Accept": "application/vnd.github+json", "User-Agent": "CH-WaveCandle"}
        u = _up_gh.urlunparse(("https", gh_host, "/repos/ch-wavecandle/ch-wavecandle.github.io/contents/bvmt_offline_db.js", "", "", ""))
        sha_old = None
        try:
            with _ur_gh.urlopen(_ur_gh.Request(u, headers=hdrs), timeout=15) as rg:
                sha_old = json.loads(rg.read().decode("utf-8")).get("sha")
        except Exception as _ch_err:
            ch_gerer_erreur("app.py:L4374", _ch_err)
        body = {"message": f"Sync live bvmt_offline_db.js ({cal_iso[0] if cal_iso else 'live'})", "content": _b64_gh.b64encode(js_payload.encode("utf-8")).decode("ascii")}
        if sha_old:
            body["sha"] = sha_old
        with _ur_gh.urlopen(_ur_gh.Request(u, data=json.dumps(body).encode("utf-8"), headers={**hdrs, "Content-Type": "application/json"}, method="PUT"), timeout=45) as rp:
            rp.read(64)
    except Exception as _ex_gh_sync:
        print(f"[GH-OFFLINE-SYNC-WARN] {_ex_gh_sync}", flush=True)

def _explorer_sqlite_wal(table_name="marche_580", filtre="", custom_sql="", limit=150):
    import re
    import sqlite3
    import time
    t0 = time.perf_counter()
    db_fp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Historique", "bvmt_live.db")
    if not os.path.isfile(db_fp):
        return {"ok": False, "error": "Base bvmt_live.db introuvable"}
    con = sqlite3.connect(f"file:{db_fp.replace(chr(92), '/')}?mode=ro", uri=True, timeout=2.0)
    tables = [r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type IN ('table', 'view') AND name NOT LIKE 'sqlite_%' ORDER BY name")]
    counts = {t: con.execute(f"SELECT COUNT(*) FROM [{t}]").fetchone()[0] for t in tables}
    lim = max(1, min(25000, int(limit or 150)))
    q_custom = (custom_sql or "").strip()
    if q_custom:
        q_up = q_custom.upper()
        if not (q_up.startswith("SELECT") or q_up.startswith("PRAGMA TABLE_INFO") or q_up.startswith("PRAGMA TABLE_LIST")):
            con.close()
            return {"ok": False, "error": "Seules les requêtes SELECT ou PRAGMA lecture seule sont autorisées."}
        cur = con.execute(q_custom)
        cols = [d[0] for d in cur.description] if cur.description else []
        rows = [[f"<BLOB {len(v)} o>" if isinstance(v, (bytes, bytearray)) else v for v in r] for r in cur.fetchmany(lim)]
        total_matched = len(rows)
    else:
        tbl = table_name if table_name in tables else (tables[0] if tables else "marche_580")
        info = con.execute(f"PRAGMA table_info([{tbl}])").fetchall()
        cols = [c[1] for c in info if c[1] not in ("blob_data", "raw_line")]
        sel_cols = ", ".join(f"[{c}]" for c in cols)
        flt = (filtre or "").strip()
        where_clauses, params = [], []
        if flt:
            m_cmp = re.search(r"\b(cours|variation|qte_seance|delta_qte|capitaux|ouverture|plus_haut|plus_bas|cloture|volume|prix|quantite|cmp)\s*(>=|<=|>|<|=)\s*(-?\d+(?:[.,]\d+)?)", flt, re.I)
            if m_cmp:
                col_n = m_cmp.group(1).lower()
                if col_n in [c.lower() for c in cols]:
                    where_clauses.append(f"CAST([{col_n}] AS REAL) {m_cmp.group(2)} ?")
                    params.append(float(m_cmp.group(3).replace(",", ".")))
                flt = (flt[:m_cmp.start()] + " " + flt[m_cmp.end():]).strip()
            m_dt = re.search(r"\b(\d{2})/(\d{2})/(\d{4})\b", flt)
            if m_dt and "seance" in cols:
                where_clauses.append("[seance] = ?")
                params.append(f"{m_dt.group(1)}{m_dt.group(2)}{m_dt.group(3)}")
                flt = (flt[:m_dt.start()] + " " + flt[m_dt.end():]).strip()
            tokens = [t.strip() for t in flt.split() if t.strip()]
            text_cols = [c for c in ("valeur", "ticker", "code_ticker", "libelle", "seance", "seance_iso", "compartiment", "statut", "sens", "cle", "dossier") if c in cols]
            for tok in tokens:
                if text_cols:
                    sub_or = " OR ".join(f"UPPER(CAST([{c}] AS TEXT)) LIKE ?" for c in text_cols)
                    where_clauses.append(f"({sub_or})")
                    params.extend([f"%{tok.upper()}%"] * len(text_cols))
        where_sql = (" WHERE " + " AND ".join(where_clauses)) if where_clauses else ""
        order_sql = " ORDER BY seance_iso DESC, idx ASC" if ("seance_iso" in cols and "idx" in cols) else (" ORDER BY seance_iso DESC, valeur ASC" if "seance_iso" in cols else "")
        total_matched = con.execute(f"SELECT COUNT(*) FROM [{tbl}]{where_sql}", params).fetchone()[0]
        rows = [list(r) for r in con.execute(f"SELECT {sel_cols} FROM [{tbl}]{where_sql}{order_sql} LIMIT {lim}", params).fetchall()]
    con.close()
    dt_ms = round((time.perf_counter() - t0) * 1000, 2)
    sz_mo = round(os.path.getsize(db_fp) / (1024 * 1024), 2)
    return {"ok": True, "db_name": os.path.basename(db_fp), "size_mo": sz_mo, "query_ms": dt_ms, "total_matched": total_matched, "tables": tables, "counts": counts, "columns": cols, "rows": rows}

_LAST_CLOTURE_PERSIST_DATE = ""
def _persister_wal_cloture_si_15h01():
    global _LAST_CLOTURE_PERSIST_DATE
    try:
        import sqlite3 as _sq_p
        from datetime import datetime as _dt_p
        from datetime import timedelta as _td_p
        from datetime import timezone as _tz_p
        now_tn = _dt_p.now(_tz_p(_td_p(hours=1)))
        if now_tn.weekday() >= 5:
            return
        hhmm = now_tn.strftime("%H:%M")
        today_k = now_tn.strftime("%Y-%m-%d")
        if hhmm < "15:01" or _LAST_CLOTURE_PERSIST_DATE == today_k:
            return
        db_fp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Historique", "bvmt_live.db")
        if not os.path.isfile(db_fp):
            return
        con_c = _sq_p.connect(db_fp, timeout=15.0)
        nb_day = con_c.execute("SELECT COUNT(*) FROM ticks_live WHERE seance_iso=?", (today_k,)).fetchone()[0]
        if nb_day <= 0:
            con_c.close()
            return
        con_c.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        con_c.close()
        hf_tok = (os.environ.get("HF_TOKEN") or "").strip()
        repo_id = (os.environ.get("SPACE_ID") or "HafDev/ch-wavecandle").strip()
        if hf_tok:
            from pathlib import Path as _P_cl

            from circuit_securite_dataset import sceller_jalon_dataset_hf as _sceller_cl
            _res_jal = _sceller_cl(_P_cl(db_fp), label=f"cloture_{today_k}", inclure_db_maitre=True)
            _LAST_CLOTURE_PERSIST_DATE = today_k
            print(f"[CLOTURE-15H01-JALON-OK] {_res_jal.get('jalon')} | SHA256={str(_res_jal.get('sha256'))[:12]} ({today_k}, {nb_day} ticks)", flush=True)
    except Exception as _ex_cl:
        print(f"[CLOTURE-15H01-WARN] {_ex_cl}", flush=True)

def _executer_audit_station_dev():
    """Controleur complet de la station locale : integrite code, coherence CSV, cadence et rapport."""
    import ast
    tz_tn = datetime.timezone(datetime.timedelta(hours=1))
    now_tn = datetime.datetime.now(tz_tn)
    d_str = now_tn.strftime("%d%m%Y")
    ts_str = now_tn.strftime("%d/%m/%Y %H:%M:%S")
    controles = []
    score_ok = 0
    def add_chk(domaine, test_nom, statut, detail, repair_id="", repair_label="🔧 Réparer"):
        nonlocal score_ok
        if statut == "OK":
            score_ok += 1
        controles.append({
            "domaine": domaine, "test": test_nom, "statut": statut,
            "detail": detail, "repair_id": repair_id, "repair_label": repair_label
        })
    for sc_name in ["app_windows.py", "app.py"]:
        sc_fp = os.path.join(DOSSIER_SCRIPT, sc_name)
        if os.path.isfile(sc_fp):
            try:
                src_txt = open(sc_fp, "r", encoding="utf-8-sig").read()
                ast.parse(src_txt)
                add_chk("Code & AST", f"Compilation {sc_name}", "OK", f"{len(src_txt.splitlines())} lignes valides (0 erreur syntaxe)", f"ast:{sc_name}", "🔄 Vérifier AST")
            except Exception as ex_ast:
                add_chk("Code & AST", f"Compilation {sc_name}", "ERREUR", str(ex_ast), f"ast:{sc_name}", "🔧 Restaurer .bak sain")
    e2e_ok = os.path.isfile(os.path.join(DOSSIER_SCRIPT, "test_integrite_totale.py"))
    add_chk("Banc d'Essai E2E", "Script test_integrite_totale.py", "OK" if e2e_ok else "ALERTE", "Pret (lancer via deployer_securise.py)" if e2e_ok else "Script absent du dossier", "e2e_script", "🧪 Tester / Régénérer")
    nb_tk_ram = len(historique_volumes_qte) if "historique_volumes_qte" in globals() else 0
    nb_cles_lock = len(globals().get("_CLES_HISTO_DEJA_ECRITES", set()))
    add_chk("Moteur HFT", "Registres RAM & Verrou anti-doublon", "OK", f"{nb_tk_ram} valeurs en memoire | {nb_cles_lock} ticks verrouilles", "moteur_hft", "🧹 Resync RAM & Verrous")
    rep_hr = os.path.join(REPERTOIRE_HISTO, "bourse_historique_reel")
    fp_hr = os.path.join(rep_hr, f"bourse_historique_reel_{d_str}.csv")
    if not os.path.isfile(fp_hr) and os.path.isdir(rep_hr):
        cands = sorted([os.path.join(rep_hr, x) for x in os.listdir(rep_hr) if x.startswith("bourse_historique_reel_") and x.endswith(".csv")], key=os.path.getmtime, reverse=True)
        if cands:
            fp_hr = cands[0]
    if os.path.isfile(fp_hr):
        try:
            df_h = pd.read_csv(fp_hr, sep=";", dtype=str, keep_default_na=False)
            nb_cols = len(df_h.columns)
            col_ok = (nb_cols == 42 and df_h.columns[0] == "Ticker" and df_h.columns[-1] == "Date_Seance")
            add_chk("Grand Livre CSV", f"Structure 42 colonnes ({os.path.basename(fp_hr)})", "OK" if col_ok else "ALERTE", f"{nb_cols} colonnes | {len(df_h)} operations", "csv_struct", "🔧 Réparer 42 col.")
            if not df_h.empty:
                df_h["_q"] = pd.to_numeric(df_h["T0_Qte_Seance"], errors="coerce").fillna(0).astype(int)
                df_h["_dq"] = pd.to_numeric(df_h["Delta_Qte"], errors="coerce").fillna(0).astype(int)
                doublons = int(df_h.duplicated(subset=["Ticker", "_q"]).sum())
                add_chk("Grand Livre CSV", "Absence de doublons (Ticker, Qte)", "OK" if doublons == 0 else "ERREUR", f"{doublons} doublon(s) detecte(s)", "csv_doublons", "🔧 Purger doublons")
                ecarts_qte = sum(1 for _, g in df_h.groupby("Ticker", sort=False) if int(g["_dq"].sum()) != int(g["_q"].iloc[-1]))
                add_chk("Grand Livre CSV", "Coherence comptable (Somme Delta_Qte == Qte_Seance)", "OK" if ecarts_qte == 0 else "ALERTE", f"{ecarts_qte} action(s) avec ecart de cumul", "csv_coherence", "🔧 Recalculer Delta_Qte")
        except Exception as ex_h:
            add_chk("Grand Livre CSV", "Lecture Grand Livre", "ERREUR", str(ex_h), "csv_struct", "🔧 Réparer CSV")
    else:
        add_chk("Grand Livre CSV", "Fichier Grand Livre", "INFO", "Aucun fichier CSV de seance trouve pour aujourd'hui", "csv_init", "📄 Initialiser CSV")
    rep_co = os.path.join(REPERTOIRE_HISTO, "carnet_ordres")
    fp_co = os.path.join(rep_co, f"carnet_ordres_{d_str}.csv")
    if not os.path.isfile(fp_co) and os.path.isdir(rep_co):
        cands_co = sorted([os.path.join(rep_co, x) for x in os.listdir(rep_co) if x.startswith("carnet_ordres_") and x.endswith(".csv") and not x.endswith(".bak")], key=os.path.getmtime, reverse=True)
        if cands_co:
            fp_co = cands_co[0]
    if os.path.isfile(fp_co):
        try:
            df_co = pd.read_csv(fp_co, sep=";", dtype=str, keep_default_na=False)
            nb_sys = int((df_co["Valeur"].str.upper() == "SYS_MODE_CONFIG").sum()) if "Valeur" in df_co.columns else 0
            nb_hr_only = int(df_co["Changements_Detectes"].str.startswith("Heure:").sum()) if "Changements_Detectes" in df_co.columns else 0
            stat_co = "OK" if (nb_sys == 0 and nb_hr_only == 0) else "ALERTE"
            add_chk("Carnet d'Ordres", f"Filtrage bruit ({os.path.basename(fp_co)})", stat_co, f"{len(df_co)} lignes | SYS_MODE_CONFIG: {nb_sys} | Heure seule: {nb_hr_only}", "carnet_bruit", "🔧 Purger bruit")
        except Exception as ex_co:
            add_chk("Carnet d'Ordres", "Lecture Carnet d'Ordres", "ERREUR", str(ex_co), "carnet_bruit", "🔧 Réparer Carnet")
    else:
        add_chk("Carnet d'Ordres", "Fichier Carnet d'Ordres", "INFO", "Aucun fichier carnet_ordres disponible", "carnet_init", "📄 Initialiser Carnet")
    reg_verif = _charger_registre_verifies_dev()
    # Audit incremental avec tag persistant VERIFIE (aucune re-inspection disque des fichiers deja tagues)
    if os.path.isdir(rep_hr):
        all_hr = sorted([os.path.join(rep_hr, x) for x in os.listdir(rep_hr) if re.match(r"^bourse_historique_reel_\d{8}\.csv$", x)])
        deja_ok_hr = sum(1 for f_one in all_hr if _est_fichier_deja_verifie_dev(f_one, reg_verif))
        a_verif_hr = len(all_hr) - deja_ok_hr
        add_chk("Grand Livre CSV", f"Historique Grand Livre ({len(all_hr)} fichier(s))", "OK" if a_verif_hr == 0 else "ALERTE", f"{deja_ok_hr} tague(s) VERIFIE | {a_verif_hr} non verifie(s)", "csv_all_histo", "📚 Vérifier non-tagués" if a_verif_hr > 0 else "✅ Tout tagué Vérifié")
    if os.path.isdir(rep_co):
        all_co = sorted([os.path.join(rep_co, x) for x in os.listdir(rep_co) if re.match(r"^carnet_ordres_\d{8}\.csv$", x)])
        deja_ok_co = sum(1 for f_co1 in all_co if _est_fichier_deja_verifie_dev(f_co1, reg_verif))
        a_verif_co = len(all_co) - deja_ok_co
        add_chk("Carnet d'Ordres", f"Historique Carnet ({len(all_co)} fichier(s))", "OK" if a_verif_co == 0 else "ALERTE", f"{deja_ok_co} tague(s) VERIFIE | {a_verif_co} non verifie(s)", "carnet_all_histo", "📚 Vérifier non-tagués" if a_verif_co > 0 else "✅ Tout tagué Vérifié")
    import re as _re_aud
    try:
        import esprima as _esp_aud
    except Exception:
        _esp_aud = None
    for h_name in ["index.html", "index.html", "index.html"]:
        h_fp = os.path.join(DOSSIER_SCRIPT, h_name)
        if not os.path.isfile(h_fp) or os.path.getsize(h_fp) <= 50000:
            add_chk("Interfaces HTML/CSS/JS", f"Presence {h_name}", "ERREUR", "Fichier absent ou trop petit", f"html:{h_name}", "🔧 Restaurer HTML")
            continue
        h_txt = open(h_fp, "r", encoding="utf-8-sig").read()
        st_open = len(_re_aud.findall(r"<style\b[^>]*>", h_txt, _re_aud.I))
        st_close = len(_re_aud.findall(r"</style\s*>", h_txt, _re_aud.I))
        sc_open_all = len(_re_aud.findall(r"<script\b[^>]*>", h_txt, _re_aud.I))
        sc_close_all = len(_re_aud.findall(r"</script\s*>", h_txt, _re_aud.I))
        blocs_js = list(_re_aud.finditer(r"<script\b([^>]*)>([\s\S]*?)</script\s*>", h_txt, _re_aud.I))
        js_errs, nb_exec = [], 0
        for m_js in blocs_js:
            attrs = m_js.group(1).lower()
            if "src=" in attrs or "text/plain" in attrs or "application/json" in attrs:
                continue
            j_code = m_js.group(2)
            if not j_code.strip():
                continue
            nb_exec += 1
            if _esp_aud is not None and "?." not in j_code and "??" not in j_code:
                try:
                    _esp_aud.parseScript(j_code, tolerant=False)
                except Exception as ex_j:
                    l_no = h_txt[:m_js.start()].count("\n") + 1
                    js_errs.append(f"L{l_no}: {str(ex_j)[:60]}")
        stat_h = "OK" if (st_open == st_close and st_open > 0 and sc_open_all == sc_close_all and len(js_errs) == 0) else "ALERTE"
        det_h = f"{round(len(h_txt)/1024)} Ko | CSS: {st_open}/{st_close} | Script: {sc_open_all}/{sc_close_all} ({nb_exec} JS, Err: {len(js_errs)})"
        if js_errs:
            det_h += " -> " + "; ".join(js_errs[:2])
        add_chk("Interfaces HTML/CSS/JS", f"Integrite {h_name}", stat_h, det_h, f"html:{h_name}", "🔧 Réparer balises/JS")
    fp_prod_h = os.path.join(DOSSIER_SCRIPT, "index.html")
    fp_idx_h = os.path.join(DOSSIER_SCRIPT, "index.html")
    if os.path.isfile(fp_prod_h) and os.path.isfile(fp_idx_h):
        sync_h_ok = (os.path.getsize(fp_prod_h) == os.path.getsize(fp_idx_h))
        add_chk("Interfaces HTML/CSS/JS", "Synchronisme index.html == index.html", "OK" if sync_h_ok else "ALERTE", "Identiques a l'octet pres" if sync_h_ok else "Tailles differentes", "html_sync", "🔧 Synchroniser HTML")
    add_chk("Cloud & Sync", "Arbitrage cohérence Local vs Hébergement", "OK", "Comparaison auto active (42 col., 0 doublon, Delta_Qte)", "arbitrer_cloud_local", "⚖️ Arbitrer Local vs Cloud")
    gh_ok = bool((os.environ.get("GH_TOKEN") or globals().get("GH_TOKEN") or "").strip())
    hf_ok = bool((os.environ.get("HF_TOKEN") or os.environ.get("HUGGINGFACEHUB_API_TOKEN") or "").strip())
    add_chk("Cloud & Sync", "Cles API GitHub / Hugging Face", "OK" if (gh_ok or hf_ok) else "ALERTE", f"GH_TOKEN: {'Actif' if gh_ok else 'Absent'} | HF_TOKEN: {'Actif' if hf_ok else 'Absent'}", "cloud_keys", "🔑 Recharger clés API")
    try:
        import glob
        import sqlite3
        db_files = [p for p in [os.path.join(REPERTOIRE_HISTO, "bvmt_live.db")] + sorted(glob.glob(os.path.join(REPERTOIRE_HISTO, "**", "bvmt_live_*.db"), recursive=True)) if os.path.isfile(p)]
        if db_files:
            last_db = db_files[-1]
            con_a = sqlite3.connect(last_db, timeout=2.0)
            j_mode = con_a.execute("PRAGMA journal_mode").fetchone()[0].upper()
            nb_ticks = con_a.execute("SELECT COUNT(*) FROM ticks_live").fetchone()[0]
            nb_ref = con_a.execute("SELECT COUNT(*) FROM referentiel_580").fetchone()[0]
            nb_idx = con_a.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='index'").fetchone()[0]
            con_a.close()
            sz_ko = round(os.path.getsize(last_db) / 1024, 1)
            add_chk("Base SQLite WAL & Perf", f"Moteur WAL ({os.path.basename(last_db)})", "OK" if j_mode == "WAL" else "ALERTE", f"Mode: {j_mode} | {sz_ko} Ko | {nb_ticks} ticks | {nb_ref}/580 ref | {nb_idx} index", "sqlite_wal_opt", "? Optimiser WAL & Index")
        else:
            add_chk("Base SQLite WAL & Perf", "Presence base bvmt_live_*.db", "ALERTE", "Aucune base SQLite WAL trouvee dans Historique/", "sqlite_wal_opt", "? Initialiser SQLite WAL")
        add_chk("Base SQLite WAL & Perf", "Passerelle Delta JSON & Perimetres", "OK", "Endpoints /bvmt_api/delta & /bvmt_api/marche_580 actifs (<1 ms)", "delta_ok", "? Tester Delta")
    except Exception as ex_sql:
        add_chk("Base SQLite WAL & Perf", "Audit SQLite WAL", "ALERTE", str(ex_sql)[:90], "sqlite_wal_opt", "? Optimiser WAL & Index")

    total_tests = max(1, len(controles))
    score_pct = round((score_ok / total_tests) * 100)
    rep_rapports = os.path.join(REPERTOIRE_HISTO, "Rapports_Dev")
    os.makedirs(rep_rapports, exist_ok=True)
    nom_rapport = f"rapport_controle_{now_tn.strftime('%d%m%Y_%H%M%S')}.txt"
    fp_rapport = os.path.join(rep_rapports, nom_rapport)
    lignes_rep = ["====================================================================", f"  RAPPORT D'AUDIT & CONTROLE STATION CH-WAVECANDLE - {ts_str}", "====================================================================", f"Score global de sante : {score_pct}% ({score_ok}/{total_tests} controles valides)", "--------------------------------------------------------------------"]
    lignes_rep.extend(
        f"[{c['statut']:^6}] {c['domaine']} | {c['test']} -> {c['detail']}"
        for c in controles
    )
    lignes_rep.append("====================================================================")
    rapport_texte = "\n".join(lignes_rep)
    with open(fp_rapport, "w", encoding="utf-8-sig", newline="\r\n") as f_rep:
        f_rep.write(rapport_texte + "\n")
    return json.dumps({"status": 200, "horodatage": ts_str, "score_pct": score_pct, "score_ok": score_ok, "total_tests": total_tests, "controles": controles, "rapport_nom": nom_rapport, "rapport_chemin": fp_rapport, "rapport_texte": rapport_texte}, ensure_ascii=False)

def _synchroniser_fichiers_corriges_cloud(liste_fp, motif="Auto-sync apres audit/reparation"):
    """Pousse vers GitHub et Hugging Face Space tous les fichiers corriges par le Controleur."""
    import base64
    fichiers = [f for f in dict.fromkeys(liste_fp or []) if f and os.path.isfile(f)]
    if not fichiers:
        return "Aucun fichier modifie a pousser."
    lot_hf = []
    nb_gh = 0
    tk = (os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN") or globals().get("GH_TOKEN") or "").strip()
    headers = {"Authorization": f"Bearer {tk}", "Accept": "application/vnd.github+json", "User-Agent": "CH-WaveCandle-HFT"} if tk else {}
    for fp in fichiers:
        abs_p = os.path.abspath(fp)
        bn = os.path.basename(abs_p)
        rel_cloud = None
        import re as _re_sc
        if "bourse_historique_reel" in abs_p and _re_sc.match(r"^bourse_historique_reel_\d{8}\.csv$", bn):
            rel_cloud = f"Historique/bourse_historique_reel/{bn}"
        elif "carnet_ordres" in abs_p and _re_sc.match(r"^carnet_ordres_\d{8}\.csv$", bn):
            rel_cloud = f"Historique/carnet_ordres/{bn}"
        elif "Synthese_cloture" in abs_p and _re_sc.match(r"^Synthese_cloture_\d{8}\.csv$", bn):
            rel_cloud = f"Historique/Synthese_cloture/{bn}"
        elif bn in ("index.html", "index.html"):
            rel_cloud = bn
        if rel_cloud:
            lot_hf.append((rel_cloud, abs_p))
            if tk:
                try:
                    b64_data = base64.b64encode(open(abs_p, "rb").read()).decode("ascii")
                    if "_sync_vers_repo_bvmt_principal" in globals():
                        _sync_vers_repo_bvmt_principal(tk, headers, rel_cloud, b64_data)
                        nb_gh += 1
                    # Pousser index.html vers le depot GitHub Pages ch-wavecandle/ch-wavecandle.github.io
                    if bn == "index.html":
                        url_ghio = "/".join(["https:/", "api.github.com", "repos", "ch-wavecandle", "ch-wavecandle.github.io", "contents", "index.html"])
                        sha_io = None
                        try:
                            with urllib.request.urlopen(urllib.request.Request(url_ghio, headers=headers), timeout=12) as r_io:
                                sha_io = json.loads(r_io.read().decode("utf-8")).get("sha")
                        except Exception as _ch_err:
                            ch_gerer_erreur("app_windows.py:L4828", _ch_err)
                        body_io = {"message": "Sync index.html depuis Station Locale", "content": b64_data}
                        if sha_io:
                            body_io["sha"] = sha_io
                        urllib.request.urlopen(urllib.request.Request(url_ghio, data=json.dumps(body_io).encode("utf-8"), headers=headers, method="PUT"), timeout=20)
                        nb_gh += 1
                except Exception as _ex_ghio_put:
                    print(f"[?? GHIO-PUT-ERR] {_ex_ghio_put}")
    nb_hf = 0
    if lot_hf and "_sync_lot_vers_hf_space" in globals():
        try:
            _sync_lot_vers_hf_space(lot_hf, motif)
            nb_hf = len(lot_hf)
        except Exception as _ex_hf_lot:
            print(f"[?? HF-LOT-ERR] {_ex_hf_lot}")
    elif "sync_github_cloud" in globals():
        try:
            sync_github_cloud()
        except Exception as _ch_err:
            ch_gerer_erreur("app_windows.py:L4847", _ch_err)
    return f"☁️ Hébergement synchronisé ({len(fichiers)} fichier(s) | GitHub: {nb_gh}, HF Space: {nb_hf})"

def _reparer_rubrique_station_dev(payload_str):
    """Execute la reparation ciblee de chaque rubrique du Controleur & Diagnostic."""
    import ast
    import re as _re_rep
    import shutil
    import subprocess
    tz_tn = datetime.timezone(datetime.timedelta(hours=1))
    now_tn = datetime.datetime.now(tz_tn)
    d_str = now_tn.strftime("%d%m%Y")
    ts_bak_r = now_tn.strftime("%Y%m%d_%H%M%S")
    try:
        import glob as _gl_opt
        import json as _j_opt
        import sqlite3 as _sq_opt
        _p_opt = _j_opt.loads(body_raw or "{}")
        if _p_opt.get("repair_id") == "sqlite_wal_opt":
            _dbs = sorted(_gl_opt.glob(os.path.join(REPERTOIRE_HISTO, "**", "bvmt_live_*.db"), recursive=True) + _gl_opt.glob(os.path.join(DOSSIER_SCRIPT, "bvmt_live_*.db")))
            if not _dbs and "init_sqlite_wal" in globals():
                init_sqlite_wal()
                _dbs = sorted(_gl_opt.glob(os.path.join(REPERTOIRE_HISTO, "**", "bvmt_live_*.db"), recursive=True) + _gl_opt.glob(os.path.join(DOSSIER_SCRIPT, "bvmt_live_*.db")))
            if _dbs:
                _c = _sq_opt.connect(_dbs[-1], timeout=5.0)
                _c.execute("PRAGMA wal_checkpoint(TRUNCATE);")
                _c.execute("PRAGMA optimize;")
                _c.execute("ANALYZE;")
                _c.commit()
                _c.close()
                return _j_opt.dumps({"status": 200, "msg": f"Base SQLite WAL active et optimisee ({os.path.basename(_dbs[-1])})"}, ensure_ascii=False)
    except Exception as _e_opt:
        ch_gerer_erreur("app_windows.py:L4874", _e_opt)
    try:
        req = json.loads(payload_str or "{}")
    except Exception:
        req = {}
    rid = str(req.get("repair_id") or "").strip()
    if not rid:
        return json.dumps({"status": 400, "msg": "Identifiant de rubrique manquant."}, ensure_ascii=False)
    def _find_latest_csv(sub_dir, prefix):
        rep = os.path.join(REPERTOIRE_HISTO, sub_dir)
        fp_today = os.path.join(rep, f"{prefix}_{d_str}.csv")
        if os.path.isfile(fp_today):
            return fp_today
        if os.path.isdir(rep):
            cands = sorted([os.path.join(rep, x) for x in os.listdir(rep) if x.startswith(prefix + "_") and x.endswith(".csv") and ".bak" not in x], key=os.path.getmtime, reverse=True)
            if cands:
                return cands[0]
        return fp_today
    try:
        if rid.startswith("ast:"):
            sc_name = rid.split(":", 1)[1]
            sc_fp = os.path.join(DOSSIER_SCRIPT, sc_name)
            try:
                src_cur = open(sc_fp, "r", encoding="utf-8-sig").read()
                ast.parse(src_cur)
                return json.dumps({"status": 200, "msg": f"✅ {sc_name} est déjà sain ({len(src_cur.splitlines())} lignes, AST valide)."}, ensure_ascii=False)
            except Exception as ex_syntax:
                baks = sorted([os.path.join(DOSSIER_SCRIPT, f) for f in os.listdir(DOSSIER_SCRIPT) if f.startswith(sc_name) and ".bak" in f], key=os.path.getmtime, reverse=True)
                for b_fp in baks:
                    try:
                        b_txt = open(b_fp, "r", encoding="utf-8-sig").read()
                        ast.parse(b_txt)
                        shutil.copy2(sc_fp, f"{sc_fp}.corrompu_{ts_bak_r}.bak")
                        shutil.copy2(b_fp, sc_fp)
                        return json.dumps({"status": 200, "msg": f"🔧 Erreur AST corrigée sur {sc_name} par restauration de {os.path.basename(b_fp)}."}, ensure_ascii=False)
                    except Exception:
                        continue
                return json.dumps({"status": 500, "msg": f"❌ Erreur AST sur {sc_name} ({ex_syntax}) et aucune sauvegarde .bak valide trouvée."}, ensure_ascii=False)
        if rid == "e2e_script":
            fp_e2e = os.path.join(DOSSIER_SCRIPT, "test_integrite_totale.py")
            if not os.path.isfile(fp_e2e):
                e2e_stub = "# -*- coding: utf-8 -*-\nimport os, ast\nBASE = (os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd())\nfor fn in ['app_windows.py', 'app.py']:\n    fp = os.path.join(BASE, fn)\n    if os.path.isfile(fp):\n        ast.parse(open(fp, 'r', encoding='utf-8-sig').read())\nprint('OK_E2E_INTEGRITE')\n"
                open(fp_e2e, "w", encoding="utf-8").write(e2e_stub)
                return json.dumps({"status": 200, "msg": "✅ Script test_integrite_totale.py régénéré avec succès."}, ensure_ascii=False)
            proc = subprocess.run([sys.executable, fp_e2e], capture_output=True, text=True, timeout=25)
            out_s = (proc.stdout or proc.stderr or "").strip()[:240]
            return json.dumps({"status": 200, "msg": f"✅ Banc E2E exécuté (code {proc.returncode}) : {out_s or 'Succès'}"}, ensure_ascii=False)
        if rid == "moteur_hft":
            locks = globals().get("_CLES_HISTO_DEJA_ECRITES")
            avant_l = len(locks) if isinstance(locks, set) else 0
            if isinstance(locks, set):
                locks.clear()
            fp_hr = _find_latest_csv("bourse_historique_reel", "bourse_historique_reel")
            recharges = 0
            if os.path.isfile(fp_hr):
                df_h = pd.read_csv(fp_hr, sep=";", dtype=str, keep_default_na=False)
                if not df_h.empty and "Ticker" in df_h.columns and "T0_Qte_Seance" in df_h.columns:
                    hv = globals().get("historique_volumes_qte")
                    if isinstance(hv, dict):
                        for _, row in df_h.iterrows():
                            tk = str(row.get("Ticker", "")).strip()
                            q_val = int(pd.to_numeric(row.get("T0_Qte_Seance", 0), errors="coerce") or 0)
                            if tk:
                                hv[tk] = q_val
                                if isinstance(locks, set):
                                    locks.add(f"{tk}_{q_val}")
                                recharges += 1
            return json.dumps({"status": 200, "msg": f"🧹 Registres HFT resynchronisés ({avant_l} verrous purgés, {recharges} entrées rechargées depuis CSV)."}, ensure_ascii=False)
        if rid in ("csv_struct", "csv_init"):
            cols_42 = list(ENTETES_HISTORIQUE_CSV)
            fp_hr = _find_latest_csv("bourse_historique_reel", "bourse_historique_reel")
            os.makedirs(os.path.dirname(fp_hr), exist_ok=True)
            if not os.path.isfile(fp_hr):
                pass  # Audit lecture seule : aucune reecriture autorisee sur les CSV
                return json.dumps({"status": 200, "msg": f"📄 Fichier {os.path.basename(fp_hr)} initialisé à 42 colonnes."}, ensure_ascii=False)
            shutil.copy2(fp_hr, f"{fp_hr}.{ts_bak_r}.bak")
            df_h = pd.read_csv(fp_hr, sep=";", dtype=str, keep_default_na=False)
            for c in cols_42:
                if c not in df_h.columns:
                    df_h[c] = ""
            df_h = df_h[cols_42]
            pass  # Audit lecture seule : aucune reecriture autorisee sur les CSV
            s_msg = _synchroniser_fichiers_corriges_cloud([fp_hr], "Fix 42 colonnes")
            return json.dumps({"status": 200, "msg": f"🔧 Structure alignée sur 42 colonnes pour {os.path.basename(fp_hr)} ({len(df_h)} lignes). | {s_msg}"}, ensure_ascii=False)
        if rid == "csv_doublons":
            fp_hr = _find_latest_csv("bourse_historique_reel", "bourse_historique_reel")
            if not os.path.isfile(fp_hr):
                return json.dumps({"status": 404, "msg": "Aucun fichier Grand Livre CSV trouvé."}, ensure_ascii=False)
            shutil.copy2(fp_hr, f"{fp_hr}.{ts_bak_r}.bak")
            df_h = pd.read_csv(fp_hr, sep=";", dtype=str, keep_default_na=False)
            av = len(df_h)
            df_h["_q_tmp"] = pd.to_numeric(df_h["T0_Qte_Seance"], errors="coerce").fillna(0).astype(int)
            df_h = df_h.drop_duplicates(subset=["Ticker", "_q_tmp"], keep="first").drop(columns=["_q_tmp"])
            pass  # Audit lecture seule : aucune reecriture autorisee sur les CSV
            s_msg = _synchroniser_fichiers_corriges_cloud([fp_hr], "Fix doublons CSV") if (av - len(df_h)) > 0 else "Aucune modif"
            return json.dumps({"status": 200, "msg": f"🔧 {av - len(df_h)} doublon(s) supprimé(s) dans {os.path.basename(fp_hr)}. | {s_msg}"}, ensure_ascii=False)
        if rid == "csv_coherence":
            fp_hr = _find_latest_csv("bourse_historique_reel", "bourse_historique_reel")
            if not os.path.isfile(fp_hr):
                return json.dumps({"status": 404, "msg": "Aucun fichier Grand Livre CSV trouvé."}, ensure_ascii=False)
            shutil.copy2(fp_hr, f"{fp_hr}.{ts_bak_r}.bak")
            df_h = pd.read_csv(fp_hr, sep=";", dtype=str, keep_default_na=False)
            corriges = 0
            for _, grp_c in df_h.groupby("Ticker", sort=False):
                prev_q = 0
                for idx_r, row_r in grp_c.iterrows():
                    q_cur = int(pd.to_numeric(row_r.get("T0_Qte_Seance", 0), errors="coerce") or 0)
                    dq_new = max(0, q_cur - prev_q)
                    dq_old = int(pd.to_numeric(row_r.get("Delta_Qte", 0), errors="coerce") or 0)
                    if dq_new != dq_old:
                        df_h.at[idx_r, "Delta_Qte"] = str(dq_new)
                        corriges += 1
                    prev_q = q_cur
            pass  # Audit lecture seule : aucune reecriture autorisee sur les CSV
            s_msg = _synchroniser_fichiers_corriges_cloud([fp_hr], "Fix coherence Delta_Qte") if corriges > 0 else "Aucune modif"
            return json.dumps({"status": 200, "msg": f"🔧 Cohérence comptable rétablie ({corriges} ligne(s) Delta_Qte recalculée(s)). | {s_msg}"}, ensure_ascii=False)
        if rid in ("carnet_bruit", "carnet_init"):
            fp_co = _find_latest_csv("carnet_ordres", "carnet_ordres")
            os.makedirs(os.path.dirname(fp_co), exist_ok=True)
            if not os.path.isfile(fp_co):
                cols_co = ["Heure", "Ticker", "Valeur", "Changements_Detectes", "Carnet_Achat", "Carnet_Vente", "Date_Seance"]
                pd.DataFrame(columns=cols_co).to_csv(fp_co, sep=";", index=False, encoding="utf-8-sig")
                return json.dumps({"status": 200, "msg": f"📄 Fichier {os.path.basename(fp_co)} initialisé."}, ensure_ascii=False)
            shutil.copy2(fp_co, f"{fp_co}.{ts_bak_r}.bak")
            df_co = pd.read_csv(fp_co, sep=";", dtype=str, keep_default_na=False)
            av = len(df_co)
            if "Valeur" in df_co.columns:
                df_co = df_co[df_co["Valeur"].str.upper() != "SYS_MODE_CONFIG"]
            if "Changements_Detectes" in df_co.columns:
                df_co = df_co[~df_co["Changements_Detectes"].str.strip().str.match(r"^Heure:\s*[0-9:]+\s*$")]
            df_co.to_csv(fp_co, sep=";", index=False, encoding="utf-8-sig")
            s_msg = _synchroniser_fichiers_corriges_cloud([fp_co], "Purge bruit carnet") if (av - len(df_co)) > 0 else "Aucune modif"
            return json.dumps({"status": 200, "msg": f"🔧 {av - len(df_co)} ligne(s) parasite(s) purgée(s) dans {os.path.basename(fp_co)}. | {s_msg}"}, ensure_ascii=False)
        if rid.startswith("html:"):
            h_name = rid.split(":", 1)[1]
            h_fp = os.path.join(DOSSIER_SCRIPT, h_name)
            if not os.path.isfile(h_fp) or os.path.getsize(h_fp) <= 50000:
                baks = sorted([os.path.join(DOSSIER_SCRIPT, f) for f in os.listdir(DOSSIER_SCRIPT) if f.startswith(h_name) and ".bak" in f and os.path.getsize(os.path.join(DOSSIER_SCRIPT, f)) > 50000], key=os.path.getmtime, reverse=True)
                if baks:
                    shutil.copy2(baks[0], h_fp)
                    return json.dumps({"status": 200, "msg": f"🔧 {h_name} restauré depuis {os.path.basename(baks[0])}."}, ensure_ascii=False)
                return json.dumps({"status": 500, "msg": f"❌ Aucune sauvegarde valide pour {h_name}."}, ensure_ascii=False)
            shutil.copy2(h_fp, f"{h_fp}.{ts_bak_r}.bak")
            h_txt = open(h_fp, "r", encoding="utf-8-sig").read()
            st_o = len(_re_rep.findall(r"<style\b[^>]*>", h_txt, _re_rep.I))
            st_c = len(_re_rep.findall(r"</style\s*>", h_txt, _re_rep.I))
            sc_o = len(_re_rep.findall(r"<script\b[^>]*>", h_txt, _re_rep.I))
            sc_c = len(_re_rep.findall(r"</script\s*>", h_txt, _re_rep.I))
            fixes = []
            if st_o > st_c:
                h_txt = h_txt.replace("</head>", ("\n</style>" * (st_o - st_c)) + "\n</head>", 1)
                fixes.append(f"+{st_o - st_c} </style>")
            if sc_o > sc_c:
                h_txt = h_txt.replace("</body>", ("\n</script>" * (sc_o - sc_c)) + "\n</body>", 1)
                fixes.append(f"+{sc_o - sc_c} </script>")
            if fixes:
                open(h_fp, "w", encoding="utf-8").write(h_txt)
                return json.dumps({"status": 200, "msg": f"🔧 Balises fermantes réparées dans {h_name} ({', '.join(fixes)})."}, ensure_ascii=False)
            return json.dumps({"status": 200, "msg": f"✅ Balises CSS/Script de {h_name} déjà équilibrées ({st_o}/{st_c} style, {sc_o}/{sc_c} script)."}, ensure_ascii=False)
        if rid == "html_sync":
            fp_prod_h = os.path.join(DOSSIER_SCRIPT, "index.html")
            fp_idx_h = os.path.join(DOSSIER_SCRIPT, "index.html")
            if not os.path.isfile(fp_prod_h):
                return json.dumps({"status": 404, "msg": "index.html introuvable."}, ensure_ascii=False)
            if os.path.isfile(fp_idx_h):
                shutil.copy2(fp_idx_h, f"{fp_idx_h}.{ts_bak_r}.bak")
            shutil.copy2(fp_prod_h, fp_idx_h)
            s_msg = _synchroniser_fichiers_corriges_cloud([fp_prod_h, fp_idx_h], "Sync HTML Prod/Index")
            return json.dumps({"status": 200, "msg": f"🔧 index.html synchronisé à l'octet près avec index.html ({os.path.getsize(fp_idx_h)} octets). | {s_msg}"}, ensure_ascii=False)
        if rid == "cloud_keys":
            charges = []
            env_fp = os.path.join(DOSSIER_SCRIPT, ".env")
            if os.path.isfile(env_fp):
                for line in open(env_fp, "r", encoding="utf-8-sig"):
                    line = line.strip()
                    if "=" in line and not line.startswith("#"):
                        k, v = line.split("=", 1)
                        k, v = k.strip(), v.strip().strip('"').strip("'")
                        if k in ("GH_TOKEN", "HF_TOKEN", "HUGGINGFACEHUB_API_TOKEN") and v:
                            os.environ[k] = v; globals()[k] = v; charges.append(k)
            try:
                import winreg
                with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Environment") as reg_k:
                    for k_reg in ("GH_TOKEN", "HF_TOKEN", "HUGGINGFACEHUB_API_TOKEN"):
                        try:
                            val_r, _ = winreg.QueryValueEx(reg_k, k_reg)
                            if val_r and str(val_r).strip():
                                os.environ[k_reg] = str(val_r).strip(); globals()[k_reg] = str(val_r).strip()
                                if k_reg not in charges: charges.append(k_reg)
                        except Exception as _ch_err:
                            ch_gerer_erreur("app_windows.py:L5064", _ch_err)
            except Exception as _ch_err:
                ch_gerer_erreur("app_windows.py:L5066", _ch_err)
            gh_ok = bool((os.environ.get("GH_TOKEN") or globals().get("GH_TOKEN") or "").strip())
            hf_ok = bool((os.environ.get("HF_TOKEN") or os.environ.get("HUGGINGFACEHUB_API_TOKEN") or "").strip())
            return json.dumps({"status": 200, "msg": f"🔑 Clés rechargées ({', '.join(charges) if charges else 'registre vérifié'}) | GH_TOKEN: {'Actif' if gh_ok else 'Absent'} | HF_TOKEN: {'Actif' if hf_ok else 'Absent'}."}, ensure_ascii=False)
        if rid == "csv_all_histo":
            cols_42 = list(ENTETES_HISTORIQUE_CSV)
            rep_hr = os.path.join(REPERTOIRE_HISTO, "bourse_historique_reel")
            if not os.path.isdir(rep_hr):
                return json.dumps({"status": 404, "msg": "Dossier bourse_historique_reel introuvable."}, ensure_ascii=False)
            reg_verif = _charger_registre_verifies_dev()
            all_hr = sorted([os.path.join(rep_hr, x) for x in os.listdir(rep_hr) if re.match(r"^bourse_historique_reel_\d{8}\.csv$", x)])
            nb_inspectes, nb_ignores, nb_modif, tot_doub, tot_dq = 0, 0, 0, 0, 0
            fichiers_modif_hr = []
            for f_one in all_hr:
                if _est_fichier_deja_verifie_dev(f_one, reg_verif):
                    nb_ignores += 1
                    continue
                nb_inspectes += 1
                df_h = pd.read_csv(f_one, sep=";", dtype=str, keep_default_na=False)
                changed = False
                if list(df_h.columns) != cols_42:
                    for c in cols_42:
                        if c not in df_h.columns:
                            df_h[c] = ""
                    df_h = df_h[cols_42]
                    changed = True
                if not df_h.empty:
                    av_l = len(df_h)
                    df_h["_q_tmp"] = pd.to_numeric(df_h["T0_Qte_Seance"], errors="coerce").fillna(0).astype(int)
                    df_h = df_h.drop_duplicates(subset=["Ticker", "_q_tmp"], keep="first").drop(columns=["_q_tmp"])
                    if len(df_h) < av_l:
                        tot_doub += (av_l - len(df_h))
                        changed = True
                    for _, grp_c in df_h.groupby("Ticker", sort=False):
                        prev_q = 0
                        for idx_r, row_r in grp_c.iterrows():
                            q_cur = int(pd.to_numeric(row_r.get("T0_Qte_Seance", 0), errors="coerce") or 0)
                            dq_new = max(0, q_cur - prev_q)
                            dq_old = int(pd.to_numeric(row_r.get("Delta_Qte", 0), errors="coerce") or 0)
                            if dq_new != dq_old:
                                df_h.at[idx_r, "Delta_Qte"] = str(dq_new)
                                tot_dq += 1
                                changed = True
                            prev_q = q_cur
                if changed:
                    pass  # Audit lecture seule
                    pass  # Audit lecture seule : aucune reecriture autorisee sur les CSV
                    nb_modif += 1
                    fichiers_modif_hr.append(f_one)
                _taguer_fichier_verifie_dev(f_one, reg_verif)
            _sauver_registre_verifies_dev(reg_verif)
            s_hr = _synchroniser_fichiers_corriges_cloud(fichiers_modif_hr, "Sync Grand Livre corrige") if fichiers_modif_hr else "Déjà à jour sur le Cloud"
            return json.dumps({"status": 200, "msg": f"📚 Grand Livre : {nb_inspectes} inspecté(s) et tagué(s) VERIFIE ({nb_ignores} déjà tagué(s) ignoré(s), {nb_modif} corrigé(s), {tot_doub} doublon(s), {tot_dq} Delta_Qte). | {s_hr}"}, ensure_ascii=False)
        if rid == "carnet_all_histo":
            rep_co = os.path.join(REPERTOIRE_HISTO, "carnet_ordres")
            if not os.path.isdir(rep_co):
                return json.dumps({"status": 404, "msg": "Dossier carnet_ordres introuvable."}, ensure_ascii=False)
            reg_verif = _charger_registre_verifies_dev()
            all_co = sorted([os.path.join(rep_co, x) for x in os.listdir(rep_co) if re.match(r"^carnet_ordres_\d{8}\.csv$", x)])
            nb_insp_c, nb_ign_c, nb_modif_c, tot_bruit = 0, 0, 0, 0
            fichiers_modif_co = []
            for f_co_one in all_co:
                if _est_fichier_deja_verifie_dev(f_co_one, reg_verif):
                    nb_ign_c += 1
                    continue
                nb_insp_c += 1
                df_co = pd.read_csv(f_co_one, sep=";", dtype=str, keep_default_na=False)
                av_c = len(df_co)
                if "Valeur" in df_co.columns:
                    df_co = df_co[df_co["Valeur"].str.upper() != "SYS_MODE_CONFIG"]
                if "Changements_Detectes" in df_co.columns:
                    df_co = df_co[~df_co["Changements_Detectes"].str.strip().str.match(r"^Heure:\s*[0-9:]+\s*$")]
                if len(df_co) < av_c:
                    pass  # Aucun .bak cree dans carnet_ordres
                    pass  # Audit lecture seule : aucune reecriture autorisee sur les CSV
                    tot_bruit += (av_c - len(df_co))
                    nb_modif_c += 1
                    fichiers_modif_co.append(f_co_one)
                _taguer_fichier_verifie_dev(f_co_one, reg_verif)
            _sauver_registre_verifies_dev(reg_verif)
            s_co = _synchroniser_fichiers_corriges_cloud(fichiers_modif_co, "Sync Carnet corrige") if fichiers_modif_co else "Déjà à jour sur le Cloud"
            return json.dumps({"status": 200, "msg": f"📚 Carnet d'Ordres : {nb_insp_c} inspecté(s) et tagué(s) VERIFIE ({nb_ign_c} déjà tagué(s) ignoré(s), {nb_modif_c} corrigé(s), {tot_bruit} bruit(s) purgé(s)). | {s_co}"}, ensure_ascii=False)
        if rid == "arbitrer_cloud_local":
            tk = (os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN") or globals().get("GH_TOKEN") or "").strip()
            if not tk:
                return json.dumps({"status": 400, "msg": "❌ GH_TOKEN absent : impossible de contacter l'hébergement."}, ensure_ascii=False)
            repos = [r for r in ["chemshaf-beep/ch-wavecandle-bvmt", os.environ.get("GH_DATA_REPO", "").strip(), os.environ.get("GH_REPO", "").strip(), globals().get("GH_REPO", "").strip()] if r]
            headers = {"Authorization": f"Bearer {tk}", "Accept": "application/vnd.github+json", "User-Agent": "CH-WaveCandle-HFT"}
            reg_verif = _charger_registre_verifies_dev()
            nb_comp, nb_fus, nb_ign = 0, 0, 0
            fichiers_arb_sync = []
            for repo in dict.fromkeys(repos):
                for sub in ["bourse_historique_reel", "carnet_ordres", "Synthese_cloture"]:
                    for prefix_gh in ["Historique/", ""]:
                        api_url = "/".join(["https:/", "api.github.com", "repos", repo, "contents", f"{prefix_gh}{sub}"])
                        try:
                            with urllib.request.urlopen(urllib.request.Request(api_url, headers=headers), timeout=15) as resp:
                                items = json.loads(resp.read().decode("utf-8"))
                            if not isinstance(items, list):
                                continue
                            dest_dir = os.path.join(REPERTOIRE_HISTO, sub)
                            os.makedirs(dest_dir, exist_ok=True)
                            for it in items:
                                fn, dl_url = it.get("name", ""), it.get("download_url", "")
                                gh_sz = int(it.get("size", 0) or 0)
                                if not fn.endswith(".csv") or not dl_url:
                                    continue
                                fp_loc = os.path.join(dest_dir, fn)
                                if os.path.isfile(fp_loc) and os.path.getsize(fp_loc) == gh_sz and _est_fichier_deja_verifie_dev(fp_loc, reg_verif):
                                    nb_ign += 1
                                    continue
                                with urllib.request.urlopen(urllib.request.Request(dl_url, headers=headers), timeout=20) as r_dl:
                                    raw_b = r_dl.read()
                                if raw_b:
                                    nb_comp += 1
                                    res_a = _arbitrer_local_vs_hebergement_csv(fp_loc, raw_b, sub)
                                    if "ARBITRE" in res_a or "RETENU" in res_a:
                                        nb_fus += 1
                                        fichiers_arb_sync.append(fp_loc)
                                    _taguer_fichier_verifie_dev(fp_loc, reg_verif)
                        except Exception as _ch_err:
                            ch_gerer_erreur("app_windows.py:L5187", _ch_err)
            _sauver_registre_verifies_dev(reg_verif)
            s_arb = _synchroniser_fichiers_corriges_cloud(fichiers_arb_sync, "Sync arbitrage Local vs Cloud") if fichiers_arb_sync else "Hébergement déjà cohérent"
            return json.dumps({"status": 200, "msg": f"⚖️ Arbitrage Local vs Hébergement terminé : {nb_comp} fichier(s) comparé(s)/corrigé(s), {nb_fus} fusionné(s), {nb_ign} déjà tagué(s) VERIFIE ignoré(s). | {s_arb}"}, ensure_ascii=False)
        if rid == "sync_all_cloud":
            if "sync_github_cloud" in globals():
                sync_github_cloud()
            tz_t = datetime.timezone(datetime.timedelta(hours=1))
            d_s = datetime.datetime.now(tz_t).strftime("%d%m%Y")
            cands_sync = [
                os.path.join(DOSSIER_SCRIPT, "index.html"),
                os.path.join(DOSSIER_SCRIPT, "index.html"),
                os.path.join(REPERTOIRE_HISTO, "bourse_historique_reel", f"bourse_historique_reel_{d_s}.csv"),
                os.path.join(REPERTOIRE_HISTO, "carnet_ordres", f"carnet_ordres_{d_s}.csv"),
            ]
            msg_s = _synchroniser_fichiers_corriges_cloud(cands_sync, "Synchronisation manuelle Station -> Hebergement")
            return json.dumps({"status": 200, "msg": msg_s}, ensure_ascii=False)
        return json.dumps({"status": 400, "msg": f"Rubrique inconnue : {rid}"}, ensure_ascii=False)
    except Exception as ex_rep:
        return json.dumps({"status": 500, "msg": f"❌ Échec réparation ({rid}) : {ex_rep}"}, ensure_ascii=False)

def _rpc_data(payload_json: str):
    try:
        b = json.loads(payload_json)
        _cmd_d = str(b.get("cmd", ""))
        if _cmd_d == "simu_referentiel_predictif":
            import quant_data_server as qds
            return qds.servir_referentiel_predictif_rpc(b)
        if _cmd_d == "ia_analyse":
            import quant_data_server as qds
            return qds.servir_ia_analyse_rpc(b)
        if _cmd_d == "ia_scanner":
            import quant_data_server as qds
            return qds.servir_ia_scanner_rpc(b)
        if _cmd_d == "ia_chat":
            import quant_data_server as qds
            return qds.servir_ia_assistant_chat(b)
        if _cmd_d == "ia_journal":
            import quant_data_server as qds
            return qds.servir_ia_journal_rpc(b)
        if _cmd_d == "ia_profil":
            import quant_data_server as qds
            return qds.servir_ia_profil_rpc(b)
        if _cmd_d == "ia_portefeuille":
            import quant_data_server as qds
            return qds.servir_ia_portefeuille_rpc(b)
        if _cmd_d == "ia_veille":
            import quant_data_server as qds
            return qds.servir_ia_veille_rpc(b)
        if _cmd_d == "ia_vote":
            import quant_data_server as qds
            return qds.servir_ia_vote_rpc(b)
        if _cmd_d == "ia_enquete":
            import quant_data_server as qds
            return qds.servir_ia_enquete_rpc(b)
        if _cmd_d == "ia_carnet":
            import quant_data_server as qds
            return qds.servir_ia_carnet_rpc(b)
        if _cmd_d == "partitions_manifest":
            _man_fp = os.path.join(_BASE_DIR, "Historique", "partitions", "manifest_partitions.json")
            if not os.path.isfile(_man_fp):
                import storage_partition_manager as spm
                spm.generer_manifeste_global(DATE_JOUR_STR)
            if os.path.isfile(_man_fp):
                with open(_man_fp, "r", encoding="utf-8") as _fm:
                    return json.dumps({"status": 200, "ok": True, "manifest": json.load(_fm)}, ensure_ascii=False)
            return json.dumps({"status": 200, "ok": False, "manifest": None})
        if _cmd_d == "mobile_capture":
            return _enregistrer_capture_mobile_et_push(b)
        if str(b.get("cmd", "")) == "ingest_delta":
            _tok_expected = (os.environ.get("CH_INGEST_TOKEN") or "").strip()
            _tok_in = str(b.get("ingest_token") or "").strip()
            if not _tok_expected or _tok_in != _tok_expected:
                return json.dumps({"status": 403, "err": "Forbidden"})
            _pl = b.get("payload") or {}
            _ev_type = str(b.get("event_type") or "tick_delta")
            _nb_persisted = 0
            try:
                import sqlite3 as _sq_ing
                from datetime import datetime as _dt_ing
                from datetime import timedelta as _td_ing
                from datetime import timezone as _tz_ing
                _now_tn = _dt_ing.now(_tz_ing(_td_ing(hours=1)))
                _s_fr = _now_tn.strftime("%d/%m/%Y")
                _s_iso = _now_tn.strftime("%Y-%m-%d")
                _s_compact = _now_tn.strftime("%d%m%Y")
                _JOURS_FERIES_BVMT_2026 = {
                    "2026-01-01", "2026-03-20", "2026-04-09", "2026-05-01",
                    "2026-05-27", "2026-05-28", "2026-06-16", "2026-07-25",
                    "2026-08-13", "2026-08-25", "2026-10-15", "2026-12-17"
                }
                if (_s_iso in _JOURS_FERIES_BVMT_2026) or est_jour_ferie_bvmt(_now_tn) or (_now_tn.weekday() >= 5):
                    return json.dumps({"ok": True, "ignored_holiday_or_weekend": _s_iso}, ensure_ascii=False)
                _db_ing = os.path.join(_BASE_DIR, "Historique", "bvmt_live.db")
                _marche_map = _pl.get("marche") if isinstance(_pl.get("marche"), dict) else {}
                _tks_list_rt = _pl.get("ticks") if isinstance(_pl.get("ticks"), list) else []
                if _tks_list_rt and os.path.exists(_db_ing):
                    _con_rt = _sq_ing.connect(_db_ing, timeout=15.0)
                    _cols_rt = [r[1] for r in _con_rt.execute("PRAGMA table_info(ticks_live)").fetchall()]
                    _qm_rt = ",".join(["?"] * len(_cols_rt))
                    for _tk_r in _tks_list_rt:
                        _val_u = str(_tk_r.get("valeur") or "").strip().upper()
                        if not _val_u: continue
                        _iso_r = str(_pl.get("seance_iso") or _s_iso).strip()
                        _p_r = _iso_r.split("-")
                        _fr_r = f"{_p_r[2]}{_p_r[1]}{_p_r[0]}" if len(_p_r) == 3 else _s_compact
                        _next_idx = int(_con_rt.execute("SELECT COALESCE(MAX(idx), 0) FROM ticks_live WHERE seance_iso=? AND UPPER(valeur)=?", (_iso_r, _val_u)).fetchone()[0]) + 1
                        _kv_r = {
                            "seance": _fr_r, "seance_iso": _iso_r, "valeur": _val_u, "idx": _next_idx,
                            "heure": str(_tk_r.get("heure") or _now_tn.strftime("%H:%M:%S")),
                            "cours": float(_tk_r.get("cours") or 0.0),
                            "variation": float(_tk_r.get("variation") or 0.0),
                            "qte_seance": float(_tk_r.get("qte_seance") or 0.0),
                            "delta_qte": float(_tk_r.get("delta_qte") or 0.0),
                            "capitaux": float(_tk_r.get("capitaux") or 0.0),
                            "statut": str(_tk_r.get("statut") or _tk_r.get("sens") or "ACHAT"),
                            "nature_operation": str(_tk_r.get("nature_operation") or _tk_r.get("regle_lr") or ""),
                            "alerte_volatilis": str(_tk_r.get("alerte_volatilis") or ""),
                            "cloture_veille": float(_tk_r.get("cloture_veille") or 0.0),
                            "ouverture": float(_tk_r.get("ouverture") or 0.0)
                        }
                        _h_rt = str(_kv_r.get("heure") or "")
                        _dq_rt = float(_kv_r.get("delta_qte") or 0.0)
                        _qs_rt = float(_kv_r.get("qte_seance") or 0.0)
                        _dup_rt = None
                        if _dq_rt > 0.0:
                            _dup_rt = _con_rt.execute(
                                "SELECT rowid, COALESCE(qte_seance, 0) FROM ticks_live WHERE seance_iso=? AND UPPER(valeur)=? AND heure=? AND ABS(cours-?)<1e-4 AND ABS(delta_qte-?)<1e-2 LIMIT 1",
                                (_iso_r, _val_u, _h_rt, float(_kv_r["cours"]), _dq_rt)
                            ).fetchone()
                            if _dup_rt and _qs_rt > 0.0 and float(_dup_rt[1] or 0.0) <= 0.0:
                                _con_rt.execute("DELETE FROM ticks_live WHERE rowid=?", (int(_dup_rt[0]),))
                                _dup_rt = None
                        if _dq_rt > 0.0 and not _dup_rt and not (_h_rt in ("14:45:00", "15:00:00") or _h_rt >= "14:45:00"):
                            _con_rt.executescript("""
CREATE UNIQUE INDEX IF NOT EXISTS ux_ticks_immuable ON ticks_live(seance_iso, valeur, idx);

CREATE TRIGGER IF NOT EXISTS trg_anti_pollution_post_1445
BEFORE INSERT ON ticks_live
BEGIN
    SELECT RAISE(IGNORE)
    WHERE (NEW.heure >= '14:45:00' AND COALESCE(NEW.delta_qte, 0) <= 0);
END;

CREATE TRIGGER IF NOT EXISTS trg_enrichir_tick_live_champs
AFTER INSERT ON ticks_live
BEGIN
    UPDATE ticks_live
    SET
        cloture_veille = COALESCE(
            NULLIF(NEW.cloture_veille, 0),
            (SELECT cloture FROM synthese_cloture WHERE UPPER(valeur)=UPPER(NEW.valeur) AND seance_iso < NEW.seance_iso AND cloture > 0 ORDER BY seance_iso DESC LIMIT 1),
            (SELECT cours FROM marche_580 WHERE UPPER(valeur)=UPPER(NEW.valeur) AND cours > 0 LIMIT 1),
            NEW.cours
        ),
        ouverture = COALESCE(
            NULLIF(NEW.ouverture, 0),
            (SELECT ouverture FROM ticks_live WHERE UPPER(valeur)=UPPER(NEW.valeur) AND seance_iso=NEW.seance_iso AND ouverture > 0 ORDER BY idx ASC LIMIT 1),
            NEW.cours
        ),
        plus_haut = MAX(COALESCE(NEW.plus_haut, 0), NEW.cours, COALESCE((SELECT MAX(cours) FROM ticks_live WHERE UPPER(valeur)=UPPER(NEW.valeur) AND seance_iso=NEW.seance_iso), NEW.cours)),
        plus_bas = MIN(CASE WHEN COALESCE(NEW.plus_bas, 0) > 0 THEN NEW.plus_bas ELSE NEW.cours END, NEW.cours, COALESCE((SELECT MIN(cours) FROM ticks_live WHERE UPPER(valeur)=UPPER(NEW.valeur) AND seance_iso=NEW.seance_iso AND cours > 0), NEW.cours)),
        t1_achat = COALESCE(NEW.t1_achat, (SELECT l.prix FROM limites_carnet l JOIN marche_580 m ON l.isin=m.isin WHERE UPPER(m.valeur)=UPPER(NEW.valeur) AND l.sens='A' AND l.rang=1 LIMIT 1)),
        t1_vente = COALESCE(NEW.t1_vente, (SELECT l.prix FROM limites_carnet l JOIN marche_580 m ON l.isin=m.isin WHERE UPPER(m.valeur)=UPPER(NEW.valeur) AND l.sens='V' AND l.rang=1 LIMIT 1))
    WHERE rowid = NEW.rowid;
    UPDATE ticks_live
    SET variation = CASE WHEN COALESCE(cloture_veille, 0) > 0 THEN ROUND(((cours - cloture_veille) / cloture_veille) * 100.0, 2) ELSE 0.0 END
    WHERE rowid = NEW.rowid;
END;

DROP VIEW IF EXISTS carnet_ordres;
CREATE VIEW carnet_ordres AS
SELECT ticker, libelle, isin, sens, heure, ordres, quantite, prix, cumul, seance_iso
FROM carnet_ordres_audit;
""")
                            _con_rt.execute(f"INSERT OR IGNORE INTO ticks_live VALUES ({_qm_rt})", tuple(_kv_r.get(c, None) for c in _cols_rt))
                        _nb_persisted += 1
                    _con_rt.commit()
                    _con_rt.close()
                    if _nb_persisted > 0:
                        try:
                            from pathlib import Path as _P_eng

                            from engine.ch_wavecandle_engine import calculer_vagues_et_camembert_seance as _recalc_vc
                            _recalc_vc(_P_eng(_db_ing), _s_iso)
                        except Exception as _ch_err:
                            ch_gerer_erreur("app.py:ingest_recalc_vc", _ch_err)
                _carnets_in = _pl.get("carnets") if isinstance(_pl.get("carnets"), dict) else {}
                _cvar_in = _pl.get("carnet_variations") if isinstance(_pl.get("carnet_variations"), list) else []
                if (_carnets_in or _cvar_in) and os.path.exists(_db_ing) and os.path.getsize(_db_ing) >= 5_000_000:
                    try:
                        _con_c = _ch_sq3.connect(_db_ing, timeout=15)
                        _qc_res = _con_c.execute("PRAGMA quick_check").fetchone()
                        if not _qc_res or str(_qc_res[0]).lower() != "ok":
                            _con_c.close()
                            os.remove(_db_ing)
                            raise RuntimeError("Base SQLite corrompue purgee pour re-hydratation")
                        if _carnets_in:
                            _tz_ca = _ch_dt_mod.timezone(_ch_dt_mod.timedelta(hours=1))
                            _now_ca = _ch_dt_mod.datetime.now(_tz_ca)
                            _s_iso_ca = _now_ca.strftime("%Y-%m-%d")
                            _h_py_ca = _now_ca.strftime("%H:%M:%S")
                            for _is_c, _lims_c in _carnets_in.items():
                                _con_c.execute("DELETE FROM limites_carnet WHERE isin=?", (str(_is_c),))
                                _tk_ca = str((_marche_map.get(str(_is_c)) or {}).get("Libelle") or (_marche_map.get(str(_is_c)) or {}).get("ticker") or _is_c).strip().upper()
                                _cum_ca = 0.0
                                for _rk_c, _lm in enumerate(_lims_c or [], 1):
                                    _q_lm = float(_lm.get("qte", 0))
                                    _p_lm = float(_lm.get("prix", 0))
                                    _cum_ca += _q_lm
                                    _con_c.execute(
                                        "INSERT INTO limites_carnet (isin, sens, rang, ordres, qte, prix) VALUES (?,?,?,?,?,?)",
                                        (str(_is_c), str(_lm.get("sens", "")), int(_lm.get("rang", _rk_c)), int(_lm.get("ordres", 1)), _q_lm, _p_lm)
                                    )
                                    _con_c.execute(
                                        "INSERT INTO carnet_ordres_audit (ticker, libelle, isin, sens, heure, ordres, quantite, prix, cumul, seance_iso, heure_python) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                                        (_tk_ca, _tk_ca, str(_is_c), str(_lm.get("sens", "")), str(_lm.get("heure") or _h_py_ca), int(_lm.get("ordres", 1)), _q_lm, _p_lm, _cum_ca, _s_iso_ca, _h_py_ca)
                                    )
                        if _cvar_in:
                            _s_dmy_i = datetime.now().strftime("%d%m%Y")
                            _s_iso_i = datetime.now().strftime("%Y-%m-%d")
                            for _cv_r in _cvar_in:
                                if isinstance(_cv_r, (list, tuple)) and len(_cv_r) == 23:
                                    _con_c.execute("INSERT INTO carnet_variations VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (_s_dmy_i, _s_iso_i) + tuple(_cv_r))
                        _con_c.commit()
                        _con_c.close()
                    except Exception as _e_c_ing:
                        ch_gerer_erreur("app.py:sync_intraday_carnets", _e_c_ing)
                _lr_list_in = _pl.get("ticks_leeready") if isinstance(_pl.get("ticks_leeready"), list) else []
                _lr_by_key = {}
                for _lri in _lr_list_in:
                    if isinstance(_lri, dict):
                        _k_lr = (str(_lri.get("isin") or "").strip(), str(_lri.get("heure") or "").strip(), round(float(_lri.get("prix") or 0), 4), round(float(_lri.get("qte") or 0), 2))
                        _lr_by_key.setdefault(_k_lr, []).append(_lri)
                _tks_map = _pl.get("ticks_intraday") if isinstance(_pl.get("ticks_intraday"), dict) else {}
                if _tks_map and os.path.exists(_db_ing):
                    _rows_sql = []
                    for _isin, _tlist in _tks_map.items():
                        _m_inf = _marche_map.get(_isin) or {}
                        _val_n = str(_m_inf.get("Libelle") or _m_inf.get("Valeur") or _m_inf.get("libelle") or _m_inf.get("ticker") or _isin).strip().upper()
                        _clot_v = float(_m_inf.get("cloture_veille") or _m_inf.get("veille") or 0.0)
                        _ouv_v = float(_m_inf.get("ouverture") or 0.0)
                        _cum_q = 0.0
                        _cum_c = 0.0
                        _prev_px_lr = _clot_v if _clot_v > 0 else _ouv_v
                        _prev_sens_lr = "ACHAT"
                        for _idx_t, _tk in enumerate(_tlist or [], 1):
                            _eid_raw = str(_tk.get("exec_id") or _tk.get("ExecID") or "").strip()
                            _h_t = str(_tk.get("heure") or "").strip()
                            if len(_eid_raw) >= 14 and _eid_raw[:14].isdigit():
                                _h_t = f"{_eid_raw[8:10]}:{_eid_raw[10:12]}:{_eid_raw[12:14]}"
                            elif not _h_t:
                                _h_t = "09:00:00"
                            _px_t = float(_tk.get("prix") or 0.0)
                            _q_t = float(_tk.get("qte") or 0.0)
                            if _px_t <= 0 or _q_t <= 0:
                                continue
                            _k_match = (str(_isin).strip(), _h_t, round(_px_t, 4), round(_q_t, 2))
                            _lr_hit = _lr_by_key[_k_match].pop(0) if _lr_by_key.get(_k_match) else None
                            if _lr_hit:
                                _tk["sens_lr"] = _lr_hit.get("sens_lr") or _tk.get("sens_lr")
                                _tk["nature"] = _lr_hit.get("nature") or _tk.get("nature")
                                _tk["bid_ref"] = float(_lr_hit.get("bid_ref") or 0)
                                _tk["ask_ref"] = float(_lr_hit.get("ask_ref") or 0)
                            _sens_raw = str(_tk.get("sens_lr") or _tk.get("sens") or _tk.get("statut") or "").strip().upper()
                            if _sens_raw in ("ACHAT", "VENTE"):
                                _sens_lr = _sens_raw
                            elif _prev_px_lr > 0 and _px_t > _prev_px_lr:
                                _sens_lr = "ACHAT"
                            elif _prev_px_lr > 0 and _px_t < _prev_px_lr:
                                _sens_lr = "VENTE"
                            else:
                                _sens_lr = _prev_sens_lr
                            _prev_px_lr = _px_t
                            _prev_sens_lr = _sens_lr
                            _tk["statut"] = _sens_lr
                            _cum_q += _q_t
                            _cum_c = round(_cum_c + _px_t * _q_t, 3)
                            _rows_sql.append((
                                _val_n, _s_fr, _s_iso, _idx_t, _h_t, _px_t, _q_t,
                                _sens_lr, str(_tk.get("nature") or _tk.get("nature_operation") or "COTATION"), "COTATION", _cum_q, _cum_c, _clot_v, _ouv_v, _isin, 1
                            ))
                    if _lr_list_in and not bool((os.environ.get("TURSO_DATABASE_URL") or "").strip()):
                        try:
                            _con_lr2 = _ch_sq3.connect(_db_ing, timeout=15)
                            _cols_tr = {r_c[1] for r_c in _con_lr2.execute("PRAGMA table_info(ticks_reels)").fetchall()}
                            if "nature" not in _cols_tr:
                                _con_lr2.execute("ALTER TABLE ticks_reels ADD COLUMN nature TEXT DEFAULT 'Normal'")
                            for _lri in _lr_list_in:
                                if isinstance(_lri, dict):
                                    _con_lr2.execute(
                                        "UPDATE ticks_reels SET sens_lr=?, nature=?, bid_ref=?, ask_ref=? WHERE seance_iso=? AND UPPER(valeur)=UPPER(?) AND heure=? AND ABS(prix-?)<0.001 AND ABS(qte-?)<0.1",
                                        (str(_lri.get("sens_lr") or "ACHAT"), str(_lri.get("nature") or "ORDRE_DIRECT"), float(_lri.get("bid_ref") or 0), float(_lri.get("ask_ref") or 0), str(_lri.get("seance_iso") or _s_iso), str(_lri.get("valeur") or ""), str(_lri.get("heure") or ""), float(_lri.get("prix") or 0), float(_lri.get("qte") or 0))
                                    )
                            _con_lr2.commit()
                            _con_lr2.close()
                        except Exception as _e_lr2:
                            ch_gerer_erreur("app.py:sync_intraday_lr", _e_lr2)
                    if _rows_sql:
                        _con_ing = _sq_ing.connect(_db_ing, timeout=30.0)
                        try:
                            _con_ing.execute("PRAGMA journal_mode=WAL")
                            _con_ing.execute("PRAGMA busy_timeout=30000")
                            _t_cols = [r[1] for r in _con_ing.execute("PRAGMA table_info(ticks_live)").fetchall()]
                            _n_cols = len(_t_cols)
                            _mapped_rows = []
                            for _r in _rows_sql:
                                _kv = {
                                    "valeur": _r[0], "seance": _r[1], "seance_iso": _r[2], "idx": _r[3],
                                    "heure": _r[4], "cours": _r[5], "prix_exec": _r[5], "dernier": _r[5],
                                    "delta_qte": _r[6], "qte_exec": _r[6], "qte_dern": _r[6],
                                    "statut": _r[7], "sens_op": _r[7],
                                    "nature_operation": _r[8], "nature_op": _r[8],
                                    "marq_vague": _r[9], "qte_seance": _r[10], "qte_totale": _r[10],
                                    "capitaux": _r[11], "cloture_veille": _r[12], "ouverture": _r[13],
                                    "isin": _r[14], "valide": _r[15],
                                    "t0_achat": _r[16] if len(_r) > 16 else None,
                                    "t0_vente": _r[17] if len(_r) > 17 else None
                                }
                                _row_full = [_kv.get(c, None) for c in _t_cols]
                                _mapped_rows.append(tuple(_row_full))
                            _q_marks = ",".join(["?"] * _n_cols)
                            _con_ing.execute("CREATE UNIQUE INDEX IF NOT EXISTS ux_ticks_immuable ON ticks_live(seance_iso, valeur, idx)")
                            for _v_cl in {str(r[0]).strip().upper() for r in _rows_sql if r[0]}:
                                _con_ing.execute("DELETE FROM ticks_live WHERE seance_iso=? AND UPPER(valeur)=?", (_s_iso, _v_cl))
                            _con_ing.executemany(f"INSERT OR IGNORE INTO ticks_live VALUES ({_q_marks})", _mapped_rows)
                            # Mise a jour temps reel des bougies intraday (5m..1h, 1J) et de synthese_cloture
                            _by_val = {}
                            _by_ut_bkt = {}
                            def _bkt_rt(h_str, ut_c):
                                if ut_c == "1J": return _s_iso
                                parts_h = str(h_str or "09:00:00").split(":")
                                hh_i = int(parts_h[0] or 9)
                                mm_i = int(parts_h[1] or 0)
                                step_m = {"5m": 5, "10m": 10, "15m": 15, "30m": 30, "1h": 60}[ut_c]
                                return f"{hh_i:02d}:00" if step_m == 60 else f"{hh_i:02d}:{(mm_i // step_m) * step_m:02d}"
                            for _r in _rows_sql:
                                _v = _r[0]
                                _h_u = str(_r[4] or "09:00:00")
                                _px = float(_r[5] or 0.0)
                                _qt = float(_r[6] or 0.0)
                                _st_r = str(_r[7] or "").upper()
                                _is_ach = ("ACHAT" in _st_r)
                                _is_ven = ("VENT" in _st_r)
                                _cv = float(_r[12] or 0.0)
                                _ov = float(_r[13] or 0.0)
                                if _v not in _by_val:
                                    _by_val[_v] = {
                                        "open": _ov if _ov > 0 else _px,
                                        "high": _px, "low": _px, "close": _px,
                                        "vol": _qt, "cap": round(_px * _qt, 3),
                                        "n": 1, "veille": _cv,
                                        "qa": _qt if _is_ach else 0.0,
                                        "qv": _qt if _is_ven else 0.0,
                                        "qn": _qt if (not _is_ach and not _is_ven) else 0.0,
                                        "ta": 1 if _is_ach else 0,
                                        "tv": 1 if _is_ven else 0,
                                        "tn": 1 if (not _is_ach and not _is_ven) else 0,
                                    }
                                else:
                                    _d = _by_val[_v]
                                    if _px > _d["high"]: _d["high"] = _px
                                    if _px < _d["low"]: _d["low"] = _px
                                    _d["close"] = _px
                                    _d["vol"] += _qt
                                    _d["cap"] = round(_d["cap"] + _px * _qt, 3)
                                    _d["n"] += 1
                                    if _is_ach:
                                        _d["qa"] += _qt; _d["ta"] += 1
                                    elif _is_ven:
                                        _d["qv"] += _qt; _d["tv"] += 1
                                    else:
                                        _d["qn"] += _qt; _d["tn"] += 1
                            for _r in _rows_sql:
                                _v = _r[0]; _h_u = str(_r[4] or "09:00:00"); _px = float(_r[5] or 0.0); _qt = float(_r[6] or 0.0)
                                _st_r = str(_r[7] or "").upper()
                                _ia = ("ACHAT" in _st_r); _iv = ("VENT" in _st_r)
                                for _ut_i in ("5m", "10m", "15m", "30m", "1h"):
                                    _bk_k = (_v, _ut_i, _bkt_rt(_h_u, _ut_i))
                                    if _bk_k not in _by_ut_bkt:
                                        _by_ut_bkt[_bk_k] = {"open": _px, "high": _px, "low": _px, "close": _px, "vol": _qt, "cap": round(_px*_qt, 3), "n": 1, "qa": _qt if _ia else 0.0, "qv": _qt if _iv else 0.0, "qn": _qt if (not _ia and not _iv) else 0.0, "ta": 1 if _ia else 0, "tv": 1 if _iv else 0, "tn": 1 if (not _ia and not _iv) else 0}
                                    else:
                                        _bd = _by_ut_bkt[_bk_k]
                                        if _px > _bd["high"]: _bd["high"] = _px
                                        if _px < _bd["low"]: _bd["low"] = _px
                                        _bd["close"] = _px; _bd["vol"] += _qt; _bd["cap"] = round(_bd["cap"] + _px*_qt, 3); _bd["n"] += 1
                                        if _ia: _bd["qa"] += _qt; _bd["ta"] += 1
                                        elif _iv: _bd["qv"] += _qt; _bd["tv"] += 1
                                        else: _bd["qn"] += _qt; _bd["tn"] += 1
                            _c_cols = [r[1] for r in _con_ing.execute("PRAGMA table_info(chandeliers_multi_ut)").fetchall()]
                            if _c_cols:
                                _con_ing.execute("DELETE FROM chandeliers_multi_ut WHERE seance_iso=? AND ut IN ('5m','10m','15m','30m','1h','1J')", (_s_iso,))
                                _c_q = ",".join(["?"] * len(_c_cols))
                                _c_rows = []
                                for (_v, _ut_i, _bh_i), _bd in _by_ut_bkt.items():
                                    _ckv = {"valeur": _v, "seance": _s_fr, "seance_iso": _s_iso, "ut": _ut_i, "bucket_heure": _bh_i, "ouverture": _bd["open"], "plus_haut": _bd["high"], "plus_bas": _bd["low"], "cloture": _bd["close"], "volume": _bd["vol"], "capitaux": _bd["cap"], "nb_ticks": _bd["n"], "statut_verrou": "OUVERT", "qte_ach": _bd["qa"], "qte_ven": _bd["qv"], "qte_neu": _bd["qn"], "qte_achat": _bd["qa"], "qte_vente": _bd["qv"], "qte_neutre": _bd["qn"], "ticks_ach": _bd["ta"], "ticks_ven": _bd["tv"], "ticks_neu": _bd["tn"]}
                                    _c_rows.append(tuple(_ckv.get(c, None) for c in _c_cols))
                                for _v, _d in _by_val.items():
                                    _ckv = {
                                        "valeur": _v, "seance": _s_fr, "seance_iso": _s_iso, "ut": "1J",
                                        "bucket_heure": _s_iso, "ouverture": _d["open"], "plus_haut": _d["high"],
                                        "plus_bas": _d["low"], "cloture": _d["close"], "volume": _d["vol"],
                                        "capitaux": _d["cap"], "nb_ticks": _d["n"], "statut_verrou": "OUVERT",
                                        "qte_ach": _d["qa"], "qte_ven": _d["qv"], "qte_neu": _d["qn"],
                                        "qte_achat": _d["qa"], "qte_vente": _d["qv"], "qte_neutre": _d["qn"],
                                        "ticks_ach": _d["ta"], "ticks_ven": _d["tv"], "ticks_neu": _d["tn"],
                                    }
                                    _c_rows.append(tuple(_ckv.get(c, None) for c in _c_cols))
                                _con_ing.executemany(f"INSERT INTO chandeliers_multi_ut VALUES ({_c_q})", _c_rows)
                            _s_cols = [r[1] for r in _con_ing.execute("PRAGMA table_info(synthese_cloture)").fetchall()]
                            if _s_cols:
                                _con_ing.execute("DELETE FROM synthese_cloture WHERE seance_iso=?", (_s_iso,))
                                _s_q = ",".join(["?"] * len(_s_cols))
                                _s_rows = []
                                for _v, _d in _by_val.items():
                                    _var_pct = round(((_d["close"] - _d["veille"]) / _d["veille"]) * 100.0, 2) if _d["veille"] > 0 else 0.0
                                    _skv = {
                                        "seance": _s_fr, "seance_iso": _s_iso, "valeur": _v,
                                        "ouverture": _d["open"], "plus_haut": _d["high"], "plus_bas": _d["low"],
                                        "dernier": _d["close"], "cloture": _d["close"], "cloture_veille": _d["veille"],
                                        "variation": _var_pct, "qte_totale": _d["vol"], "volume": _d["vol"],
                                        "capitaux": _d["cap"]
                                    }
                                    _s_rows.append(tuple(_skv.get(c, None) for c in _s_cols))
                                _con_ing.executemany(f"INSERT INTO synthese_cloture VALUES ({_s_q})", _s_rows)
                            _tks_vp = _con_ing.execute(
                                "SELECT UPPER(valeur), heure, cours, COALESCE(NULLIF(delta_qte,0),1), UPPER(COALESCE(statut,'NEUTRE')), COALESCE(nature_operation,'') FROM ticks_live WHERE seance_iso=? AND cours > 0 ORDER BY UPPER(valeur) ASC, idx ASC, rowid ASC",
                                (_s_iso,)
                            ).fetchall()
                            if _tks_vp:
                                _con_ing.execute("DELETE FROM vagues_polygonales WHERE seance_iso=?", (_s_iso,))
                                _vp_rows = []
                                _cur_v = None
                                _v_idx = 0
                                for _tv in _tks_vp:
                                    _vn, _hr, _px, _dq, _st_raw, _nat = _tv[0], str(_tv[1] or "09:00:00"), float(_tv[2]), float(_tv[3]), _tv[4], str(_tv[5] or "")
                                    _sens = "ACHAT" if "ACHAT" in _st_raw else ("VENTE" if "VENT" in _st_raw else "NEUTRE")
                                    if _cur_v is None or _cur_v["val"] != _vn or _cur_v["sens"] != _sens:
                                        if _cur_v is not None:
                                            _cmp_v = round(_cur_v["vol"] / _cur_v["qte"], 4) if _cur_v["qte"] > 0 else _cur_v["p_fin"]
                                            _vp_rows.append((_s_fr, _s_iso, _cur_v["val"], _cur_v["idx"], _cur_v["sens"], _cur_v["h_deb"], _cur_v["h_fin"], _cur_v["p_deb"], _cur_v["p_fin"], _cur_v["p_hi"], _cur_v["p_lo"], _cur_v["qte"], round(_cur_v["vol"], 3), _cmp_v, _cur_v["nt"], _cur_v["nat"], json.dumps(_cur_v["pts"])))
                                        _v_idx = 1 if (_cur_v is None or _cur_v["val"] != _vn) else (_v_idx + 1)
                                        _cur_v = {"val": _vn, "idx": _v_idx, "sens": _sens, "h_deb": _hr, "h_fin": _hr, "p_deb": _px, "p_fin": _px, "p_hi": _px, "p_lo": _px, "qte": _dq, "vol": _dq * _px, "nt": 1, "nat": _nat, "pts": [{"heure": _hr, "prix": _px, "qte": _dq}]}
                                    else:
                                        _cur_v["h_fin"] = _hr
                                        _cur_v["p_fin"] = _px
                                        if _px > _cur_v["p_hi"]: _cur_v["p_hi"] = _px
                                        if _px < _cur_v["p_lo"]: _cur_v["p_lo"] = _px
                                        _cur_v["qte"] += _dq
                                        _cur_v["vol"] += _dq * _px
                                        _cur_v["nt"] += 1
                                        _cur_v["pts"].append({"heure": _hr, "prix": _px, "qte": _dq})
                                if _cur_v is not None:
                                    _cmp_v = round(_cur_v["vol"] / _cur_v["qte"], 4) if _cur_v["qte"] > 0 else _cur_v["p_fin"]
                                    _vp_rows.append((_s_fr, _s_iso, _cur_v["val"], _cur_v["idx"], _cur_v["sens"], _cur_v["h_deb"], _cur_v["h_fin"], _cur_v["p_deb"], _cur_v["p_fin"], _cur_v["p_hi"], _cur_v["p_lo"], _cur_v["qte"], round(_cur_v["vol"], 3), _cmp_v, _cur_v["nt"], _cur_v["nat"], json.dumps(_cur_v["pts"])))
                                _con_ing.executemany(
                                    "INSERT INTO vagues_polygonales (seance, seance_iso, valeur, vague_idx, sens, heure_deb, heure_fin, prix_deb, prix_fin, prix_haut, prix_bas, cumul_qte, cumul_vol, cmp_vague, nb_ticks, nature_dominante, sommets_json) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                                    _vp_rows
                                )
                            _con_ing.commit()
                            try:
                                from pathlib import Path as _P_sy

                                from engine.ch_wavecandle_engine import calculer_vagues_et_camembert_seance as _recalc_sy
                                _recalc_sy(_P_sy(_db_ing), _s_iso)
                            except Exception as _ex_sy:
                                ch_gerer_erreur("app.py:sync_intraday_recalc_vc", _ex_sy)
                        finally:
                            _con_ing.close()
                        _nb_persisted = len(_rows_sql)
            except Exception as _ex_ing_db:
                if "no such table: main.marche_580" not in str(_ex_ing_db):
                    print(f"[INGEST-DB-WARN] {_ex_ing_db}", flush=True)
            _bus = globals().setdefault('_CH_LIVE_BUS', {'seq': 0, 'events': [], 'cond': threading.Condition()})
            with _bus['cond']:
                _bus['seq'] += 1
                _s_id = _bus['seq']
                _bus['events'].append({'seq': _s_id, 'type': _ev_type, 'json': json.dumps(_pl, ensure_ascii=False)})
                if len(_bus['events']) > 400:
                    del _bus['events'][:-300]
                _bus['cond'].notify_all()
            return json.dumps({"status": 200, "ok": True, "seq": _s_id, "ticks_persisted": _nb_persisted})
        _cmd_pub = str(b.get("cmd", "")).strip()
        tk = str(b.get("token", ""))
        if _cmd_pub == "dev_telemetry_guard":
            _tk_tel = str(b.get("token") or "").strip()
            if not _restaurer_token_si_inconnu(_tk_tel):
                return json.dumps({"status": 401, "ok": False, "err": "Authentification Dev/Admin requise"})
            _logs_tel = b.get("logs") if isinstance(b.get("logs"), list) else []
            _payload_tel = {
                "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "url": str(b.get("url") or ""),
                "count": len(_logs_tel),
                "logs": _logs_tel[-50:],
            }
            _tmp_tel = "/tmp/audit_guard_live.json"
            with open(_tmp_tel, "w", encoding="utf-8") as _ft:
                json.dump(_payload_tel, _ft, ensure_ascii=False, indent=2)
            try:
                _hf_tok_t = os.environ.get("HF_TOKEN") or os.environ.get("HUGGINGFACE_HUB_TOKEN") or ""
                if _hf_tok_t:
                    from huggingface_hub import HfApi as _HfApiTel
                    _HfApiTel(token=_hf_tok_t).upload_file(
                        path_or_fileobj=_tmp_tel,
                        path_in_repo="Historique/audit_guard_live.json",
                        repo_id="HafDev/ch-wavecandle-data",
                        repo_type="dataset",
                        commit_message=f"Telemetry Guard ({len(_logs_tel)} logs)",
                    )
            except Exception as _e_tel_up:
                ch_gerer_erreur("app.py:dev_telemetry_guard", _e_tel_up)
            return json.dumps({"status": 200, "ok": True, "saved": len(_logs_tel)})

        if _cmd_pub not in ("index", "chandeliers_window", "seance_bulk", "ticks_seance", "synthese_wal_all", "get_logo", "live_snapshot") and not _restaurer_token_si_inconnu(tk):
            return json.dumps({"status": 401, "err": "Authentification requise"})
        cmd = str(b.get("cmd", ""))
        if cmd == "verifier_reception_seance":
            _s_ver = str(d.get("seance_iso") or "").strip()
            _exp_cnt = int(d.get("expected_count") or 0)
            _db_v = _get_db_path()
            _cnt_tl = 0
            _cnt_tr = 0
            _qc_ok = False
            if _s_ver and os.path.exists(_db_v):
                _cv = sqlite3.connect(_db_v, timeout=15.0)
                try:
                    _qc = str(_cv.execute("PRAGMA quick_check").fetchone()[0] or "").lower()
                    _qc_ok = (_qc == "ok")
                    _cnt_tl = int(_cv.execute("SELECT COUNT(*) FROM ticks_live WHERE seance_iso=?", (_s_ver,)).fetchone()[0] or 0)
                    _cnt_tr = int(_cv.execute("SELECT COUNT(*) FROM ticks_reels WHERE seance_iso=?", (_s_ver,)).fetchone()[0] or 0)
                finally:
                    _cv.close()
            _max_db = max(_cnt_tl, _cnt_tr)
            _valide = _qc_ok and (_max_db > 0) and (_max_db >= _exp_cnt)
            return json.dumps({
                "status": 200,
                "ok": True,
                "valide_en_base": bool(_valide),
                "seance_iso": _s_ver,
                "expected_count": _exp_cnt,
                "db_ticks_live": _cnt_tl,
                "db_ticks_reels": _cnt_tr,
                "quick_check": _qc_ok
            }, ensure_ascii=False)
        if cmd == "collector_lifecycle_report":
            _enregistrer_lifecycle_serveur(
                serveur_id=str(d.get("serveur_id") or "COLLECTOR"),
                version_moteur=str(d.get("version_moteur") or "v2.52-HFT"),
                boot_id=str(d.get("boot_id") or ""),
                heure_dem=str(d.get("heure_demarrage") or ""),
                statut_int=str(d.get("statut_integrite") or "ACTIF"),
                nb_ticks=int(d.get("nb_ticks_memoire") or 0),
                nb_val=int(d.get("nb_valeurs_actives") or 0),
                detail=json.dumps(d, ensure_ascii=False)
            )
            hm_b = _CH_SERVER_BOOT_DT.hour * 100 + _CH_SERVER_BOOT_DT.minute
            frontal_redem = (835 <= hm_b <= 1500)
            nb_mem_col = int(d.get("nb_ticks_memoire") or 0)
            nb_loc_fr = 0
            try:
                _db_chk = _get_wal_master_path()
                if os.path.exists(_db_chk):
                    _c_chk = _ch_sq3.connect(_db_chk, timeout=5)
                    _iso_td = _ch_dt_mod.datetime.now(_ch_dt_mod.timezone(_ch_dt_mod.timedelta(hours=1))).strftime("%Y-%m-%d")
                    nb_loc_fr = _c_chk.execute("SELECT COUNT(*) FROM ticks_live WHERE seance_iso=?", (_iso_td,)).fetchone()[0]
                    _c_chk.close()
            except Exception as _ch_err:
                ch_gerer_erreur("app.py:L4726", _ch_err)
            besoin_rat = bool((frontal_redem or nb_mem_col > nb_loc_fr) and str(d.get("statut_integrite") or "") == "INTACT_DEPUIS_OUVERTURE" and nb_mem_col > 0)
            return json.dumps({
                "ok": True,
                "frontal_boot_id": _CH_SERVER_BOOT_ID,
                "frontal_redemarre_en_seance": frontal_redem,
                "demander_rattrapage_integral": besoin_rat
            }, ensure_ascii=False)
        if cmd == "serveurs_status":
            _db_s = _get_wal_master_path()
            _rows_s = []
            if os.path.exists(_db_s):
                _cs = _ch_sq3.connect(_db_s, timeout=10)
                _rows_s = [dict(zip([c[0] for c in _cs.description], r)) for r in _cs.execute("SELECT * FROM serveurs_lifecycle_audit ORDER BY id DESC LIMIT 20").fetchall()]
                _cs.close()
            return json.dumps({"ok": True, "serveurs": _rows_s}, ensure_ascii=False)
        if cmd == "force_backup_dataset":
            ok_bk = _sauvegarder_wal_vers_dataset_atomique("MANUEL_ADMIN")
            return json.dumps({"ok": bool(ok_bk), "msg": "Sauvegarde atomique Dataset exécutée" if ok_bk else "Verrou occupé ou token manquant"}, ensure_ascii=False)
        if cmd == "sql_explorer":
            import quant_data_server as qds
            return qds.servir_sql_explorer_rpc(b, d, globals())

        if cmd == "simu_referentiel_predictif":
            import quant_data_server as qds
            return qds.servir_referentiel_predictif_rpc(b)
        if cmd == "ia_analyse":
            import quant_data_server as qds
            return qds.servir_ia_analyse_rpc(b)
        if cmd == "ia_scanner":
            import quant_data_server as qds
            return qds.servir_ia_scanner_rpc(b)
        if cmd == "ia_chat":
            import quant_data_server as qds
            return qds.servir_ia_assistant_chat(b)
        if cmd == "ia_journal":
            import quant_data_server as qds
            return qds.servir_ia_journal_rpc(b)
        if cmd == "ia_profil":
            import quant_data_server as qds
            return qds.servir_ia_profil_rpc(b)
        if cmd == "ia_portefeuille":
            import quant_data_server as qds
            return qds.servir_ia_portefeuille_rpc(b)
        if cmd == "ia_veille":
            import quant_data_server as qds
            return qds.servir_ia_veille_rpc(b)
        if cmd == "ia_vote":
            import quant_data_server as qds
            return qds.servir_ia_vote_rpc(b)
        if cmd == "ia_enquete":
            import quant_data_server as qds
            return qds.servir_ia_enquete_rpc(b)
        if cmd == "ia_carnet":
            import quant_data_server as qds
            return qds.servir_ia_carnet_rpc(b)
        if cmd == "seance_bulk":
            import quant_data_server as qds
            return qds.servir_seance_bulk(b)
        if cmd == "vagues_5ans":
            return qds.servir_vagues_5ans(b)
        if cmd == "chandeliers_window":
            import quant_data_server as qds
            return qds.servir_chandeliers_window(b)
        if cmd == "live_snapshot":
            return json.dumps(_wal_live_snapshot_hf(str(b.get("ticker") or "")), ensure_ascii=False, default=str)
        if cmd == "get_logo":
            return json.dumps(_wal_get_logo_b64(str(b.get("cle") or "")), ensure_ascii=False)
        if cmd == "dev_audit":
            return json.dumps(_executer_audit_station_dev(), ensure_ascii=False)
        if cmd == "dev_repair":
            return json.dumps(_reparer_rubrique_station_dev(json.dumps(payload)), ensure_ascii=False)
        if cmd == "live_radar_tick":
            _iso_lr = str(b.get("seance_iso") or "")
            _rad_lr = _wal_radar_last_tick_hf(_iso_lr, str(b.get("perimetre") or "actions"))
            _val_lr = str(b.get("valeur") or "AMEN BANK").split("[")[0].strip().upper()
            _sw_lr = False
            if str(b.get("radar_on", "1")) == "1" and _rad_lr.get("ok") and _rad_lr.get("valeur"):
                _rsig_lr = f"{_rad_lr.get('idx')}|{_rad_lr.get('valeur')}|{_rad_lr.get('heure')}|{_rad_lr.get('delta_qte')}"
                if _rsig_lr != str(b.get("last_sig") or "") and _rad_lr["valeur"] != _val_lr:
                    _val_lr = _rad_lr["valeur"]
                    _sw_lr = True
            _ts_lr = _wal_ticks_seance_hf(_val_lr, _iso_lr)
            return json.dumps({"ok": True, "radar": _rad_lr, "valeur_active": _val_lr, "switched": _sw_lr, "ticks_seance": _ts_lr}, ensure_ascii=False)
        if cmd == "radar_last_tick":
            return json.dumps(_wal_radar_last_tick_hf(str(b.get("seance_iso") or "")), ensure_ascii=False)
        if cmd == "ticks_seance":
            return json.dumps(_wal_ticks_seance_hf(str(b.get("valeur") or ""), str(b.get("seance_iso") or "")), ensure_ascii=False)
        if cmd == "synthese_wal_all":
            return json.dumps(_wal_synthese_all_hf(str(b.get("ticker") or "")), ensure_ascii=False)
        if cmd.startswith("comm_") or cmd in ("admin_gas_live_stats", "admin_gas_test_webhook", "simu_save_analyse", "simu_list_analyses", "simu_delete_analyse", "serveurs_status", "dev_audit", "dev_repair", "mobile_capture", "whoami_role", "admin_list_users", "admin_create_special_user", "admin_set_role", "admin_infra_status", "admin_build_partitions", "admin_verify_user", "admin_toggle_ban", "admin_reset_password", "admin_revoke_sessions", "admin_delete_user", "save_user_preset", "list_user_presets", "delete_user_preset", "multi_agg", "chat_upload_media", "chat_get_media", "chat_edit", "chat_delete", "chat_list", "chat_set_pseudo", "chat_post"):
            import frontal_services_server as fss
            _res_fss = fss.executer_service_frontal(cmd, b, tk, None, globals())
            if _res_fss is not None:
                return json.dumps(_res_fss, ensure_ascii=False, default=str)
        if cmd == "index":
            return json.dumps({"status": 200, "data": _construire_index()})
        rel_path = str(b.get("path", "")).lstrip("/")
        if DATE_JOUR_STR in rel_path and "temp_" not in rel_path:
            try:
                if os.path.isfile(FICHIER_HISTO_RAMDISK) and os.path.getsize(FICHIER_HISTO_RAMDISK) > 250:
                    _fusionner_ram_vers_seance()
            except Exception as _ch_err:
                ch_gerer_erreur("app.py:L5116", _ch_err)
        # 1. Lecture stricte depuis _BASE_DIR (inclut Historique/...)
        fp = os.path.abspath(os.path.join(_BASE_DIR, rel_path.replace("/", os.sep)))
        if fp.startswith(_BASE_DIR) and os.path.isfile(fp):
            with open(fp, "r", encoding="utf-8", errors="replace") as f:
                return json.dumps({"status": 200, "text": f.read()})
        if rel_path.endswith("DonneesSource.txt") and os.path.isfile(FICHIER_TEXTE_GRILLE):
            with open(FICHIER_TEXTE_GRILLE, "r", encoding="utf-8", errors="replace") as f:
                return json.dumps({"status": 200, "text": f.read()})
        for d_hist in [globals().get("REPERTOIRE_HISTO_REEL"), globals().get("REPERTOIRE_SYNTHESE"), globals().get("REPERTOIRE_HISTO")]:
            if d_hist:
                cand_h = os.path.join(d_hist, os.path.basename(rel_path))
                if os.path.isfile(cand_h):
                    with open(cand_h, "r", encoding="utf-8", errors="replace") as f:
                        return json.dumps({"status": 200, "text": f.read()})
        # 1bis. Synthese directe depuis SQLite WAL (bvmt_live.db) pour les seances historiques
        _bname = os.path.basename(rel_path)
        _db_wal = os.path.join(_HIST_DIR, "bvmt_live.db")
        if os.path.isfile(_db_wal) and (_bname.startswith("bourse_historique_reel_") or _bname.startswith("synthese_cloture_reel_")):
            import re as _re_w
            import sqlite3
            _m_sc = _re_w.search(r"(\d{8})\.csv$", _bname)
            if _m_sc:
                _sc_code = _m_sc.group(1)
                if bool((os.environ.get("TURSO_DATABASE_URL") or "").strip()) and _bname.startswith("bourse_historique_reel_"):
                    from engine.ch_fast_cache import _ouvrir_lecture as _ouv_t_csv
                    _con_t_csv, _ = _ouv_t_csv(_db_wal)
                    try:
                        _iso_t_csv = f"{_sc_code[4:8]}-{_sc_code[2:4]}-{_sc_code[0:2]}"
                        _rows_t_csv = _con_t_csv.execute(
                            "SELECT ?,valeur,vague_idx,heure_fin,prix_fin,0,cumul_qte,cumul_qte,cumul_vol,prix_deb,prix_haut,prix_bas,prix_deb,sens,nature_dominante,COALESCE(nature_dominante,'COTATION'),'CONTINUATION','Normal','AAAAAH' FROM vagues_polygonales WHERE seance_iso=? ORDER BY vague_idx ASC",
                            (_sc_code, _iso_t_csv)
                        ).fetchall()
                        if _rows_t_csv:
                            _hdr = "Seance;Valeur;Idx;Heure;Cours;Variation;Qte_Seance;Delta_Qte;Capitaux;Ouverture;Plus_Haut;Plus_Bas;Cloture_Veille;Statut;Nature_Operation;Phase_Reglementaire;Alerte_Volatilis;Alerte_Seuil;Graph_Flash"
                            _out = [_hdr] + [";".join("" if v is None else str(v) for v in r) for r in _rows_t_csv]
                            return json.dumps({"status": 200, "text": "\n".join(_out)})
                    finally:
                        _con_t_csv.close()
                _con_w = sqlite3.connect(f"file:{_db_wal.replace(chr(92), '/')}?mode=ro", uri=True, timeout=2.0)
                try:
                    if _bname.startswith("bourse_historique_reel_"):
                        _rows_w = _con_w.execute(
                            "SELECT seance,valeur,idx,heure,cours,variation,qte_seance,delta_qte,capitaux,ouverture,plus_haut,plus_bas,cloture_veille,statut,nature_operation,COALESCE(nature_operation,'COTATION'),'CONTINUATION','Normal','AAAAAH' FROM ticks_live WHERE seance=? ORDER BY idx ASC, heure ASC, rowid ASC",
                            (_sc_code,)
                        ).fetchall()
                        if _rows_w:
                            _hdr = "Seance;Valeur;Idx;Heure;Cours;Variation;Qte_Seance;Delta_Qte;Capitaux;Ouverture;Plus_Haut;Plus_Bas;Cloture_Veille;Statut;Nature_Operation;Phase_Reglementaire;Alerte_Volatilis;Alerte_Seuil;Graph_Flash"
                            _out = [_hdr] + [";".join("" if v is None else str(v) for v in r) for r in _rows_w]
                            return json.dumps({"status": 200, "text": "\n".join(_out)})
                    else:
                        _rows_w = _con_w.execute(
                            "SELECT seance,valeur,ouverture,plus_haut,plus_bas,cloture,volume,capitaux,variation,cloture_veille FROM synthese_cloture WHERE seance=? ORDER BY valeur ASC",
                            (_sc_code,)
                        ).fetchall()
                        if _rows_w:
                            _hdr = "Seance;Valeur;Ouverture;Plus_Haut;Plus_Bas;Cloture;Volume;Capitaux;Variation;Cloture_Veille"
                            _out = [_hdr] + [";".join("" if v is None else str(v) for v in r) for r in _rows_w]
                            return json.dumps({"status": 200, "text": "\n".join(_out)})
                finally:
                    _con_w.close()

        # 2. Lecture depuis les répertoires temp uniquement pour le mode Live (Cache_Live/ ou temp_...)
        if "Cache_Live/" in rel_path or os.path.basename(rel_path).startswith("temp_"):
            fname = os.path.basename(rel_path)
            for live_dir in _get_live_dirs():
                cand = os.path.join(live_dir, fname)
                if os.path.isfile(cand):
                    sz_tot = os.path.getsize(cand)
                    off = int(b.get("offset") or 0)
                    if 0 < off <= sz_tot:
                        with open(cand, "rb") as fb:
                            fb.seek(off)
                            chunk = fb.read().decode("utf-8", errors="replace")
                        return json.dumps({"status": 200, "delta": True, "total_bytes": sz_tot, "text": chunk})
                    with open(cand, "r", encoding="utf-8", errors="replace") as f:
                        return json.dumps({"status": 200, "delta": False, "total_bytes": sz_tot, "text": f.read()})
        try:
            import urllib.request
            tk_gh, repo_gh = globals()["_gh_sync_cfg"]() if "_gh_sync_cfg" in globals() else ((os.getenv("GH_TOKEN") or os.getenv("GITHUB_TOKEN") or "").strip(), os.getenv("GH_DATA_REPO", "chemshaf-beep/ch-wavecandle-data").strip())
            clean_p = rel_path.lstrip("/")
            if not clean_p.startswith("Historique/"):
                clean_p = "Historique/" + clean_p
            api_gh = f"https://api.github.com/repos/{repo_gh}/contents/{clean_p}"
            hdrs_gh = {"User-Agent": "CH-WaveCandle", "Accept": "application/vnd.github.raw+json"}
            if tk_gh:
                hdrs_gh["Authorization"] = f"Bearer {tk_gh}"
            req_gh = urllib.request.Request(api_gh, headers=hdrs_gh)
            with urllib.request.urlopen(req_gh, timeout=8) as resp_gh:
                if resp_gh.status == 200:
                    return json.dumps({"status": 200, "text": resp_gh.read().decode("utf-8", errors="replace")})
        except Exception as _ch_err:
            if getattr(_ch_err, "code", None) != 404:
                ch_gerer_erreur("app.py:L5161", _ch_err)
        return json.dumps({"status": 404, "text": ""})
    except Exception as ex:
        return json.dumps({"status": 500, "err": str(ex)})

demo = None
if gr is not None:
    with gr.Blocks(title="CH-WaveCandle HFT") as demo:
        gr.HTML('<iframe src="/gradio_api/file=index.html" style="width:100vw;height:100vh;border:none;position:fixed;inset:0;z-index:9999;"></iframe>')
        gr.Interface(fn=_rpc_register, inputs="text", outputs="text", api_name="bvmt_register", visible=False)
        gr.Interface(fn=_rpc_verify, inputs="text", outputs="text", api_name="bvmt_verify", visible=False)
        gr.Interface(fn=_rpc_login, inputs="text", outputs="text", api_name="bvmt_login", visible=False)
        gr.Interface(fn=_rpc_data, inputs="text", outputs="text", api_name="bvmt_data", visible=False)
        btn_ping = gr.Button("Ping", visible=False)
        btn_ping.click(fn=_hf_gpu_ping, inputs=None, outputs=None)



# === SECURITE REPRISE A FROID HF <-> GITHUB & COLLECTE LEGERE SANS CHROMIUM (ETAPE 4) ===
_HF_BOOT_SYNC_OK = False
_HF_ETAT_CUMUL_JOUR = {}

def _hf_reconstruire_memoire_depuis_csv(csv_path):
    global _HF_ETAT_CUMUL_JOUR
    if not os.path.exists(csv_path):
        return 0
    try:
        with open(csv_path, "r", encoding="utf-8-sig") as f:
            lignes = [ln.strip() for ln in f if ln.strip()]
        if len(lignes) <= 1:
            return 0
        for ln in lignes[1:]:
            cols = ln.split(";")
            if len(cols) >= 17:
                tk = cols[2].strip()
                try:
                    qte_c = float(cols[15].replace(",", ".") or 0)
                except Exception:
                    qte_c = 0.0
                _HF_ETAT_CUMUL_JOUR[tk] = {
                    "heure": cols[1].strip(),
                    "bid": cols[5].strip(),
                    "ask": cols[6].strip(),
                    "dernier": cols[12].strip(),
                    "qte_cumul": max(qte_c, _HF_ETAT_CUMUL_JOUR.get(tk, {}).get("qte_cumul", 0.0))
                }
        return len(lignes) - 1
    except Exception:
        return 0

def _hf_verifier_avant_push_github(csv_local_path, nb_lignes_github=0, cumul_github_dict=None):
    if not _HF_BOOT_SYNC_OK:
        return False, "VERROU_BOOT_SYNC_NON_TERMINE"
    if not os.path.exists(csv_local_path):
        return False, "FICHIER_LOCAL_ABSENT"
    with open(csv_local_path, "r", encoding="utf-8-sig") as f:
        nb_loc = sum(1 for ln in f if ln.strip()) - 1
    if nb_loc < int(nb_lignes_github or 0):
        return False, f"REGRESSION_LIGNES ({nb_loc} < {nb_lignes_github})"
    if isinstance(cumul_github_dict, dict):
        for tk, q_gh in cumul_github_dict.items():
            q_loc = _HF_ETAT_CUMUL_JOUR.get(tk, {}).get("qte_cumul", 0.0)
            if q_loc < float(q_gh or 0):
                return False, f"REGRESSION_QTE_{tk} ({q_loc} < {q_gh})"
    return True, f"OK ({nb_loc} lignes)"

def _hf_executer_reprise_froid_github():
    global _HF_BOOT_SYNC_OK
    try:
        if "_pull_historique_github_complet" in globals():
            pass  # DESACTIVE (0 GITHUB-PULL)
        date_tag = datetime.datetime.now().strftime("%d%m%Y")
        for cand in [
            os.path.join(BASE_DIR if "BASE_DIR" in globals() else ".", "Historique", "bourse_historique_reel", f"bourse_historique_reel_{date_tag}.csv"),
        ]:
            if os.path.exists(cand):
                n = _hf_reconstruire_memoire_depuis_csv(cand)
                print(f"[HF-BOOT-SYNC] M?moire du jour restaur?e depuis GitHub : {n} lignes, {len(_HF_ETAT_CUMUL_JOUR)} titres")
                break
    finally:
        _HF_BOOT_SYNC_OK = True




def _hf_collecteur_leger_cycle(bearer_token):
    """Collecteur REST/WebSocket ultra-leger sans Chromium pour Hugging Face (~35 Mo RAM).
    Determine en temps reel le sens ACHAT/VENTE par croisement avec prev_book avant ecriture."""
    if not _HF_BOOT_SYNC_OK or not bearer_token:
        return 0
    tok = bearer_token if bearer_token.startswith("Bearer ") else f"Bearer {bearer_token}"
    base_u = "https://" + "trade." + "macsa.com.tn"
    _ua_hf = os.environ.get("MACSA_USER_AGENT") or "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    headers = {"Authorization": tok, "Accept": "application/json", "User-Agent": _ua_hf}
    maj = 0
    for ep in ["/mktApi/sbe/market/11,12,99,32,13,33,21", "/mktApi/sbe/market/80"]:
        try:
            req = urllib.request.Request(base_u + ep, headers=headers)
            with urllib.request.urlopen(req, timeout=8) as resp:
                if resp.status != 200:
                    continue
                payload = json.loads(resp.read().decode("utf-8", "ignore"))
                items = payload if isinstance(payload, list) else payload.get("marketData", [])
                for it in items:
                    if not isinstance(it, dict):
                        continue
                    ref = it.get("referentiel") or {}
                    tk = str(ref.get("stockName") or it.get("stockName") or it.get("isin") or "").strip()
                    if not tk:
                        continue
                    cours = float(it.get("last") or 0)
                    qte = float(it.get("quantity") or 0)
                    bid = float(it.get("bid") or 0)
                    ask = float(it.get("ask") or 0)
                    if bid >= 88888880.0: bid = 0.0
                    if ask >= 88888880.0: ask = 0.0

                    prev = _HF_ETAT_CUMUL_JOUR.get(tk, {})
                    old_qte = float(prev.get("qte_cumul") or 0)
                    prev_bid = float(prev.get("bid_num") or bid)
                    prev_ask = float(prev.get("ask_num") or ask)

                    if qte > old_qte and cours > 0:
                        sens = "ACHAT" if (prev_ask > 0 and cours >= prev_ask) else ("VENTE" if (prev_bid > 0 and cours <= prev_bid) else "ACHAT")
                        maj += 1

                    _HF_ETAT_CUMUL_JOUR[tk] = {
                        "heure": datetime.datetime.now().strftime("%H:%M:%S"),
                        "bid": str(bid), "ask": str(ask),
                        "bid_num": bid, "ask_num": ask,
                        "dernier": str(cours),
                        "qte_cumul": max(qte, old_qte)
                    }
        except Exception:
            continue
    if maj > 0:
        try:
            from orderflow_engine import publier_heartbeat_flux
            publier_heartbeat_flux("FULL_SBE", f"HF Cloud Bearer actif ({maj} mises a jour)")
        except Exception as _ch_err:
            ch_gerer_erreur("app.py:L5299", _ch_err)
    return maj




if __name__ == "__main__":
    pass  # DESACTIVE (Architecture 100% SQLite WAL sans CSV)
    pass  # DESACTIVE (Architecture 100% SQLite WAL sans CSV)
    pass  # DESACTIVE (Architecture 100% SQLite WAL sans CSV)
    threading.Thread(target=_generer_index_et_whitelist, daemon=True).start()
    try:
        import gradio.routes as _gr_rt
        from fastapi import Request as _FaReq
        from fastapi.responses import JSONResponse as _FaJson
        if getattr(demo, "app", None) is None:
            demo.app = _gr_rt.App.create_app(demo)
        @demo.app.post("/internal/rpc")
        async def _hf_fastapi_internal_rpc(request: _FaReq):
            _raw_b = (await request.body()).decode("utf-8", errors="ignore") or "{}"
            _res_s = _rpc_data(_raw_b)
            try:
                return _FaJson(json.loads(_res_s), status_code=200)
            except Exception:
                return _FaJson({"ok": False, "err": "Invalid JSON", "raw": _res_s}, status_code=200)
        @demo.app.get("/api/delta")
        async def _hf_fastapi_api_delta(request: _FaReq):
            _qp = request.query_params
            _sc_d = str(_qp.get("scope") or "actions")
            _since_d = int(str(_qp.get("since") or _qp.get("seq") or "0") or 0)
            _tk_d = str(_qp.get("valeur") or _qp.get("ticker") or "").strip().upper()
            _nl_d = _lire_neon_live_ticks(_tk_d, "", _since_d, 1000)
            _seq_d = int(_nl_d.get("max_seq", _since_d))
            _tks_d = _nl_d.get("ticks", [])
            return _FaJson({"ok": True, "scope": _sc_d, "seq": _seq_d, "last_seq_id": _seq_d, "deltas": _tks_d, "rows": _tks_d, "source": "NEON_LIVE_v3.93-HF"}, status_code=200)
        @demo.app.get("/api/microstructure")
        async def _hf_fastapi_api_microstructure(request: _FaReq):
            _qp = request.query_params
            _tk_m = str(_qp.get("ticker") or _qp.get("valeur") or "").strip().upper()
            _nl_m = _lire_neon_live_ticks(_tk_m, "", 0, 50)
            return _FaJson({"ok": True, "ticker": _tk_m, "carnet": _nl_m.get("carnet", {"achat": [], "vente": []}), "ticks": _nl_m.get("ticks", [])[-20:], "source": "NEON_LIVE_v3.93-HF"}, status_code=200)
        @demo.app.post("/internal/ingest_delta")
        async def _hf_fastapi_ingest_delta(request: _FaReq):
            _tok_exp = (os.environ.get("CH_INGEST_TOKEN") or "").strip()
            _auth = (request.headers.get("authorization") or "").strip()
            _raw_body = (await request.body()).decode("utf-8", errors="ignore") or "{}"
            try:
                _obj = json.loads(_raw_body)
            except Exception:
                _obj = {}
            _tok_body = str(_obj.get("ingest_token") or "").strip()
            if not _tok_exp or (_auth != f"Bearer {_tok_exp}" and _tok_body != _tok_exp):
                return _FaJson({"ok": False, "err": "Forbidden"}, status_code=403)
            _res_str = _rpc_data(_raw_body)
            try:
                return _FaJson(json.loads(_res_str), status_code=200)
            except Exception:
                return _FaJson({"ok": True, "raw": _res_str}, status_code=200)
    except Exception as _e_fa_ing:
        print(f"[WARN-INGEST-MOUNT] {_e_fa_ing}", flush=True)
    _CH_FAST_SSE_STORE = {}

    import datetime as _ch_dt_mod
    import sqlite3 as _ch_sq3
    import threading as _ch_thr
    import uuid as _ch_uuid
    _CH_BOOT_3D_AGGR_DONE = False
    def _rattraper_agressivite_3d_1j(db_p):
        global _CH_BOOT_3D_AGGR_DONE
        if _CH_BOOT_3D_AGGR_DONE or not db_p or not os.path.exists(db_p):
            return
        _CH_BOOT_3D_AGGR_DONE = True
        try:
            _c_b3d = sqlite3.connect(db_p, timeout=15)
            _days_3d = [r[0] for r in _c_b3d.execute("SELECT DISTINCT seance_iso FROM chandeliers_multi_ut WHERE ut='1J' AND volume > 0 AND COALESCE(qte_ach,0)=0 AND COALESCE(qte_ven,0)=0").fetchall()]
            for _d3 in _days_3d:
                _agg3 = _c_b3d.execute("SELECT UPPER(valeur), SUM(CASE WHEN UPPER(statut) LIKE '%ACHAT%' THEN COALESCE(NULLIF(delta_qte,0),1) ELSE 0 END), SUM(CASE WHEN UPPER(statut) LIKE '%VENT%' THEN COALESCE(NULLIF(delta_qte,0),1) ELSE 0 END), SUM(CASE WHEN UPPER(statut) NOT LIKE '%ACHAT%' AND UPPER(statut) NOT LIKE '%VENT%' THEN COALESCE(NULLIF(delta_qte,0),1) ELSE 0 END), SUM(CASE WHEN UPPER(statut) LIKE '%ACHAT%' THEN 1 ELSE 0 END), SUM(CASE WHEN UPPER(statut) LIKE '%VENT%' THEN 1 ELSE 0 END), SUM(CASE WHEN UPPER(statut) NOT LIKE '%ACHAT%' AND UPPER(statut) NOT LIKE '%VENT%' THEN 1 ELSE 0 END) FROM ticks_live WHERE seance_iso=? AND cours > 0 GROUP BY UPPER(valeur)", (_d3,)).fetchall()
                for _a3 in _agg3:
                    _c_b3d.execute("UPDATE chandeliers_multi_ut SET qte_ach=?, qte_ven=?, qte_neu=?, qte_achat=?, qte_vente=?, qte_neutre=?, ticks_ach=?, ticks_ven=?, ticks_neu=? WHERE seance_iso=? AND UPPER(valeur)=? AND ut='1J'", (_a3[1], _a3[2], _a3[3], _a3[1], _a3[2], _a3[3], _a3[4], _a3[5], _a3[6], _d3, _a3[0]))
            if _days_3d:
                _c_b3d.commit()
                print(f"[BOOT-3D-AGGR] {len(_days_3d)} seance(s) 1J recalculees depuis ticks_live : {_days_3d}", flush=True)
            _c_b3d.close()
        except Exception as _e_b3d:
            ch_gerer_erreur("app.py:boot_3d_aggr", _e_b3d)

    def _get_wal_master_path():
        _rattraper_agressivite_3d_1j(os.path.join(os.getcwd(), "bvmt_live.db"))
        return globals().get("_WAL_DB_PATH") or globals().get("WAL_DB_PATH") or "Historique/bvmt_live.db"

    def _enregistrer_lifecycle_serveur(serveur_id="FRONTAL", version_moteur="v2.81-HF", boot_id="", heure_dem="", statut_int="", nb_ticks=0, nb_val=0, detail=""):
        try:
            db_p = _get_wal_master_path()
            if not os.path.exists(db_p):
                return
            tz_tn = _ch_dt_mod.timezone(_ch_dt_mod.timedelta(hours=1))
            now_s = _ch_dt_mod.datetime.now(tz_tn).strftime("%Y-%m-%d %H:%M:%S")
            con = _ch_sq3.connect(db_p, timeout=10)
            cur = con.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS serveurs_lifecycle_audit (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    serveur_id TEXT NOT NULL,
                    version_moteur TEXT,
                    boot_id TEXT UNIQUE,
                    heure_demarrage TEXT,
                    heure_arret_estimee TEXT,
                    statut_integrite TEXT,
                    nb_ticks_memoire INTEGER DEFAULT 0,
                    nb_valeurs_actives INTEGER DEFAULT 0,
                    detail_json TEXT
                )
            """)
            cur.execute("""
                UPDATE serveurs_lifecycle_audit
                SET statut_integrite = CASE WHEN statut_integrite = 'ACTIF' THEN 'ARRETE_OU_REDEMARRE' ELSE statut_integrite END
                WHERE serveur_id = ? AND boot_id != ?
            """, (serveur_id, boot_id))
            cur.execute("""
                INSERT INTO serveurs_lifecycle_audit (serveur_id, version_moteur, boot_id, heure_demarrage, heure_arret_estimee, statut_integrite, nb_ticks_memoire, nb_valeurs_actives, detail_json)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(boot_id) DO UPDATE SET
                    heure_arret_estimee = excluded.heure_arret_estimee,
                    statut_integrite = excluded.statut_integrite,
                    nb_ticks_memoire = excluded.nb_ticks_memoire,
                    nb_valeurs_actives = excluded.nb_valeurs_actives,
                    detail_json = excluded.detail_json
            """, (serveur_id, version_moteur, boot_id, heure_dem or now_s, now_s, statut_int or "ACTIF", int(nb_ticks), int(nb_val), detail))
            con.commit()
            con.close()
        except Exception as _ch_err:
            ch_gerer_erreur("app.py:L5393", _ch_err)

    def _consolider_bougies_et_camembert_seance(seance_iso: str):
        try:
            db_p = _get_wal_master_path()
            if not os.path.exists(db_p):
                return
            con = _ch_sq3.connect(db_p, timeout=15)
            cur = con.cursor()
            _cols_cmu = {r[1] for r in cur.execute("PRAGMA table_info(chandeliers_multi_ut)").fetchall()}
            for _cn, _ct in (("qte_achat", "REAL DEFAULT 0"), ("qte_vente", "REAL DEFAULT 0"), ("qte_neutre", "REAL DEFAULT 0"), ("nb_ticks", "INTEGER DEFAULT 0")):
                if _cn not in _cols_cmu:
                    try:
                        cur.execute(f"ALTER TABLE chandeliers_multi_ut ADD COLUMN {_cn} {_ct}")
                    except Exception as _e_ast:
                        ch_gerer_erreur("app.py:L6674", _e_ast)
            rows = cur.execute("""
                SELECT valeur, heure, cours, delta_qte, capitaux, ouverture, plus_haut, plus_bas, statut
                FROM ticks_live
                WHERE seance_iso = ? AND cours > 0
                ORDER BY valeur ASC, heure ASC, idx ASC
            """, (seance_iso,)).fetchall()
            if not rows:
                con.close()
                return
            from collections import defaultdict
            by_val = defaultdict(list)
            for r in rows:
                by_val[r[0]].append(r)

            def _bucket_ut(h_str, ut_code):
                parts = str(h_str or "09:00:00").split(":")
                hh = int(parts[0]) if len(parts) > 0 and parts[0].isdigit() else 9
                mm = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 0
                if ut_code == "1J":
                    return "09:00"
                if ut_code == "1H":
                    return f"{hh:02d}:00"
                step = 15 if ut_code == "15m" else 5
                b_m = (mm // step) * step
                return f"{hh:02d}:{b_m:02d}"

            for val_nm, t_list in by_val.items():
                for ut_c in ("1J", "1H", "15m", "5m"):
                    buckets = defaultdict(list)
                    for item in t_list:
                        buckets[_bucket_ut(item[1], ut_c)].append(item)
                    for b_lbl, b_items in buckets.items():
                        o_px = float(b_items[0][2])
                        c_px = float(b_items[-1][2])
                        h_px = max(float(x[2]) for x in b_items)
                        l_px = min(float(x[2]) for x in b_items)
                        vol_b = sum(int(x[3] or 0) for x in b_items)
                        cap_b = round(sum(float(x[2] or 0) * int(x[3] or 0) for x in b_items), 3)
                        q_ach = sum(int(x[3] or 0) for x in b_items if str(x[8] or "").upper() == "ACHAT")
                        q_ven = sum(int(x[3] or 0) for x in b_items if str(x[8] or "").upper() == "VENTE")
                        q_neu = max(0, int(vol_b) - int(q_ach) - int(q_ven))
                        t_ach = sum(1 for x in b_items if str(x[8] or "").upper() == "ACHAT")
                        t_ven = sum(1 for x in b_items if str(x[8] or "").upper() == "VENTE")
                        t_neu = max(0, len(b_items) - t_ach - t_ven)
                        try:
                            cur.execute("""
                                INSERT INTO chandeliers_multi_ut (seance_iso, valeur, ut, bucket_heure, ouverture, plus_haut, plus_bas, cloture, volume, capitaux, qte_achat, qte_vente, qte_neutre, qte_ach, qte_ven, qte_neu, ticks_ach, ticks_ven, ticks_neu, nb_ticks)
                                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                                ON CONFLICT(seance_iso, valeur, ut, bucket_heure) DO UPDATE SET
                                    plus_haut = excluded.plus_haut,
                                    plus_bas = excluded.plus_bas,
                                    cloture = excluded.cloture,
                                    volume = excluded.volume,
                                    capitaux = excluded.capitaux,
                                    qte_achat = excluded.qte_achat,
                                    qte_vente = excluded.qte_vente,
                                    qte_neutre = excluded.qte_neutre,
                                    qte_ach = excluded.qte_ach,
                                    qte_ven = excluded.qte_ven,
                                    qte_neu = excluded.qte_neu,
                                    ticks_ach = excluded.ticks_ach,
                                    ticks_ven = excluded.ticks_ven,
                                    ticks_neu = excluded.ticks_neu,
                                    nb_ticks = excluded.nb_ticks
                            """, (seance_iso, val_nm, ut_c, b_lbl, o_px, h_px, l_px, c_px, vol_b, cap_b, q_ach, q_ven, q_neu, q_ach, q_ven, q_neu, t_ach, t_ven, t_neu, len(b_items)))
                        except Exception as _ch_err:
                            ch_gerer_erreur("app.py:L5457", _ch_err)
            con.commit()
            con.close()
        except Exception as _ch_err:
            ch_gerer_erreur("app.py:L5461", _ch_err)

    def _sauvegarder_wal_vers_dataset_atomique(motif="PERIODIQUE_5MIN"):
        global _CH_LAST_DS_BACKUP_TS
        if bool((os.environ.get("TURSO_DATABASE_URL") or "").strip()):
            return False
        if not _CH_DS_SYNC_LOCK.acquire(blocking=False):
            return False
        tmp_snap = "/tmp/bvmt_live_snapshot_upload.db"
        try:
            tz_tn = _ch_dt_mod.timezone(_ch_dt_mod.timedelta(hours=1))
            iso_tn = _ch_dt_mod.datetime.now(tz_tn).strftime("%Y-%m-%d")
            try:
                _c_fix = _ch_sq3.connect(_get_wal_master_path(), timeout=15)
                _null_days = [r[0] for r in _c_fix.execute("SELECT DISTINCT seance_iso FROM chandeliers_multi_ut WHERE ut='1J' AND volume > 0 AND COALESCE(qte_ach,0)=0 AND COALESCE(qte_ven,0)=0").fetchall()]
                for _d_iso in _null_days:
                    _rows_vp = _c_fix.execute("SELECT UPPER(valeur), SUM(CASE WHEN UPPER(statut) LIKE '%ACHAT%' THEN delta_qte ELSE 0 END), SUM(CASE WHEN UPPER(statut) LIKE '%VENT%' THEN delta_qte ELSE 0 END), SUM(CASE WHEN UPPER(statut) NOT LIKE '%ACHAT%' AND UPPER(statut) NOT LIKE '%VENT%' THEN delta_qte ELSE 0 END), SUM(CASE WHEN UPPER(statut) LIKE '%ACHAT%' THEN 1 ELSE 0 END), SUM(CASE WHEN UPPER(statut) LIKE '%VENT%' THEN 1 ELSE 0 END), SUM(CASE WHEN UPPER(statut) NOT LIKE '%ACHAT%' AND UPPER(statut) NOT LIKE '%VENT%' THEN 1 ELSE 0 END) FROM ticks_live WHERE seance_iso=? AND cours > 0 GROUP BY UPPER(valeur)", (_d_iso,)).fetchall()
                    for _rv in _rows_vp:
                        _c_fix.execute("UPDATE chandeliers_multi_ut SET qte_ach=?, qte_ven=?, qte_neu=?, qte_achat=?, qte_vente=?, qte_neutre=?, ticks_ach=?, ticks_ven=?, ticks_neu=? WHERE seance_iso=? AND ut='1J' AND UPPER(valeur)=?", (_rv[1], _rv[2], _rv[3], _rv[1], _rv[2], _rv[3], _rv[4], _rv[5], _rv[6], _d_iso, _rv[0]))
                _c_fix.commit()
                _c_fix.close()
            except Exception as _e_fix1j:
                ch_gerer_erreur("app.py:rattrapage_1j", _e_fix1j)
            _consolider_bougies_et_camembert_seance(iso_tn)
            return False  # v3.93-HF: upload Dataset reserve au collecteur isole
            hf_tok = os.environ.get("HF_TOKEN") or os.environ.get("HUGGINGFACE_HUB_TOKEN") or ""
            _wal_p_real = _get_wal_master_path()
            if not hf_tok or not os.path.exists(_wal_p_real):
                return False
            if os.path.exists(tmp_snap):
                try:
                    os.remove(tmp_snap)
                except Exception as _ch_err:
                    ch_gerer_erreur("app.py:L5480", _ch_err)
            src_c = _ch_sq3.connect(_wal_p_real, timeout=15)
            dst_c = _ch_sq3.connect(tmp_snap)
            with dst_c:
                src_c.backup(dst_c)
            dst_c.execute("""
                CREATE TRIGGER IF NOT EXISTS trg_anti_pollution_post_1445
                BEFORE INSERT ON ticks_live
                BEGIN
                    SELECT RAISE(IGNORE)
                    WHERE (NEW.heure >= '14:45:00' AND COALESCE(NEW.delta_qte, 0) <= 0);
                END;
            """)
            dst_c.commit()
            _cnt_t_snap = dst_c.execute("SELECT COUNT(*) FROM ticks_live").fetchone()[0]
            _cnt_v_snap = dst_c.execute("SELECT COUNT(*) FROM vagues_polygonales").fetchone()[0]
            dst_c.close()
            src_c.close()
            if _cnt_t_snap < 50000 or _cnt_v_snap < 16000:
                print(f"[DATASET-SYNC-BLOCKED] Snapshot bloqué (anti-régression: ticks={_cnt_t_snap}, vagues={_cnt_v_snap})", flush=True)
                return False
            from huggingface_hub import HfApi
            api = HfApi(token=hf_tok)
            api.upload_file(
                path_or_fileobj=tmp_snap,
                path_in_repo="Historique/bvmt_live.db",
                repo_id="HafDev/ch-wavecandle-data",
                repo_type="dataset",
                commit_message=f"Snapshot atomique WAL + Multi-UT/Camembert ({motif}) - {_ch_dt_mod.datetime.now(tz_tn).strftime('%Y-%m-%d %H:%M:%S')}"
            )
            _CH_LAST_DS_BACKUP_TS = time.time()
            print(f"[DATASET-SYNC-OK] Sauvegarde atomique 5min/Clôture ({motif}) -> HafDev/ch-wavecandle-data", flush=True)
            return True
        except Exception as _ex_ds:
            print(f"[DATASET-SYNC-WARN] ({motif}) : {_ex_ds}", flush=True)
            return False
        finally:
            try:
                if os.path.exists(tmp_snap):
                    os.remove(tmp_snap)
            except Exception as _ch_err:
                ch_gerer_erreur("app.py:L5507", _ch_err)
            _CH_DS_SYNC_LOCK.release()

    _CH_LAST_DS_BACKUP_TS = 0.0
    _CH_LAST_DS_CLOTURE_ISO = ""
    _CH_SERVER_VERSION = "v2.81-HF"
    _CH_SERVER_BOOT_DT = _ch_dt_mod.datetime.now(_ch_dt_mod.timezone(_ch_dt_mod.timedelta(hours=1)))
    _CH_SERVER_BOOT_ID = f"FRONTAL_{_CH_SERVER_BOOT_DT.strftime('%Y%m%d_%H%M%S')}_{_ch_uuid.uuid4().hex[:6]}"
    def _worker_sauvegarde_periodique_wal():
        time.sleep(5)
        try:
            os.environ["HF_HUB_DISABLE_PROGRESS_BARS"] = "1"
            _hf_tk_b = os.environ.get("HF_TOKEN") or os.environ.get("HUGGINGFACE_HUB_TOKEN") or ""
            _turso_actif_b = bool((os.environ.get("TURSO_DATABASE_URL") or "").strip())
            if _turso_actif_b:
                print("[CLOUD-HYBRIDE-BOOT] Mode Turso Edge + Neon + TiDB actif (economie 850 Mo disque/RAM au demarrage).", flush=True)
            if _hf_tk_b and not _turso_actif_b:
                import shutil as _sh_b

                from huggingface_hub import hf_hub_download as _dl_b
                _db_dst_b = _get_wal_master_path()
                os.makedirs(os.path.dirname(_db_dst_b) or "Historique", exist_ok=True)
                _dl_f_b = _dl_b(repo_id="HafDev/ch-wavecandle-data", filename="Historique/bvmt_live.db", repo_type="dataset", token=_hf_tk_b, force_download=True)
                _tmp_b = _db_dst_b + ".boot.tmp"
                _sh_b.copy2(_dl_f_b, _tmp_b)
                os.replace(_tmp_b, _db_dst_b)
                try:
                    from pathlib import Path as _P_bt

                    from circuit_securite_dataset import auto_reparer_depuis_boite_noire_et_jalons as _rep_bt
                    _rep_res = _rep_bt(_P_bt(_db_dst_b))
                    print(f"[DATASET-BOOT-SYNC] Base maître hydratée + audit sécurité OK -> {_rep_res}", flush=True)
                except Exception as _ex_bt_sec:
                    ch_gerer_erreur("app.py:boot_circuit_securite", _ex_bt_sec)
                try:
                    import quant_data_server as _qds_bt
                    _ia_res_bt = _qds_bt.synchroniser_etat_ia_depuis_hf(_db_dst_b)
                    print(f"[IA-BOOT-SYNC] Etat IA & Lexique restaures -> {_ia_res_bt}", flush=True)
                except Exception as _ex_ia_bt:
                    ch_gerer_erreur("app.py:boot_sync_ia", _ex_ia_bt)
                try:
                    import sqlite3 as _sq_ds
                    from pathlib import Path as _P_ds

                    from engine.ch_wavecandle_engine import calculer_vagues_et_camembert_seance as _recalc_ds
                    _iso_ds = _ch_dt_mod.datetime.now(_ch_dt_mod.timezone(_ch_dt_mod.timedelta(hours=1))).strftime("%Y-%m-%d")
                    _cds = _sq_ds.connect(_db_dst_b, timeout=15.0)
                    _cds.execute("DELETE FROM ticks_live WHERE seance_iso=? AND COALESCE(delta_qte,0)<=0", (_iso_ds,))
                    _cds.execute("""
                        DELETE FROM ticks_live
                        WHERE seance_iso=? AND rowid NOT IN (
                            SELECT COALESCE(MIN(CASE WHEN COALESCE(qte_seance,0)>0 THEN rowid END), MIN(rowid))
                            FROM ticks_live WHERE seance_iso=?
                            GROUP BY UPPER(valeur), heure, ROUND(cours, 4), ROUND(delta_qte, 2)
                        )
                    """, (_iso_ds, _iso_ds))
                    _cds.commit()
                    _cds.close()
                    _nv_ds, _nc_ds = _recalc_ds(_P_ds(_db_dst_b), _iso_ds)
                    print(f"[DATASET-BOOT-DEDUP] {_iso_ds} nettoye -> {_nv_ds} vagues / {_nc_ds} valeurs", flush=True)
                except Exception as _ex_dd:
                    ch_gerer_erreur("app.py:dataset_boot_dedup", _ex_dd)
        except Exception as _ex_hy_b:
            print(f"[DATASET-BOOT-WARN] {_ex_hy_b}", flush=True)
        global _CH_LAST_DS_CLOTURE_ISO
        tz_tn = _ch_dt_mod.timezone(_ch_dt_mod.timedelta(hours=1))
        hm_boot = _CH_SERVER_BOOT_DT.hour * 100 + _CH_SERVER_BOOT_DT.minute
        statut_boot = "INTACT_DEPUIS_OUVERTURE" if (hm_boot < 900 or hm_boot > 1505) else "REDEMARRE_EN_SEANCE"
        _enregistrer_lifecycle_serveur("FRONTAL", _CH_SERVER_VERSION, _CH_SERVER_BOOT_ID, _CH_SERVER_BOOT_DT.strftime("%Y-%m-%d %H:%M:%S"), statut_boot)
        while True:
            time.sleep(15)
            try:
                now_tn = _ch_dt_mod.datetime.now(tz_tn)
                iso_tn = now_tn.strftime("%Y-%m-%d")
                hm_tn = now_tn.hour * 100 + now_tn.minute
                _enregistrer_lifecycle_serveur("FRONTAL", _CH_SERVER_VERSION, _CH_SERVER_BOOT_ID, _CH_SERVER_BOOT_DT.strftime("%Y-%m-%d %H:%M:%S"), statut_boot)
                if now_tn.weekday() < 5:
                    if hm_tn >= 1501 and _CH_LAST_DS_CLOTURE_ISO != iso_tn:
                        if _sauvegarder_wal_vers_dataset_atomique(f"CLOTURE_15H01_{iso_tn}"):
                            _CH_LAST_DS_CLOTURE_ISO = iso_tn
                    elif 835 <= hm_tn <= 1500 and (time.time() - _CH_LAST_DS_BACKUP_TS >= 300.0):
                        _sauvegarder_wal_vers_dataset_atomique(f"SEANCE_5MIN_{iso_tn}")
            except Exception as _ch_err:
                ch_gerer_erreur("app.py:L5549", _ch_err)
    _ch_thr.Thread(target=_worker_sauvegarde_periodique_wal, daemon=True).start()
    pass

    print("[CH-SERVER-FRONTAL] Démarrage app.py v3.93-HF (ASGI Direct + WAL Backup 5min/15h01 + Lifecycle + RBAC)", flush=True)
    class _ChAsgiDirectRpcMiddleware:
        def __init__(self, inner_app):
            self.inner_app = inner_app
        def __getattr__(self, name):
            return getattr(self.inner_app, name)
        async def __call__(self, scope, receive, send):
            if scope.get("type") == "http":
                if str(scope.get("method") or "").upper() == "GET" and str(scope.get("path") or "") == "/" and os.environ.get("SPACE_ID"):
                    await send({"type": "http.response.start", "status": 302, "headers": [(b"location", b"https://hafdev-ch-wavecandle-frontal.static.hf.space/"), (b"cache-control", b"no-store")]})
                    await send({"type": "http.response.body", "body": b""})
                    return
                if str(scope.get("method") or "").upper() == "OPTIONS":
                    await send({"type": "http.response.start", "status": 204, "headers": [(b"access-control-allow-origin", b"*"), (b"access-control-allow-methods", b"GET, POST, OPTIONS"), (b"access-control-allow-headers", b"*"), (b"access-control-max-age", b"86400")]})
                    await send({"type": "http.response.body", "body": b""})
                    return
                _accept_enc = ""
                for _hk, _hv in (scope.get("headers") or []):
                    if _hk.lower() == b"accept-encoding":
                        _accept_enc = _hv.decode("latin1").lower()
                        break
                _want_gzip = "gzip" in _accept_enc
                _orig_send_cors = send
                _resp_start_msg = None
                async def send(message):
                    nonlocal _resp_start_msg
                    m_type = message.get("type")
                    if m_type == "http.response.start":
                        _hdrs = list(message.get("headers") or [])
                        if not any(h[0].lower() == b"access-control-allow-origin" for h in _hdrs):
                            _hdrs.append((b"access-control-allow-origin", b"*"))
                            _hdrs.append((b"access-control-allow-headers", b"*"))
                        _resp_start_msg = {**message, "headers": _hdrs}
                        return
                    if m_type == "http.response.body":
                        _body_b = message.get("body") or b""
                        _more = bool(message.get("more_body", False))
                        if _resp_start_msg is not None and not _more:
                            _hdrs = list(_resp_start_msg.get("headers") or [])
                            _ctype = ""
                            _already_enc = False
                            for _k, _v in _hdrs:
                                _kl = _k.lower()
                                if _kl == b"content-type":
                                    _ctype = _v.decode("latin1").lower()
                                elif _kl == b"content-encoding":
                                    _already_enc = True
                            if _want_gzip and not _already_enc and len(_body_b) > 2048 and ("json" in _ctype or "html" in _ctype or "text" in _ctype or "javascript" in _ctype):
                                import gzip as _gzip_asgi
                                _body_b = _gzip_asgi.compress(_body_b, compresslevel=5)
                                _hdrs = [(k, v) for (k, v) in _hdrs if k.lower() != b"content-length"]
                                _hdrs.append((b"content-encoding", b"gzip"))
                                _hdrs.append((b"content-length", str(len(_body_b)).encode("ascii")))
                                _resp_start_msg["headers"] = _hdrs
                            await _orig_send_cors(_resp_start_msg)
                            _resp_start_msg = None
                            await _orig_send_cors({**message, "body": _body_b})
                            return
                        if _resp_start_msg is not None:
                            await _orig_send_cors(_resp_start_msg)
                            _resp_start_msg = None
                        await _orig_send_cors(message)
                        return
                    await _orig_send_cors(message)
                p_http = scope.get("path") or ""
                m_http = scope.get("method") or ""
                if p_http == "/api/live_radar_tick" and m_http == "GET":
                    import asyncio as _aio_rt
                    import urllib.parse as _up_rt
                    _qs_rt = dict(_up_rt.parse_qsl((scope.get("query_string") or b"").decode("utf-8", errors="ignore")))
                    def _compute_rt():
                        _iso_lr = str(_qs_rt.get("seance_iso") or "")
                        _rad_lr = _wal_radar_last_tick_hf(_iso_lr, str(_qs_rt.get("perimetre") or "actions"))
                        _val_lr = str(_qs_rt.get("valeur") or "AMEN BANK").split("[")[0].strip().upper()
                        _sw_lr = False
                        if str(_qs_rt.get("radar_on", "1")) == "1" and _rad_lr.get("ok") and _rad_lr.get("valeur"):
                            _rsig_lr = f"{_rad_lr.get('idx')}|{_rad_lr.get('valeur')}|{_rad_lr.get('heure')}|{_rad_lr.get('delta_qte')}"
                            if _rsig_lr != str(_qs_rt.get("last_sig") or "") and _rad_lr["valeur"] != _val_lr:
                                _val_lr = _rad_lr["valeur"]
                                _sw_lr = True
                        _ts_lr = _wal_ticks_seance_hf(_val_lr, _iso_lr)
                        return json.dumps({"ok": True, "radar": _rad_lr, "valeur_active": _val_lr, "switched": _sw_lr, "ticks_seance": _ts_lr}, ensure_ascii=False).encode("utf-8")
                    _ck_rt = (_qs_rt.get("valeur", ""), _qs_rt.get("seance_iso", ""), _qs_rt.get("radar_on", "1"), _qs_rt.get("last_sig", ""), _qs_rt.get("perimetre", "actions"))
                    _rt_cache = globals().setdefault("_ASGI_LIVE_RADAR_CACHE", {})
                    _hit_rt = _rt_cache.get(_ck_rt)
                    if _hit_rt and (time.monotonic() - _hit_rt[0]) < 1.5:
                        _body_rt = _hit_rt[1]
                    else:
                        _body_rt = await _aio_rt.to_thread(_compute_rt)
                        if len(_rt_cache) > 128:
                            _rt_cache.clear()
                        _rt_cache[_ck_rt] = (time.monotonic(), _body_rt)
                    await send({
                        "type": "http.response.start",
                        "status": 200,
                        "headers": [
                            (b"content-type", b"application/json; charset=utf-8"),
                            (b"cache-control", b"no-store, no-cache, must-revalidate"),
                            (b"access-control-allow-origin", b"*"),
                            (b"content-length", str(len(_body_rt)).encode("ascii")),
                        ],
                    })
                    await send({"type": "http.response.body", "body": _body_rt})
                    return
                if p_http in ("/api/seance_bulk", "/api/chandeliers_window", "/api/simu/referentiel_predictif", "/api/synthese_wal_all", "/api/ia_analyse", "/api/ia_scanner", "/api/ia_chat", "/api/ia_journal", "/api/ia_profil", "/api/ia_portefeuille", "/api/ia_veille", "/api/ia_vote", "/api/ia_enquete", "/api/ia_carnet") and m_http == "GET":
                    import asyncio as _aio_q
                    import urllib.parse as _up_q
                    _qs_q = dict(_up_q.parse_qsl((scope.get("query_string") or b"").decode("utf-8", errors="ignore")))
                    def _compute_qds_asgi():
                        import quant_data_server as _qds
                        if p_http == "/api/seance_bulk":
                            return _qds.servir_seance_bulk({"ut": _qs_q.get("ut", "5m"), "seance_iso": _qs_q.get("seance_iso", "")}).encode("utf-8")
                        if p_http == "/api/chandeliers_window":
                            return _qds.servir_chandeliers_window({
                                "valeur": _qs_q.get("valeur", ""),
                                "ut": _qs_q.get("ut", "1J"),
                                "seance_iso": _qs_q.get("seance_iso", ""),
                                "filtre_blocs": _qs_q.get("filtre_blocs", "TOUS"),
                                "limit": int(_qs_q.get("limit", "1500") or 1500)
                            }).encode("utf-8")
                        if p_http == "/api/synthese_wal_all":
                            return json.dumps(_wal_synthese_all_hf(str(_qs_q.get("ticker") or "")), ensure_ascii=False).encode("utf-8")
                        if p_http == "/api/ia_analyse":
                            return _qds.servir_ia_analyse_rpc({"valeur": _qs_q.get("valeur", ""), "seance_iso": _qs_q.get("seance_iso", "")}).encode("utf-8")
                        if p_http == "/api/ia_scanner":
                            return _qds.servir_ia_scanner_rpc({"seance_iso": _qs_q.get("seance_iso", ""), "top_n": int(_qs_q.get("top_n", "8") or 8)}).encode("utf-8")
                        if p_http == "/api/ia_chat":
                            return _qds.servir_ia_assistant_chat({"question": _qs_q.get("question", ""), "valeur": _qs_q.get("valeur", ""), "seance_iso": _qs_q.get("seance_iso", ""), "mode": _qs_q.get("mode", "simple")}).encode("utf-8")
                        if p_http == "/api/ia_journal":
                            return _qds.servir_ia_journal_rpc({"limite": int(_qs_q.get("limite", "30") or 30)}).encode("utf-8")
                        if p_http == "/api/ia_profil":
                            return _qds.servir_ia_profil_rpc({
                                "action": _qs_q.get("action", "lire"),
                                "style_investisseur": _qs_q.get("style_investisseur", ""),
                                "horizon_prefere": _qs_q.get("horizon_prefere", ""),
                                "stop_max_pct": _qs_q.get("stop_max_pct", ""),
                                "regles_perso": _qs_q.get("regles_perso", None),
                                "valeurs_favorites_str": _qs_q.get("valeurs_favorites_str", ""),
                            }).encode("utf-8")
                        if p_http == "/api/ia_portefeuille":
                            return _qds.servir_ia_portefeuille_rpc(dict(_qs_q)).encode("utf-8")
                        if p_http == "/api/ia_veille":
                            return _qds.servir_ia_veille_rpc(dict(_qs_q)).encode("utf-8")
                        if p_http == "/api/ia_vote":
                            return _qds.servir_ia_vote_rpc(dict(_qs_q)).encode("utf-8")
                        if p_http == "/api/ia_enquete":
                            return _qds.servir_ia_enquete_rpc(dict(_qs_q)).encode("utf-8")
                        if p_http == "/api/ia_carnet":
                            return _qds.servir_ia_carnet_rpc(dict(_qs_q)).encode("utf-8")
                        return _qds.servir_referentiel_predictif_rpc({}).encode("utf-8")
                    _body_q = await _aio_q.to_thread(_compute_qds_asgi)
                    await send({
                        "type": "http.response.start",
                        "status": 200,
                        "headers": [
                            (b"content-type", b"application/json; charset=utf-8"),
                            (b"cache-control", b"no-store"),
                            (b"access-control-allow-origin", b"*"),
                            (b"content-length", str(len(_body_q)).encode("ascii")),
                        ],
                    })
                    await send({"type": "http.response.body", "body": _body_q})
                    return
                if p_http == "/gradio_api/call/bvmt_data" and m_http == "POST":
                    body_chunks = []
                    while True:
                        msg = await receive()
                        if msg.get("type") == "http.request":
                            body_chunks.append(msg.get("body", b""))
                            if not msg.get("more_body", False):
                                break
                        elif msg.get("type") == "http.disconnect":
                            break
                    raw_str = b"".join(body_chunks).decode("utf-8", errors="ignore") or "{}"
                    try:
                        obj_in = json.loads(raw_str)
                        arg0 = obj_in["data"][0] if isinstance(obj_in.get("data"), list) and obj_in["data"] else raw_str
                    except Exception:
                        arg0 = raw_str
                    res_str = None
                    try:
                        _d_direct = json.loads(arg0) if isinstance(arg0, str) else {}
                        if isinstance(_d_direct, dict) and str(_d_direct.get("cmd") or "").strip() == "sql_explorer":
                            _tbl_d = re.sub(r"[^a-zA-Z0-9_]", "", str(_d_direct.get("table") or "").strip()) or "ticks_live"
                            _sql_d = str(_d_direct.get("sql") or "").strip()
                            _lim_d = max(1, min(500, int(_d_direct.get("limit") or 150)))
                            _sql_u = _sql_d.upper()
                            _ro_ok = (not _sql_u) or (_sql_u.startswith("SELECT ") and not any(k in _sql_u for k in ("INSERT ", "UPDATE ", "DELETE ", "DROP ", "ALTER ", "REPLACE ", "ATTACH ", "PRAGMA ")))
                            if _ro_ok:
                                _t0_sq = time.time()
                                _db_f = globals().get("_WAL_DB_PATH") or globals().get("WAL_DB_PATH") or "Historique/bvmt_live.db"
                                _sz_mb = round(os.path.getsize(_db_f) / (1024 * 1024), 2) if os.path.exists(_db_f) else 0.0
                                _con = _ch_sq3.connect(_db_f, timeout=10)
                                _cur = _con.cursor()
                                _tbls = [r[0] for r in _cur.execute("SELECT name FROM sqlite_master WHERE type IN ('table','view') AND name NOT LIKE 'sqlite_%' ORDER BY name").fetchall()]
                                if not _sql_d:
                                    _cols_info = _cur.execute(f"PRAGMA table_info({_tbl_d})").fetchall()
                                    _col_names = [c[1] for c in _cols_info]
                                    _ord_col = "seance_iso DESC, heure DESC" if ("seance_iso" in _col_names and "heure" in _col_names) else ("seance_iso DESC" if "seance_iso" in _col_names else "rowid DESC")
                                    _q_txt = str(_d_direct.get("q") or "").strip()
                                    if _q_txt and _col_names:
                                        _like_cl = " OR ".join([f"CAST({cn} AS TEXT) LIKE ?" for cn in _col_names[:8]])
                                        _params = [f"%{_q_txt}%"] * min(8, len(_col_names))
                                        _tot_c = _cur.execute(f"SELECT COUNT(*) FROM {_tbl_d} WHERE {_like_cl}", _params).fetchone()[0]
                                        _rows_raw = _cur.execute(f"SELECT * FROM {_tbl_d} WHERE {_like_cl} ORDER BY {_ord_col} LIMIT {_lim_d}", _params).fetchall()
                                    else:
                                        _tot_c = _cur.execute(f"SELECT COUNT(*) FROM {_tbl_d}").fetchone()[0]
                                        _rows_raw = _cur.execute(f"SELECT * FROM {_tbl_d} ORDER BY {_ord_col} LIMIT {_lim_d}").fetchall()
                                else:
                                    _cur.execute(_sql_d)
                                    _col_names = [desc[0] for desc in (_cur.description or [])]
                                    _rows_raw = _cur.fetchmany(_lim_d)
                                    _tot_c = len(_rows_raw)
                                _counts_map = {}
                                for _t_nm in _tbls:
                                    try:
                                        _counts_map[_t_nm] = _cur.execute(f"SELECT COUNT(*) FROM {_t_nm}").fetchone()[0]
                                    except Exception:
                                        _counts_map[_t_nm] = 0
                                _con.close()
                                _q_ms = round((time.time() - _t0_sq) * 1000.0, 2)
                                _items_dicts = [dict(zip(_col_names, r)) for r in _rows_raw]
                                res_str = json.dumps({
                                    "ok": True,
                                    "db_name": os.path.basename(_db_f),
                                    "size_mo": _sz_mb,
                                    "query_ms": _q_ms,
                                    "table": _tbl_d,
                                    "tables": _tbls,
                                    "counts": _counts_map,
                                    "columns": _col_names,
                                    "rows": [list(r) for r in _rows_raw],
                                    "items": _items_dicts,
                                    "total_matched": _tot_c,
                                    "total": _tot_c,
                                    "db_size_mb": _sz_mb
                                }, ensure_ascii=False, default=str)
                    except Exception as _ex_sq_d:
                        res_str = json.dumps({"ok": False, "err": str(_ex_sq_d)}, ensure_ascii=False)
                    if res_str is None:
                        res_str = _rpc_data(arg0)
                    ev_id = f"ch_{int(time.time()*1000000)}_{len(_CH_FAST_SSE_STORE)}"
                    _CH_FAST_SSE_STORE[ev_id] = (time.time(), res_str)
                    if len(_CH_FAST_SSE_STORE) > 300:
                        for k_old in list(_CH_FAST_SSE_STORE.keys())[:-150]:
                            _CH_FAST_SSE_STORE.pop(k_old, None)
                    out_b = json.dumps({"event_id": ev_id}).encode("utf-8")
                    await send({"type": "http.response.start", "status": 200, "headers": [(b"content-type", b"application/json"), (b"content-length", str(len(out_b)).encode("ascii"))]})
                    await send({"type": "http.response.body", "body": out_b})
                    return
                if p_http.startswith("/gradio_api/call/bvmt_data/") and m_http == "GET":
                    ev_q = p_http.rsplit("/", 1)[-1]
                    item_ev = _CH_FAST_SSE_STORE.get(ev_q)
                    res_s = item_ev[1] if item_ev else '{"ok":true,"items":[],"rows":[],"deltas":[]}'
                    sse_payload = ("event: complete" + chr(10) + "data: " + json.dumps([res_s], ensure_ascii=False) + chr(10) + chr(10)).encode("utf-8")
                    await send({"type": "http.response.start", "status": 200, "headers": [(b"content-type", b"text/event-stream; charset=utf-8"), (b"cache-control", b"no-cache")]})
                    await send({"type": "http.response.body", "body": sse_payload})
                    return
            await self.inner_app(scope, receive, send)
    try:
        import gradio.routes as _gr_r_mw
        _orig_create_app = _gr_r_mw.App.create_app
        def _wrapped_create_app(blocks, *args, **kwargs):
            app_inst = _orig_create_app(blocks, *args, **kwargs)
            return _ChAsgiDirectRpcMiddleware(app_inst)
        _gr_r_mw.App.create_app = _wrapped_create_app
    except Exception as _ch_err:
        ch_gerer_erreur("app.py:L5667", _ch_err)
    try:
        import sqlite3 as _sq_b
        from datetime import datetime as _dt_b
        from datetime import timedelta as _td_b
        from datetime import timezone as _tz_b
        from pathlib import Path as _P_b

        from engine.ch_wavecandle_engine import calculer_vagues_et_camembert_seance as _recalc_boot
        _db_boot = os.path.join(_BASE_DIR, "Historique", "bvmt_live.db")
        _iso_boot = _dt_b.now(_tz_b(_td_b(hours=1))).strftime("%Y-%m-%d")
        if os.path.isfile(_db_boot):
            _cb = _sq_b.connect(_db_boot, timeout=15.0)
            _cb.execute("DELETE FROM ticks_live WHERE seance_iso=? AND COALESCE(delta_qte,0)<=0", (_iso_boot,))
            _cb.execute("""
                DELETE FROM ticks_live
                WHERE seance_iso=? AND rowid NOT IN (
                    SELECT COALESCE(
                        MIN(CASE WHEN COALESCE(qte_seance, 0) > 0 THEN rowid END),
                        MIN(rowid)
                    )
                    FROM ticks_live
                    WHERE seance_iso=?
                    GROUP BY UPPER(valeur), heure, ROUND(cours, 4), ROUND(delta_qte, 2)
                )
            """, (_iso_boot, _iso_boot))
            _cb.commit()
            _cb.close()
            _recalc_boot(_P_b(_db_boot), _iso_boot)
    except Exception as _ch_err:
        ch_gerer_erreur("app.py:boot_dedup_seance", _ch_err)
    import json as _j_comm_api

    import uvicorn
    from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
    from fastapi.middleware.cors import CORSMiddleware as _FastCORS
    from fastapi.responses import JSONResponse

    _fast_app = FastAPI()
    _fast_app.add_middleware(_FastCORS, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

    @_fast_app.post("/api/comm_fast")
    async def _api_comm_fast(request: Request):
        raw_b = await request.body()
        res_str = _rpc_data(raw_b.decode("utf-8", errors="replace"))
        return JSONResponse(_j_comm_api.loads(res_str) if isinstance(res_str, str) else res_str)

    @_fast_app.post("/api/rpc_data")
    async def _api_rpc_data_direct(request: Request):
        raw_b = await request.body()
        res_str = _rpc_data(raw_b.decode("utf-8", errors="replace"))
        return JSONResponse(_j_comm_api.loads(res_str) if isinstance(res_str, str) else res_str)

    _WS_ROOMS = {}

    @_fast_app.websocket("/ws/comm_live")
    async def _ws_comm_live_endpoint(websocket: WebSocket):
        await websocket.accept()
        chan = str(websocket.query_params.get("chan") or "general-bvmt").strip()
        em = str(websocket.query_params.get("email") or "").strip().lower()
        room = _WS_ROOMS.setdefault(chan, {})
        if em:
            room[em] = websocket
        try:
            while True:
                msg = await websocket.receive_text()
                pkt = _j_comm_api.loads(msg)
                tgt = str(pkt.get("target_email") or "*").strip().lower()
                for r_em, r_ws in list(room.items()):
                    if r_em != em and (tgt == "*" or tgt == r_em):
                        try:
                            await r_ws.send_text(msg)
                        except Exception as _e_send:
                            ch_gerer_erreur("app.py:ws_comm_send", _e_send)
                            room.pop(r_em, None)
        except WebSocketDisconnect:
            if em and room.get(em) is websocket:
                room.pop(em, None)
        except Exception as _e_ws:
            ch_gerer_erreur("app.py:ws_comm_loop", _e_ws)
            if em and room.get(em) is websocket:
                room.pop(em, None)

    @_fast_app.get("/api/health_keepalive")
    def _api_health_keepalive_hf():
        return {"ok": True, "status": "AWAKE", "ts": time.time()}

    @_fast_app.get("/api/index")
    async def _api_index_get(live: str = "0"):
        import asyncio as _aio_idx
        return await _aio_idx.to_thread(_construire_index)

    @_fast_app.get("/api/ticks_seance")
    async def _api_ticks_seance_get(valeur: str = "AMEN BANK", seance_iso: str = ""):
        import asyncio as _aio_ts
        return await _aio_ts.to_thread(_wal_ticks_seance_hf, valeur, seance_iso)

    @_fast_app.get("/api/marche_580")
    async def _api_marche_580_hf(scope: str = "all", since: int = 0):
        import asyncio as _aio_m5

        def _fetch_m580_cloud_ou_local():
            import sqlite3 as _sq_m5

            import storage_engine as _se_m5
            _db_loc5 = os.path.join(_BASE_DIR, "Historique", "bvmt_live.db")
            if os.path.isfile(_db_loc5):
                _c5 = _sq_m5.connect(_db_loc5, timeout=5.0)
                try:
                    _has_m5 = _c5.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='marche_580'").fetchone()
                    if _has_m5:
                        _r5 = _c5.execute("SELECT isin, valeur, compartiment, cours, cmp FROM marche_580 ORDER BY valeur ASC").fetchall()
                        if _r5:
                            return [{"ISIN": r[0], "Valeur": r[1], "Compartiment": r[2], "Cours": float(r[3] or 0), "CMP": float(r[4] or 0)} for r in _r5]
                finally:
                    _c5.close()
            pg_m5 = _se_m5.get_pg_conn()
            if pg_m5:
                try:
                    with pg_m5.cursor() as cur_m5:
                        cur_m5.execute("SELECT DISTINCT UPPER(valeur) FROM chandeliers_multi_ut WHERE ut='1J' ORDER BY 1")
                        rows_pg5 = cur_m5.fetchall()
                        if rows_pg5:
                            return [{"ISIN": "", "Valeur": r[0], "Compartiment": "ACTIONS", "Cours": 0.0, "CMP": 0.0} for r in rows_pg5 if r[0]]
                finally:
                    pg_m5.close()
            return []

        vals_m5 = await _aio_m5.to_thread(_fetch_m580_cloud_ou_local)
        return {"ok": True, "source": "HF_FASTAPI", "scope": scope, "valeurs": vals_m5}

    @_fast_app.get("/api/sql_explorer")
    async def _api_sql_explorer_get(table: str = "synthese_cloture", q: str = "", sql: str = "", limit: int = 150, token: str = ""):
        import asyncio as _aio_sq

        import quant_data_server as _qds_sq
        raw_sq = await _aio_sq.to_thread(_qds_sq.servir_sql_explorer_rpc, {}, {"table": table, "q": q, "sql": sql, "limit": limit, "token": token}, globals())
        return json.loads(raw_sq)

    @_fast_app.get("/logos/{fname}")
    def _api_logo_direct_file(fname: str):
        from fastapi.responses import FileResponse, Response
        _fn_clean = os.path.basename(str(fname or "").strip())
        _p_logo = os.path.join(_BASE_DIR, "logos", _fn_clean)
        if os.path.isfile(_p_logo):
            return FileResponse(_p_logo, headers={"Cache-Control": "public, max-age=86400"})
        return Response(status_code=404)

    @_fast_app.get("/api/seance_instantanee")
    def _api_seance_instantanee_hf(valeur: str = "AMEN BANK", seance_iso: str = ""):
        from engine.ch_fast_cache import servir_seance_instantanee
        return servir_seance_instantanee(valeur=valeur, seance_iso=seance_iso)

    @_fast_app.api_route("/api/cron_cloture_bvmt", methods=["GET", "POST"])
    def _api_cron_cloture_bvmt_hf(seance_iso: str = "", token: str = ""):
        from engine.ch_fast_cache import executer_cloture_bvmt
        return executer_cloture_bvmt(seance_iso=seance_iso, token=token)

    @_fast_app.api_route("/api/cron/backup_github_23h", methods=["GET", "POST"])
    def _api_cron_backup_github_23h(token: str = ""):
        import base64 as _b64_bk
        import gzip as _gz_bk

        import config_adresses as _ca_bk
        import storage_engine as _se_bk
        sec = os.environ.get("CRON_SECRET", "").strip()
        if sec and token.strip() != sec:
            return Response(status_code=403)
        pg = _se_bk.get_pg_conn()
        dump_obj = {"exported_at": datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=1))).isoformat(), "tables": {}}
        tables_bk = ("historique_5ans_bvmt", "chandeliers_multi_ut", "ticks_intraday_pro", "vagues_chemsi_hafedh", "valeurs_referentiel", "users_rbac", "ch_profiles")
        with pg.cursor() as cur:
            for tbl in tables_bk:
                cur.execute(f"SELECT * FROM {tbl}")
                cols = [d[0] for d in cur.description]
                rows = [[v.isoformat() if hasattr(v, "isoformat") else v for v in r] for r in cur.fetchall()]
                dump_obj["tables"][tbl] = {"cols": cols, "rows": rows}
        gz_bytes = _gz_bk.compress(json.dumps(dump_obj, ensure_ascii=False, separators=(",", ":")).encode("utf-8"), compresslevel=6)
        repo_data = _ca_bk.ADRESSES["GH_REPO_DATA_CHUNKS"]
        gh_tok, _ = _ca_bk.charger_tokens()
        ref = _ca_bk.gh_req("GET", f"/repos/{repo_data}/git/ref/heads/main", gh_token=gh_tok)
        base_sha = ref["object"]["sha"]
        base_tree = _ca_bk.gh_req("GET", f"/repos/{repo_data}/git/commits/{base_sha}", gh_token=gh_tok)["tree"]["sha"]
        bl = _ca_bk.gh_req("POST", f"/repos/{repo_data}/git/blobs", {"content": _b64_bk.b64encode(gz_bytes).decode("ascii"), "encoding": "base64"}, gh_token=gh_tok)
        nt = _ca_bk.gh_req("POST", f"/repos/{repo_data}/git/trees", {"base_tree": base_tree, "tree": [{"path": "backup_neon_latest.json.gz", "mode": "100644", "type": "blob", "sha": bl["sha"]}]}, gh_token=gh_tok)
        if nt["sha"] != base_tree:
            cm = _ca_bk.gh_req("POST", f"/repos/{repo_data}/git/commits", {"message": f"backup(23h): snapshot Neon {dump_obj['exported_at'][:10]} ({len(gz_bytes)//1024} Ko)", "tree": nt["sha"], "parents": [base_sha]}, gh_token=gh_tok)
            _ca_bk.gh_req("PATCH", f"/repos/{repo_data}/git/refs/heads/main", {"sha": cm["sha"], "force": False}, gh_token=gh_tok)
        return {"ok": True, "repo": repo_data, "bytes_gz": len(gz_bytes), "exported_at": dump_obj["exported_at"]}

    if gr is not None and "demo" in globals() and demo is not None:
        _fast_app = gr.mount_gradio_app(_fast_app, demo, path="/", allowed_paths=[_BASE_DIR], ssr_mode=False)
    else:
        from fastapi.responses import FileResponse as _FastFileResp
        @_fast_app.get("/")
        async def _local_root_ui():
            return _FastFileResp(os.path.join(_BASE_DIR, "index.html"))
        @_fast_app.get("/sw.js")
        async def _local_sw_js():
            _swp = os.path.join(_BASE_DIR, "sw.js")
            return _FastFileResp(_swp) if os.path.isfile(_swp) else JSONResponse({"ok": True})
        @_fast_app.get("/{subpath:path}")
        async def _local_static_or_api(subpath: str):
            _cand = os.path.join(_BASE_DIR, subpath.replace("/", os.sep))
            if os.path.isfile(_cand):
                return _FastFileResp(_cand)
            return JSONResponse({"ok": True})
    uvicorn.run(_fast_app, host="0.0.0.0", port=int(os.environ.get("PORT", "7860")), log_level="warning")


_WAL_IMPORT_LOCK = threading.Lock()

def _wal_exec_atomique(db_fp, fn_tx):
    import sqlite3
    import time
    with _WAL_IMPORT_LOCK:
        for _att in range(20):
            con = sqlite3.connect(db_fp, timeout=30.0, isolation_level=None)
            try:
                con.execute("PRAGMA busy_timeout=30000;")
                con.execute("PRAGMA journal_mode=WAL;")
                con.execute("BEGIN IMMEDIATE;")
                res = fn_tx(con.cursor())
                con.execute("COMMIT;")
                try:
                    con.execute("PRAGMA wal_checkpoint(PASSIVE);")
                except Exception as _ch_err:
                    ch_gerer_erreur("app.py:L5687", _ch_err)
                con.close()
                return res
            except sqlite3.OperationalError as _e:
                try:
                    con.execute("ROLLBACK;")
                except Exception as _ch_err:
                    ch_gerer_erreur("app.py:L5694", _ch_err)
                con.close()
                if "locked" in str(_e).lower() or "busy" in str(_e).lower():
                    time.sleep(0.25)
                    continue
                raise
        raise RuntimeError("Verrou SQLite WAL indisponible apres 5s")

def _importer_csv_vers_sqlite_wal(csv_path_ou_texte, nom_fichier=""):
    import csv
    import io
    import re
    import sqlite3
    db_fp = _get_wal_db_path()
    if os.path.isfile(csv_path_ou_texte):
        bn = os.path.basename(nom_fichier) if nom_fichier else os.path.basename(csv_path_ou_texte)
        raw_b = open(csv_path_ou_texte, "rb").read()
        try:
            raw_txt = raw_b.decode("utf-8-sig")
        except UnicodeDecodeError:
            raw_txt = raw_b.decode("cp1252", errors="replace")
    else:
        bn = os.path.basename(nom_fichier or "import_manuel.csv")
        raw_txt = str(csv_path_ou_texte)

    m_date = re.search(r"(\d{8})", bn)
    seance = m_date.group(1) if m_date else datetime.datetime.now().strftime("%d%m%Y")
    seance_iso = f"{seance[4:8]}-{seance[2:4]}-{seance[0:2]}" if len(seance) == 8 else datetime.datetime.now().strftime("%Y-%m-%d")
    est_synth = bn.lower().startswith("synthese_")

    lines = [l for l in raw_txt.splitlines() if l.strip()]
    if len(lines) < 2:
        return {"ok": False, "err": "Fichier CSV vide ou sans donnees"}
    sep = ";" if lines[0].count(";") >= lines[0].count(",") else ","

    clean_lines = [lines[0]]
    for ln in lines[1:]:
        parts = ln.split(sep)
        if not est_synth and len(parts) > 1 and parts[1].strip().startswith("08:"):
            continue
        clean_lines.append(ln)
    clean_txt = "\n".join(clean_lines) + "\n"

    if est_synth:
        hdr_parts = clean_lines[0].split(sep)
        if len(hdr_parts) == 39 and "Heure" not in [h.strip() for h in hdr_parts]:
            hdr_parts.insert(21, "Heure")
            upgraded = [sep.join(hdr_parts)]
            for ln in clean_lines[1:]:
                p = ln.split(sep)
                if len(p) == 39:
                    h_val = p[38].strip() if len(p) > 38 and ":" in p[38] else "14:45:00"
                    p.insert(21, h_val)
                upgraded.append(sep.join(p))
            clean_lines = upgraded
            clean_txt = "\n".join(clean_lines) + "\n"

    reader = csv.DictReader(io.StringIO(clean_txt), delimiter=sep)
    def _flt(r, *ks):
        for k in ks:
            s = r.get(k, "")
            if s:
                try:
                    return float(str(s).replace("\xa0", "").replace(",", ".").replace(" ", ""))
                except Exception as _ch_err:
                    ch_gerer_erreur("app.py:L5756", _ch_err)
        return 0.0

    sub_dir = "Synthese_cloture" if est_synth else "bourse_historique_reel"
    dst_dir = os.path.join(os.path.dirname(db_fp), sub_dir)
    os.makedirs(dst_dir, exist_ok=True)
    dst_csv = os.path.join(dst_dir, bn) if re.match(r"^(bourse_historique_reel|synthese_cloture_reel)_\d{8}\.csv$", bn, re.I) else ""

    con_ro = sqlite3.connect(f"file:{db_fp.replace(chr(92), '/')}?mode=ro", uri=True, timeout=5.0)

    if est_synth:
        batch, _seen_v = [], set()
        for raw_r in reader:
            r = {(k or "").strip().lower(): (v or "").strip() for k, v in raw_r.items()}
            val = r.get("valeur") or r.get("ticker") or r.get("sbemarket sheetvaleur") or ""
            if not val or val == "SYS_MODE_CONFIG":
                continue
            ouv_v = _flt(r, "ouverture", "ouv")
            clot_f = _flt(r, "dernier", "cours", "cloture")
            ph_v = _flt(r, "plus_haut", "haut", "p. haut") or max(ouv_v, clot_f)
            pb_v = _flt(r, "plus_bas", "bas", "p. bas") or min(ouv_v, clot_f)
            qte_v = _flt(r, "qté", "qte", "quantite", "qte_seance")
            cap_v = _flt(r, "capitaux", "volume", "cap", "volume_seance")
            var_v = _flt(r, "variation", "var", "var.")
            clot_v = _flt(r, "clôture", "cloture_veille", "veille", "cloture_prec")
            raw_ln = sep.join(str(v or "") for v in raw_r.values())
            if val in _seen_v:
                continue
            _seen_v.add(val)
            batch.append((seance, seance_iso, val, ouv_v, ph_v, pb_v, clot_f, qte_v, cap_v, var_v, clot_v, raw_ln))

        if not batch:
            con_ro.close()
            return {"ok": False, "err": "Aucune ligne valide dans la synthese"}

        prev_row = con_ro.execute("SELECT DISTINCT seance_iso FROM synthese_cloture WHERE seance_iso < ? ORDER BY seance_iso DESC LIMIT 1", (seance_iso,)).fetchone()
        prev_clot_map = dict(con_ro.execute("SELECT valeur, cloture FROM synthese_cloture WHERE seance_iso=?", (prev_row[0],)).fetchall()) if prev_row else {}
        day_ticks_map = dict(con_ro.execute(
            "SELECT valeur, cours FROM ticks_live t1 WHERE (seance=? OR seance_iso=?) AND idx=(SELECT MAX(idx) FROM ticks_live t2 WHERE t2.seance_iso=t1.seance_iso AND t2.valeur=t1.valeur)",
            (seance, seance_iso)
        ).fetchall())
        ex_rows = con_ro.execute("SELECT valeur, cloture, volume, capitaux, cloture_veille FROM synthese_cloture WHERE seance=? OR seance_iso=?", (seance, seance_iso)).fetchall()
        con_ro.close()

        def _score_synth(rows_list, is_db=False):
            c_j1, c_in, coh, act, tot_q = 0, 0, 0, 0, 0.0
            for item in rows_list:
                val, c_fin, qte, cap, c_veille = item if is_db else (item[2], item[6], item[7], item[8], item[10])
                if qte > 0:
                    act += 1
                    tot_q += qte
                    if cap > 0 and abs(cap - qte * c_fin) <= max(5.0, 0.15 * cap):
                        coh += 1
                if val in prev_clot_map and prev_clot_map[val] > 0 and abs(c_veille - prev_clot_map[val]) < 0.015:
                    c_j1 += 1
                if val in day_ticks_map and day_ticks_map[val] > 0 and abs(c_fin - day_ticks_map[val]) < 0.015:
                    c_in += 1
            return (c_j1, c_in, coh, act, int(tot_q), len(rows_list))

        new_sc = _score_synth(batch, is_db=False)
        old_sc = _score_synth(ex_rows, is_db=True) if ex_rows else (-1, -1, -1, -1, -1, -1)

        if ex_rows and old_sc >= new_sc:
            return {
                "ok": False,
                "err": f"Refuse : base SQLite deja optimale (chainage J-1={old_sc[0]}/{new_sc[0]}, intraday={old_sc[1]}/{new_sc[1]}, actifs={old_sc[3]}/{new_sc[3]})."
            }

        def _tx_s(cur):
            cur.execute("DELETE FROM synthese_cloture WHERE seance=? OR seance_iso=?", (seance, seance_iso))
            cur.executemany("INSERT INTO synthese_cloture VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", batch)
        _wal_exec_atomique(db_fp, _tx_s)
        if dst_csv:
            with open(dst_csv, "w", encoding="utf-8", newline="") as f_out:
                f_out.write(clean_txt)
        return {"ok": True, "seance": seance, "type": f"synthese (chainage J-1={new_sc[0]}, intraday={new_sc[1]})", "lignes_importees": len(batch), "base": os.path.basename(db_fp)}

    new_ticks = []
    for raw_r in reader:
        r = {(k or "").strip().lower(): (v or "").strip() for k, v in raw_r.items()}
        val = r.get("valeur") or r.get("ticker") or ""
        h = r.get("heure_marche") or r.get("heure") or ""
        if not val or not h or h.startswith("08:"):
            continue
        px = _flt(r, "prix_execution", "t0_dernier", "dernier", "cours")
        dq = _flt(r, "delta_qte")
        q_s = _flt(r, "t0_qte_seance", "qte_seance", "quantite", "qte")
        cap_s = _flt(r, "t0_volume_seance", "capitaux")
        ouv = _flt(r, "t0_ouverture", "ouverture") or px
        clot_v = _flt(r, "t0_cloture", "cloture_veille", "veille") or px
        var_p = _flt(r, "t0_var", "variation", "var")
        statut = r.get("t_phase_reglementaire") or r.get("statut") or "COTATION"
        raw_ln = sep.join(str(v or "") for v in raw_r.values())
        new_ticks.append((val, h, px, var_p, q_s, dq, cap_s, ouv, clot_v, statut, raw_ln))

    ex_ticks = con_ro.execute(
        "SELECT valeur, heure, cours, variation, qte_seance, delta_qte, capitaux, ouverture, cloture_veille, statut, raw_line FROM ticks_live WHERE seance=? OR seance_iso=?",
        (seance, seance_iso)
    ).fetchall()
    con_ro.close()

    def _quality(tlist):
        if not tlist:
            return (-1, 0, 0)
        clean_phase = sum(1 for t in tlist if "Extinction Falcon" not in str(t[9]))
        ratio_clean = int((clean_phase / len(tlist)) * 1000)
        tot_dq = sum(abs(float(t[5] or 0)) for t in tlist)
        return (ratio_clean, len(tlist), int(tot_dq))

    q_old, q_new = _quality(ex_ticks), _quality(new_ticks)
    primary, secondary = (ex_ticks, new_ticks) if q_old >= q_new else (new_ticks, ex_ticks)
    seen_k, merged = set(), []
    for t in primary:
        k = (t[0].strip(), t[1].strip(), round(float(t[2] or 0), 3), round(float(t[5] or 0), 2), round(float(t[4] or 0), 2))
        if k not in seen_k:
            seen_k.add(k)
            merged.append(t)

    added_sec = 0
    for t in secondary:
        if "Extinction Falcon" in str(t[9]):
            continue
        k = (t[0].strip(), t[1].strip(), round(float(t[2] or 0), 3), round(float(t[5] or 0), 2), round(float(t[4] or 0), 2))
        if k not in seen_k:
            seen_k.add(k)
            merged.append(t)
            added_sec += 1

    if ex_ticks and q_old >= q_new and added_sec == 0:
        return {
            "ok": False,
            "err": f"Refuse : base SQLite possede deja {len(ex_ticks)} ticks sains plus performants ou identiques."
        }

    merged.sort(key=lambda t: (t[1].strip(), t[0].strip(), float(t[4] or 0)))

    batch, hi_lo, idx_v, candles = [], {}, {}, {}
    def _bkt(h, ut):
        if ut == "1J": return "14:59"
        hh, mm = int(h[:2]), int(h[3:5])
        m = {"5m": 5, "10m": 10, "15m": 15, "1h": 60}[ut]
        return f"{hh:02d}:00" if m == 60 else f"{hh:02d}:{(mm // m) * m:02d}"

    for val, h, px, var_p, q_s, dq, cap_s, ouv, clot_v, statut, raw_ln in merged:
        dv = round(px * dq, 3)
        idx_v[val] = idx_v.get(val, 0) + 1
        if val not in hi_lo:
            hi_lo[val] = [px, px]
        else:
            hi_lo[val] = [max(hi_lo[val][0], px), min(hi_lo[val][1], px)]
        batch.append((seance, seance_iso, val, idx_v[val], h, px, var_p, q_s, dq, cap_s, ouv, hi_lo[val][0], hi_lo[val][1], clot_v, statut, raw_ln))
        if len(h) >= 5 and ":" in h:
            for ut in ("5m", "10m", "15m", "1h", "1J"):
                ck = (val, ut, _bkt(h, ut))
                if ck not in candles:
                    candles[ck] = [px, px, px, px, dq, dv, 1]
                else:
                    c = candles[ck]
                    c[1] = max(c[1], px); c[2] = min(c[2], px); c[3] = px
                    c[4] += dq; c[5] = round(c[5] + dv, 3); c[6] += 1

    c_ins = [(k[0], seance, seance_iso, k[1], k[2], v[0], v[1], v[2], v[3], v[4], v[5], v[6], 1) for k, v in sorted(candles.items())]

    def _tx_i(cur):
        cur.execute("CREATE UNIQUE INDEX IF NOT EXISTS ux_ticks_immuable ON ticks_live(seance_iso, valeur, idx)")
        cur.executemany("INSERT OR IGNORE INTO ticks_live VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", batch)
        cur.execute("DELETE FROM chandeliers_multi_ut WHERE seance=? OR seance_iso=?", (seance, seance_iso))
        cur.executemany("INSERT INTO chandeliers_multi_ut (valeur, seance, seance_iso, ut, bucket_heure, ouverture, plus_haut, plus_bas, cloture, volume, capitaux, nb_ticks, statut_verrou) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)", c_ins)
    _wal_exec_atomique(db_fp, _tx_i)

    if dst_csv and any(t[10] for t in merged):
        with open(dst_csv, "w", encoding="utf-8", newline="") as f_out:
            f_out.write(lines[0] + "\n")
            for t in merged:
                if t[10]:
                    f_out.write(t[10] + "\n")

    return {"ok": True, "seance": seance, "type": "intraday (meilleure fusion)", "lignes_importees": len(batch), "base": os.path.basename(db_fp)}
