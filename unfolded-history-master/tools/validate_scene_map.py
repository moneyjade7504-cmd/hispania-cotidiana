#!/usr/bin/env python3
"""Check CSV scene timing, sequential IDs, missing fields and hook. Does not verify history/media."""
import argparse, csv, math, sys
p=argparse.ArgumentParser();p.add_argument('scene_map');p.add_argument('--duration',type=float);p.add_argument('--tolerance',type=float,default=.041);a=p.parse_args()
with open(a.scene_map,encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f))
errors=[]; warnings=[]; end=0.; hooks=0
if not rows: errors.append('No scene rows')
for i,r in enumerate(rows,1):
 sid=r.get('scene_id','')
 if sid!=f'S{i:03d}': errors.append(f'Row {i}: expected S{i:03d}, got {sid}')
 try:
  s,e=float(r['start_s']),float(r['end_s'])
  if not (math.isfinite(s) and math.isfinite(e)): raise ValueError()
 except (ValueError,KeyError,TypeError): errors.append(f'{sid}: invalid timestamp');continue
 if e<=s or s<0: errors.append(f'{sid}: invalid duration')
 if abs(s-end)>a.tolerance: errors.append(f'{sid}: gap or overlap, expected start {end}')
 if s<10-a.tolerance: hooks+=1
 end=e
 for k in ('speech_es','visual_type','shot','asset_ids','image_prompt','motion_prompt','status'):
  if not r.get(k,'').strip(): errors.append(f'{sid}: missing {k}')
if a.duration is not None and abs(end-a.duration)>a.tolerance: errors.append(f'End {end} differs from expected {a.duration}')
if end>=10 and hooks!=4: warnings.append(f'Hook starts in first 10s: {hooks}; default 4')
for x in errors: print('ERROR:',x)
for x in warnings: print('WARNING:',x)
print(f'{len(rows)} scenes, {end:.3f}s, {len(errors)} errors, {len(warnings)} warnings. Timing/fields only; no historical/media validation.')
sys.exit(bool(errors))
