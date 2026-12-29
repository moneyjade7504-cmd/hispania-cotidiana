#!/usr/bin/env python3
"""Offline scene planning, not transcription, asset generation or rendering."""
import argparse,csv,json,re,subprocess,unicodedata,math,hashlib
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
def load(p): return json.loads(Path(p).read_text(encoding='utf-8'))
def save(p,obj): Path(p).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
def norm(s): return ' '.join(re.findall(r'\w+', ''.join(c for c in unicodedata.normalize('NFD',s.lower()) if unicodedata.category(c)!='Mn').replace('đ','d')))
def has(s,words): return any(' '+norm(w)+' ' in ' '+s+' ' for w in words.split('|'))
def tstamp(t):
 h,m,s=re.split(':',t); return round((int(h)*3600+int(m)*60+float(s.replace(',','.')))*1000)
def read_srt(p):
 pattern=r'(\d{1,2}:\d{2}:\d{2}[,.]\d{3})\s*-->\s*(\d{1,2}:\d{2}:\d{2}[,.]\d{3})[^\n]*\n(.*)'
 rows=[]
 for block in re.split(r'\n\s*\n',Path(p).read_text(encoding='utf-8-sig').strip()):
  m=re.search(pattern,block,re.S)
  if m: rows.append((tstamp(m[1]),tstamp(m[2]),re.sub(r'\s+',' ',m[3]).strip()))
 if not rows: raise ValueError('No valid SRT cues')
 rows.sort()
 if any(b<=a or a<0 for a,b,_ in rows): raise ValueError('Invalid SRT interval')
 if any(rows[i][0]<rows[i-1][1] for i in range(1,len(rows))): raise ValueError('Overlapping SRT cues; align before planning')
 return rows
# Lexical suggestions, NOT a substitute for script comprehension / period research.
# environment ID, terms (ES/VI/EN), role hint, action, palette, prop, camera options, environmental motion
RULES=[
(2,'mercado|market|chợ|vendedor|vendedora|bán hàng|merchant','Người bán','offer','market','basket',[13,6,8,2], 'mái bạt, người mua'),
(10,'panadero|panadería|baker|bakery|thợ bánh|lò bánh','Thợ bánh','work','hearth','bread',[6,4,20,3],'hơi nóng, ánh lửa'),
(4,'cocina|kitchen|cocinar|bếp|nấu ăn|olla','Người nội trợ','work','hearth','pot',[20,6,4,8],'hơi nước, ánh lửa'),
(7,'alfarero|cerámica|potter|thợ gốm|gốm','Thợ gốm','work','workshop','pot',[6,4,3,8],'bàn xoay, đất sét'),
(8,'herrero|blacksmith|forja|thợ rèn','Thợ rèn','work','workshop','hammer',[6,4,3,19],'tia lửa, khói'),
(9,'tejedor|tejedora|weaver|dệt vải|telar','Người dệt vải','work','workshop','cloth',[4,19,3,8],'sợi, vải'),
(11,'campo|granja|farm|nông dân|nông trại|campesino','Nông dân','work','farm','tool',[1,3,6,11],'cây, gió, bụi'),
(15,'puerto|harbor|harbour|cảng|barco|ship|thuyền','Người khuân vác','heavy_carry','harbor','sack',[1,3,9,6],'nước, dây, buồm'),
(17,'pozo|well|giếng|gầu','Người lấy nước','lift','linen_day','jug',[3,6,9,8],'dây gầu, nước'),
(21,'escuela|school|trường học|escriba|scribe|chép sách','Người chép sách','read','linen_day','scroll',[4,6,12,3],'tay, giấy'),
(19,'taberna|tavern|quán ăn|comer|eat|ăn uống','Khách','eat','hearth','bowl',[4,13,6,20],'đèn, người phục vụ'),
(5,'familia|family|gia đình|casa|home|nhà','Dân thường','talk','poverty','bowl',[20,13,8,5],'đèn, cử chỉ'),
(3,'calle|street|đường phố|caminar|walk|đi bộ|viajero','Khách đi đường','walk','linen_day','none',[3,7,9,15,16],'người qua, bụi'),
(1,'plaza|square|quảng trường|multitud|crowd|đám đông','Dân thường','stroll','linen_day','none',[1,2,11,14],'người đi lại, chim')]
FACING={7:90,15:90,9:180,16:180,12:135,8:45,4:315,13:0,6:45,3:270,1:225,2:0,11:135,14:315,20:45,5:0,19:45}
def timing(a,b,cues):
 # Attribute each exact subtitle word once, proportionally within its own cue.
 # No word-level alignment claim: only cue intervals are supplied.
 parts=[]
 for x,y,txt in cues:
  if y<=a or x>=b: continue
  w=txt.split(); seg=[word for i,word in enumerate(w) if a<=x+(i+.5)*(y-x)/len(w)<b] if w else []
  if seg: parts.extend(seg)
 return ' '.join(parts)
