"""Prepare the AI backgrounds for EP004 ink:
  * soft-focus variants for close-ups (palace, Alps pass)
    <studio .venv>/python -I ai_prep.py
"""
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageFilter

SB = Path(__file__).resolve().parents[1] / '05_SCENE_BIBLE'


def path(env, name):
    return SB / env / 'master_background' / f'{env}_{name}.jpg'


# palace crest kept: a generic crowned shield (no legible charges) — an inpaint smeared the cornice
for env, src in (('ENV_PALACE_01', 'MASTER_WIDE_v01'), ('ENV_ALPS_PASS_01', 'MASTER_WIDE_v01')):
    d = SB / env / 'camera_variants'; d.mkdir(exist_ok=True)
    Image.open(path(env, src)).filter(ImageFilter.GaussianBlur(10)).save(d / f'{env}_CU_SOFT_v01.jpg', quality=95)
print('ok')
