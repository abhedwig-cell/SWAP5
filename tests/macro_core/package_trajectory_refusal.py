"""Preserve actual first original trajectory refusal and hydraulic context."""
import argparse,hashlib,json,math,struct,zipfile,zlib
from pathlib import Path
from run import ROOT,sha

def main():
 p=argparse.ArgumentParser();p.add_argument('--work-root',type=Path,required=True);p.add_argument('--evidence-repo',type=Path,required=True);a=p.parse_args()
 raw=a.work_root/'priority04-core-evidence';dest=a.evidence_repo/'integration/macro-complete01'
 labels=[f'{kind}-{o}-{number}' for o in ('O0','O2') for kind,number in [('original-trajectory-control','082'),('original-trajectory','083'),('trajectory-refusal','084'),('entry-observe','085'),('hydraulic-context','086')]]
 data={n:json.loads((raw/n/'result.json').read_text()) for n in labels};statistics=[];groups_by_opt={}
 initial=json.loads((raw/'original-initialization-003/result.json').read_text());b=(raw/'original-initialization-003/initial-context.bin').read_bytes();fields={x['name']:x for x in initial['schema']}
 arrays={k:struct.unpack('<112d',b[fields[k]['offset']:fields[k]['offset']+fields[k]['bytes']])for k in ('dz','matrix_area')}
 def inventory(path):
  b=path.read_bytes();assert zlib.crc32(b[:-4])==struct.unpack('<I',b[-4:])[0]
  w=struct.unpack('<'+str((len(b)-4)//8)+'q',b[:-4]);real=lambda i:struct.unpack('<d',struct.pack('<q',w[i]))[0]
  n=w[13];start=26+2*n;nd=w[start+2];assert (n,nd)==(112,5)
  water=start+7+nd+4*nd*n
  return math.fsum(arrays['dz'][i]*arrays['matrix_area'][i]*real(26+n+i)for i in range(n))+math.fsum(real(i)for i in range(water,water+nd*n))+real(24)+real(len(w)-18+3)
 for opt in ('O0','O2'):
  control=data[f'original-trajectory-control-{opt}-082'];trajectory=data[f'original-trajectory-{opt}-083'];isolated=data[f'trajectory-refusal-{opt}-084'];observe=data[f'entry-observe-{opt}-085'];hydraulic=data[f'hydraulic-context-{opt}-086']
  assert control['complete'] and hydraulic['complete'] and trajectory['outcome']=='MODEL_REFUSAL'
  assert trajectory['observed_completed_outer_intervals']==22
  origin=raw/f'original-trajectory-{opt}-083/trajectory-final.bin-refusal-origin.bin';digest=sha(origin)
  for kind,number,d in [('trajectory-refusal','084',isolated),('entry-observe','085',observe)]:
   assert not d['complete'];run=next(iter(d['runs'].values()));assert run['returncode']!=0 and run['seconds']<20
   assert sha(raw/f'{kind}-{opt}-{number}/forcing-window-day-cold-next2-final.bin-restored-initial.bin')==digest
   assert sha(raw/f'{kind}-{opt}-{number}/forcing-window-day-cold-next2-final.bin-refusal-origin.bin')==digest
   assert 'ANDELST_BOOTSTRAP_REFUSAL ADMITTED' in run['stdout']
  before=raw/f'original-trajectory-control-{opt}-082/next-day-checkpoint.bin';last=trajectory['last_observed_period']
  residual=inventory(origin)-inventory(before)-last[3]+last[4];assert abs(residual)<1e-9
  groups=[];g=None
  for l in next(iter(observe['runs'].values()))['stdout'].splitlines():
   t=l.split()
   if not t:continue
   if t[0]=='ANDELST_ENTRY_STATE':g=dict(state=list(map(float,t[1:])),domains=[]);groups.append(g)
   elif t[0]=='ANDELST_ENTRY_DOMAIN':g['domains'].append(list(map(float,t[1:])))
  groups_by_opt[opt]=groups;dt=min(x['state'][0]for x in groups);pair=[]
  for below in (True,False):
   subset=[x for x in groups if x['state'][0]==dt and (x['state'][1]<x['state'][2]-1e-8)==below]
   v=min(subset,key=lambda x:abs(x['state'][1]-x['state'][2]+1e-8));assert v['state'][7]==0 and v['domains'][3][6]==1
   pair.append(v)
  assert pair[0]['domains'][3][5]>0 and pair[1]['domains'][3][5]==0
  assert pair[0]['domains'][3][1:4]==pair[1]['domains'][3][1:4]
  assert hydraulic['node48']['initial_conductivity_cm_day']==pair[0]['state'][5]
  statistics.append(dict(optimization=opt,trajectory_seconds=trajectory['run']['seconds'],isolated_seconds=next(iter(isolated['runs'].values()))['seconds'],observer_seconds=next(iter(observe['runs'].values()))['seconds'],
    actual_refusal_origin_sha256=digest,accepted_outer_intervals=22,clock_days=last[0],independent_native_period_residual_cm=residual,
    maximum_observed_prefix_residual_cm=trajectory['maximum_observed_prefix_mass_residual_cm'],same_dt_entry_sides=pair,hydraulic_context=hydraulic['node48']))
 assert groups_by_opt['O0']==groups_by_opt['O2'] and statistics[0]['actual_refusal_origin_sha256']==statistics[1]['actual_refusal_origin_sha256']
 files=[]
 for label in labels:
  for f in (raw/label).iterdir():
   if f.is_file():files.append(('raw/'+label+'/'+f.name,f))
  for row in data[label].get('objects',[]):
   if row.get('compiled_snapshot'):files.append(('producer/'+label+'/'+Path(row['compiled_snapshot']).name,Path(row['compiled_snapshot'])))
  if data[label].get('snapshot'):files.append(('producer/'+label+'/hydraulic_context_case.f90',Path(data[label]['snapshot'])))
 for name in ('andelst.py','andelst_initial_case.f90','andelst_bootstrap_probe.inc','crop_mapping.py','selected_trajectory.py','hydraulic_context.py','hydraulic_context_case.f90','package_trajectory_refusal.py'):
  files.append(('source/tests/macro_core/'+name,ROOT/'tests/macro_core'/name))
 files.append(('authority/manual-printed100.png',a.work_root/'priority04-canonical-O2/entry-manual-086/manual-102.png'))
 reference=a.work_root/'macro-complete01-O2/original-worker-reference/build/swap-selected'
 for name in ('headcalc.f90','soilwater.f90','macrorate.f90'):files.append(('authority/selected-original/'+name,reference/name))
 archive=dest/'PRIORITY04_FIRST_TRAJECTORY_REFUSAL_EVIDENCE.zip';members=set();manifest=[]
 with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for name,f in files:
   b=f.read_bytes();digest=hashlib.sha256(b).hexdigest();member='bodies/'+digest
   manifest.append(dict(path=name,bytes=len(b),sha256=digest,member=member))
   if member not in members:z.writestr(member,b);members.add(member)
  z.writestr('manifest.json',json.dumps(dict(files=manifest),indent=2))
 with zipfile.ZipFile(archive) as z:
  for row in manifest:
   b=z.read(row['member']);assert len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256']
 receipt=dict(outcome='ACTUAL_ORIGINAL_FIRST_CROP_TRAJECTORY_REFUSAL_ISOLATED_WITH_EXACT_ROLLBACK_O0_O2',
  requested_end_days=66.002,actual_end_days=statistics[0]['clock_days'],statistics=statistics,
  refusal='Both variants:8solver,0temporal,0massrefusals;12HeadCalc calls. Node48approaches entry-10cm. No wall20scensor. No day65/66/full-period success.',
  entry_finding='Actual domain4Darcy switches from.020492366190884743to0cm/day across source entry gate; selected total falls to sorption.017712788726199604. Same dt/macrowater/head, no stocklimiting, zero dynamic volume. These are nearby live states, not a complete residual root-existence theorem.',
  hydraulic_finding='Configured macro K equals actual initial1.4044529171269386; same actual MvG provider at accepted refusal origin gives2.506315026856362. Original HeadCalc resets conductivity at each new solve and freezes withinSWKIMPL0iterations. Current macro template remains initialized only once: general stale hydraulic interface defect.',
  scientific_disposition='Do not classify explicit original GEM entry conditional as an accidental typo or silently enable smoothing. Manual printed100equations6.32/6.33visually checked and wetDarcy language retained. First restore hydraulic context under existing declared K units and SWKIMPL0origin-freeze policy, then reassess entry-law defect separately.',
  archive=dict(path=archive.name,bytes=archive.stat().st_size,sha256=sha(archive),identities=len(manifest),unique_bodies=len(members),all_members_fully_read_and_verified=True),
  next_batch='Minimal explicit matrix-origin conductivity binding in existing macro runtime; qualify same physical refusal context and actual updated K, complete mass/rollback/native under distinct parameter identity. Keep source entry gate and budgets unchanged.',
  production_physics_changed=False,MACRO_CORE_READY=False,MACRO_HISTORICAL_COMPLETE=False,canonical_admitted=False,full_goal_achieved=False)
 (dest/'PRIORITY04_FIRST_TRAJECTORY_REFUSAL_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n')
 print(json.dumps(dict(archive=receipt['archive'],statistics=[{k:v for k,v in x.items()if k!='same_dt_entry_sides'}for x in statistics])))
if __name__=='__main__':main()
