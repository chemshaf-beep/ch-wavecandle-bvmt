# MÉMOIRE DE PASSATION TECHNIQUE & OPÉRATIONNELLE — CH-WAVECANDLE PRO (v3.93-HF)

## 1. ARCHITECTURE MODULAIRE (ZERO CORS, 100% GPU)
- **app.py** : Point d'entrée unique ASGI / Gradio (`HafDev/ch-wavecandle`), sert `CH-WaveCandle.html` (100% `NativePreBakedEngine` GPU, zéro ECharts), routes ASGI directes (`/api/live_radar_tick`, `/api/seance_bulk`, `/api/chandeliers_window`, `/bvmt_api`) avec cache RAM court (`1.5s`) et hydratation au démarrage (`[DATASET-BOOT-SYNC]`).
- **quant_data_server.py** : Données boursières BVMT, Lee-Ready 6 Niveaux, Vagues Polygonales, Carnet 5L, Chandeliers 3D, `/api/simu/referentiel_predictif`, fallback automatique sur Neon Postgres (`ticks_intraday_pro`) pour la séance clôturée du jour, et `servir_sql_explorer_rpc`.
- **frontal_services_server.py** : 29 services frontaux (RBAC, OTP Google Apps Script, Chat & Médias, Presets utilisateur, Diagnostic Dev, Mobile Capture et `mes_analyses` Neon Postgres).
- **HafDev/ch-wavecandle-collector (`collector_app.py`)** : Collecteur isolé du navigateur, écrit live dans Neon Postgres + batch Dataset HF, réveillé par `.github/workflows/wake_hf_spaces.yml` via `config_adresses.py` (zéro URL en dur). *Chantier futur noté : `timeout=25s` + backoff `15s` sur `[FRONTAL-PUSH-ERR]`.*

## 2. LOGIQUE MÉTIER & RÉGLEMENTAIRE BVMT (HEURE DE TUNIS)
- **Groupes en Continu (`11`, `12`, `99`)** : `08:30` Pré-ouverture | `09:00` Fixing d'ouverture -> Continu | `14:00` Pré-fixing clôture | `14:05` Fixing clôture | `14:05–14:15` TAL (Trading au Dernier Cours).
- **Groupes au Fixing (`21`, `22`, `32`, `51`, `52`, `71`, `81`)** : `08:30–11:30` Pré-ouverture | `11:30` 1er Fixing | `11:30–14:05` Pré-ouverture | `14:05` 2nd Fixing.
- **Marché de Gros / Blocs & Clôture** : `14:15` Fermeture continu & ouverture marché de gros | `14:45` Fermeture marché de gros (fenêtre corrections jusqu'à `15:00`) | `15:00` Fermeture définitive du marché.
- **Immuabilité & Lee-Ready** : Toute exécution `(seance_iso, valeur, ExecID)` est immuable (`INSERT OR IGNORE`). Lee-Ready calculé sur le carnet `T-1`.
- **Simulateur Prédictif Unifié** : 3 scénarios (`FONDAMENTAL`, `BLOCS`, `STRESS`), 4 horizons (`+5/+10/+20/+60` séances ouvrées), respect réglementaire (`±3%`, `TABLE_RAMADAN_BVMT`, gels `15m/10m/5m`), cache local + sauvegarde/rechargement cloud Neon (`mes_analyses`).

## 3. UTILISATION DES MOYENS DE BORD (`dev_studio/`)
- `python dev_studio\station_dev_studio.py search "terme"` : Recherche dans l'index auto-apprenant (`.ch_code_index.json`).
- `python dev_studio\station_dev_studio.py check` : Contrôle intelligent ciblé (AST Python, `0 except: pass`, Biome JS, DOM/Champion).
- `python dev_studio\station_dev_studio.py anomalies` : Détecteur spécialisé SRE (`detecteur_anomalies_sre.py` : SQLite WAL, cohérence sélecteur/titre, anti-clignotement DOM, `0` erreur HTTP/JS, latence HF).
- `python dev_studio\station_dev_studio.py audit` : Détecteur d'anomalies + Banc d'essai intégral (`banc_essai_integral.py`).
- `python dev_studio\station_dev_studio.py deploy "message"` : Contrôle local -> Push synchronisé HF Space + GitHub -> Mise à jour `BRIEFING_MASTER_IA.md` -> Attente 45s -> Vérification Playwright live.
- **Règles strictes** : `0` erreur & `0` warning (Biome + Console), `0 except: pass` / `0` catch vide (`window.__CH_GUARD` / `ch_gerer_erreur`), `0` URL en dur (`config_adresses.py`), sauvegarde de référence dans `C:\Bourse\Sauvegardes_Station\avant_decoupage_serveurs_et_simu_predictive_20261224`.
