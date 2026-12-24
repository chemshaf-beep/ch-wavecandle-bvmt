# -*- coding: utf-8 -*-
"""
frontal_server_pro.py — Serveur 2 : Frontal Web, Diffusion SSE Live & Services Utilisateurs
Architecture spécialisée : zéro calcul quantitatif lourd (Pre-Baked depuis Neon + RAM SSE).
"""
import os, sys, json, time, random, urllib.request
from datetime import datetime
from fastapi import FastAPI, Request, HTTPException, Header
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)
import registre_urls_et_endpoints as reg
import storage_engine as se
import live_bus as lb

app = FastAPI(title="CH-WaveCandle Pro — Serveur Frontal & SSE", version="4.0-PRO")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

@app.get("/healthz")
def healthz():
    return {"status": "ok", "service": "frontal_pro", "marche_actif": lb.est_marche_bvmt_actif(), "ts": datetime.now().isoformat()}

# ==============================================================================
# 1. BUS TEMPS RÉEL (INGESTION SERVEUR 1 -> DIFFUSION SSE NAVIGATEURS)
# ==============================================================================
@app.post("/api/ingest_delta")
async def api_ingest_delta(request: Request, x_ch_ingest_key: str = Header(default="")):
    expected_key = reg.get_secret("CH_INGEST_KEY", "")
    if expected_key and x_ch_ingest_key != expected_key:
        raise HTTPException(status_code=401, detail="Clé d'ingestion invalide")
    payload = await request.json()
    res = lb.ingerir_delta_dans_neon_et_sse(payload)
    return JSONResponse(res)

@app.get("/api/stream_live")
async def api_stream_live(last_seq: int = 0):
    return StreamingResponse(lb.generer_flux_sse(last_seq), media_type="text/event-stream")

# ==============================================================================
# 2. BOOTSTRAP MARCHÉ BVMT (INDICES TUNINDEX/TUNINDEX20 + 584 VALEURS)
# ==============================================================================
@app.get("/api/bootstrap")
def api_bootstrap():
    conn = se.get_pg_conn()
    with conn.cursor() as cur:
        cur.execute("SELECT isin, ticker, libelle, cours, variation_pct, plus_haut, plus_bas FROM indices_bvmt_live ORDER BY ticker;")
        indices = [
            {"isin": r[0], "ticker": r[1], "libelle": r[2], "cours": r[3], "variation_pct": r[4], "plus_haut": r[5], "plus_bas": r[6]}
            for r in cur.fetchall()
        ]
        cur.execute("""
            SELECT isin, mnemonique, libelle_court, libelle_long, compartiment, secteur_unifie, nominal, nbr_titres_admis, flottant, div_previsionnel, indicateur_cotation
            FROM valeurs_referentiel ORDER BY libelle_court ASC;
        """)
        valeurs = [
            {
                "isin": r[0], "ticker": r[1], "nom": r[2], "nom_long": r[3], "compartiment": r[4],
                "secteur": r[5], "nominal": r[6], "titres": r[7], "flottant": r[8], "div_prev": r[9], "statut": r[10] or "C"
            }
            for r in cur.fetchall()
        ]
        cur.execute("SELECT valeur FROM meta_session WHERE cle='bvmt_session_officielle';")
        s_row = cur.fetchone()
        session_info = json.loads(s_row[0]) if s_row else {"session": "", "status": "unknown"}
    conn.close()
    return {"indices": indices, "valeurs": valeurs, "session": session_info}

