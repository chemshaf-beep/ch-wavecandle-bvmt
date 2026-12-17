import json
import os
import subprocess
import sys
import threading
import time
from collections import deque
from datetime import datetime, timezone, timedelta
import gradio as gr
import spaces

LOG_RING = deque(maxlen=250)
LAST_OP_LINE = "En attente de la prochaine opération..."
LAST_TICKS_COUNT = 0
TZ_TUNIS = timezone(timedelta(hours=1))
JOURS_FERIES_BVMT_2026 = {
    "2026-01-01", "2026-03-20", "2026-04-09", "2026-05-01",
    "2026-05-27", "2026-05-28", "2026-06-16", "2026-07-25",
    "2026-08-13", "2026-08-25", "2026-10-15", "2026-12-17",
}

def _ensure_playwright_chromium():
    try:
        LOG_RING.append(f"[{time.strftime('%H:%M:%S')}] Vérification Playwright Chromium...")
        res = subprocess.run(
            [sys.executable, "-m", "playwright", "install", "chromium"],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            timeout=240
        )
        for l in (res.stdout or "").splitlines()[-6:]:
            LOG_RING.append(l)
    except Exception as e:
        LOG_RING.append(f"[{time.strftime('%H:%M:%S')}] Info Playwright: {e}")

def _run_collector_loop():
    global LAST_OP_LINE, LAST_TICKS_COUNT
    _ensure_playwright_chromium()
    child_env = {**os.environ, "PYTHONUNBUFFERED": "1", "CH_MACSA_DAEMON": "1"}
    while True:
        try:
            LOG_RING.append(f"[{time.strftime('%H:%M:%S')}] Démarrage macsa_flux_live.py v2.54-HFT (Cycle HFT 40ms)...")
            proc = subprocess.Popen(
                [sys.executable, "-u", "macsa_flux_live.py"],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                env=child_env
            )
            for line in proc.stdout:
                txt = line.rstrip()
                if not txt:
                    continue
                if "[PURGE-COLLECTOR-OK]" in txt:
                    LAST_TICKS_COUNT = 0
                    LAST_OP_LINE = txt
                elif "[OP-EFFECTUEE" in txt or "[TICK " in txt or "[ORDERFLOW" in txt:
                    LAST_OP_LINE = txt
                if "Total=" in txt:
                    try:
                        LAST_TICKS_COUNT = int(txt.split("Total=")[-1].split(")")[0])
                    except Exception:
                        pass
                print(txt, flush=True)
                LOG_RING.append(txt)
            code = proc.wait()
            LOG_RING.append(f"[{time.strftime('%H:%M:%S')}] Arrêt (code={code}), redémarrage dans 10s...")
        except Exception as e:
            LOG_RING.append(f"[{time.strftime('%H:%M:%S')}] Erreur : {e}")
        time.sleep(10)

threading.Thread(target=_run_collector_loop, daemon=True).start()

def get_status_and_logs():
    now_tn = datetime.now(TZ_TUNIS)
    date_fr = now_tn.strftime("%d/%m/%Y")
    iso_tn = now_tn.strftime("%Y-%m-%d")
    hm = now_tn.hour * 100 + now_tn.minute
    if iso_tn in JOURS_FERIES_BVMT_2026:
        statut_m = "🔴 MARCHÉ BVMT FERMÉ — JOUR FÉRIÉ OFFICIEL (Cycle HFT 40ms VEILLE STRICTE)"
    elif now_tn.weekday() >= 5:
        statut_m = "🔴 MARCHÉ BVMT FERMÉ — WEEK-END (Cycle HFT 40ms VEILLE STRICTE)"
    elif 900 <= hm <= 1415:
        statut_m = "🟢 SÉANCE BVMT OUVERTE (Cycle HFT 40ms ACTIF — v2.54-HFT)"
    else:
        statut_m = "🟡 HORS SÉANCE / PRÉ-OUVERTURE (Cycle HFT 40ms VEILLE — v2.54-HFT)"
    frontal = os.environ.get("CH_FRONTAL_URL", "(non défini)")
    has_tok = "OUI" if os.environ.get("CH_INGEST_TOKEN") else "NON"
    status_md = (
        f"### {statut_m} — Séance du **{date_fr}**\n"
        f"**Version :** `v2.54-HFT` &nbsp;|&nbsp; **Ticks captés ce jour :** `{LAST_TICKS_COUNT}` &nbsp;|&nbsp; "
        f"**Frontal :** `{frontal}` &nbsp;|&nbsp; **Token :** `{has_tok}`\n\n"
        f"**Dernière opération :** `{LAST_OP_LINE}`"
    )
    return status_md, "\n".join(LOG_RING) or "Collecteur v2.54-HFT initialisé..."

