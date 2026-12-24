# -*- coding: utf-8 -*-
"""
live_bus.py — Bus Dual-Speed Temps Réel (Diffusion RAM 150ms + Persistance Batch Neon 2s)
"""
import os, sys, json, time, asyncio, threading, urllib.request
from datetime import datetime
from collections import deque

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)
import storage_engine as se

_LIVE_EVENTS_RING = deque(maxlen=1000)
_NEON_WRITE_BUFFER = []
_BUF_LOCK = threading.Lock()
_LAST_SEQ_ID = 0
_WORKER_STARTED = False

def est_marche_bvmt_actif():
    now = datetime.now()
    if now.weekday() >= 5:
        return False
    hhmm = now.hour * 100 + now.minute
    return 845 <= hhmm <= 1520

def pousser_delta_vers_frontal(frontal_url, ingest_key, delta_payload):
    """Envoi ultra-rapide (cadence 250ms si activité, 0 envoi si marché fermé)."""
    if not frontal_url:
        return False
    url = frontal_url.rstrip("/") + "/api/ingest_delta"
    body = json.dumps(delta_payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        url, data=body, method="POST",
        headers={"Content-Type": "application/json; charset=utf-8", "X-CH-INGEST-KEY": ingest_key or ""}
    )
    try:
        with urllib.request.urlopen(req, timeout=3.0) as resp:
            return resp.status == 200
    except Exception:
        return False

def _flush_buffer_to_neon_loop():
    """Worker asynchrone qui persiste vers Neon en 1 transaction batch toutes les 2.0s."""
    while True:
        time.sleep(2.0)
        with _BUF_LOCK:
            if not _NEON_WRITE_BUFFER:
                continue
            batch = list(_NEON_WRITE_BUFFER)
            _NEON_WRITE_BUFFER.clear()
        try:
            ticks_all, indices_map, limites_map, last_sess = [], {}, {}, None
            for p in batch:
                if p.get("session"):
                    last_sess = p["session"]
                for idx_it in (p.get("indices") or []):
                    if idx_it.get("isin"):
                        indices_map[idx_it["isin"]] = idx_it
                for tk in (p.get("ticks") or []):
                    ticks_all.append(tk)
                for lm in (p.get("limites") or []):
                    if lm.get("isin"):
                        limites_map[(lm["isin"], lm["sens"], int(lm["rang"]))] = lm

            conn = se.get_pg_conn()
            with conn.cursor() as cur:
                if last_sess:
                    cur.execute(
                        "INSERT INTO meta_session (cle, valeur, updated_at) VALUES ('bvmt_session_officielle', %s, NOW()) "
                        "ON CONFLICT (cle) DO UPDATE SET valeur=EXCLUDED.valeur, updated_at=NOW();",
                        (json.dumps(last_sess, ensure_ascii=False),)
                    )
                if indices_map:
                    cur.executemany("""
                        INSERT INTO indices_bvmt_live (isin, ticker, libelle, cours, variation_pct, plus_haut, plus_bas, updated_at)
                        VALUES (%s,%s,%s,%s,%s,%s,%s,NOW())
                        ON CONFLICT (isin) DO UPDATE SET
                            cours=EXCLUDED.cours, variation_pct=EXCLUDED.variation_pct,
                            plus_haut=EXCLUDED.plus_haut, plus_bas=EXCLUDED.plus_bas, updated_at=NOW();
                    """, [(
                        x["isin"], x.get("ticker",""), x.get("libelle",""),
                        float(x.get("cours",0)), float(x.get("variation_pct",0)),
                        float(x.get("plus_haut",0)), float(x.get("plus_bas",0))
                    ) for x in indices_map.values()])
                if ticks_all:
                    classified = se.classifier_ticks_lee_ready(ticks_all)
                    cur.executemany("""
                        INSERT INTO ticks_intraday_pro
                        (seance_iso, isin, valeur, seq_idx, heure, cours, qte, capitaux, sens_lr, nature_op, est_gros_bloc, bid_ref, ask_ref)
                        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                        ON CONFLICT DO NOTHING;
                    """, [(
                        t.get("seance_iso"), t.get("isin") or t.get("valeur"), t.get("valeur"),
                        int(t.get("seq_idx") or i), str(t.get("heure") or "09:00:00"),
                        float(t["cours"]), float(t["qte"]), round(float(t["cours"])*float(t["qte"]), 3),
                        t["sens_lr"], t["nature_op"], bool(t["est_gros_bloc"]),
                        float(t.get("bid_ref") or 0), float(t.get("ask_ref") or 0)
                    ) for i, t in enumerate(classified)])
                if limites_map:
                    cur.executemany("""
                        INSERT INTO limites_carnet_live (isin, sens, rang, ordres, qte, prix, updated_at)
                        VALUES (%s,%s,%s,%s,%s,%s,NOW())
                        ON CONFLICT (isin, sens, rang) DO UPDATE SET
                            ordres=EXCLUDED.ordres, qte=EXCLUDED.qte, prix=EXCLUDED.prix, updated_at=NOW();
                    """, [(
                        l["isin"], l["sens"], int(l["rang"]), int(l.get("ordres",0)), int(l.get("qte",0)), float(l.get("prix",0))
                    ) for l in limites_map.values()])
            conn.close()
        except Exception as e:
            print(f"[NEON-BATCH-WARN] {e}")

def demarrer_worker_neon():
    global _WORKER_STARTED
    if not _WORKER_STARTED:
        _WORKER_STARTED = True
        threading.Thread(target=_flush_buffer_to_neon_loop, daemon=True).start()

def ingerir_delta_dans_neon_et_sse(payload):
    """1. Diffusion immédiate en RAM SSE (< 20ms) | 2. Mise en file pour Neon batch (2.0s)."""
    global _LAST_SEQ_ID
    demarrer_worker_neon()
    _LAST_SEQ_ID += 1
    evt = {"seq": _LAST_SEQ_ID, "ts": datetime.now().strftime("%H:%M:%S.%f")[:-3], "data": payload}
    _LIVE_EVENTS_RING.append(evt)
    with _BUF_LOCK:
        _NEON_WRITE_BUFFER.append(payload)
    return {"ok": True, "seq": _LAST_SEQ_ID}

async def generer_flux_sse(last_seq=0):
    """Diffusion SSE ultra-fluide toutes les 150ms aux navigateurs connectés."""
    cur_seq = int(last_seq or 0)
    while True:
        sent = False
        for evt in list(_LIVE_EVENTS_RING):
            if evt["seq"] > cur_seq:
                cur_seq = evt["seq"]
                yield f"id: {cur_seq}\nevent: bvmt_delta\ndata: {json.dumps(evt, ensure_ascii=False)}\n\n"
                sent = True
        if not sent:
            yield f": hb {int(time.time())}\n\n"
        await asyncio.sleep(0.15)

if __name__ == "__main__":
    print(f"[LIVE-BUS DUAL-SPEED] Diffusion RAM 150ms + Batch Neon 2.0s prêt | Marché actif : {est_marche_bvmt_actif()}")
