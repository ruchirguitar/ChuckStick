#!/usr/bin/env python3
"""One blueprint sheet per band from the planner page, with headless Chrome: python3 scripts/make_blueprints.py"""
import pathlib, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
CH = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'; R = pathlib.Path(__file__).resolve().parents[1]
def go(b):
    n, f, a = b
    with tempfile.TemporaryDirectory() as t: subprocess.run([CH, '--headless=new', '--hide-scrollbars', '--allow-file-access-from-files', '--user-data-dir='+t, '--force-device-scale-factor=1.5', '--window-size=1200,772', '--virtual-time-budget=3000', f'--screenshot={R}/docs/blueprints/{n}.png', f'{(R/"docs/planner/index.html").as_uri()}?sheet=1&f={f}&awg={a}'], capture_output=True, timeout=60)
with ThreadPoolExecutor(4) as e: list(e.map(go, [('10m', 28.5, 18), ('12m', 24.94, 18), ('15m', 21.2, 18), ('17m', 18.11, 18), ('20m', 14.2, 18), ('30m', 10.125, 18), ('40m', 7.1, 18), ('80m', 3.65, 20)]))
