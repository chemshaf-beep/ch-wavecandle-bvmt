# DOSSIER DE PASSATION — INTÉGRATION DE L'INTELLIGENCE ARTIFICIELLE FINANCIÈRE
## Station Quantitative HFT BVMT — CH-WaveCandle Pro (v4.0-PRO) | Tunis, 26/12/2026

### 1. Architecture Multi-Serveurs & Stockage
- **Frontal Statique CDN (`HafDev/ch-wavecandle-frontal` & `ch-wavecandle.github.io`)** : `index.html` (`100% NativePreBakedEngine GPU`, 0 ECharts, CSS PC `>=761px` vs Mobile `<=760px` strict, Boot `~262 ms`).
- **Moteur Data & Services (`HafDev/ch-wavecandle`)** : `app.py` (ASGI Gzip `/api/seance_bulk`, `/api/chandeliers_window`, `/api/synthese_wal_all`, `/api/simu/referentiel_predictif`) + `quant_data_server.py` + `frontal_services_server.py` + `comm_live_server.py` + `circuit_securite_dataset.py` + `storage_engine.py`.
- **Collecteur HFT Isolé (`HafDev/ch-wavecandle-collector`)** : `macsa_flux_live.py` avec worker asynchrone non-bloquant (`0 ms` boucle Lee-Ready), stream Neon `<2s` (`ticks_intraday_pro`), Boîte Noire 10 séances (`boite_noire_10s/*.jsonl.gz`) et Verrou Anti-Purge.
- **Dataset & Circuit de Sécurité Cryptographique (`HafDev/ch-wavecandle-data`)** : `Historique/bvmt_live.db` (`62` séances dont `2026-12-25` à `1 621` ops, `61 986` ticks, `17 717` vagues polygonales), `jalons/MANIFESTE_INTEGRITE.json` (SHA-256 `10ca1afea288...`, `concordance_sha256: true`) et auto-réparation au boot.
- **Base Cloud Neon Postgres (`ch-wavecandle-db`)** : `36 Mo / 512 Mo` (`7%`), 24 tables actives dont `ch_profiles`, `ch_channels`, `ch_channel_members`, `ch_messages_v2`, `ch_media_catalog`, `webrtc_signals` (TTL 10m), `ch_room_scheduler`.

### 2. Modules Fonctionnels Opérationnels
1. **Analyse Quantitative & Vagues Polygonales GPU** : 10 modes natifs (`Vagues Polygonales`, `Chandeliers 3D`, `Footprint Bid×Ask`, `Volume Profile POC/VA`, `Delta Bars`, etc.), Carnet 5 Limites BVMT, Time & Sales Lee-Ready 6 Niveaux.
2. **Simulateur Prédictif Unifié (Web Worker)** : 100 % réglementation BVMT (`TABLE_RAMADAN_BVMT`, seuils `±3 %`, gels `15m/10m/5m`, borne `6,09 %`), fondamentaux PER/ROE/PBK/DivYield/OST/Flottant, 3 scénarios et sauvegarde Neon (`mes_analyses`).
3. **Communication, Salons, Groupes, Médiathèque & Visioconférence « Scène & Salle » (`#btnOpenChat` / `Alt+V`)** :
   - 3 onglets : `💬 Salons & Groupes` (citations `$VALEUR`), `🎙️ Scène & Salle` (`1..6` présentateurs vidéo au choix avec `P=3` optimum, file des mains levées `✋`, partage caméra ou Canvas CH-WaveCandle live), `🎬 Médiathèque BVMT`.
   - Régulateur Équitable : `P2P <= 4` illimité 24h/24 | paliers SFU automatiques (`0-70%` Normal `90m`, `70-90%` Partage `45m & P<=2`, `90-98%` Audio+Graphique, `>98%` P2P `<=4`).

### 3. Prochain Chantier pour la Session Suivante
- **Visualisation live des emails & inscriptions Google Apps Script** + **Intégration de l'Intelligence Artificielle Financière** (analyse prédictive multi-signaux, détection d'anomalies de carnet et synthèse décisionnelle BVMT).
### 4. Collecte Live & Visualisation Emails / Inscriptions Google Apps Script (Actif v4.0-PRO)
- **Persistance & Audit Neon Postgres (`gas_email_audit.py` + `storage_engine.py`)** :
  - Tables `ch_gas_email_audit` (purge glissante 90 jours, code masqué `48****`, mesure latence `ms`, statut HTTP) et `ch_pending_otp` (survie des codes OTP aux redémarrages HF, purge 24h).
  - Pré-validation DNS MX + suggestion automatique de fautes de frappe (`gmial.com` -> `gmail.com`) avant consommation de quota.
  - Jauge quota journalier GAS (`X / 100 emails/24h`) avec bascule automatique vers secours à `85 %`.
- **Cockpit Admin Live (`index.html` -> `👑 Administrateur` -> `📩 Emails & Inscriptions GAS`)** :
  - KPI temps réel (`Quota 24h`, `Taux de conversion %`, `Latence GAS ms`, `OTP actifs`), journal chronologique live et bouton **🧪 Tester GAS**.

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

- **Plan d'Optimisation Zero-Latency enregistré** : `dev_studio/PLAN_OPTIMISATION_ZERO_LATENCY.md` (Phases 0 à 4 : Banc Miroir Cloud -> Packs Statiques CDN < 1,5 Mo -> Service Worker Zero-Latency -> FastAPI Pur sans Gradio).
