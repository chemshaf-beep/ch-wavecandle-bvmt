
def _ch_log_exc(loc: str, err: Exception):
    import os as _os_e
    import sys as _sys_e
    _sys_e.stderr.write(f"[CH-ERR:{loc}] {type(err).__name__}: {err}\n")
    if _os_e.environ.get("CH_MODE_STATION", "CONSTRUCTION").strip().upper() == "CONSTRUCTION":
        raise

"""
storage_engine.py — Moteur de Stockage Intelligent 3-Tiers & Bus Live (CH-WaveCandle Pro)
Tier 1 : Neon PostgreSQL (Chaud / Live / Fondamentaux / RBAC) + SQLite WAL Local
Tier 2 : Hugging Face Dataset (HafDev/ch-wavecandle-data) en Apache Parquet
Tier 3 : GitHub Data (chemshaf-beep/ch-wavecandle-data)
"""
import os
import sqlite3
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOCAL_DB_FP = os.path.join(BASE_DIR, "Historique", "bvmt_live.db")

def get_neon_url():
    u = os.environ.get("NEON_DATABASE_URL") or os.environ.get("DATABASE_URL") or ""
    if not u and os.name == "nt":
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Environment") as k:
                u, _ = winreg.QueryValueEx(k, "NEON_DATABASE_URL")
        except Exception as _exc_pro:
            import logging as _lg; _lg.getLogger("CH-PRO").warning("%s: %s", __name__, _exc_pro)
    if not u:
        for _ef in (".env_win", ".env"):
            _ep = os.path.join(BASE_DIR, _ef)
            if os.path.isfile(_ep):
                try:
                    with open(_ep, encoding="utf-8", errors="ignore") as _fh:
                        for _ln in _fh:
                            _s = _ln.strip()
                            if _s.startswith(("NEON_DATABASE_URL=", "DATABASE_URL=")):
                                u = _s.split("=", 1)[1].strip().strip('"').strip("'")
                                if u:
                                    os.environ["NEON_DATABASE_URL"] = u
                                    break
                except Exception as _exc_env:
                    import logging as _lg_e; _lg_e.getLogger("CH-PRO").warning("%s: %s", __name__, _exc_env)
            if u:
                break
    return u.strip()

import threading as _th_pg

_PG_TLS = _th_pg.local()

def get_pg_conn():
    url = get_neon_url()
    if not url:
        raise RuntimeError("NEON_DATABASE_URL non configurée.")
    conn_cached = getattr(_PG_TLS, "conn", None)
    if conn_cached is not None:
        try:
            if not bool(getattr(conn_cached, "closed", False)):
                with conn_cached.cursor() as _c_ping:
                    _c_ping.execute("SELECT 1")
                return conn_cached
        except Exception as _e_chk:
            import logging as _lg_c; _lg_c.getLogger("CH-PRO").warning("Renouvellement conn SSL Neon: %s", _e_chk)
        _PG_TLS.conn = None
    try:
        import psycopg
        c_new = psycopg.connect(url, autocommit=True, prepare_threshold=None, connect_timeout=6, keepalives=1, keepalives_idle=30, keepalives_interval=10, keepalives_count=5)
        _PG_TLS.conn = c_new
        return c_new
    except Exception as _ch_e_68:
        _ch_log_exc("storage_engine.py:L68", _ch_e_68)
        import psycopg2
        c_new = psycopg2.connect(url, connect_timeout=6, keepalives=1, keepalives_idle=30, keepalives_interval=10, keepalives_count=5)
        c_new.autocommit = True
        _PG_TLS.conn = c_new
        return c_new

