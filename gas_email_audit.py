import socket
import time
import uuid

import storage_engine as se
from config_adresses import ch_gerer_erreur

TYPOS_DOMAINES = {"gmial.com": "gmail.com", "gmal.com": "gmail.com", "gamil.com": "gmail.com", "hotmal.com": "hotmail.com", "yaho.com": "yahoo.com", "outlok.com": "outlook.com", "gnat.tn": "gnet.tn", "topnt.tn": "topnet.tn"}
QUOTA_GAS_JOUR = 100

def valider_et_suggerer_email(email: str) -> dict:
    em = str(email or "").strip().lower()
    if "@" not in em or "." not in em.split("@")[-1]:
        return {"ok": False, "err": "Format d'adresse e-mail invalide."}
    user_p, dom = em.rsplit("@", 1)
    if dom in TYPOS_DOMAINES:
        return {"ok": False, "err": f"Domaine suspect '{dom}'. Voulez-vous dire {user_p}@{TYPOS_DOMAINES[dom]} ?", "suggestion": f"{user_p}@{TYPOS_DOMAINES[dom]}"}
    try:
        socket.getaddrinfo(dom, None, proto=socket.IPPROTO_TCP)
    except Exception as _edns:
        ch_gerer_erreur("gas_email_audit.py:dns_check", _edns)
        return {"ok": False, "err": f"Le domaine '{dom}' semble introuvable. Vérifiez l'orthographe."}
    return {"ok": True, "email": em}

def enregistrer_event_gas(email: str, nom: str, type_event: str, provider: str = "GAS", http_status: int = 200, latence_ms: int = 0, code_otp: str = "", erreur_detail: str = ""):
    try:
        se.init_comm_live_tables_neon()
        conn = se.get_pg_conn()
        with conn.cursor() as cur:
            cur.execute("DELETE FROM ch_gas_email_audit WHERE created_at < NOW() - INTERVAL '90 days'")
            cur.execute("DELETE FROM ch_pending_otp WHERE expires_at < %s", (time.time() - 3600,))
            masque = (str(code_otp)[:2] + "****") if len(str(code_otp)) >= 4 else ""
            cur.execute("INSERT INTO ch_gas_email_audit (event_id, email, nom, type_event, provider, http_status, latence_ms, code_masque, erreur_detail) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)", (f"gas_{int(time.time()*1000)}_{uuid.uuid4().hex[:5]}", str(email).lower(), str(nom)[:50], type_event, provider, int(http_status), int(latence_ms), masque, str(erreur_detail)[:250]))
        conn.commit()
        conn.close()
    except Exception as _ea:
        ch_gerer_erreur("gas_email_audit.py:enregistrer_event", _ea)

def lire_stats_et_journal_gas(limite: int = 60) -> dict:
    se.init_comm_live_tables_neon()
    conn = se.get_pg_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FILTER (WHERE type_event IN ('OTP_SENT','RESEND_CODE','ADMIN_INVITE') AND provider='GAS' AND created_at >= date_trunc('day', NOW())), COUNT(*) FILTER (WHERE type_event='OTP_VERIFIED'), COUNT(*) FILTER (WHERE type_event IN ('OTP_SENT','RESEND_CODE')), COALESCE(AVG(latence_ms) FILTER (WHERE latence_ms>0), 0), COUNT(*) FILTER (WHERE type_event='MAIL_ERROR') FROM ch_gas_email_audit")
            sent_24h, verif_tot, sent_tot, avg_ms, err_tot = cur.fetchone() or (0, 0, 0, 0, 0)
            cur.execute("SELECT COUNT(*) FROM ch_pending_otp WHERE expires_at > %s", (time.time(),))
            pend_cnt = int((cur.fetchone() or [0])[0] or 0)
            cur.execute("SELECT event_id, email, nom, type_event, provider, http_status, latence_ms, code_masque, erreur_detail, created_at FROM ch_gas_email_audit ORDER BY created_at DESC LIMIT %s", (limite,))
            logs = [{"id": r[0], "email": r[1], "nom": r[2], "type": r[3], "provider": r[4], "status": r[5], "latence_ms": r[6], "code": r[7], "err": r[8], "date": str(r[9])} for r in cur.fetchall()]
        conv_pct = round((float(verif_tot) / max(1, float(sent_tot))) * 100.0, 1)
        return {"ok": True, "quota_used_24h": int(sent_24h or 0), "quota_max_24h": QUOTA_GAS_JOUR, "bascule_secours_active": int(sent_24h or 0) >= 85, "conversion_pct": conv_pct, "latence_moy_ms": int(avg_ms or 0), "pending_otp_count": pend_cnt, "erreurs_tot": int(err_tot or 0), "logs": logs}
    finally:
        conn.close()
