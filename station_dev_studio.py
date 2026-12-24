# -*- coding: utf-8 -*-
import os, runpy, sys
STUDIO_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dev_studio")
if STUDIO_DIR not in sys.path:
    sys.path.insert(0, STUDIO_DIR)
if __name__ == "__main__":
    runpy.run_path(os.path.join(STUDIO_DIR, "station_dev_studio.py"), run_name="__main__")