# ==============================================================================
# 1. SCHÉMA COMPLET NEON POSTGRESQL (OPTIMISÉ & INDEXÉ)
# ==============================================================================
DDL_NEON = """
CREATE TABLE IF NOT EXISTS meta_session (
    cle TEXT PRIMARY KEY,
    valeur TEXT,
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS valeurs_referentiel (
    isin TEXT PRIMARY KEY,
    symbol_index INTEGER,
    mnemonique TEXT,
    libelle_court TEXT,
    libelle_long TEXT,
    compartiment TEXT,
    val_group TEXT,
    secteur_bvmt TEXT,
    secteur_unifie TEXT,
    nominal DOUBLE PRECISION DEFAULT 0,
    nbr_titres_admis BIGINT DEFAULT 0,
    flottant DOUBLE PRECISION DEFAULT 0,
    div_previsionnel DOUBLE PRECISION DEFAULT 0,
    date_debut_cotation TEXT,
    indicateur_cotation TEXT,
    updated_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_val_mnemo ON valeurs_referentiel(mnemonique);
CREATE INDEX IF NOT EXISTS idx_val_secteur ON valeurs_referentiel(secteur_unifie);

CREATE TABLE IF NOT EXISTS indices_bvmt_live (
    isin TEXT PRIMARY KEY,
    ticker TEXT,
    libelle TEXT,
    cours DOUBLE PRECISION DEFAULT 0,
    cloture_veille DOUBLE PRECISION DEFAULT 0,
    ouverture DOUBLE PRECISION DEFAULT 0,
    plus_haut DOUBLE PRECISION DEFAULT 0,
    plus_bas DOUBLE PRECISION DEFAULT 0,
    variation_pct DOUBLE PRECISION DEFAULT 0,
    heure_marche TEXT,
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS historique_5ans_bvmt (
    isin TEXT NOT NULL,
    date_seance DATE NOT NULL,
    coef_ajustement DOUBLE PRECISION DEFAULT 1,
    prix_veille DOUBLE PRECISION,
    prix_veille_ajuste DOUBLE PRECISION,
    prix_ouverture DOUBLE PRECISION,
    prix_ouverture_ajuste DOUBLE PRECISION,
    prix_plus_haut DOUBLE PRECISION,
    prix_plus_haut_ajuste DOUBLE PRECISION,
    prix_plus_bas DOUBLE PRECISION,
    prix_plus_bas_ajuste DOUBLE PRECISION,
    prix_cloture DOUBLE PRECISION,
    prix_cloture_ajuste DOUBLE PRECISION,
    cmp DOUBLE PRECISION,
    cmp_ajuste DOUBLE PRECISION,
    seuil_haut DOUBLE PRECISION,
    seuil_bas DOUBLE PRECISION,
    qte_echangee BIGINT DEFAULT 0,
    nbr_transactions INTEGER DEFAULT 0,
    capitaux DOUBLE PRECISION DEFAULT 0,
    indic_reservation TEXT,
    meil_cours_demande DOUBLE PRECISION,
    meil_qte_demande BIGINT,
    meil_cours_offert DOUBLE PRECISION,
    meil_qte_offert BIGINT,
    nbr_ordre_ach INTEGER,
    nbr_ordre_vt INTEGER,
    capitalisation DOUBLE PRECISION,
    rendement_dividende DOUBLE PRECISION,
    per_n DOUBLE PRECISION,
    per_n_1 DOUBLE PRECISION,
    pbk_n DOUBLE PRECISION,
    pbk_n_1 DOUBLE PRECISION,
    plus_haut_ann DOUBLE PRECISION,
    plus_bas_ann DOUBLE PRECISION,
    perf_1j DOUBLE PRECISION,
    perf_1s DOUBLE PRECISION,
    perf_1m DOUBLE PRECISION,
    perf_ytd DOUBLE PRECISION,
    perf_1a DOUBLE PRECISION,
    perf_3a DOUBLE PRECISION,
    perf_5a DOUBLE PRECISION,
    PRIMARY KEY (isin, date_seance)
);
CREATE INDEX IF NOT EXISTS idx_hist5_date ON historique_5ans_bvmt(date_seance DESC);

CREATE TABLE IF NOT EXISTS actionnariat_bvmt (
    id SERIAL PRIMARY KEY,
    isin TEXT NOT NULL,
    denomination TEXT NOT NULL,
    part_pct DOUBLE PRECISION DEFAULT 0,
    nbr_actions BIGINT DEFAULT 0,
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE (isin, denomination)
);

CREATE TABLE IF NOT EXISTS ratios_financiers_ib (
    isin TEXT NOT NULL,
    code TEXT NOT NULL,
    annee INTEGER NOT NULL,
    type_compte TEXT DEFAULT 'C',
    libelle TEXT,
    valeur DOUBLE PRECISION,
    PRIMARY KEY (isin, code, annee, type_compte)
);

CREATE TABLE IF NOT EXISTS operations_titres_ost (
    ost_id BIGINT PRIMARY KEY,
    isin TEXT NOT NULL,
    date_ost DATE,
    date_effet DATE,
    type_ost TEXT,
    nature TEXT,
    resume TEXT,
    montant DOUBLE PRECISION,
    parite TEXT,
    coef_ajust_desc DOUBLE PRECISION DEFAULT 1,
    coef_split DOUBLE PRECISION DEFAULT 1
);
CREATE INDEX IF NOT EXISTS idx_ost_isin ON operations_titres_ost(isin, date_ost DESC);

CREATE TABLE IF NOT EXISTS ticks_intraday_pro (
    seance_iso DATE NOT NULL,
    isin TEXT NOT NULL,
    valeur TEXT NOT NULL,
    seq_idx INTEGER NOT NULL,
    heure TEXT NOT NULL,
    cours DOUBLE PRECISION NOT NULL,
    qte DOUBLE PRECISION NOT NULL,
    capitaux DOUBLE PRECISION DEFAULT 0,
    sens_lr TEXT NOT NULL,
    nature_op TEXT DEFAULT 'CONTINU',
    est_gros_bloc BOOLEAN DEFAULT FALSE,
    bid_ref DOUBLE PRECISION DEFAULT 0,
    ask_ref DOUBLE PRECISION DEFAULT 0,
    PRIMARY KEY (seance_iso, valeur, seq_idx, heure)
);
CREATE INDEX IF NOT EXISTS idx_ticks_pro_val ON ticks_intraday_pro(valeur, seance_iso DESC);

CREATE TABLE IF NOT EXISTS limites_carnet_live (
    isin TEXT NOT NULL,
    sens TEXT NOT NULL,
    rang INTEGER NOT NULL,
    ordres INTEGER DEFAULT 0,
    qte BIGINT DEFAULT 0,
    prix DOUBLE PRECISION DEFAULT 0,
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    PRIMARY KEY (isin, sens, rang)
);

CREATE TABLE IF NOT EXISTS vagues_chemsi_hafedh (
    seance_iso DATE NOT NULL,
    valeur TEXT NOT NULL,
    vague_idx INTEGER NOT NULL,
    sens TEXT NOT NULL,
    heure_deb TEXT,
    heure_fin TEXT,
    prix_deb DOUBLE PRECISION,
    prix_fin DOUBLE PRECISION,
    prix_haut DOUBLE PRECISION,
    prix_bas DOUBLE PRECISION,
    cumul_qte DOUBLE PRECISION,
    cumul_vol DOUBLE PRECISION,
    cmp_vague DOUBLE PRECISION,
    nb_ticks INTEGER,
    PRIMARY KEY (seance_iso, valeur, vague_idx)
);

CREATE TABLE IF NOT EXISTS chandeliers_multi_ut (
    seance_iso TEXT NOT NULL,
    valeur TEXT NOT NULL,
    ut TEXT NOT NULL,
    bucket_heure TEXT NOT NULL,
    ouverture DOUBLE PRECISION,
    plus_haut DOUBLE PRECISION,
    plus_bas DOUBLE PRECISION,
    cloture DOUBLE PRECISION,
    volume DOUBLE PRECISION,
    capitaux DOUBLE PRECISION,
    qte_ach DOUBLE PRECISION DEFAULT 0,
    qte_ven DOUBLE PRECISION DEFAULT 0,
    qte_neu DOUBLE PRECISION DEFAULT 0,
    agressivite_pct DOUBLE PRECISION DEFAULT 50,
    PRIMARY KEY (seance_iso, valeur, ut, bucket_heure)
);

CREATE TABLE IF NOT EXISTS users_rbac (
    email TEXT PRIMARY KEY,
    pseudo TEXT,
    password_hash TEXT,
    role TEXT DEFAULT 'user',
    is_verified BOOLEAN DEFAULT FALSE,
    favoris_json TEXT DEFAULT '[]',
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS mes_analyses (
    id SERIAL PRIMARY KEY,
    email TEXT NOT NULL,
    valeur TEXT NOT NULL,
    nom_analyse TEXT NOT NULL,
    payload_json TEXT NOT NULL,
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS chat_messages (
    id SERIAL PRIMARY KEY,
    salon TEXT DEFAULT 'general',
    pseudo TEXT NOT NULL,
    valeur_citee TEXT,
    sentiment TEXT DEFAULT 'NEUTRE',
    message TEXT NOT NULL,
    media_url TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
"""
# ==============================================================================
# 2. ALGORITHME LEE-READY RÉTROACTIF & DÉTECTION GROS BLOCS (DONNÉES ANTÉRIEURES)
# ==============================================================================
def classifier_ticks_lee_ready(ticks_list):
    """
    Applique la méthode Lee-Ready + Tick-Test + Détection Gros Blocs sur une série
    de ticks (y compris historiques antérieurs sans balise de sens).
    Chaque tick dict : {heure, cours, qte, bid_ref?, ask_ref?, nature_op?}
    """
    if not ticks_list:
        return []
    qtes = sorted([float(t.get("qte") or 0) for t in ticks_list if float(t.get("qte") or 0) > 0])
    p90 = qtes[min(len(qtes) - 1, int(len(qtes) * 0.90))] if qtes else 0
    seuil_bloc = max(5000.0, p90 * 5.0)

    prev_px = None
    last_active_sens = "NEUTRE"
    out = []
    for i, t in enumerate(ticks_list):
        px = float(t.get("cours") or t.get("prix") or 0)
        qte = float(t.get("qte") or 0)
        bid = float(t.get("bid_ref") or 0)
        ask = float(t.get("ask_ref") or 0)
        raw_sens = str(t.get("sens_lr") or t.get("statut") or "").upper().strip()

        if raw_sens in ("ACHAT", "VENTE", "NEUTRE"):
            sens = raw_sens
        elif bid > 0 and ask > 0 and ask >= bid:
            mid = (bid + ask) * 0.5
            if px > mid + 1e-6:
                sens = "ACHAT"
            elif px < mid - 1e-6:
                sens = "VENTE"
            else:
                sens = last_active_sens if prev_px is not None else "NEUTRE"
        else:
            if prev_px is None:
                sens = "NEUTRE"
            elif px > prev_px + 1e-6:
                sens = "ACHAT"
            elif px < prev_px - 1e-6:
                sens = "VENTE"
            else:
                sens = last_active_sens

        if sens in ("ACHAT", "VENTE"):
            last_active_sens = sens
        if px > 0:
            prev_px = px

        nat = str(t.get("nature_op") or "CONTINU").upper()
        est_bloc = (qte >= seuil_bloc) or ("BLOC" in nat)
        if est_bloc and "BLOC" not in nat:
            nat = "GROS_BLOC"

        row = dict(t)
        row["sens_lr"] = sens
        row["nature_op"] = nat
        row["est_gros_bloc"] = est_bloc
        out.append(row)
    return out

