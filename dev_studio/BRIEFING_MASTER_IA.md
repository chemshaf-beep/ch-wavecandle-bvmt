# BRIEFING MAITRE INTEGRAL DE A a Z — STATION CH-WAVECANDLE BVMT HFT (v3.93-HF)
_Auto-genere le 24/12/2026 19:06:16 (Africa/Tunis) — Source unique de verite_

## H. OBJECTIF GLOBAL, JALON CIBLE & ETAPES EN COURS (PRIORITE ABSOLUE)
- **Objectif global** : Stabiliser et moderniser CH-WaveCandle BVMT HFT : 100% Pre-Baked GPU, vitre verre translucide unifiee, mode Clair haute lisibilite, puis separation multi-serveurs (Collecteur / Frontal / Neon).
- **Jalon cible** : `v3.54-HF` (Actif : `v3.93-HF`)
- **[FAIT] `E1`** : Cartographie complete des 9 hebergements (HF, GitHub, Neon, Apps Script) & rollback sain v3.53-HF
- **[FAIT] `E2`** : Pipeline de validation sans doublons (inspecteur -> test_integrite -> auto_pipeline -> playwright_ui)
- **[FAIT] `E3`** : Nettoyer le residu index.html sur HF Space HafDev/ch-wavecandle
- **[FAIT] `E4`** : Inspecter dessinerStagePreBaked (L22475:22600) et re-appliquer v3.54-HF (chandeliers_window + vitre verre translucide + Mode Clair)
- **[A_FAIRE] `E5`** : Retrait propre du moteur legacy ECharts pour passer 100% Pre-Baked GPU

## A. ETAT ACTIF & INVARIANTS METIER BVMT
- **Version** : `v3.93-HF` | **Derniere seance SQLite** : `2026-12-23` | **Parite HTML** : `CH-WaveCandle.html == CH-WaveCandle-local.html == index.html` (`28,851` lignes)
- **Invariants** : Boot derniere seance + `AMEN BANK` ; verrouillage calendrier `window.__CH_LOCKED_DATE_ISO` ; Lee-Ready `T-1` (`Bid(t-1)`/`Ask(t-1)`) ; immuabilite `INSERT OR IGNORE` ; moteur 100% Pre-Baked GPU.

## B. TOPOGRAPHIE REELLE DES 9 HEBERGEMENTS & SERVICES
1. **HF Space Moteur (`HafDev/ch-wavecandle`)** : Public (`Running on Zero`), `app.py` + **UNIQUEMENT `CH-WaveCandle.html`** (**JAMAIS `index.html`**). Hydrate `bvmt_live.db` au boot et sauvegarde 5min/15h01.
2. **HF Space Collecteur (`HafDev/ch-wavecandle-collector`)** : Private (`Running on Zero`), collecte live MAC SA / BVMT + Lee-Ready.
3. **HF Dataset (`HafDev/ch-wavecandle-data`)** : Private (`~115 Mo`), `Historique/bvmt_live.db`, `chat_media/`, `chat_messages.json`, `jalons/`.
4. **GitHub Code (`chemshaf-beep/ch-wavecandle-bvmt`, `main`)** | 5. **GitHub Pages (`ch-wavecandle/ch-wavecandle.github.io`, `main`)** | 6. **GitHub Data (`chemshaf-beep/ch-wavecandle-data`, `main`, `<25 Mo`)**.
7. **Neon PostgreSQL (`ch-wavecandle-db`, AWS Frankfurt, Free Plan)** : Medias, chat, images/graphiques (identifiants intouchables).
8. **Google Apps Script (`CH-WaveCandle OTP Mailer`, 20 nov. 2026)** : `doPost(e)` via `GmailApp.sendEmail` + `doGet(e)` ; secret `MAIL_WEBHOOK_URL` dans Settings HF.
9. **Poste Local (`C:\Bourse\Station_CH_Wavecandle`)** & sauvegarde `C:\Bourse\Sauvegardes_Station\passage_prebaked`.

