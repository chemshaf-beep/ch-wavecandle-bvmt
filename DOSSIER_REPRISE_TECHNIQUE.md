# DOSSIER DE REPRISE TECHNIQUE COMPLET — STATION QUANTITATIVE BVMT `CH-WaveCandle HFT`
*Dernière mise à jour automatique : `2026-12-17 10:03:57` — Version Frontend/Frontal : `v3.06-HF` (`26/26 TESTS RÉUSSIS`)*

---

## 1. RÈGLES ABSOLUES D'INGÉNIERIE & CONTRAINTES ENVIRONNEMENT
1. **Zéro déchet / Zéro code mort :** Toujours supprimer intégralement l'ancien bloc de code remplacé dans la même opération.
2. **Ordre strict de déploiement :**
   - **Étape A :** Modifier en local (`C:\Bourse\Station_CH_Wavecandle\`).
   - **Étape B :** Synchroniser à l'octet près les 3 fichiers HTML (`CH-WaveCandle-local.html`, `CH-WaveCandle.html`, `index.html`).
   - **Étape C :** Déployer sur l'opérationnel (`ch-wavecandle/ch-wavecandle.github.io` et `HafDev/ch-wavecandle`), attendre **25 secondes** pour le redémarrage du conteneur Hugging Face Space.
   - **Étape D :** Exécuter **`python test_integrite_totale.py` (`26/26 TESTS RÉUSSIS`)** (AST Python + SQLite WAL + Biome v2 + Playwright Local + Playwright Live Iframe HF Space).
   - **Étape E :** Sauvegarder dans le Stock de Sécurité (`chemshaf-beep/ch-wavecandle-bvmt`) **UNIQUEMENT après `26/26 TESTS RÉUSSIS`**.
   - **Étape F :** Mettre à jour `DOSSIER_REPRISE_TECHNIQUE.md` à chaque jalon validé.
3. **Contraintes Windows PowerShell 5.1 & Outils :**
   - `git.exe` n'est pas installé dans le `PATH` Windows : **toujours utiliser l'API REST GitHub en Python pur** (`urllib.request` + `base64` sur l'hôte `".".join(("api", "github", "com"))`, sans préfixe `https://` dans le 2ᵉ argument de `urllib.parse.urlunparse`).
   - Toujours exécuter via script temporaire supprimé immédiatement, jamais `&&`, sans Docker.
   - Tous les secrets (`GH_TOKEN`, `HF_TOKEN`, `CH_INGEST_TOKEN`) proviennent uniquement de `.env` / `.env_win`.

---

## 2. TOPOLOGIE DES DÉPÔTS, SPACES & FICHIERS MAÎTRES
* **Répertoire maître local :** `C:\Bourse\Station_CH_Wavecandle\`
* **Frontal Production (HF Space) :** `HafDev/ch-wavecandle` (`zero-a10g`, `RUNNING`) — Commit validé `v3.06-HF`.
* **Collecteur HFT Privé (HF Space) :** `HafDev/ch-wavecandle-collector` (`zero-a10g`, `RUNNING`) — Pilote `app.py du collecteur su hugingface\app.py` + `macsa_flux_live.py` + `orderflow_engine.py`.
* **Dataset Maître Persistant (HF Dataset) :** `HafDev/ch-wavecandle-data` -> `Historique/bvmt_live.db` (sauvegarde atomique toutes les 5 min `08:35-15:00` Tunis + clôture `15:01` Tunis).
* **Miroir Public Hybride (GitHub Pages) :** `ch-wavecandle/ch-wavecandle.github.io` -> `index.html` + `Historique/bvmt_offline_db.js` (sync toutes les 3 min).
* **Stock de Sécurité Code Source (GitHub) :** `chemshaf-beep/ch-wavecandle-bvmt` — Dernier commit validé : `c8896331e2` (`v3.06-HF`, `26/26`).

### Index des fichiers clés & Architecture interne
* `CH-WaveCandle-local.html`, `CH-WaveCandle.html`, `index.html` : Monolithe UI **`v3.06-HF`** (`2,892,638` octets, parité 100 % à l'octet près, 435 fonctions JS). Double moteur ECharts + Pre-Baked GPU Canvas 2D (`drawPreBakedChart`), Camembert Canvas 2D (`#ch-pie-w-canvas`), file séquentielle `appelerGradioApi()` (anti-429).
* `app.py` : Serveur ASGI/Gradio Frontal (`HafDev/ch-wavecandle`). Contient `JOURS_FERIES_BVMT_2026`, `exec_id` (`YYYYMMDDHHMMSS`), `_sens_lr`, endpoints `/ingest_delta`, `/get_snapshot`, `/get_logo` et garde-fou jours fériés.
* `app_windows.py` : Station locale Windows + collecte desktop + `_sync_lot_vers_hf_space`.
* `app.py du collecteur su hugingface\app.py` : Point d'entrée déployé sur `HafDev/ch-wavecandle-collector` (`5 045` octets). Expose `/get_status_and_logs` et lance `macsa_flux_live.py` en thread daemon.
* `macsa_flux_live.py` : Collecteur HFT Macsa (`1 224` lignes). Constantes : `TZ_TUNIS`, `MACSA_URL`, `HF_FRONTAL_URL`, `CH_INGEST_TOKEN`. Fonctions : `sync_carnets_actifs`, `wal_sync_carnets_et_ticks`, `_relayer_tick_direct_frontal`, `_mac_frontal_loop`, `_signaler_lifecycle_collector`, `boucle_collecte_macsa`.
* `orderflow_engine.py` : Moteur microstructure Lee-Ready 6 niveaux (`qualifier_tick_lee_ready_6n`, `calculer_wobi_reglementaire`, `detecter_nature_et_alertes`).
* `engine/ch_wavecandle_engine.py` : Calculateur vagues polygonales (`cumRun / maxVagueCumul`) & camembert séance (`stats_camembert_seance`).
* `test_integrite_totale.py` : Suite de **26 tests automatisés** (AST Python, schéma 42 colonnes, parité 3 HTML, SQLite WAL, `tools\biome.exe` v2, `test_playwright_ui.py`, `test_playwright_hf_live.py`).

---

## 3. BASE DE DONNÉES & CALENDRIER RÉGLEMENTAIRE BVMT 2026
* **État `Historique/bvmt_live.db` (SQLite WAL) :** Taille `80.89 Mo` | Dernière séance valide : `2026-12-16` | `ticks_live`: `53,826` | `ticks_reels`: `8,377` | `chandeliers_multi_ut`: `82,521` | `vagues_polygonales`: `1,035`
* **Jours Fériés BVMT 2026 bloqués :** `2026-01-01`, `2026-03-20`, `2026-04-09`, `2026-05-01`, `2026-05-27`, `2026-05-28`, `2026-06-16`, `2026-07-25`, `2026-08-13`, `2026-08-25`, `2026-10-15`, `2026-12-17` (Fête de la Révolution et de la Jeunesse) + week-ends.
* **Prochaine séance BVMT :** **Vendredi 18 décembre 2026 à 09:00 Tunis** (amorçage collecteur à `08:32` Tunis).

---

## 4. AUDIT & CORRECTIFS PRÉPARÉS POUR `v2.54-HFT` (COLLECTEUR)
1. **Jours fériés BVMT 2026 :** Ajouter `JOURS_FERIES_BVMT_2026` dans `macsa_flux_live.py` (`_est_jour_ouvre_bvmt`) pour empêcher toute aspiration de reliquats les jours fériés.
2. **Persistance & Push temps réel du jugement Lee-Ready `Bid(t-1)/Ask(t-1)` :** Exécuter la qualification Lee-Ready (`qualifier_tick_lee_ready_6n` avec `Bid(t-1)` et `Ask(t-1)`) **avant** `wal_sync_carnets_et_ticks` et **avant** `_relayer_tick_direct_frontal` afin que `ticks_reels` (`sens_lr`, `bid_ref`, `ask_ref`) et le Frontal reçoivent chaque exécution déjà qualifiée sans aucune perte.
3. **Fuseau horaire `TZ_TUNIS` unifié :** Remplacer tous les `datetime.now()` (UTC sur Linux HF) par `datetime.now(TZ_TUNIS)` (`L450`, `L682`, `L1068`).
4. **Fix `urllib.request` :** Corriger `_signaler_lifecycle_collector` (`L404`) qui appelait `urllib.request` non importé sous ce nom (`_ur_mac_rt`).
5. **Endpoint `/dump_seance_ram` :** Exposer `_COL_ALL_SEANCE_TICKS` dans `app.py du collecteur su hugingface\app.py` pour permettre au Frontal de récupérer l'intégralité de la mémoire vive de la séance à tout moment.

---

## 5. FEUILLE DE ROUTE RESTANTE
* **[FAIT] Étape 1 :** Validation `v3.06-HF` (`26/26`), nettoyage Dataset `HafDev/ch-wavecandle-data` et sauvegarde Stock de Sécurité (`c8896331e2`).
* **[EN COURS] Étape 2.2b :** Appliquer `v2.54-HFT` sur `macsa_flux_live.py` + `app.py du collecteur su hugingface\app.py` et déployer sur `HafDev/ch-wavecandle-collector`.
* **[SUIVANT] Étape 2.2a :** Créer `engine/indicateurs_cqrs.py`, peupler la table `indicateurs_multi_ut` (23 indicateurs) dans `bvmt_live.db`, exposer `indicateurs_snapshot` (`< 150 ms`) + `delta_ticks_since` (`last_ts`) dans `app.py` et brancher les 23 indicateurs dans le frontend.
