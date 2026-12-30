# DOSSIER DE PASSATION — STATION CH WAVECANDLE (BVMT) — PRODUCTION VERROUILLÉE (2026-12-29 10:55 Tunis)
• Base Métier Complète (engine/base_connaissance_bvmt.json) : 143 valeurs BVMT indexées (cours réels, plages 52 semaines, liquidité 20j, pas de cotation officiel 0.001 / 0.010 / 0.020 TND, frais place de Tunis 0,95 % A/R, fiscalité PEA vs Compte Ordinaire, repli garanti cours_reference > 0 au 1er et au 2e passage).
• Veille Parallèle, Déchiffreur Multilingue & Auto-Apprentissage (engine/veille_bvmt_cmf.py + engine/lexique_bvmt.json) : Collecte 8 threads (BVMT, CMF, BCT, IlBoursa, Managers.tn, Webmanagercenter, Tunisie Valeurs), traduction FR / AR / EN / Tunisien-Arabizi, mémorisation dynamique (apprendre_terme_lexique + commande "Retiens que...").
• Persistance Cloud HF Dataset (quant_data_server.py + app.py) : Restauration automatique au boot du Space HF depuis HafDev/ch-wavecandle-data/ia_etat_persistant.json et sauvegarde asynchrone (debounce 3s) des tables IA (ia_carnet_positions, ia_profils_utilisateurs, ia_consensus_communaute, ia_enquetes_reponses, ia_veille_officielle, ia_veille_sources_perso) et du lexique appris.
• Cerveau Collectif & Carnet TND (engine/ch_alpha_bvmt_pro.py) : Isolation stricte par user_id, votes collectifs, micro-enquêtes 1 clic, et carnet de bord complet (ajouter, lire, fermer avec calcul en direct du gain/perte latent en TND).
• Cockpit & Projection Graphique Universelle (index.html + assets/js/ch_ia_quant_panel.js) : 100 % UTF-8 pur sans BOM (biome = 0 erreur), déballage RPC universel (_unwrapRpc), fonction unifiée dessinerProjectionIaSurPreBaked (OBJECTIF IA, ENTRÉE IA, STOP IA) active dans tous les modes (CHANDELIERS, HEIKIN_ASHI, RENKO, KAGI, FOOTPRINT, DELTA_BARS), Comparateur Duel côte à côte, Carnet TND avec bouton ✕ Clôturer et badge temps réel des signaux forts.
• Sonde Automatique Développeur & Liste Blanche Déploiement (dev_studio/sonde_controle_ia.py + dev_studio/station_dev_studio.py) : 6/6 contrôles bloquants + 26/26 tests + déploiement complet des modules engine/ et assets/ vers Hugging Face Spaces et GitHub.

---

## MISE A JOUR ARCHITECTURE HYBRIDE 5 PILIERS & MOTEUR DUAL-LAYER (30/12/2026)

### 1. Bases & Services Cloud Enregistrés dans `config_adresses.py`
* **Hugging Face Spaces (`16 Go RAM`)** : `HafDev/ch-wavecandle` (`https://hf.space`), `HafDev/ch-wavecandle-frontal` (`https://hf.space`), `HafDev/ch-wavecandle-collector`.
* **Neon PostgreSQL (`0,5 Go` — Couche Chaude)** : `ticks_intraday_pro`, `limites_carnet_live`, `indices_bvmt_live` (rétention glissante `15` séances ouvrées). Variables `.env` / HF Secrets : `NEON_DATABASE_URL`, `DATABASE_URL`.
* **Turso SQLite Edge (`9 Go` Francfort — Couche Tiède)** : `libsql://ch-wavecandle-graph-chems-haf.aws-eu-central-1.turso.io` (`vagues_polygonales`, `stats_camembert_seance`, `synthese_cloture`, `chandeliers_multi_ut`, `marche_580`, `actionnariat_bvmt`, `operations_titres_ost`, `ratios_financiers_ib`, `profils_blocs_historiques`, `portefeuilles_etats_financiers`, `blocs_intelligence_log`). Variables : `TURSO_DATABASE_URL`, `TURSO_AUTH_TOKEN`.
* **TiDB Cloud Starter (`50 Go` — Couche Froide)** : `https://tidbcloud.com` (`carnet_ordres_audit`, `carnet_variations`, `orderflow_alertes`). Variables : `TIDB_DATABASE_URL`, `TIDB_HOST`, `TIDB_PORT`, `TIDB_USER`, `TIDB_PASSWORD`.
* **Cron-job.org (`Africa/Tunis`, Lun–Ven)** : Keep-alive `*/10 8-15 * * 1-5` (`/api/health_keepalive`) + Clôture `5 15 * * 1-5` (`/api/cron_cloture_bvmt?token=$CRON_SECRET`).

### 2. Nouveaux Modules Moteur & Mécanismes
* `engine/ch_turso_sync.py` : Client HTTP Turso (`TursoClientKA`), création des index couvrants et purge glissante Neon > 15j.
* `engine/ch_tidb_archive.py` : Connecteur PostgreSQL/TLS vers TiDB Cloud Starter (`50 Go`).
* `engine/ch_fast_cache.py` : Cache RAM LRU (`256 Mo`), boucle incrémentale `350 ms` (`/dev/shm/ch_live_truth.json`), dédoublonnage strict `(heure, cours, qte)` et endpoints `/api/seance_instantanee` + `/api/cron_cloture_bvmt`.
* `engine/ch_blocs_intelligence.py` : Référentiel capitalistique RAM (`~180 Ko`), algorithme **Lee-Ready Dual-Layer** séparant le carnet central pur des blocs négociés (`BLOC_PRIME`, `BLOC_DECOTE`, `BLOC_GRE_A_GRE`, `BLOC_OBLIGATAIRE_TAUX`, `ARBITRAGE_DROITS_OST`), calcul `% capital`, `% flottant`, seuils légaux CMF (`2% / 5% / 10% / 20% / 33,3% / 40%`) et analogues historiques 5 ans (`47` profils calibrés et ajustés des OST).
* `quant_data_server.py` : Branchement de `/api/chandeliers_window` et `/api/seance_bulk` sur **Turso Edge** lorsque `bvmt_live.db` n'est pas en local.

### 3. Procédure Officielle Unique de Déploiement
* Toujours passer par **`python dev_studio\station_dev_studio.py deploy "<message>" ok`** (exécute Sonde `6/6` -> `cmd_check` + `audit_champion_bvmt.py` -> `test_integrite_totale.py` `26/26` -> `_maj_sw_sha256_et_sri()` -> push HF Frontal + HF Static + GitHub Backup + GitHub Pages -> Mémoire & Index -> attente `45 s` -> `test_playwright_hf_live.py` -> `audit_champion_bvmt.py`).
