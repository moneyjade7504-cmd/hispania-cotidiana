"""8-view sprite selector. Static poses, not a directional walk cycle."""
from pathlib import Path
import json, math
from PIL import Image
from functools import lru_cache
ROOT=Path(__file__).resolve().parent
MODELS=json.loads((ROOT/'assets/turnaround/manifest.json').read_text())

def quantize_angle(angle):
    return int(math.floor((angle%360+22.5)/45)*45)%360

def heading(dx,dy,previous=0):
    # Screen coordinates: down=front, right=right. Keep previous while stationary.
    return previous%360 if math.hypot(dx,dy)<1e-6 else math.degrees(math.atan2(dx,dy))%360

@lru_cache(maxsize=64)
def sprite(model,angle):
    return Image.open(ROOT/MODELS[model][str(quantize_angle(angle))]['path']).convert('RGBA')

def composite(canvas,model,angle,foot,height):
    s=sprite(model,quantize_angle(angle)); ratio=height/s.height
    entry=MODELS[model][str(quantize_angle(angle))]; a=entry['anchor']
    s=s.resize((max(1,round(s.width*ratio)),max(1,round(height))),Image.Resampling.LANCZOS)
    pos=(round(foot[0]-a[0]*ratio),round(foot[1]-a[1]*ratio))
    if canvas.mode=='RGBA': canvas.alpha_composite(s,pos)
    else: canvas.paste(s,pos,s)
    return canvas
