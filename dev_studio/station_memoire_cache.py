import os, sys, re, sqlite3
from datetime import datetime
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = r"C:\Bourse\Station_CH_Wavecandle"
FICHIERS = [
    "index.html", "app.py", "macsa_flux_live.py",
    "audit_champion_bvmt.py", "test_integrite_totale.py",
    "station_memoire_cache.py", "station_patch_chirurgical.py",
    "station_diag_dom_live.py", "station_inspecteur_code.py",
    "station_auto_pipeline.py", "registre_urls_et_endpoints.py", "storage_engine.py", "live_bus.py", "quant_engine_pro.py", "frontal_server_pro.py", "import_et_unification_bvmt.py", "CH_WaveCandle_Pro.html"
]

def generer_instantane():
    html_p = os.path.join(ROOT, "index.html")
    hl = open(html_p, "r", encoding="utf-8").read().splitlines()
    _vers = re.findall(r'v3\.\d+-HF', "\n".join(hl))
    ver = _vers[-1] if _vers else "v3.54-HF"

    out = [
        f"=== MÉMOIRE CACHE STATION ({ver} | {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}) ===",
        "=== ARCHITECTURE & FEUILLE DE ROUTE GRAVÉES (NE JAMAIS OUBLIER) ===",
        "  * 1. HF Moteur Site (Space)     : HafDev/ch-wavecandle (app.py + UNIQUEMENT index.html ; JAMAIS index.html)",
        "  * 2. HF Collecteur (Space)      : HafDev/ch-wavecandle-collector (collecte live MACSA/BVMT)",
        "  * 3. HF Base & Jalons (Dataset) : HafDev/ch-wavecandle-data (Historique/, chat_media/, chat_messages.json, jalons/ + futur circuit sécurité)",
        "  * 4. Base Cloud Neon (Postgres) : Médias, chat, images, graphiques (identifiants intouchables ; futur : vidéos + connexion directe audio/visuel)",
        "  * 5. Répondeur Google Apps Script: Emails/codes inscription & accès (futur : collecte live + visualisation emails & inscriptions)",
        "  * 6. GitHub & GitHub Pages      : chemshaf-beep/ch-wavecandle-bvmt (principal) | chemshaf-beep/ch-wavecandle-data (tranches <25Mo) | ch-wavecandle.github.io (index.html)",
        "  * 7. Poste Local & Sauvegardes  : C:\\Bourse\\Station_CH_Wavecandle | C:\\Bourse\\Sauvegardes_Station\\avant_decoupage_serveurs_et_simu_predictive_20261224 (0 push avant validation visuelle)",
        "  * DEV_STUDIO LOCAL -> HÉBERGÉ  : Tous les outils dev, index (.ch_code_index.json), mémoire (BRIEFING_MASTER_IA.md) et auto-réparation (app.py L4649/L4874) sont centralisés dans dev_studio/ et synchronisés depuis le local vers HF Space & GitHub.",
        "  * COLLECTEUR ISOLÉ (INTOUCHABLE): HafDev/ch-wavecandle-collector (collector_app.py ; aucun lien direct navigateur ; écrit live Neon + batch 10-15m Dataset HF ; réveil auto .github/workflows/wake_hf_spaces.yml via config_adresses.py, 0 URL en dur).",
        "  * DÉCOUPE APP.PY EN 2 MODULES  : 1) quant_data_server.py (données boursières, Lee-Ready 6N, Vagues, Carnet 5L, Chandeliers 3D, /api/simu/referentiel_predictif) + 2) frontal_services_server.py (UI index.html GPU, RBAC, OTP Google Apps Script, Chat, Médias, mes_analyses Neon) — point d'entrée unique navigateur (0 CORS).",
        "  * SIMULATEUR PRÉDICTIF UNIFIÉ  : Web Worker navigateur (100% réglementation BVMT : TABLE_RAMADAN_BVMT, ±3%, gels 15m/10m/5m, 6,09%) + Snapshot JSON fondamentaux (PER/ROE/PBK/DivYield/OST/Flottant) & historique + 3 scénarios + sauvegarde mes_analyses Neon.",
        "  * RÈGLE UNIQUE MODE CONSTRUCTION / NORMAL : Tout except/catch est gouverné par ch_gerer_erreur (Python) et window.__CH_GUARD (JS) — actif en CONSTRUCTION, silencieux et non-bloquant en mode NORMAL de production finale.",
    "  * RÈGLE UNIQUE MODE CONSTRUCTION : Toute erreur, catch ou retour anticipé silencieux doit être gouverné EXCLUSIVEMENT par if (window.__CH_MODE_STATION === 'CONSTRUCTION' && typeof window.__CH_GUARD === 'function') window.__CH_GUARD(...) (L3-L22) — jamais de flag secondaire ni de catch vide.",
    "  * RÈGLE MODE CONSTRUCTION STRICT : 0 erreur ET 0 warning (Biome + Console), 0 except: pass / 0 catch vide, 0 URL en dur (registre_urls_et_endpoints.py), validation visuelle locale obligatoire avant push.",
    "  * BASE CLOUD NEON (Postgres)    : ch-wavecandle-db 35.63 Mo / 512 Mo (7.0%) — 13 tables (584 valeurs, 14 indices BVMT, 52 716 séances 5 ans, 743 OST, 184 actionnaires, 112 ratios IB, 6 693 vagues, 10 736 chandeliers 3D).",
    "  * ZÉRO ECHARTS (ÉRADICATION TOTALE) : Aucune librairie echarts.min.js ni appel echarts.init ; 100 % NativePreBakedEngine GPU. CAP STRATÉGIQUE               : 1) Retrait moteur Standard (ECharts) -> 100% Pre-Baked GPU -> 2) Validation visuelle -> 3) Architecture multi-serveurs spécialisés, bases spécialisées & HTML professionnel.",
        "  * QUOTAS & OPTIMISATION HF/GH   : GitHub <25Mo/fichier (tranches SQLite) & <10 builds/h | HF Space RAM/disque éphémère -> persistence Dataset/Neon + 1 seul create_commit groupé | Neon -> pool léger pour médias/chat.",
        "  * RÈGLE LEE-READY & RÉCONCILIATION: Lee-Ready se calcule et se revérifie sur le carnet T-1 (1re ligne Bid/Ask t-1 en base carnet_ordres_audit/ticks_live) ; Ticks_Intraday (ISIN|Valeur|ExecID|Heure|Quantite|Prix) fournit les horaires exacts (Heure, ExecID) même post-14:45/15:00.",
        "  * HORAIRES OFFICIELS BVMT (PAR GROUPE): Continu (11/12/99): 08:30 Pré-ouv | 09:00 Fixing ouv -> Continu | 14:00 Pré-fixing | 14:05 Fixing clôture | 14:05-14:15 TAL | Fixing (21/22/32/51/52/71/81): 08:30-11:30 Pré-ouv | 11:30 1er Fixing | 11:30-14:05 Pré-ouv | 14:05 2nd Fixing | Gros/Blocs: 14:15-14:45 | Corrections: 14:45-15:00 | 15:00 Fermeture définitive.",
        "  * COLLECTEUR TODO (FUTUR CHANTIER)  : HafDev/ch-wavecandle-collector -> timeout=25s + backoff 15s sur [FRONTAL-PUSH-ERR].",
        "  * RÈGLE IMMUABILITÉ & POST-14:45  : Toute exécution enregistrée (seance_iso, valeur, ExecID) est IMMUABLE (INSERT OR IGNORE strict, jamais de DELETE/REPLACE). Après 14:45, ignorer toute ligne où seul l'horaire change (14:45:00/15:00:00) sans nouvel ExecID ni variation de quantité.",
        "  * RÈGLE DIRECT LIVE TEMPS RÉEL   : Toujours préserver et tester le mode Séance en direct live (flux SSE/delta 0,25s->10s, dessin incrémental Pre-Baked GPU sans rechargement, Lee-Ready T-1 instantané).", 
        "  * RÈGLE ATOMICITÉ TABLES SÉANCE  : Toute ingestion/réconciliation d'une séance doit toujours mettre à jour simultanément ticks_live, vagues_polygonales, stats_camembert_seance, synthese_cloture et chandeliers_multi_ut (1J) pour que Multiséances soit 100% à jour.",
        "  * PROTOCOLE ANTI-REGRESSION       : Cartographier ecrivains (=) et timers avant patch ; injection script via rfind ; attente 45s post-HF ; stop immediat si erreur.",
        "* RÈGLE ZÉRO CODE MORT           : Dès qu'un composant ou contrôle est remplacé par une version unifiée, supprimer immédiatement tout code mort résiduel (HTML/JS/CSS) et vérifier avec station_auto_pipeline.py.",
        "  * PIPELINE VALIDATION LOCAL-FIRST AUTO-COMMIT : 1) Tests locaux complets D'ABORD (Playwright local + Audit Champion local + Biome + 27/27) -> 2) Si 0 erreur : Commit & Push synchronise HF + GH + 45s -> 3) Verification finale post-deploy. Ancien ordre : 1) station_inspecteur_code.py --index -> 2) test_integrite_totale.py (26/26 : AST + 3 HTML + Biome + PW local/HF + Dates hist.) -> 3) station_auto_pipeline.py (memoire_cache + diag_dom_live + audit_champion_bvmt) -> 4) test_playwright_ui.py.",
        "=== FICHIERS & BASE SQLITE ==="
    ]
    for f in FICHIERS:
        p = os.path.join(ROOT, f)
        if os.path.exists(p):
            nb = len(open(p, "r", encoding="utf-8").read().splitlines())
            ko = os.path.getsize(p) / 1024
            out.append(f"  * {f:<28} : {nb:>6} lignes ({ko:>6.1f} Ko)")

    db_p = os.path.join(ROOT, "Historique", "bvmt_live.db")
    if os.path.exists(db_p):
        con = sqlite3.connect(db_p)
        cur = con.cursor()
        tables = [r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
        stats_t = [f"{tb}={cur.execute(f'SELECT COUNT(*) FROM [{tb}]').fetchone()[0]:,}" for tb in tables]
        dt_max = cur.execute("SELECT MAX(seance_iso) FROM ticks_live").fetchone()[0] if "ticks_live" in tables else "?"
        con.close()
        out.append(f"  * Base SQLite WAL            : {' | '.join(stats_t)} | Dernière séance={dt_max}")

    cibles = [
        ("getOpfs (OPFS/IDB)", "async function getOpfs"),
        ("estThemeClair", "function estThemeClair"),
        ("dessinerGraphique (Legacy Stub)", "function dessinerGraphique("),
        ("hauteurMaxPx (Legacy Stub)", "const hauteurMaxPx ="),
        ("construireObjetSeance", "function construireObjetSeance"),
        ("panelAutres (Menu Autres)", "const panelAutres = document.createElement"),
        ("chPbHoverTooltip (Vitre survol)", 'id="chPbHoverTooltip"'),
        ("dessinerStagePreBaked (GPU)", "function dessinerStagePreBaked"),
        ("hMaxPolygonePb (GPU 25%+zoom)", "const hMaxPolygonePb ="),
        ("angL (Étiquette pente plancher)", "const angL = Math.hypot(dxL, dyL)"),
        ("__CH_COMPUTE_BVMT_Y_BOUNDS", "window.__CH_COMPUTE_BVMT_Y_BOUNDS = function"),
        ("monterEmpreinteAdminEtLiveSousTitre", "function monterEmpreinteAdminEtLiveSousTitre"),
        ("majCarteEtatMarchePreBaked", "function majCarteEtatMarchePreBaked"),
        ("ch-autres-subgroups-css", 'id="ch-autres-subgroups-css"'),
        ("__CH_SELECTED_OBJECT (Sélection)", "window.__CH_SELECTED_OBJECT ="),
        ("ch-autres-flyout-root (Tiroirs)", "ch-autres-flyout-root"),
    ]
    out.append("=== INDEX EXACT DES REPÈRES CLÉS (index.html) ===")
    index_md = []
    for nom, motif in cibles:
        for idx, l in enumerate(hl, 1):
            if motif in l:
                out.append(f"  - {nom:<34} -> L{idx}")
                index_md.append(f"* {nom} : `index.html:L{idx}`")
                break

    app_p = os.path.join(ROOT, "app.py")
    if os.path.exists(app_p):
        al = open(app_p, "r", encoding="utf-8", errors="replace").read().splitlines()
        out.append("=== INDEX EXACT DES ROUTES & FONCTIONS CLÉS (app.py) ===")
        for idx, l in enumerate(al, 1):
            if any(k in l for k in ("@app.get(", "@app.post(", "def get_seance", "def sync_", "NEON", "DATABASE_URL")):
                if l.strip().startswith(("@app.", "def ")):
                    out.append(f"  - {l.strip()[:52]:<52} -> app.py:L{idx}")
    rapport = "\n".join(out)
    open(os.path.join(ROOT, "MEMOIRE_CACHE_ACTIVE.txt"), "w", encoding="utf-8").write(rapport + "\n")

    memo_fp = os.path.join(ROOT, "DOSSIER_REPRISE_TECHNIQUE.md")
    if os.path.exists(memo_fp):
        mtxt = open(memo_fp, "r", encoding="utf-8").read()
        mtxt = re.sub(r'\n### CARTOGRAPHIE COMPLÈTE.*', '', mtxt, flags=re.S)
        bloc_carto = """
### CARTOGRAPHIE COMPLÈTE, QUOTAS & FEUILLE DE ROUTE STRATÉGIQUE
* **1. Hugging Face — Moteur du site (Space actif) :** `HafDev/ch-wavecandle` (`app.py` + **uniquement `index.html`** ; ne jamais y pousser `index.html`).
* **2. Hugging Face — Collecteur live (Space actif) :** `HafDev/ch-wavecandle-collector` (collecte temps réel MACSA / BVMT).
* **3. Hugging Face — Base & Jalons (Dataset actif) :** `HafDev/ch-wavecandle-data` (`Historique/`, `chat_media/`, `chat_messages.json`, `jalons/` + futur circuit de sécurité automatisé).
* **4. Base Cloud Neon (PostgreSQL) :** Gère médias, chat, images et graphiques (identifiants intouchables ; évolution prévue : vidéos + connexion directe audio/visuelle ; pool léger pour préserver les heures compute).
* **5. Répondeur Google Apps Script :** Envoi des emails/codes d'inscription et validation des accès (évolution prévue : collecte live + visualisation des emails et inscriptions).
* **6. GitHub & GitHub Pages :** `chemshaf-beep/ch-wavecandle-bvmt` (`principal`) | `chemshaf-beep/ch-wavecandle-data` (`main`, archive SQLite WAL consolidée en tranches `< 25 Mo`) | `ch-wavecandle/ch-wavecandle.github.io` (`main`, site public `index.html`).
* **7. Quotas & Optimisation HF / GitHub :** Fichiers `< 25 Mo` sur GitHub, 0 archive `.zip`/`.db` dans le code, regroupement en 1 seul `create_commit` atomique sur Hugging Face, rendu 100 % GPU côté client.
* **8. Poste Local & Sauvegardes :** `C:\\Bourse\\Station_CH_Wavecandle` | `C:\\Bourse\\Sauvegardes_Station\\passage_prebaked` (**0 push avant validation visuelle**).
* **CAP STRATÉGIQUE :**
  1. Retrait propre du moteur Standard (ECharts) pour passer 100 % en Pre-Baked GPU,
  2. Validation visuelle complète,
  3. Migration directe vers la **nouvelle architecture multi-serveurs spécialisés, bases spécialisées et HTML purement professionnel**.
"""
        mtxt = mtxt.rstrip() + "\n" + bloc_carto + f"\n### INDEX EXHAUSTIF DES FONCTIONS, CONSTANTES & VARIABLES ({len(hl)} lignes)\n" + "\n".join(index_md) + "\n"
        open(memo_fp, "w", encoding="utf-8").write(mtxt)

    print(rapport)

if __name__ == "__main__":
    generer_instantane()
try:
    pass  # Briefing gere via dev_studio/INTEGRATION_INTELLIGENCE_ARTIFICIELLE_FINANCIERE.md
    pass  # Briefing consolide dans dev_studio/INTEGRATION_INTELLIGENCE_ARTIFICIELLE_FINANCIERE.md
except Exception as _e_br:
    print(f"[WARN] Briefing auto: {_e_br}")
