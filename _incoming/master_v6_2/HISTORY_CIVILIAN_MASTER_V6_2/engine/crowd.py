"""Deterministic straight-lane planner. Preplans clearance for entire shot; no dynamic pathfinding."""
import json,random,argparse
from pathlib import Path
from render import MODELS
ROOT=Path(__file__).resolve().parent

def plan(count=8,duration=6,seed=51):
    rng=random.Random(seed); actors=[]; lanes=[(620,.60,1),(655,.74,-1),(700,.92,1)]
    ids=list(MODELS);rng.shuffle(ids)
    # For each lane, constant speed and evenly spaced centers; opposite directions use separate lanes.
    for i in range(min(count,len(ids))):
        y,scale,direction=lanes[i%3]; j=i//3; speed=28 if direction==1 else 31
        spacing=120*scale+40; base=200 if direction==1 else 870
        x=base+j*spacing*direction
        if not 150<=x<=920 or not 150<=x+direction*speed*duration<=920:continue
        actors.append(dict(id=ids[i],x=x,y=y,scale=scale,direction=direction,speed=speed,phase=rng.random(),action='walk',expression=rng.choice(['neutral','happy','worried'])))
    return dict(duration=duration,background='plaza.jpg',camera_zoom=0,effects=[dict(type='birds',x=100,y=90)],actors=actors)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--count',type=int,default=8);ap.add_argument('--duration',type=float,default=6);ap.add_argument('--seed',type=int,default=51);ap.add_argument('--output',type=Path,default=ROOT/'scene_auto.json');a=ap.parse_args();scene=plan(a.count,a.duration,a.seed);a.output.write_text(json.dumps(scene,indent=2));print(f"Placed {len(scene['actors'])} of {a.count} requested; remaining actors omitted to preserve spacing.")