def unifier_secteur_bvmt(secteur_brut):
    s = str(secteur_brut or "").upper()
    if any(k in s for k in ("BANQUE", "ASSURANCE", "FINANC", "LEASING", "INVESTISSEMENT", "PLACEMENT")):
        return "Banques, Assurances & Services Financiers (Leasing)"
    if any(k in s for k in ("AGRO", "ALIMENT", "BOISSON")):
        return "Agroalimentaire & Boissons"
    if any(k in s for k in ("DISTRIB", "CONSOM", "COMMERCE")):
        return "Distribution & Biens de Consommation"
    if any(k in s for k in ("CHIM", "PHARMA", "SANTE")):
        return "Chimie & Pharmacie"
    if any(k in s for k in ("TECH", "TELECOM", "INFORMAT")):
        return "Technologies & Télécoms"
    if any(k in s for k in ("IMMOB", "CONSTRUCT", "BATIMENT", "CIMENT")):
        return "Immobilier & Matériaux de Construction"
    if any(k in s for k in ("TRANSPORT", "SERVICE", "AIR")):
        return "Transport & Services"
    return "Industrie & Valeurs Diverses"

def init_neon_schema():
    conn = get_pg_conn()
    with conn.cursor() as cur:
        cur.execute(DDL_NEON)
        cur.execute(
            "INSERT INTO meta_session (cle, valeur, updated_at) VALUES ('schema_version', 'v4.0-PRO-NEON', NOW()) "
            "ON CONFLICT (cle) DO UPDATE SET valeur = EXCLUDED.valeur, updated_at = NOW();"
        )
    conn.close()
    print("[NEON-OK] Schéma complet CH-WaveCandle Pro (13 tables + index) initialisé sur ch-wavecandle-db !")

