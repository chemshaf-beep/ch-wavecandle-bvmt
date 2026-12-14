import os
import subprocess
import sys
import threading
import time
from collections import deque
import gradio as gr

LOG_RING = deque(maxlen=150)

def _run_collector_loop():
    while True:
        try:
            LOG_RING.append(f"[{time.strftime('%H:%M:%S')}] Demarrage macsa_flux_live.py...")
            proc = subprocess.Popen(
                [sys.executable, "-u", "macsa_flux_live.py"],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1
            )
            for line in proc.stdout:
                LOG_RING.append(line.rstrip())
            code = proc.wait()
            LOG_RING.append(f"[{time.strftime('%H:%M:%S')}] Processus arrete (code={code}), redemarrage dans 5s...")
        except Exception as e:
            LOG_RING.append(f"[{time.strftime('%H:%M:%S')}] Erreur collecteur: {e}")
        time.sleep(5)

threading.Thread(target=_run_collector_loop, daemon=True).start()

def get_status():
    frontal = os.environ.get("CH_FRONTAL_URL", "(non defini)")
    has_tok = "OUI" if os.environ.get("CH_INGEST_TOKEN") else "NON"
    return f"Frontal cible : {frontal} | CH_INGEST_TOKEN : {has_tok}\n\n" + "\n".join(LOG_RING)

with gr.Blocks(title="CH-WaveCandle Collector (Space 1 Privé)") as demo:
    gr.Markdown("## 🛰️ CH-WaveCandle — Collecteur Privé BVMT (Space 1)")
    out = gr.Textbox(value=get_status, lines=22, label="Journal temps réel macsa_flux_live.py", every=3)

demo.launch(server_name="0.0.0.0", server_port=int(os.environ.get("PORT", 7860)))