def boundaries(end,cues):
 if end<=0: raise ValueError('Voice duration must be positive')
 cuts=[0]
 if end>=10000: cuts.extend([2500,5000,7500,10000])
 while cuts[-1]<end:
  a=cuts[-1]; rem=end-a
  if rem<=6000: cuts.append(end); break
  candidates=[b for x,b,_ in cues if a+3000<=b<=a+6000 and end-b>=3000]
  target=min(candidates,key=lambda x:abs(x-a-4500)) if candidates else a+4500
  if end-target<3000: target=end-3000
  cuts.append(target)
 return list(zip(cuts,cuts[1:]))
def audio_ms(path):
 return round(float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','default=noprint_wrappers=1:nokey=1',str(path)],text=True).strip())*1000)
def provisional(text,d):
 words=text.split()
 if not words: raise ValueError('Empty script')
 return [(0,d,text)]
def choose(pool,usage,recent,seed):
 if not pool: return None
 return min(pool,key=lambda c:(c['id'] in recent,usage[c['id']],hashlib.sha256((seed+c['id']).encode()).hexdigest()))
def run(args):
 script=Path(args.script).read_text(encoding='utf-8-sig').strip(); out=Path(args.output); out.mkdir(parents=True,exist_ok=True)
 if not script: raise ValueError('Empty script')
 if args.voice: duration=audio_ms(args.voice)
 elif args.srt: duration=max(y for _,y,_ in read_srt(args.srt))
 else: raise ValueError('Provide voice or SRT. No timing is guessed without either.')
 cues=read_srt(args.srt) if args.srt else provisional(script,duration)
 if cues[-1][1]>duration+100: raise ValueError('SRT exceeds voice duration; realign')
 if any(x>=duration for x,y,_ in cues): raise ValueError('Cue starts beyond audio')
 cues=[(x,min(y,duration),text) for x,y,text in cues]
 timing_status='SRT_CUE_TIMED' if args.srt else 'PROVISIONAL_WORD_WEIGHTED_REQUIRES_ALIGNMENT'
 hist=load(args.history) if args.history and Path(args.history).exists() else {'projects':{}}
 if not isinstance(hist.get('projects'),dict): raise ValueError('Invalid history')
 old=[s for pid,p in hist['projects'].items() if pid!=args.project for s in p.get('scenes',[])]
 usage=Counter(c for s in old for c in s['cast_ids']); envusage=Counter(s['environment_variant'] for s in old)
 cast=load(ROOT/'engine/characters.json'); camera={int(r['id']):r for r in csv.DictReader((ROOT/'templates/CAMERA_CATALOG.tsv').open(encoding='utf-8'),delimiter='\t')}; env={int(r['id']):r for r in csv.DictReader((ROOT/'templates/ENVIRONMENT_CATALOG.tsv').open(encoding='utf-8'),delimiter='\t')}
 palettes={p['id']:p['colors'] for p in load(ROOT/'library/palettes.json')}; motion={p['id'] for p in load(ROOT/'library/motion_presets.json')}
 scenes=[]; requests={}; recent=[]; prior=None; main_id=args.main_id
 if main_id and main_id not in {x['id'] for x in cast}: raise ValueError('Unknown main ID')
 # Main identity is only locked if explicitly given. Never assume a narrator is on camera.
 def req(key,kind,brief):
  requests.setdefault(key,{'id':key,'kind':kind,'brief':brief,'status':'DESIGN_REQUEST_NOT_RENDERED','era':args.era,'region':args.region,'style':'V6_STYLE_LOCK','approval_required':True})
  return key
 for n,(a,b) in enumerate(boundaries(duration,cues),1):
  line=timing(a,b,cues); s=norm(line); rule=next((r for r in RULES if has(s,r[1])),None)
  context='LEXICAL_SUGGESTION' if rule else 'CONTEXT_REVIEW_REQUIRED'
  if rule: e,_,role,action,pal,prop,angles,ambient=rule
  elif prior:
   e=prior['environment_id']; role=prior['role_hint']; action='listen'; pal=prior['palette']; prop='none'; angles=[4,6,8,3,12,5,9]; ambient=prior['environment_motion']
  else: e,role,action,pal,prop,angles,ambient=1,'Dân thường','stroll','linen_day','none',[1,2,3,8,11],'người đi lại'
  if has(s,'noche|night|ban đêm'): pal='night'
  elif has(s,'amanecer|dawn|bình minh'): pal='dawn'
  elif has(s,'invierno|winter|mùa đông'): pal='winter'
  emotion='worried' if has(s,'miedo|fear|lo lắng|sợ|hambre|đói') else 'happy' if has(s,'alegría|happy|vui|celebrar') else 'neutral'
  prevcam=prior['camera_id'] if prior else None
  cam=min((x for x in angles if x!=prevcam),key=lambda x:(sum(t['camera_id']==x for t in scenes[-4:]), angles.index(x)))
  # Same location can have a fresh plate / camera layout; not random location changes.
  variant=f'{args.project}-E{e:02d}-S{n:04d}'; envusage[variant]+=1
  cast_ids=[]
  if main_id: cast_ids.append(main_id)
  if line:
   candidates=[c for c in cast if c['id']!=main_id and norm(role) in norm(c['role'])] or [c for c in cast if c['id']!=main_id and c['cast_tier'] in ('support','background')]
   fresh=[c for c in candidates if c['id'] not in recent]
   if not fresh: fresh=[c for c in cast if c['id']!=main_id and c['id'] not in recent and c['cast_tier'] in ('support','background')]; context='CONTEXT_REVIEW_REQUIRED'
   first=choose(fresh or candidates,usage,recent,args.project+str(n)); cast_ids.append(first['id']); usage[first['id']]+=1
   # Add extra people only where justified by scene type.
   if e in (1,2,15,19):
    extras=[c for c in cast if c['cast_tier']=='background' and c['id'] not in cast_ids and c['id'] not in recent]
    second=choose(extras,usage,recent,args.project+str(n)+'extra')
    if second: cast_ids.append(second['id']); usage[second['id']]+=1
  recent=[c for t in scenes[-2:] for c in t['cast_ids']]+cast_ids
  sid=f'SC{n:04d}'; envkey=req(variant,'environment',f"{env[e]['setting']}; {env[e]['visual_direction']}; {camera[cam]['shot']}; palette {pal}; narration: {line[:200]}; clean plate, historically validate, separate foreground")
  cast_requests=[]
  for cid in cast_ids:
   key=f'{args.project}-CAST-{cid}'
   config=next(c for c in cast if c['id']==cid)
   cast_requests.append(req(key,'character_art_rig',f"{cid}, role {role if cid==cast_ids[-1] and len(cast_ids)==1 else config['role']}; full body, 8 views, period-correct outfit, stable face; validate casting; rig separate layers and pivots"))
  if not any(norm(role) in norm(c['role']) for c in cast): req(f'{args.project}-ROLE-{hashlib.sha1(role.encode()).hexdigest()[:8]}','new_role',f'{role}; design and validate distinct identity')
  if prop!='none': req(f'{args.project}-PROP-{prop}','prop',f'{prop}; era-specific design, alpha, grip socket and occlusion')
  if e in (15,): req(f'{args.project}-VEHICLE-{e}','vehicle','Period-appropriate vessel, rig hull/sail/water only if required by narration')
  req(f'{args.project}-MOTION-{action}','motion_review',f'{action}; confirm exact narrated action, facing and contact; V6 prototype only; create advanced rig if needed')
  facing=FACING.get(cam,0)
  # prevent repeated visuals even if narration remains in one location
  rec={'scene_id':sid,'batch':(n-1)//20+1,'start_ms':a,'end_ms':b,'duration_ms':b-a,'voice_text':line,'timing_status':timing_status,'context_status':context,'environment_id':e,'environment':env[e]['setting'],'environment_variant':variant,'camera_id':cam,'camera':camera[cam]['shot'],'facing_deg':facing,'palette':pal,'palette_colors':palettes[pal],'role_hint':role,'cast_ids':cast_ids,'locked_main_id':main_id,'expression':emotion,'motion':action,'motion_status':'V6_PROTOTYPE' if action in motion else 'DESIGN_ONLY','prop':prop,'environment_motion':ambient,'asset_requests':[envkey,*cast_requests],'shot_purpose':'new visual beat / cut; validate against actual narration','production_status':'PLANNED_NOT_RENDERED'}
  scenes.append(rec); prior=rec
 # hard structural QA
 issues=[]
 if scenes[0]['start_ms']!=0 or scenes[-1]['end_ms']!=duration: issues.append('coverage')
 for i,x in enumerate(scenes):
  if x['duration_ms']>6000 or x['duration_ms']<=0: issues.append('duration '+x['scene_id'])
  if i and (x['start_ms']!=scenes[i-1]['end_ms'] or x['camera_id']==scenes[i-1]['camera_id'] or x['environment_variant']==scenes[i-1]['environment_variant']): issues.append('adjacent '+x['scene_id'])
  if i and set(x['cast_ids'])-{main_id} and set(x['cast_ids'])-{main_id}==set(scenes[i-1]['cast_ids'])-{main_id}: issues.append('repeated extras '+x['scene_id'])
 if issues: raise ValueError('QC failed: '+', '.join(issues))
 if args.srt:
  actual=' '.join(t['voice_text'] for t in scenes).split(); expected=' '.join(t[2] for t in cues).split()
  if actual!=expected: raise ValueError('SRT text conservation failed')
 warnings=['Shot content, period, role match, props and motion must be reviewed; no asset generated.','Timing inside a subtitle cue is estimated, not word-aligned.']
 if not args.srt: warnings.append('No SRT: approximate timing only; obtain ASR/forced alignment before render.')
 if not args.voice: warnings.append('No voice: duration taken from final SRT cue, not measured audio.')
 if args.srt and norm(script)!=norm(' '.join(t[2] for t in cues)): warnings.append('Script and SRT text differ; SRT used for scene dialogue; reconcile before production.')
 if not args.main_id: warnings.append('No main identity locked; review recurring roles and assign main ID if story follows a person.')
 save(out/'scene_map.json',{'project':args.project,'era':args.era,'region':args.region,'duration_ms':duration,'timing_status':timing_status,'scenes':scenes})
 save(out/'asset_growth_queue.json',list(requests.values()))
 fields=['scene_id','batch','start_ms','end_ms','duration_ms','voice_text','environment','environment_variant','camera','facing_deg','palette','cast_ids','expression','motion','prop','environment_motion','production_status']
 with (out/'SCENE_MAP.tsv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fields,delimiter='\t',extrasaction='ignore');w.writeheader();w.writerows([{**t,'cast_ids':','.join(t['cast_ids'])} for t in scenes])
 (out/'SCENE_TEXT.txt').write_text('\n'.join(f"{i}. {t['voice_text']}" for i,t in enumerate(scenes,1)),encoding='utf-8')
 save(out/'QC_REPORT.json',{'structural_status':'PASS','visual_status':'NOT_TESTED','scenes':len(scenes),'duration_ms':duration,'unique_camera_types':len({t['camera_id'] for t in scenes}),'distinct_cast':len({c for t in scenes for c in t['cast_ids']}),'asset_requests':len(requests),'warnings':warnings})
 if args.commit_plan:
  if not args.history: raise ValueError('--commit-plan requires --history')
  hist['projects'][args.project]={'status':'PLANNING_HISTORY_NOT_ASSET_APPROVAL','scenes':[{k:t[k] for k in ('cast_ids','environment_variant','camera_id')} for t in scenes]}; Path(args.history).parent.mkdir(parents=True,exist_ok=True); save(args.history,hist)
 print(f'PASS: {len(scenes)} scenes, {duration/1000:.3f}s, {len(requests)} draft requests; {timing_status}')
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for k in ('script','project','era','region','output'): p.add_argument('--'+k,required=True)
 for k in ('voice','srt','history','main-id'): p.add_argument('--'+k)
 p.add_argument('--commit-plan',action='store_true'); run(p.parse_args())