## C. SCHEMA & COMPTEURS REELS SQLITE WAL (`Historique\bvmt_live.db`)
- **`carnet_ordres_audit`** (`369,308` lignes) : `ticker, libelle, isin, sens, heure, ordres, quantite, prix, cumul, seance_iso, heure_python, etat, changements_detectes, cto, vto, seuil_s_haut, seuil_s_bas, seuil_d_haut, seuil_d_bas, dernier, cloture, prev_qt_a, prev_achat, prev_vente, prev_qt_v, prev_cto, prev_vto`
- **`carnet_ordres_consolide`** (`4,086` lignes) : `ticker, isin, sens, rang, ordres, quantite, prix, cumul, source_priorite, concordance`
- **`carnet_variations`** (`8,439` lignes) : `seance, seance_iso, valeur, heure_python, heure_marche, etat, changements, qt_achat, achat, vente, qt_vente, cto, vto, seuil_s_haut, seuil_s_bas, seuil_d_haut, seuil_d_bas, dernier, cloture, prev_qt_achat, prev_achat, prev_vente, prev_qt_vente, prev_cto, prev_vto`
- **`chandeliers_gros_blocs_ut`** (`34,770` lignes) : `valeur, seance, seance_iso, ut, bucket_heure, filtre_blocs, ouverture, plus_haut, plus_bas, cloture, volume, capitaux, nb_ticks, statut_verrou, qte_ach, qte_ven, qte_neu, ticks_ach, ticks_ven, ticks_neu`
- **`chandeliers_multi_ut`** (`34,000` lignes) : `valeur, seance, seance_iso, ut, bucket_heure, ouverture, plus_haut, plus_bas, cloture, volume, capitaux, nb_ticks, statut_verrou, qte_ach, vol_ach, qte_ven, vol_ven, qte_neu, vol_neu, ticks_ach, ticks_ven, ticks_neu, qte_achat, qte_vente, qte_neutre, filtre_blocs`
- **`fondamentaux_predictifs_bvmt`** (`584` lignes) : `isin, val_group, flottant, div_previsionnel, per, roe, pbk, div_yield, ost_date, ost_type, part_maj_pct, score_predictif, updated_ts`
- **`limites_carnet`** (`1,539` lignes) : `isin, sens, rang, ordres, qte, prix`
- **`logos_bvmt`** (`1,559` lignes) : `cle, dossier, nom_fichier, content_type, blob_data`
- **`marche_580`** (`584` lignes) : `isin, seq_id, compartiment, valeur, code_ticker, cours, cmp, payload_json`
- **`meta_session`** (`13` lignes) : `cle, valeur`
- **`meta_wal`** (`3` lignes) : `cle, valeur`
- **`orderflow_alertes`** (`2,669` lignes) : `id, seance_iso, heure, isin, valeur, type_alerte, nature_ordre, sens, prix, qte, nb_paliers, wobi_pct, microprice, details_json`
- **`orderflow_metrics`** (`124` lignes) : `isin, valeur, heure, wobi_pct, microprice, cto, vto, qte_achat_reg, qte_vente_reg, nb_hors_seuil, derniere_nature, derniere_regle_lr, derniere_alerte, updated_ts`
- **`profondeur_ordres`** (`2,623` lignes) : `ticker, libelle, isin, rang, sens, heure, ordres, quantite, prix`
- **`serveurs_lifecycle_audit`** (`11` lignes) : `id, serveur_id, version_moteur, boot_id, heure_demarrage, heure_arret_estimee, statut_integrite, nb_ticks_memoire, nb_valeurs_actives, detail_json`
- **`sqlite_sequence`** (`3` lignes) : `name, seq`
- **`sqlite_stat1`** (`30` lignes) : `tbl, idx, stat`
- **`stats_camembert_seance`** (`369` lignes) : `seance, seance_iso, valeur, h_deb, h_fin, qte_ach, vol_ach, cmp_ach, ticks_ach, qte_ven, vol_ven, cmp_ven, ticks_ven, qte_neu, vol_neu, cmp_neu, ticks_neu, vol_total, cap_total, ticks_total, agressivite_ach_pct, nb_vagues, updated_at`
- **`synthese_cloture`** (`5,913` lignes) : `seance, seance_iso, valeur, ouverture, plus_haut, plus_bas, cloture, volume, capitaux, variation, cloture_veille, raw_line, qte_ach, vol_ach, qte_ven, vol_ven, qte_neu, vol_neu, ticks_ach, ticks_ven, etat, qt_a, achat, vente, qt_v, cto, vto, cmp, seuil_s_haut, seuil_s_bas, seuil_d_haut, seuil_d_bas, heure, diff_qte_nette, diff_vol_nette, cmp_diff_nette, spread_millimes, spread_pourcent, imbalance_carnet, phase_reglementaire, nature_operation, tendance_veille, tendance_ouverture, heure_reprise_calcul, volatiles_alertes, etat_calcule, heure_calculee, est_sys_config`
- **`ticks_live`** (`58,243` lignes) : `seance, seance_iso, valeur, idx, heure, cours, variation, qte_seance, delta_qte, capitaux, ouverture, plus_haut, plus_bas, cloture_veille, statut, raw_line, heure_python, nature_operation, phase_reglementaire, alerte_volatilis, alerte_seuil, graph_flash, t0_cmp, t0_etat, t0_qt_a, t0_achat, t0_vente, t0_qt_v, t0_cloture, t0_cto, t0_vto, t0_ouverture, t0_dernier, t0_var, t0_cmp_brut, t0_qte_seance, t0_volume_seance, t0_heure_marche, t1_etat, t1_qt_a, t1_achat, t1_vente, t1_qt_v, t1_cloture, t1_cto, t1_vto, t1_ouverture, t1_dernier, t1_var, t1_cmp, t1_qte_seance, t1_volume_seance, date_seance_fr`
- **`ticks_reels`** (`13,593` lignes) : `exec_id, isin, valeur, heure, prix, qte, sens_lr, bid_ref, ask_ref, seance_iso, nature`
- **`vagues_polygonales`** (`17,021` lignes) : `id, seance, seance_iso, valeur, vague_idx, sens, heure_deb, heure_fin, prix_deb, prix_fin, prix_haut, prix_bas, cumul_qte, cumul_vol, cmp_vague, nb_ticks, nature_dominante, sommets_json`