# ==============================================================================
# 3. DOSSIER COMPLET PAR VALEUR (PRE-BAKED GRAPHES + CARNET 5L + FONDAMENTAUX)
# ==============================================================================
@app.get("/api/instrument/{code}")
def api_instrument_detail(code: str, ut: str = "1J"):
    code_up = code.strip().upper()
    conn = se.get_pg_conn()
    with conn.cursor() as cur:
        cur.execute("""
            SELECT isin, mnemonique, libelle_court, libelle_long, compartiment, secteur_unifie, nominal, nbr_titres_admis, flottant, div_previsionnel
            FROM valeurs_referentiel WHERE UPPER(isin)=%s OR UPPER(mnemonique)=%s OR UPPER(libelle_court)=%s LIMIT 1;
        """, (code_up, code_up, code_up))
        vrow = cur.fetchone()
        if not vrow:
            conn.close()
            raise HTTPException(status_code=404, detail="Instrument introuvable")
        isin, mnemo, nom_c, nom_l, comp, sec, nom_val, nb_tit, flot, div_p = vrow

        # Historique 5 ans ajusté + ratios PER/PBK/Rendement/Perf
        cur.execute("""
            SELECT date_seance, prix_ouverture_ajuste, prix_plus_haut_ajuste, prix_plus_bas_ajuste, prix_cloture_ajuste, cmp_ajuste,
                   qte_echangee, capitaux, seuil_haut, seuil_bas, capitalisation, rendement_dividende, per_n, pbk_n,
                   plus_haut_ann, plus_bas_ann, perf_1j, perf_1s, perf_1m, perf_ytd, perf_1a, perf_3a, perf_5a
            FROM historique_5ans_bvmt WHERE isin=%s ORDER BY date_seance ASC;
        """, (isin,))
        hist5 = [
            {
                "date": str(r[0]), "open": r[1], "high": r[2], "low": r[3], "close": r[4], "cmp": r[5],
                "vol": r[6], "cap": r[7], "s_haut": r[8], "s_bas": r[9], "capitalisation": r[10],
                "rendement": r[11], "per": r[12], "pbk": r[13], "haut_52s": r[14], "bas_52s": r[15],
                "perf": {"1J": r[16], "1S": r[17], "1M": r[18], "YTD": r[19], "1A": r[20], "3A": r[21], "5A": r[22]}
            }
            for r in cur.fetchall()
        ]

        # Vagues Chemsi Hafedh (dernière séance disponible)
        cur.execute("""
            SELECT seance_iso, vague_idx, sens, heure_deb, heure_fin, prix_deb, prix_fin, prix_haut, prix_bas, cumul_qte, cumul_vol, cmp_vague, nb_ticks
            FROM vagues_chemsi_hafedh WHERE UPPER(valeur) IN (%s, %s)
            AND seance_iso = (SELECT MAX(seance_iso) FROM vagues_chemsi_hafedh WHERE UPPER(valeur) IN (%s, %s))
            ORDER BY vague_idx ASC;
        """, (nom_c.upper(), mnemo.upper(), nom_c.upper(), mnemo.upper()))
        vagues = [
            {
                "seance": str(r[0]), "idx": r[1], "sens": r[2], "h_deb": r[3], "h_fin": r[4],
                "p_deb": r[5], "p_fin": r[6], "p_haut": r[7], "p_bas": r[8],
                "qte": r[9], "vol": r[10], "cmp": r[11], "ticks": r[12]
            }
            for r in cur.fetchall()
        ]

        # Chandeliers 3D sur l'UT demandée
        cur.execute("""
            SELECT bucket_heure, ouverture, plus_haut, plus_bas, cloture, volume, capitaux, qte_ach, qte_ven, qte_neu, agressivite_pct
            FROM chandeliers_multi_ut WHERE UPPER(valeur) IN (%s, %s) AND ut=%s ORDER BY bucket_heure ASC LIMIT 400;
        """, (nom_c.upper(), mnemo.upper(), ut))
        chandeliers = [
            {
                "t": r[0], "o": r[1], "h": r[2], "l": r[3], "c": r[4], "vol": r[5], "cap": r[6],
                "qte_ach": r[7], "qte_ven": r[8], "qte_neu": r[9], "agressivite": r[10]
            }
            for r in cur.fetchall()
        ]

        # Carnet 5 limites côte à côte
        cur.execute("SELECT sens, rang, ordres, qte, prix FROM limites_carnet_live WHERE isin=%s ORDER BY rang ASC;", (isin,))
        carnet = {"ACHAT": [], "VENTE": []}
        for r in cur.fetchall():
            if r[0] in carnet:
                carnet[r[0]].append({"rang": r[1], "ordres": r[2], "qte": r[3], "prix": r[4]})

        # Actionnariat, Ratios IB, OST
        cur.execute("SELECT denomination, part_pct, nbr_actions FROM actionnariat_bvmt WHERE isin=%s ORDER BY part_pct DESC;", (isin,))
        actionnaires = [{"nom": r[0], "part": r[1], "actions": r[2]} for r in cur.fetchall()]

        cur.execute("SELECT annee, code, libelle, valeur FROM ratios_financiers_ib WHERE isin=%s ORDER BY annee DESC, code ASC;", (isin,))
        ratios = [{"annee": r[0], "code": r[1], "libelle": r[2], "valeur": r[3]} for r in cur.fetchall()]

        cur.execute("SELECT date_ost, type_ost, resume, montant, parite FROM operations_titres_ost WHERE isin=%s ORDER BY date_ost DESC LIMIT 20;", (isin,))
        ost = [{"date": str(r[0]), "type": r[1], "resume": r[2], "montant": r[3], "parite": r[4]} for r in cur.fetchall()]

    conn.close()
    return {
        "fiche": {"isin": isin, "ticker": mnemo, "nom": nom_c, "nom_long": nom_l, "compartiment": comp, "secteur": sec, "nominal": nom_val, "titres": nb_tit, "flottant": flot, "div_prev": div_p},
        "historique_5ans": hist5,
        "vagues": vagues,
        "chandeliers_3d": chandeliers,
        "carnet_5l": carnet,
        "actionnaires": actionnaires,
        "ratios_ib": ratios,
        "ost": ost
    }

