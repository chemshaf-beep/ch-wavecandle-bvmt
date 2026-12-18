# DOSSIER DE REPRISE TECHNIQUE COMPLET — STATION QUANTITATIVE BVMT `CH-WaveCandle HFT`
*Dernière mise à jour automatique : `2026-12-17 10:41:12` — Frontal `v3.07-HF` + Collecteur `v2.54-HFT` (`26/26 TESTS RÉUSSIS`)*

---

## 1. RÈGLES ABSOLUES D'INGÉNIERIE & CONTRAINTES ENVIRONNEMENT
1. **Zéro déchet / Zéro code mort :** Toujours supprimer intégralement l'ancien bloc de code remplacé dans la même opération.
2. **Ordre strict de déploiement :**
   - **Étape A :** Modifier en local (`C:\Bourse\Station_CH_Wavecandle\`).
   - **Étape B :** Synchroniser à l'octet près les 3 fichiers HTML (`CH-WaveCandle-local.html`, `CH-WaveCandle.html`, `index.html`).
   - **Étape C :** Déployer sur l'opérationnel (`ch-wavecandle/ch-wavecandle.github.io`, `HafDev/ch-wavecandle`, `HafDev/ch-wavecandle-collector`), attendre **25 secondes** pour le redémarrage du conteneur Hugging Face Space.
   - **Étape D :** Exécuter **`python test_integrite_totale.py` (`26/26 TESTS RÉUSSIS`)** (AST Python + SQLite WAL + Biome v2 + Playwright Local + Playwright Live Iframe HF Space).
   - **Étape E :** Sauvegarder dans le Stock de Sécurité (`chemshaf-beep/ch-wavecandle-bvmt`) **UNIQUEMENT après `26/26 TESTS RÉUSSIS`**.
   - **Étape F :** Mettre à jour `DOSSIER_REPRISE_TECHNIQUE.md` à chaque jalon validé.
3. **Contraintes Windows PowerShell 5.1 & Communication :**
   - **Toujours découper les scripts longs ou multi-étapes en au moins 2 parties courtes** lors de l'envoi dans le chat.
   - `git.exe` n'est pas installé dans le `PATH` Windows : **toujours utiliser l'API REST GitHub en Python pur** (`urllib.request` + `base64` sur l'hôte `".".join(("api", "github", "com"))`, sans préfixe `https://` dans le 2ᵉ argument de `urllib.parse.urlunparse`).
   - Toujours exécuter via script temporaire supprimé immédiatement, jamais `&&`, sans Docker.
   - Tous les secrets (`GH_TOKEN`, `HF_TOKEN`, `CH_INGEST_TOKEN`) proviennent uniquement de `.env` / `.env_win`.

---


### Règle architecturale des 3 fichiers HTML (Topologie & Synchronisation)
* **`index.html`** : dédié **exclusivement** à **GitHub Pages (`ch-wavecandle/ch-wavecandle.github.io`)** (portail hybride / miroir public). Ne jamais l'uploader sur `HafDev/ch-wavecandle`.
* **`CH-WaveCandle.html`** : dédié **exclusivement** à **Hugging Face Space (`HafDev/ch-wavecandle`)** (station cloud temps réel).
* **`CH-WaveCandle-local.html`** : dédié **exclusivement** à **la station locale Windows (`app_windows.py`)**.
* **Principe de synchronisation :** Ces 3 fichiers peuvent différer selon leur cible d'hébergement (pas d'obligation d'identité binaire strictement identique), mais **chaque évolution fonctionnelle ou correctif doit être appliqué et déployé de manière synchronisée sur les 3 cibles**.
* **Discipline console :** Toujours limiter chaque sortie console à **35–40 lignes maximum** par tranche et découper les scripts longs en **au moins 2 parties courtes**.

## 2. TOPOLOGIE DES DÉPÔTS, SPACES & FICHIERS MAÎTRES
* **Répertoire maître local :** `C:\Bourse\Station_CH_Wavecandle\`
* **Frontal Production (HF Space) :** `HafDev/ch-wavecandle` (`zero-a10g`, `RUNNING`) — **`v3.07-HF`** déployé et validé (`26/26`).
* **Collecteur HFT Privé (HF Space) :** `HafDev/ch-wavecandle-collector` (`zero-a10g`, `RUNNING`) — **`v2.54-HFT`** déployé et validé en production (`0 tick` aspiré le jour férié `2026-12-17`, 4 verrous actifs).
* **Dataset Maître Persistant (HF Dataset) :** `HafDev/ch-wavecandle-data` -> `Historique/bvmt_live.db` (propre, 0 reliquat `2026-12-17`).
* **Miroir Public Hybride (GitHub Pages) :** `ch-wavecandle/ch-wavecandle.github.io` -> `index.html` + `Historique/bvmt_offline_db.js`.
* **Stock de Sécurité Code Source (GitHub) :** `chemshaf-beep/ch-wavecandle-bvmt`.

### Index des fichiers clés & Mécanismes déployés
* `CH-WaveCandle-local.html`, `CH-WaveCandle.html`, `index.html` : Monolithe UI **`v3.07-HF`** (`2,892,638` octets, parité 100 % à l'octet près, 435 fonctions JS). Double moteur ECharts + Pre-Baked GPU Canvas 2D (`drawPreBakedChart`), Camembert Canvas 2D (`#ch-pie-w-canvas`), file séquentielle `appelerGradioApi()` (anti-429).
* `app.py` : Serveur ASGI/Gradio Frontal (`HafDev/ch-wavecandle`). Contient `JOURS_FERIES_BVMT_2026`, consommation prioritaire de `sens_lr` et `nature` Lee-Ready `Bid(t-1)/Ask(t-1)` dans `sync_intraday`, et l'endpoint **`verifier_reception_seance`** (`PRAGMA quick_check` + comptage exact `ticks_live` / `ticks_reels` en SQLite).
* `macsa_flux_live.py` & `app.py du collecteur su hugingface\app.py` : Collecteur **`v2.54-HFT`**. Intègre `JOURS_FERIES_BVMT_2026`, fuseau `TZ_TUNIS_HFT` unifié, qualification Lee-Ready `Bid(t-1)/Ask(t-1)` avant écriture SQLite WAL & push Frontal, endpoint `/dump_seance_ram` et **purge automatique sécurisée** (`_purger_operations_seance_achevee`) qui vérifie d'abord la persistance en base sur le Frontal via `verifier_reception_seance` avant de vider la mémoire du collecteur.
* `orderflow_engine.py` : Moteur microstructure Lee-Ready 6 niveaux (`qualifier_tick_lee_ready_6n`, `calculer_wobi_reglementaire`, `detecter_nature_et_alertes`).
* `engine/ch_wavecandle_engine.py` : Calculateur vagues polygonales (`cumRun / maxVagueCumul`) & camembert séance (`stats_camembert_seance`).
* `test_integrite_totale.py` : Suite de **26 tests automatisés** (AST Python, schéma 42 colonnes, parité 3 HTML, SQLite WAL, `tools\biome.exe` v2, `test_playwright_ui.py`, `test_playwright_hf_live.py`).

---

## 3. BASE DE DONNÉES & CALENDRIER RÉGLEMENTAIRE BVMT 2026
* **État `Historique/bvmt_live.db` (SQLite WAL) :** Taille `80.89 Mo` | Dernière séance valide : `2026-12-16` | `ticks_live`: `53,826` | `ticks_reels`: `8,377` | `chandeliers_multi_ut`: `82,521` | `vagues_polygonales`: `1,035`
* **Jours Fériés BVMT 2026 bloqués :** `2026-01-01`, `2026-03-20`, `2026-04-09`, `2026-05-01`, `2026-05-27`, `2026-05-28`, `2026-06-16`, `2026-07-25`, `2026-08-13`, `2026-08-25`, `2026-10-15`, `2026-12-17` (Fête de la Révolution et de la Jeunesse) + week-ends.
* **Prochaine séance BVMT :** **Vendredi 18 décembre 2026 à 09:00 Tunis** (amorçage collecteur automatique à `08:32` Tunis).

---

## 4. AVANCEMENT DE LA FEUILLE DE ROUTE
* **[FAIT & VALIDÉ 26/26] Étape 1 :** Clôture `v3.07-HF`, purge `2026-12-17` sur Dataset `HafDev/ch-wavecandle-data`, sauvegarde Stock de Sécurité.
* **[FAIT & VALIDÉ 26/26] Étape 2.2b :** Déploiement Collecteur **`v2.54-HFT`** + Frontal **`app.py`** (Lee-Ready `Bid(t-1)/Ask(t-1)` temps réel, Jours Fériés 2026, `TZ_TUNIS`, `/dump_seance_ram`, vérification SQLite `verifier_reception_seance` avant purge).
* **[PROCHAINE ÉTAPE] Étape 2.2a :** Créer `engine/indicateurs_cqrs.py`, peupler la table `indicateurs_multi_ut` (**23 indicateurs**) sur toutes les paires `(valeur, ut)` de `chandeliers_multi_ut` (`['5m', '10m', '15m', '1h', '1J', '3M', '6M', '1A']`), exposer `indicateurs_snapshot` (`< 150 ms`) + `delta_ticks_since` (`last_ts`) dans `app.py` et brancher les 23 indicateurs dans le frontend.

## JOURNAL VIVANT D'AVANCEMENT (MIS À JOUR AUTOMATIQUEMENT)
* **État local prêt pour validation (`v3.34-HF`, zéro commit en attente) :** Badge `<meta name="ch-version">` et `#ch-auto-ver-badge` synchronisés sur les 3 HTML.
* **Politique stricte des Polygones Vague nature (100 % unifiée entre `Standard ECharts` et `Pre-Baked GPU`) :**
  1. **Plancher direct tick-à-tick :** La base du polygone relie directement chaque tick `(x_k, y_k)` au suivant `(x_{k+1}, y_{k+1})` en suivant l'évolution réelle des prix (sans palier horizontal artificiel `endX`).
  2. **Hauteur strictement proportionnelle aux quantités :** Chaque tick `k` a pour hauteur `h_k = Math.max(2, (q_k / maxTickQteSeance) * pasGraduationYPx)`, où `maxTickQteSeance` est le volume unitaire maximal d'un tick sur toute la séance (`864` titres sur `AMEN BANK` 16/12/2026) et `pasGraduationYPx` est la distance exacte en pixels entre deux graduations de cours de l'axe Y, sans écrêtage `yTopGrid` grâce à la marge haute de `+1 graduation` sur `yAxis.max`.
  3. **Précalculs CQRS unifiés :** `Standard ECharts` et `Pre-Baked GPU` consomment tous deux `vagues_polygonales` (`17` Vagues nature) et `stats_camembert_seance` (`64 %` Achat, `4 668` titres).

### RÈGLE OFFICIELLE DE L'ÉCHELLE Y (BVMT — 2 PHASES)
* **Phase 1 — Au démarrage (0 vague représentée) :** L'axe Y est calé sur les **bornes réglementaires BVMT** (réservation basse -> réservation haute + marge).
* **Phase 2 — Dès que la 1ʳᵉ vague est finie (`premiereVagueFinie`) :** L'axe Y se cale dynamiquement sur le **Plus Haut et le Plus Bas réels de la séance, majorés de `15 %`** autour de l'amplitude `[prixMin, prixMax]`.
* **Relais temps réel carnets & variations d'accumulation (`macsa_flux_live.py` -> `app.py`) :** Envoi continu de `carnets` (`limites_carnet`) et `carnet_variations` durant l'accumulation (`08:55`–`09:00`) et la séance (`09:00`–`14:00`), + auto-migration `chandeliers_multi_ut` (`qte_achat`, `qte_vente`, `qte_neutre`, `nb_ticks`).
* **Préservation bout-en-bout Lee-Ready temps réel (`macsa_flux_live.py` -> `app.py`) :** Indexation et application directe de `ticks_leeready` (`sens_lr`, `nature`, `bid_ref`, `ask_ref`) sur `ticks_live`, `ticks_reels` et `vagues_polygonales` lors de chaque `sync_intraday`.

### RÈGLE REPLAY & SIMULATIONS (CONSERVATION DÉFINITIVE)
* **Persistance intégrale :** Tout tick (`ticks_live` / `ticks_reels` : `sens_lr`, `nature_operation`, `Bid(t-1)`, `Ask(t-1)`) et toute variation de carnet (`carnet_variations`, `limites_carnet`, accumulation `08:55` + séance) sont conservés définitivement dans `bvmt_live.db` et sauvegardés toutes les 5 min dans `HafDev/ch-wavecandle-data` pour le **Replay Séance** et les **Simulations**.

### POLITIQUE AXE Y & 4 ÉTIQUETTES SEUILS BVMT (MISE À JOUR)
* **4 étiquettes sur l'axe Y :**
  1. **Sommet (verte) :** Seuil statique haut (`seuilStatiqueHaut`).
  2. **Base (rouge) :** Seuil statique bas (`seuilStatiqueBas`).
  3. **Entre les deux (2 étiquettes) :** Seuil dynamique haut (`seuilDynamiqueHaut`) et seuil dynamique bas (`seuilDynamiqueBas`).
* **Cadrage minimum strict de l'axe Y :** Dès que la 1ʳᵉ vague est finie, l'axe Y prend le Plus Haut / Plus Bas majorés de `20 %`, **sans jamais être plus étroit que les seuils dynamiques** (`minY <= seuilDynamiqueBas` et `maxY >= seuilDynamiqueHaut`), borné par les seuils statiques (sauf dépassement réglementaire).

### RÈGLE D'HYGIÈNE DU CODE À CHAQUE INSPECTION
* **Nettoyage continu :** À chaque inspection de fichier, détecter et éliminer systématiquement **les doublons, les anomalies et le code mort** au fur et à mesure.

### RÈGLE D'INDEXATION CONTINUE DES FICHIERS
* **Mise à jour d'index après chaque changement :** Actualiser systématiquement la carte des lignes clés dans `DOSSIER_REPRISE_TECHNIQUE.md` après chaque modification afin d'accélérer et cibler directement les recherches futures.

### CARTE DES LIGNES CLÉS (INDEX ACTIF — 25742 lignes)
* `Dessiner_Stage_PreBaked_GPU` : `CH-WaveCandle.html:L22046`
* `ECharts_markLine_4_seuils` : `CH-WaveCandle.html:L5034`
* `Compute_BVMT_Y_Bounds_DynFloor` : `CH-WaveCandle.html:L23593`
* `Sync_Live_Sqlite_250ms` : `CH-WaveCandle.html:L23680`
* `Move_Live_Admin_Autres` : `CH-WaveCandle.html:L25686`

### CARTE DES LIGNES CLÉS (INDEX ACTIF — 25836 lignes)
* `Dessiner_Stage_PreBaked_GPU` : `CH-WaveCandle.html:L22114`
* `ECharts_Y_Axis_4_Badges` : `CH-WaveCandle.html:L5102`
* `Compute_BVMT_Y_Bounds_DynFloor` : `CH-WaveCandle.html:L23661`
* `Sync_Live_Sqlite_250ms` : `CH-WaveCandle.html:L23768`
* `Move_Live_Admin_Autres` : `CH-WaveCandle.html:L25774`

### ERGONOMIE DÉFINITIVE DES 4 SEUILS BVMT (AXE Y & GRAPHIQUE)
* **Seuils statiques (limites absolues) :** **Trait continu plein** traversant le graphique + badge incorporé à l'axe Y à sa cote exacte (**`▲` vert vif `#10b981`** en haut, **`▼` rouge vif `#ef4444`** en bas).
* **Seuils dynamiques :** **Trait tireté** traversant le graphique + badge incorporé à l'axe Y à sa cote exacte (**`D+` vert émeraude `#22c55e`**, **`D-` orange corail `#f97316`**).
* **Minimum strict d'affichage de l'axe Y :** Dès que la 1ʳᵉ vague est finie, cadrage sur Plus Haut / Plus Bas majorés de `20 %` borné par les seuils statiques (sans élargissement forcé aux seuils dynamiques).

### CARTE DES LIGNES CLÉS (INDEX ACTIF — 25829 lignes)
* `Dessiner_Stage_PreBaked_GPU` : `CH-WaveCandle.html:L22110`
* `ECharts_Y_Axis_4_Badges` : `CH-WaveCandle.html:L5114`
* `PreBaked_Y_Axis_4_Badges` : `CH-WaveCandle.html:L22218`
* `Compute_BVMT_Y_Bounds_DynFloor` : `CH-WaveCandle.html:L23654`
* `Sync_Live_Sqlite_250ms` : `CH-WaveCandle.html:L23761`
* `Move_Live_Admin_Autres` : `CH-WaveCandle.html:L25767`
* **Auto-reconnexion MAC SA sur navigation Playwright (`macsa_flux_live.py:L1326`) :** Rechargement automatique `page.goto('https://macsa.com.tn')` + `_tenter_auto_login(page)` dès qu'une navigation détruit le contexte Playwright.
* **Nouvelle règle hauteur max des ticks :** La hauteur maximale d'un tick est strictement plafonnée à **`25 %` de la longueur totale de l'axe Y** (`0.25 * hPrix` en Pre-Baked GPU et `0.25 * hPrixPlot` en Standard ECharts).

### CARTE DES LIGNES CLÉS (INDEX ACTIF — 25844 lignes)
* `Dessiner_Stage_PreBaked_GPU` : `CH-WaveCandle.html:L22110`
* `ECharts_Y_Axis_4_Badges` : `CH-WaveCandle.html:L5114`
* `PreBaked_Y_Axis_4_Badges` : `CH-WaveCandle.html:L22218`
* `Compute_BVMT_Y_Bounds_DynFloor` : `CH-WaveCandle.html:L23654`
* `Sync_Live_Sqlite_250ms` : `CH-WaveCandle.html:L23761`
* `Admin_Watermark_Under_Title` : `CH-WaveCandle.html:L25769`

### JALON DE SAUVEGARDE TOTALE : `passage_prebaked` (20261218_160543)
* **Archive locale complète :** `C:\Bourse\Station_CH_Wavecandle\Backups_Jalons\passage_prebaked_20261218_160543.zip` (`21.3 Mo` — code intégral `v3.34-HF` + `bvmt_live.db` + `bvmt_offline_db.js` avec les 2 moteurs `Standard ECharts` et `Pre-Baked GPU` encore présents).
* **Objectif suivant :** Suppression complète du moteur `Standard (ECharts)` et du sélecteur de moteur pour ne conserver exclusivement que le moteur natif **`Pre-Baked GPU`**.

### RÈGLES D'IMPORT & UPLOAD API (CONSOLIDÉES)
* **`config_adresses.py` :** Exporte `ADRESSES`, `hf_upload` et `gh_push_files`.
* **Upload vers Space :** `hf_upload(local_fp, remote_rel, 'HF_SPACE_FRONTAL')` (défaut `repo_type='space'`).
* **Upload vers Dataset (`HF_DATASET_DATA`) :** `hf_upload(local_rel, remote_rel, 'HF_DATASET_DATA', repo_type='dataset', msg='...')`.
* **Hauteur max des ticks (règle consolidée) :** Plafonnée strictement à **`25 %` de la longueur totale de l'axe Y** (`0.25 * hPrix`).
* **Coupure nette en fin de vague :** La ligne de base des prix et le polygone d'une vague coupent net verticalement à l'abscisse exacte de son dernier tick (`rawX`), sans jamais s'étirer horizontalement jusqu'au début de la vague suivante.
* **Contour supérieur des vagues (liaison directe sommet-à-sommet) :** Le haut du polygone relie directement chaque sommet de tick `(pxX_k, yTk_k - hPx_k)` au sommet suivant par segment direct (sans escalier), avec coupure nette au dernier tick (`xDeb + 6 px` pour une vague à 1 tick).
* **Superposition naturelle au même instant (`rawX`) :** Plusieurs ticks exécutés à la même seconde proviennent d'une même opération fractionnée (acheteuse ou vendeuse) ; ils restent superposés à leur abscisse horaire exacte `rawX` (sans décalage `+0.5 px`), avec hauteur max à `25 %` de la longueur de l'axe Y indexée au zoom.
* **Conversion horaire unifiée (`secDepuisHeure`) :** `Pre-Baked GPU` utilise désormais la même fonction `secDepuisHeure` que `Standard ECharts` pour positionner chaque tick de vague, éliminant tout écart de tracé polygonal.

### CARTE DES LIGNES CLÉS (INDEX ACTIF — 25934 lignes)
* `Rendu_PreBaked_GPU` : `CH-WaveCandle.html:L22131`
* `ECharts_Badges_AxeY` : `CH-WaveCandle.html:L5124`
* `PreBaked_Badges_AxeY` : `CH-WaveCandle.html:L22239`
* `Cadrage_AxeY_PlusHaut_PlusBas_20pct` : `CH-WaveCandle.html:L23675`
* `Empreinte_Admin_Sous_Titre` : `CH-WaveCandle.html:L25788`
* `Carte_Marche_Ferme_PreBaked` : `CH-WaveCandle.html:L25875`
* **Verdict Auditeur 100 % Valide (`audit_champion_bvmt.py`) :** Exige strictement **`PageErrs=0`**, **`ConsoleErrs=0`** et **`GuardLogs=0`**.
