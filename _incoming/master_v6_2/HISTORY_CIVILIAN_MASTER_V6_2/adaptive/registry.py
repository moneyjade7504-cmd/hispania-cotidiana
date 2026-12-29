#!/usr/bin/env python3
"""Register a reviewed asset explicitly. Does not generate or inspect image quality."""
import argparse,hashlib,json,os
from pathlib import Path

def main():
 p=argparse.ArgumentParser(description=__doc__); p.add_argument('--queue',required=True);p.add_argument('--request-id',required=True);p.add_argument('--asset',required=True,action='append');p.add_argument('--registry',required=True);p.add_argument('--reviewer',required=True);p.add_argument('--qc-note',required=True);p.add_argument('--approve',action='store_true',required=True);a=p.parse_args()
 req=next((r for r in json.loads(Path(a.queue).read_text(encoding='utf-8')) if r['id']==a.request_id),None)
 if not req: p.error('Request ID not found')
 if not a.reviewer.strip() or not a.qc_note.strip(): p.error('Reviewer and QC note required')
 reg=Path(a.registry).resolve(); reg.parent.mkdir(parents=True,exist_ok=True)
 assets=[]
 for x in a.asset:
  f=Path(x).resolve()
  if not f.is_file() or not f.stat().st_size: p.error('Missing or empty asset: '+x)
  assets.append({'path':os.path.relpath(f,reg.parent),'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'bytes':f.stat().st_size})
 data=json.loads(reg.read_text(encoding='utf-8')) if reg.exists() else {'schema_version':1,'entries':[]}
 version=1+max([r['version'] for r in data['entries'] if r['id']==req['id']]+[0]); data['entries'].append({**req,'version':version,'status':'REVIEWER_APPROVED','reviewer':a.reviewer,'qc_note':a.qc_note,'files':assets,'review_scope':'Human/agent attestation; registry only verifies nonempty file and SHA256, not visual fidelity or rig quality.'})
 temp=reg.with_suffix('.tmp');temp.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8');temp.replace(reg);print(f'Registered {req["id"]} v{version}')
if __name__=='__main__': main()