# ==============================================================================
# 4. SALON CHAT COMMUNAUTAIRE & ENVOI OTP VIA RÉPONDEUR GOOGLE (MAIL_WEBHOOK_URL)
# ==============================================================================
@app.get("/api/chat")
def api_get_chat(salon: str = "general"):
    conn = se.get_pg_conn()
    with conn.cursor() as cur:
        cur.execute("SELECT id, pseudo, valeur_citee, sentiment, message, created_at FROM chat_messages WHERE salon=%s ORDER BY id DESC LIMIT 50;", (salon,))
        msgs = [{"id": r[0], "pseudo": r[1], "valeur": r[2], "sentiment": r[3], "message": r[4], "ts": str(r[5])} for r in cur.fetchall()]
    conn.close()
    return {"messages": list(reversed(msgs))}

@app.post("/api/chat")
async def api_post_chat(request: Request):
    d = await request.json()
    conn = se.get_pg_conn()
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO chat_messages (salon, pseudo, valeur_citee, sentiment, message) VALUES (%s,%s,%s,%s,%s) RETURNING id;",
            (d.get("salon", "general"), d.get("pseudo", "Trader"), d.get("valeur", ""), d.get("sentiment", "NEUTRE"), d.get("message", ""))
        )
        new_id = cur.fetchone()[0]
    conn.close()
    return {"ok": True, "id": new_id}

@app.post("/api/auth/send_otp")
async def api_send_otp(request: Request):
    d = await request.json()
    dest = str(d.get("email") or "").strip()
    if "@" not in dest:
        raise HTTPException(status_code=400, detail="Adresse e-mail invalide")
    code = f"{random.randint(100000, 999999)}"
    webhook = reg.get_secret("MAIL_WEBHOOK_URL", "")
    if not webhook:
        return {"ok": False, "detail": "MAIL_WEBHOOK_URL non configuré"}
    payload = json.dumps({
        "to": dest,
        "subject": f"[{code}] Code de validation CH-WaveCandle Pro",
        "body": f"Bienvenue sur CH-WaveCandle Pro (Bourse de Tunis).\n\nVotre code de validation à 6 chiffres est : {code}\nCe code est valable 15 minutes."
    }).encode("utf-8")
    req = urllib.request.Request(webhook, data=payload, headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=15) as resp:
        return {"ok": resp.status in (200, 201, 202, 302)}

@app.get("/", response_class=HTMLResponse)
def serve_station_ui():
    v13_fp = os.path.join(BASE_DIR, "maquette_CH_WaveCandle_Pro_V13.html")
    if os.path.exists(v13_fp):
        return FileResponse(v13_fp)
    return HTMLResponse("<h1>CH-WaveCandle Pro Frontal Actif</h1>")

if __name__ == "__main__":
    from fastapi.testclient import TestClient
    client = TestClient(app)
    r_boot = client.get("/api/bootstrap").json()
    r_amen = client.get("/api/instrument/AB").json()
    print(f"[FRONTAL-OK] Bootstrap : {len(r_boot['indices'])} indices, {len(r_boot['valeurs'])} valeurs | Fiche AB (AMEN BANK) : {len(r_amen['historique_5ans'])} séances 5 ans, {len(r_amen['actionnaires'])} actionnaires, {len(r_amen['ost'])} OST !")
