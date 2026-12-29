"""Deterministic multi-lane planner. Clearance within each lane, not dynamic obstacle avoidance."""
import random,json,argparse
from pathlib import Path
from render import MODELS
ROOT=Path(__file__).resolve().parent
def plan(count=12,duration=4,seed=620):
    rng=random.Random(seed); pool=list(MODELS.values());rng.shuffle(pool)
    actors=[]; lanes=[(606,.53,1),(638,.64,-1),(665,.76,1),(704,.93,-1)]
    for lane,(y,s,d) in enumerate(lanes):
        n=max(0,(count+3-lane)//4); speed=24+lane*3
        # Fixed same-lane velocity guarantees center spacing throughout the shot.
        spacing=160*s+24; lo=190; hi=1060-speed*duration
        capacity=max(0,int((hi-lo)//spacing)+1)
        for j in range(min(n,capacity,len(pool))):
            m=pool.pop();x=lo+j*spacing if d==1 else 1280-lo-j*spacing
            a='elder_walk' if m['age']=='senior' else 'carry' if m['prop']!='none' else 'walk'
            actors.append(dict(id=m['id'],x=x,y=y,scale=s,direction=d,speed=speed,action=a,phase=rng.random(),expression=rng.choice(['neutral','happy','tired','worried'])))
    return dict(duration=duration,background='plaza.jpg',camera_zoom=0,effects=[dict(type='birds',x=100,y=90)],actors=actors,requested=count,placed=len(actors))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--count',type=int,default=12);p.add_argument('--duration',type=float,default=4);p.add_argument('--seed',type=int,default=620);p.add_argument('--output',type=Path,default=ROOT/'scene_v6_auto.json');a=p.parse_args();s=plan(a.count,a.duration,a.seed);a.output.write_text(json.dumps(s,indent=2));print(f"Placed {s['placed']}/{s['requested']} (straight lanes, no dynamic avoidance)")