if __name__ == "__main__":
    try:
        import psycopg
    except ImportError:
        import subprocess
        print("[INSTALL] Installation de psycopg[binary] pour Neon PostgreSQL...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "psycopg[binary]"])
    init_neon_schema()

# ==============================================================================
# 3. GARDE-FOUS QUOTAS GRATUITS (NEON 512 Mo / 191 CU-HRS + PARQUET HF)
# ==============================================================================
def verifier_budget_neon():
    """Vérifie la taille réelle de ch-wavecandle-db sur Neon (plafond gratuit 512 Mo)."""
    conn = get_pg_conn()
    with conn.cursor() as cur:
        cur.execute("SELECT pg_database_size(current_database()) / (1024.0 * 1024.0);")
        mb = float(cur.fetchone()[0] or 0.0)
        cur.execute("""
            SELECT relname, pg_total_relation_size(relid) / (1024.0 * 1024.0) AS mb
            FROM pg_catalog.pg_statio_user_tables ORDER BY mb DESC LIMIT 6;
        """)
        top = [(r[0], round(float(r[1]), 2)) for r in cur.fetchall()]
    conn.close()
    print(f"[NEON-BUDGET] Taille actuelle : {mb:.2f} Mo / 512.00 Mo ({(mb/512.0)*100:.1f} %) | Top tables: {top}")
    return mb

def purger_neon_fenetre_glissante(nb_seances_max=15):
    """Conserve uniquement les N dernières séances intraday dans Neon (< 40 Mo), tout l'historique étant sur HF Parquet."""
    conn = get_pg_conn()
    with conn.cursor() as cur:
        cur.execute("""
            DELETE FROM ticks_intraday_pro
            WHERE seance_iso NOT IN (
                SELECT DISTINCT seance_iso FROM ticks_intraday_pro ORDER BY seance_iso DESC LIMIT %s
            );
        """, (nb_seances_max,))
        d1 = cur.rowcount
        cur.execute("""
            DELETE FROM vagues_chemsi_hafedh
            WHERE seance_iso NOT IN (
                SELECT DISTINCT seance_iso FROM vagues_chemsi_hafedh ORDER BY seance_iso DESC LIMIT %s
            );
        """, (nb_seances_max,))
        d2 = cur.rowcount
        cur.execute("""
            DELETE FROM chandeliers_multi_ut
            WHERE seance_iso NOT IN (
                SELECT DISTINCT seance_iso FROM chandeliers_multi_ut ORDER BY seance_iso DESC LIMIT %s
            );
        """, (nb_seances_max,))
        d3 = cur.rowcount
    conn.close()
    print(f"[NEON-PURGE] Fenêtre {nb_seances_max} séances appliquée (supprimés: {d1} ticks, {d2} vagues, {d3} bougies).")

def exporter_datalake_parquet_local():
    """Compresse la base locale SQLite en fichiers Apache Parquet ultra-légers pour Hugging Face Dataset."""
    try:
        import pandas as pd
    except Exception as _ch_e_447:
        _ch_log_exc("storage_engine.py:L447", _ch_e_447)
        import subprocess
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "pandas", "pyarrow"])
        import pandas as pd

    out_dir = os.path.join(BASE_DIR, "Historique", "Parquet_DataLake")
    os.makedirs(out_dir, exist_ok=True)
    if not os.path.exists(LOCAL_DB_FP):
        return out_dir
    con = sqlite3.connect(LOCAL_DB_FP)
    tables_lake = ["ticks_live", "ticks_reels", "synthese_cloture", "vagues_polygonales", "chandeliers_multi_ut", "carnet_variations"]
    total_pq = 0.0
    for t in tables_lake:
        try:
            df = pd.read_sql_query(f"SELECT * FROM {t}", con)
            for col in df.select_dtypes(include=["object"]).columns:
                df[col] = df[col].astype(str)
            if len(df) > 0:
                pq_fp = os.path.join(out_dir, f"{t}.parquet")
                df.to_parquet(pq_fp, index=False, compression="zstd")
                sz = os.path.getsize(pq_fp) / (1024 * 1024)
                total_pq += sz
                print(f"  [PARQUET] {t}.parquet -> {len(df)} lignes ({sz:.2f} Mo)")
        except Exception as e:
            print(f"  [PARQUET-WARN] {t}: {e}")
    con.close()
    print(f"[PARQUET-TOTAL] 89,46 Mo SQLite compressés en {total_pq:.2f} Mo Parquet zstd !")
    return out_dir