## D. REPERES EXACTS DU CODE (`CH-WaveCandle.html` & `app.py`)
- `getOpfs (Cache OPFS/IDB)` -> `CH-WaveCandle.html:L1347`
- `estThemeClair (Theme Clair/Sombre)` -> `CH-WaveCandle.html:L4185`
- `dessinerGraphique (Moteur ECharts)` -> `CH-WaveCandle.html:L5155`
- `construireObjetSeance` -> `CH-WaveCandle.html:L5250`
- `panelAutres (Menu Autres)` -> `CH-WaveCandle.html:L10923`
- `chPbHoverTooltip (Vitre survol GPU)` -> `CH-WaveCandle.html:L21559`
- `hMaxPolygonePb (GPU 25%+zoom)` -> `CH-WaveCandle.html:L22446`
- `angL (Etiquette pente plancher)` -> `CH-WaveCandle.html:L22556`
- `dessinerStagePreBaked (Rendu GPU)` -> `CH-WaveCandle.html:L23075`
- `__CH_COMPUTE_BVMT_Y_BOUNDS` -> `CH-WaveCandle.html:L24965`
- `syncLiveFromSqliteWal (Poller WAL)` -> `CH-WaveCandle.html:L25128`
- `majCarteEtatMarchePreBaked` -> `CH-WaveCandle.html:L27415`
- `def executer_requete_sbe_marche_live():` -> `app.py:L1973`
- `def _sync_lot_vers_hf_space(paires_rel_fp, msg="Auto-archive BVMT lo` -> `app.py:L2226`
- `def _sync_vers_hf_space(rel, fp):` -> `app.py:L2259`
- `def _sync_vers_repo_bvmt_principal(tk, headers, rel, b64):` -> `app.py:L2281`
- `def sync_github_cloud():` -> `app.py:L2375`
- `def _get_live_dirs():` -> `app.py:L3529`
- `def _sync_chat_depuis_github():` -> `app.py:L3709`
- `def _wal_live_snapshot_hf(ticker: str = ""):` -> `app.py:L4173`
- `def _lire_neon_live_ticks(valeur: str = "", seance_iso: str = "", si` -> `app.py:L4251`
- `if cmd == "verifier_reception_seance":` -> `app.py:L5680`
- `if cmd == "collector_lifecycle_report":` -> `app.py:L5708`
- `if cmd == "serveurs_status":` -> `app.py:L5739`
- `if cmd == "force_backup_dataset":` -> `app.py:L5747`
- `if cmd == "sql_explorer":` -> `app.py:L5750`
- `if cmd == "chandeliers_window":` -> `app.py:L5769`
- `if cmd == "live_snapshot":` -> `app.py:L5923`
- `if cmd == "get_logo":` -> `app.py:L5925`
- `if cmd == "dev_audit":` -> `app.py:L5927`
- `if cmd == "dev_repair":` -> `app.py:L5929`
- `if cmd == "ticks_seance":` -> `app.py:L5931`
- `if cmd == "synthese_wal_all":` -> `app.py:L5933`
- `if cmd == "sql_explorer":` -> `app.py:L5935`
- `if cmd == "whoami_role":` -> `app.py:L5951`
- `if cmd == "admin_list_users":` -> `app.py:L5954`
- `if cmd == "admin_create_special_user":` -> `app.py:L5970`
- `if cmd == "admin_set_role":` -> `app.py:L5992`
- `if cmd == "save_user_preset":` -> `app.py:L6036`
- `if cmd == "delete_user_preset":` -> `app.py:L6047`
- `if cmd == "multi_agg":` -> `app.py:L6056`
- `if cmd == "chat_upload_media":` -> `app.py:L6058`
- `if cmd == "chat_get_media":` -> `app.py:L6072`
- `if cmd == "chat_edit":` -> `app.py:L6110`
- `if cmd == "chat_delete":` -> `app.py:L6145`
- `if cmd == "chat_list":` -> `app.py:L6165`
- `if cmd == "chat_set_pseudo":` -> `app.py:L6188`
- `if cmd == "chat_post":` -> `app.py:L6207`
- `if cmd == "mobile_capture":` -> `app.py:L6255`
- `if cmd == "index":` -> `app.py:L6257`

