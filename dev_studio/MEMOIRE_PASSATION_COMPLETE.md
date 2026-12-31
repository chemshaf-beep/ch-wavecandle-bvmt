# DOSSIER DE PASSATION TECHNIQUE & OPÉRATIONNEL — CH-WAVECANDLE HFT
**Méthode Chemsi Hafedh — Station Quantitative BVMT**
**Dernière mise à jour vérifiée :** 28/12/2026 07:26:25
**Répertoire maître :** `C:\Bourse\Station_CH_Wavecandle`

---

## 1. État Vérifié de la Station & Métriques Réelles
* **`index.html`** : `1,467,979` octets (Moteur 100 % Pre-Baked Canvas2D GPU, zéro ECharts en production, coffre IndexedDB AES `v3.94-clean`, cache RAM instantané `2.5–6.5 ms`).
* **`sw.js`** : Stratégie **Network-First (`cache: "no-store"`)** sur `index.html` et la navigation (`zéro Ctrl+F5 requis` après déploiement) + **Cache-First** sur `/logos/`.
* **Base SQLite WAL (`Historique/bvmt_live.db`)** :
  * Ticks temps réel (`ticks_live`) : **`61,986`**
  * Vagues polygonales (`vagues_polygonales`) : **`17,717`**
  * Chandeliers journaliers (`chandeliers_multi_ut`, `ut='1J'`) : **`3,858`**
  * Dernière séance clôturée en base : **`2026-12-25`** (`25/12/2026`)
* **Arsenal de Validation (`dev_studio/test_integrite_totale.py`)** : **`27/27` tests obligatoires**, verrouillés automatiquement dans `dev_studio/station_dev_studio.py` (`VERROU_OBLIGATOIRE_TESTS_AVANT_DEPLOY`) avant toute validation humaine et avant tout déploiement.

---

## 2. Correctifs Majeurs Validés & Verrouillés
1. **Bascule & Cadrage Multiséances (`index.html`)** :
   * Bascule automatique en granularité **Journalier (`1J`)** au premier passage `Séance unique -> Multiséances`.
   * Désactivation des bornes de seuils journaliers intraday (`__CH_COMPUTE_BVMT_Y_BOUNDS`) en mode `MULTI`, réinitialisation automatique de `yManualMin`/`yManualMax` et marge verticale confortable **`+22 %` haut / `+12 %` bas**.
   * Réaffichage systématique de `#chNativePreBakedStage` (`st.style.display = "block"`) lors des hits `_pbCache` (élimine tout écran noir lors d'un aller-retour `Séance unique <-> Multiséances`).
2. **Synchronisation KPI & Latence (`index.html` + `assets/js/ch_dev_guard.js`)** :
   * Synchronisation immédiate (`< 5 ms`, `HTTP=0`) du cadran central (`syncCockpitGauge` + `_syncKpiDepuisHitRaw`) sur `prix_fin`/`close` et `qte_dern_op`/`cumul` en **Séance unique** et **Multiséances**.
   * Panneau **⏱️ Chronomètre & Latence Dev** (`#ch-dev-chrono-panel`) piloté par délégation globale sur `document`.
3. **Intégrité Backend & Données (`quant_data_server.py`)** :
   * Validation stricte `YYYY-MM-DD` de `seance_iso` bloquant toute erreur PostgreSQL Neon (`invalid input syntax for type date: "undefined"`).
4. **Pipeline de Déploiement Sécurisé (`dev_studio/station_dev_studio.py`)** :
   * Commande unique : `python dev_studio\station_dev_studio.py deploy "<message>"`
   * Exécute obligatoirement les **27/27 tests** (dont Playwright HF Live + Playwright Local E2E), exige `ok` de l'opérateur, puis synchronise le Space Backend HF, le Space Frontal Statique HF et les 2 dépôts GitHub (`ch-wavecandle/ch-wavecandle.github.io`, `chemshaf-beep/ch-wavecandle-bvmt`).

---

## 3. Règles Impératives pour la Suite (Perfectionnement de l'Intelligence Artificielle)
* **Zéro modification à l'aveugle** : Toujours inspecter les lignes exactes (`station_inspecteur_code.py` / lecture ciblée) avant tout patch.
* **Patchs chirurgicaux uniquement** : Utiliser `dev_studio/patch_guard.py` (`appliquer_patch_texte_securise` + `valider_contenu`), interdisant tout `except: pass` silencieux et toute modification ambiguë.
* **Contrôle statique systématique** : `biome lint --diagnostic-level=error index.html sw.js` (JS/HTML) et `ruff check .` (Python).
* **Auto-apprentissage permanent** : Enregistrer chaque avancée via `station_inspecteur_code.memoriser_experience(...)` et reconstruire l'index (`construire_index()`).
* **Déploiement strictement encadré** : Uniquement via `python dev_studio\station_dev_studio.py deploy "..."` (qui exécute automatiquement les **27/27 tests** avant le push).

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
