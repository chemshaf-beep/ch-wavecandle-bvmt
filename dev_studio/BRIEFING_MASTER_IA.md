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