## E. ARCHITECTURE CIBLE (`ARCHITECTURE_REFONTE_MASTER.md`)
﻿# CAHIER DES CHARGES MAÎTRE — CH-WAVECANDLE PRO (REFONTE INTÉGRALE)

## 1. MÉTHODE PROPRIÉTAIRE CHEMSI HAFEDH (RÈGLES EXACTES)
- **Segmentation en Vagues Directionnelles** : nouvelle vague déclenchée uniquement au changement de sens (`ACHAT` / `VENTE` / `NEUTRE`), calcul de `cumul`, `montant`, `cmp = montant / cumul`, `prix_deb -> prix_fin`.
- **Géométrie des Vagues Polygonales** : polygone flottant au-dessus du plancher de prix fléché (`plancherPts` : vert `#00FF66` hausse, rouge `#FF3B3B` baisse, jaune `#FFD700` stable) + enveloppe volumétrique supérieure (`calcWaveHeightPb` avec exposant anti-outlier `0.38` vs `0.65`) + 3 étiquettes (`N ticks` au sommet, `volume cumulé` au centre, `prix_deb->prix_fin` pivoté selon l'angle de pente).
- **8 Modes de Rendu 100 % Pre-Baked GPU** : `Vagues Polygonales`, `Bulles Volumétriques (CMP)`, `Chandeliers 3D` (volume en haut + `%` agressivité en bas), `Bougies Japonaises`, `Ligne / Aire`, `Heikin-Ashi`, `Renko`, `Footprint / Cluster`.
- **Repères Horaires Officiels BVMT** : `08:55 Pré-Ouv.`, `14:00 Pré-Clôt.`, `14:05 Fix`, `14:15 TAL`, `14:20 Blocs`, `14:25 Fin Blocs`, `14:45 Post-Clôt.`, `15:00 Clôt.`.

## 2. PRÉSENTATION & INTERFACE INSTITUTIONNELLE (MAQUETTE V13 VALIDÉE)
- **Esthétique Feutrée (`Glassmorphism`)** : Sombre & Clair Haute Lisibilité (émeraude `#047857`, carmin `#b91c1c`, ambre `#b45309`, ardoise `#0f172a` en mode Clair), **sans modes Avion/Voiture**.
- **Contrôle Universel des Fenêtres** : toutes les fenêtres et sous-sections ont `▾/▸` (replier) et `✕` (fermer), rouvrables depuis la Topbar ou la languette latérale `◀ Flux`.
- **Bandeau Indices & Capitaux BVMT** : `TUNINDEX`, `TUNINDEX20` + répartition capitaux (`Continu`, `Fixing`, `Blocs`, `Total Marché`).
- **Sélecteur Unifié `🔍 Sélection Valeurs ▾`** : affiché au démarrage tant qu'aucune valeur n'est ouverte ; onglets officiels BVMT (`Toutes les actions 75`, `🏢 Secteurs BVMT` avec secteur unifié **Banques, Assurances & Services Financiers (Leasing)**, `Lignes secondaires 237`, `Hors cote 2`, `Obligations 255`, `⭐ Mes favoris`) + badges de statut (`C`, `F`, `R`, `S`).
- **Panneau Droit BVMT** : Carnet d'Ordres 5 Limites **côte à côte** (`ORD | QTÉ | ACHAT || VENTE | QTÉ | ORD` + ligne `TOTAL` + jauge seuils statiques/dynamiques), Histogramme **Quantité par Cours (POC)**, et **Radar Multiséances**.
- **Modales Officielles BVMT** : `📋 Fiche & Fondamentaux` (ISIN, Compartiment, Capitalisation, PER, Dividende, Fourchette 52 sem., Performances `1S/1M/3M/6M/YTD/1A` vs TUNINDEX, Actionnariat, Ratios IB, OST) et `🏆 Palmarès & Seuils`.
- **Sécurité RBAC Stricte** : les outils techniques (`Explorateur SQL`, `Spy Audit`, `Benchmark`, passerelles `.bat`) et la bascule `Mode Utilisateur / Dev` sont **strictement masqués** aux utilisateurs standard (`role === 'user'`).

## 3. SOURCES DE DONNÉES & ARCHITECTURE 3-TIERS
- **Tier 1 (Chaud & Live)** : **Neon PostgreSQL (`ch-wavecandle-db`)** + **SQLite WAL local (`bvmt_live.db`)**.
- **Tier 2 (Data Lake Parquet)** : **Hugging Face Dataset (`HafDev/ch-wavecandle-data`)**.
- **Tier 3 (Miroir & Secours)** : **GitHub Data (`chemshaf-beep/ch-wavecandle-data`)** + **GitHub Pages (`ch-wavecandle/ch-wavecandle.github.io`)** + **Vault (`chemshaf-beep/bvmt-users-vault`)**.
- **Nouveaux Endpoints `/mktApi` & `/stats/gdfApi` à collecter** :
  1. `/mktApi/sbe/market/80` (14 indices BVMT dont TUNINDEX & TUNINDEX20)
  2. `/mktApi/sbe/session` (statut officiel `open` / `closed`)
  3. `/stats/gdfApi/cours-titre/historique/valeur/isin/{isin}/5` (5 ans / 1205 séances brutes & ajustées + PER/PBK/Div/Perf)
  4. `/stats/gdfApi/valeur/isin/{isin}` & `/stats/gdfApi/valeur/secteur/{code}`
  5. `/stats/gdfApi/actionnaire/valeur/isin/{isin}`
  6. `/stats/gdfApi/analyse-financiere/ib/{isin}`
  7. `/stats/gdfApi/ost/valeur/isin/{isin}`
- **Communication Live** : Collecteur -> `POST /api/ingest_delta` (batch 1.5s) -> Neon PostgreSQL -> `GET /api/stream_live` (SSE < 80ms) -> Buffers GPU Pre-Baked.

## 4. SPÉCIALISATION DES SERVEURS, CHANDELIERS 3D (9 UT) & RÉPONDEUR GOOGLE
- **Serveur 1 (`HafDev/ch-wavecandle-collector` — Privé)** : Acquisition brute MAC SA/BVMT, détection Lee-Ready 6 niveaux, détection Gros Blocs/Iceberg/Spoofing, construction des Vagues Polygonales Chemsi Hafedh, agrégation des **Chandeliers 3D Multi-UT sur les 9 horizons (`5m`, `15m`, `1h`, `1J`, `1S`, `1M`, `3M`, `6M`, `1A`)** avec pourcentage d'agressivité, calcul WOBI 5 Limites (hors-seuils exclus) & Microprice `µP`, écriture batch Neon (2s) et archive Parquet `zstd` à 15h10.
- **Serveur 2 (`HafDev/ch-wavecandle` — Public)** : Interface Web Pre-Baked GPU, diffusion Live SSE (`150 ms`), lecture directe des graphiques pré-calculés dans Neon, authentification & RBAC (`user`/`dev`/`admin`), Salon Chat communautaire, Mes Analyses & Alertes Prix.
- **Répondeur Google (Google Apps Script)** : Relais cloud de secours, ping de maintien actif uniquement pendant la séance BVMT (`08h50–15h15` Tunis) pour économiser les quotas gratuits, et notification immédiate en cas d'alerte critique (expiration session MAC SA ou gros bloc exceptionnel).

## F. REGLES D'INGENIERIE & PIPELINE VALIDATION SANS DOUBLONS
- Toujours inspecter via `station_inspecteur_code.py` avant patch ; valider `ast.parse` + Biome/Playwright local **AVANT** push HF ; attendre **45s** post-HF ; `CommitOperationAdd` sur HF ; prefixe API GitHub lu depuis `app.py`.
- **4 commandes sans doublons** : `python station_inspecteur_code.py --index` -> `python test_integrite_totale.py` -> `python station_auto_pipeline.py` -> `python test_playwright_ui.py`.

## G. JOURNAL TECHNIQUE (`DOSSIER_REPRISE_TECHNIQUE.md`)
- **[2026-12-21 13:19] Détecteur Spécialisé Dates Historiques (`audit_sondes_dates_historiques.py` + sonde Guard `DATE_HIST_DRIFT` / `VAGUES_GEOM_CORRUPT`)** : Vérifie en API et sous Chromium Playwright que toute séance historique (`18/12/2026`, `20 vagues` sur `AMEN BANK`) conserve sa date et ses sommets normalisés `{heure, prix, qte}` sans dérive live.

- **[2026-12-21 17:51] Jalon `v3.54-HF` Validé (26/26 + Champion + UI)** : 1) `app.py` (`chandeliers_window`) enrichi avec `qte_ach/ven/neu`, `ticks_ach/ven/neu`, `cmp` exact et fallback `COUNT(*)` depuis `ticks_live` ; 2) Vitre de survol Multiséances (`#chPbHoverTooltip`) alignée sur le style verre translucide *Séance unique* (`rgba(...,0.22)`, `blur(6px) saturate(130%)`, liseré gauche coloré, Capitaux DT et CMP 3 déc.) ; 3) Mode Clair haute lisibilité sur bougies creuses et chandeliers (`#047857`, `#b91c1c`, `#b45309`, `#0f172a`) ; 4) Combinaison optimale de validation sans doublons gravée : `station_inspecteur_code.py --index` -> `test_integrite_totale.py` -> `station_auto_pipeline.py` -> `test_playwright_ui.py`.