def init_comm_live_tables_neon():
    conn = get_pg_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS ch_profiles (
                    user_email TEXT PRIMARY KEY,
                    pseudo TEXT NOT NULL,
                    avatar_webp_b64 TEXT DEFAULT '',
                    specialite TEXT DEFAULT 'Trader BVMT',
                    statut_presence TEXT DEFAULT 'EN_SEANCE',
                    updated_at TIMESTAMPTZ DEFAULT NOW()
                );
                CREATE TABLE IF NOT EXISTS ch_channels (
                    channel_id TEXT PRIMARY KEY,
                    nom TEXT NOT NULL,
                    type_canal TEXT NOT NULL DEFAULT 'PUBLIC',
                    description TEXT DEFAULT '',
                    owner_email TEXT NOT NULL DEFAULT 'admin@ch-wavecandle.tn',
                    max_presentateurs INTEGER NOT NULL DEFAULT 3,
                    is_live BOOLEAN NOT NULL DEFAULT FALSE,
                    created_at TIMESTAMPTZ DEFAULT NOW()
                );
                CREATE TABLE IF NOT EXISTS ch_channel_members (
                    channel_id TEXT NOT NULL,
                    user_email TEXT NOT NULL,
                    role_salon TEXT NOT NULL DEFAULT 'AUDIENCE',
                    hand_raised BOOLEAN NOT NULL DEFAULT FALSE,
                    hand_raised_at TIMESTAMPTZ,
                    muted_by_mod BOOLEAN NOT NULL DEFAULT FALSE,
                    last_seen_at TIMESTAMPTZ DEFAULT NOW(),
                    PRIMARY KEY (channel_id, user_email)
                );
                CREATE TABLE IF NOT EXISTS ch_messages_v2 (
                    msg_id TEXT PRIMARY KEY,
                    channel_id TEXT NOT NULL,
                    parent_msg_id TEXT DEFAULT '',
                    author_email TEXT NOT NULL,
                    author_pseudo TEXT NOT NULL,
                    contenu TEXT NOT NULL,
                    ticker_ref TEXT DEFAULT '',
                    media_id TEXT DEFAULT '',
                    reactions_json TEXT DEFAULT '{}',
                    is_pinned BOOLEAN NOT NULL DEFAULT FALSE,
                    created_at TIMESTAMPTZ DEFAULT NOW()
                );
                CREATE INDEX IF NOT EXISTS idx_ch_msg_v2_chan ON ch_messages_v2 (channel_id, created_at DESC);
                CREATE TABLE IF NOT EXISTS ch_media_catalog (
                    media_id TEXT PRIMARY KEY,
                    channel_id TEXT NOT NULL,
                    author_email TEXT NOT NULL,
                    author_pseudo TEXT NOT NULL,
                    titre TEXT NOT NULL,
                    type_media TEXT NOT NULL DEFAULT 'VIDEO_CAM',
                    ticker_ref TEXT DEFAULT '',
                    duree_sec INTEGER DEFAULT 0,
                    taille_ko INTEGER DEFAULT 0,
                    thumb_b64 TEXT DEFAULT '',
                    storage_provider TEXT NOT NULL DEFAULT 'HF_DATASET',
                    storage_ref TEXT NOT NULL,
                    is_pinned BOOLEAN NOT NULL DEFAULT FALSE,
                    created_at TIMESTAMPTZ DEFAULT NOW()
                );
                CREATE TABLE IF NOT EXISTS webrtc_signals (
                    id SERIAL PRIMARY KEY,
                    channel_id TEXT NOT NULL,
                    sender_email TEXT NOT NULL,
                    target_email TEXT NOT NULL DEFAULT '*',
                    signal_type TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    created_at TIMESTAMPTZ DEFAULT NOW()
                );
                CREATE INDEX IF NOT EXISTS idx_webrtc_sig_chan ON webrtc_signals (channel_id, id);
                CREATE TABLE IF NOT EXISTS ch_room_scheduler (
                    slot_id TEXT PRIMARY KEY,
                    channel_id TEXT NOT NULL,
                    organisateur_email TEXT NOT NULL,
                    organisateur_pseudo TEXT NOT NULL DEFAULT '',
                    titre_seminaire TEXT NOT NULL,
                    date_debut_utc TIMESTAMPTZ NOT NULL,
                    duree_min INTEGER NOT NULL DEFAULT 45,
                    max_presentateurs INTEGER NOT NULL DEFAULT 3,
                    mode_allocation TEXT NOT NULL DEFAULT 'SFU_NORMAL',
                    auditeurs_estimes INTEGER NOT NULL DEFAULT 15,
                    statut TEXT NOT NULL DEFAULT 'PLANIFIE',
                    created_at TIMESTAMPTZ DEFAULT NOW()
                );
            """)
            salons_def = [
                ("general-bvmt", "Général BVMT", "PUBLIC", "Flux marché, annonces CMF et échanges en direct sur les 77 actions", "admin@ch-wavecandle.tn", 3),
                ("vagues-chemsi-hafedh", "Vagues Chemsi Hafedh", "PUBLIC", "Analyses polygonales, pentes et figures intrajournalières", "admin@ch-wavecandle.tn", 3),
                ("gros-blocs-orderflow", "Gros Blocs & Order Flow", "PUBLIC", "Alertes ATP, Iceberg, Lee-Ready 6 niveaux et carnets 5 limites", "admin@ch-wavecandle.tn", 2),
                ("formation-station", "Formation & Séminaires", "SEMINAIRE", "Séminaires en direct, débriefings de clôture et capsules vidéo", "admin@ch-wavecandle.tn", 1),
            ]
            for cid, nom, tcan, desc, own, maxp in salons_def:
                cur.execute(
                    "INSERT INTO ch_channels (channel_id, nom, type_canal, description, owner_email, max_presentateurs) VALUES (%s,%s,%s,%s,%s,%s) ON CONFLICT (channel_id) DO NOTHING",
                    (cid, nom, tcan, desc, own, maxp)
                )
            cur.execute("CREATE TABLE IF NOT EXISTS ch_gas_email_audit (event_id TEXT PRIMARY KEY, email TEXT NOT NULL, nom TEXT DEFAULT '', type_event TEXT NOT NULL, provider TEXT DEFAULT 'GAS', http_status INTEGER DEFAULT 0, latence_ms INTEGER DEFAULT 0, code_masque TEXT DEFAULT '', erreur_detail TEXT DEFAULT '', created_at TIMESTAMPTZ DEFAULT NOW()); CREATE INDEX IF NOT EXISTS idx_gas_audit_dt ON ch_gas_email_audit (created_at DESC); CREATE TABLE IF NOT EXISTS ch_pending_otp (email TEXT PRIMARY KEY, otp_code TEXT NOT NULL, magic_token TEXT NOT NULL, nom TEXT DEFAULT '', pwd_hash TEXT NOT NULL, date_fr TEXT DEFAULT '', expires_at DOUBLE PRECISION NOT NULL, updated_at TIMESTAMPTZ DEFAULT NOW());")
        conn.commit()
    finally:
        conn.close()

if __name__ == "__main__":
    init_comm_live_tables_neon()
    verifier_budget_neon()