def dump_seance_ram(token=""):
    expected = os.environ.get("CH_INGEST_TOKEN", "")
    if expected and str(token or "") != expected:
        return json.dumps({"ok": False, "error": "unauthorized"})
    dump_fp = "/tmp/chw_seance_ram.json" if os.name != "nt" else os.path.join(os.environ.get("TEMP", "."), "chw_seance_ram.json")
    if not os.path.exists(dump_fp):
        now_tn = datetime.now(TZ_TUNIS)
        return json.dumps({"ok": True, "version": "v2.54-HFT", "seance_iso": now_tn.strftime("%Y-%m-%d"), "count": 0, "ticks": []})
    with open(dump_fp, "r", encoding="utf-8") as f:
        data = json.load(f)
    data["ok"] = True
    return json.dumps(data, ensure_ascii=False)

@spaces.GPU(duration=15)
def gpu_ping_diag():
    return get_status_and_logs()

CLOCK_JS = """
() => {
  if (window.__CH_COL_CLK_INIT) return;
  window.__CH_COL_CLK_INIT = true;
  setInterval(() => {
    const el = document.getElementById("ch-col-live-clock");
    if (!el) return;
    const d = new Date();
    const utc = d.getTime() + (d.getTimezoneOffset() * 60000);
    const tn = new Date(utc + 3600000);
    const hh = String(tn.getHours()).padStart(2, "0");
    const mm = String(tn.getMinutes()).padStart(2, "0");
    const ss = String(tn.getSeconds()).padStart(2, "0");
    const ms = String(tn.getMilliseconds()).padStart(3, "0");
    el.textContent = "⏱️ HEURE MARCHÉ BVMT (TUNIS) : " + hh + ":" + mm + ":" + ss + "." + ms;
  }, 40);
}
"""

with gr.Blocks(title="CH-WaveCandle Collector v2.54-HFT (Space 1 Privé)") as demo:
    gr.Markdown("## 🛰️ CH-WaveCandle — Collecteur Privé BVMT `v2.54-HFT` (Cycle HFT 40ms)")
    gr.HTML(
        '<div id="ch-col-live-clock" style="background:#0f172a;color:#38bdf8;border:1px solid #38bdf8;'
        'border-radius:10px;padding:14px 18px;font-family:monospace;font-size:24px;font-weight:800;">'
        '⏱️ HEURE MARCHÉ BVMT (TUNIS) : --:--:--.---</div>'
    )
    st_box = gr.Markdown(value=get_status_and_logs()[0])
    btn = gr.Button("🔄 Actualiser le journal des opérations", variant="primary")
    out = gr.Textbox(value=get_status_and_logs()[1], lines=20, label="Journal temps réel des opérations (macsa_flux_live.py v2.54-HFT)")
    btn.click(fn=get_status_and_logs, outputs=[st_box, out])
    tok_in = gr.Textbox(visible=False)
    ram_out = gr.Textbox(visible=False)
    btn_ram = gr.Button("dump_seance_ram", visible=False)
    btn_ram.click(fn=dump_seance_ram, inputs=[tok_in], outputs=[ram_out], api_name="dump_seance_ram")
    demo.load(fn=None, inputs=None, outputs=None, js=CLOCK_JS)

demo.launch(server_name="0.0.0.0", server_port=int(os.environ.get("PORT", 7860)))