### CARTOGRAPHIE COMPLÈTE, QUOTAS & FEUILLE DE ROUTE STRATÉGIQUE
* **1. Hugging Face — Moteur du site (Space actif) :** `HafDev/ch-wavecandle` (`app.py` + **uniquement `CH-WaveCandle.html`** ; ne jamais y pousser `index.html`).
* **2. Hugging Face — Collecteur live (Space actif) :** `HafDev/ch-wavecandle-collector` (collecte temps réel MACSA / BVMT).
* **3. Hugging Face — Base & Jalons (Dataset actif) :** `HafDev/ch-wavecandle-data` (`Historique/`, `chat_media/`, `chat_messages.json`, `jalons/` + futur circuit de sécurité automatisé).
* **4. Base Cloud Neon (PostgreSQL) :** Gère médias, chat, images et graphiques (identifiants intouchables ; évolution prévue : vidéos + connexion directe audio/visuelle ; pool léger pour préserver les heures compute).
* **5. Répondeur Google Apps Script :** Envoi des emails/codes d'inscription et validation des accès (évolution prévue : collecte live + visualisation des emails et inscriptions).
* **6. GitHub & GitHub Pages :** `chemshaf-beep/ch-wavecandle-bvmt` (`principal`) | `chemshaf-beep/ch-wavecandle-data` (`main`, archive SQLite WAL consolidée en tranches `< 25 Mo`) | `ch-wavecandle/ch-wavecandle.github.io` (`main`, site public `index.html`).
* **7. Quotas & Optimisation HF / GitHub :** Fichiers `< 25 Mo` sur GitHub, 0 archive `.zip`/`.db` dans le code, regroupement en 1 seul `create_commit` atomique sur Hugging Face, rendu 100 % GPU côté client.
* **8. Poste Local & Sauvegardes :** `C:\Bourse\Station_CH_Wavecandle` | `C:\Bourse\Sauvegardes_Station\passage_prebaked` (**0 push avant validation visuelle**).
* **CAP STRATÉGIQUE :**
  1. Retrait propre du moteur Standard (ECharts) pour passer 100 % en Pre-Baked GPU,
  2. Validation visuelle complète,
  3. Migration directe vers la **nouvelle architecture multi-serveurs spécialisés, bases spécialisées et HTML purement professionnel**.

### INDEX EXHAUSTIF DES FONCTIONS, CONSTANTES & VARIABLES (28851 lignes)
* getOpfs (OPFS/IDB) : `CH-WaveCandle.html:L1347`
* estThemeClair : `CH-WaveCandle.html:L4185`
* dessinerGraphique (Legacy Stub) : `CH-WaveCandle.html:L5155`
* hauteurMaxPx (Legacy Stub) : `CH-WaveCandle.html:L22440`
* construireObjetSeance : `CH-WaveCandle.html:L5250`
* panelAutres (Menu Autres) : `CH-WaveCandle.html:L10923`
* chPbHoverTooltip (Vitre survol) : `CH-WaveCandle.html:L21559`
* dessinerStagePreBaked (GPU) : `CH-WaveCandle.html:L23075`
* hMaxPolygonePb (GPU 25%+zoom) : `CH-WaveCandle.html:L22446`
* angL (Étiquette pente plancher) : `CH-WaveCandle.html:L22556`
* __CH_COMPUTE_BVMT_Y_BOUNDS : `CH-WaveCandle.html:L24965`
* monterEmpreinteAdminEtLiveSousTitre : `CH-WaveCandle.html:L27328`
* majCarteEtatMarchePreBaked : `CH-WaveCandle.html:L27415`
* ch-autres-subgroups-css : `CH-WaveCandle.html:L3048`
* __CH_SELECTED_OBJECT (Sélection) : `CH-WaveCandle.html:L27465`
* ch-autres-flyout-root (Tiroirs) : `CH-WaveCandle.html:L3049`
