"""Current original-initial prefix and later genuine entry-gate refusal."""
import argparse,hashlib,json,math,struct,zipfile,zlib
from pathlib import Path
from run import ROOT,sha

def main():
 p=argparse.ArgumentParser();p.add_argument('--work-root',type=Path,required=True);p.add_argument('--evidence-repo',type=Path,required=True);a=p.parse_args()
 raw=a.work_root/'priority04-core-evidence';dest=a.evidence_repo/'integration/macro-complete01'
 labels=[f'{kind}-{o}-{number}'for o in ('O0','O2')for kind,number in [('matrix-initial-prefix','095'),('matrix-prefix-cold','096'),('matrix-next-day','097'),('matrix-own-day3','098'),('matrix-current-entry','099')]]
 data={n:json.loads((raw/n/'result.json').read_text())for n in labels}
 initial=json.loads((raw/'original-initialization-003/result.json').read_text());body=(raw/'original-initialization-003/initial-context.bin').read_bytes();fields={x['name']:x for x in initial['schema']}
 values=lambda name:struct.unpack('<'+str(fields[name]['bytes']//8)+'d',body[fields[name]['offset']:fields[name]['offset']+fields[name]['bytes']])
 dz,area,theta,water=[values(k)for k in ('dz','matrix_area','theta','water')]
 source_inventory=math.fsum(dz[i]*area[i]*theta[i]for i in range(112))+math.fsum(water)
 def inventory(path):
  b=path.read_bytes();assert zlib.crc32(b[:-4])==struct.unpack('<I',b[-4:])[0]
  w=struct.unpack('<'+str((len(b)-4)//8)+'q',b[:-4]);real=lambda i:struct.unpack('<d',struct.pack('<q',w[i]))[0]
  n=w[13];start=26+2*n;nd=w[start+2];assert (n,nd,w[3])==(112,5,509201)
  water_start=start+7+nd+4*nd*n
  return math.fsum(dz[i]*area[i]*real(26+n+i)for i in range(n))+math.fsum(real(i)for i in range(water_start,water_start+nd*n))+real(24)+real(len(w)-18+3)
 def rows(text):return [list(map(float,l.split()[1:]))for l in text.splitlines()if l.strip().startswith('ANDELST_BOOTSTRAP_PERIOD ')]
 stats=[]
 for opt in ('O0','O2'):
  first=data[f'matrix-initial-prefix-{opt}-095'];cold=data[f'matrix-prefix-cold-{opt}-096'];nextday=data[f'matrix-next-day-{opt}-097'];refusal=data[f'matrix-own-day3-{opt}-098'];observe=data[f'matrix-current-entry-{opt}-099']
  assert first['complete']and cold['complete']and nextday['complete']and refusal['outcome']=='MODEL_REFUSAL'and not observe['complete']
  assert all(r['returncode']==0 and r['seconds']<20 for d in (first,nextday)for r in d['runs'].values())
  fr=rows(first['runs']['forcing-window-day']['stdout']);nr=rows(nextday['runs']['next-day']['stdout']);rr=rows(refusal['run']['stdout'])
  assert len(fr)==503 and len(nr)==513 and len(rr)==22
  day1=next(r for r in fr if r[0]==1);day2=next(r for r in nr if r[0]==2)
  nextdir=raw/f'matrix-next-day-{opt}-097';end=nextdir/'next-day.bin'
  whole_residual=inventory(end)-source_inventory-day1[3]-nr[-1][3]+day1[4]+nr[-1][4];assert abs(whole_residual)<1e-9
  refused=raw/f'matrix-own-day3-{opt}-098/day-final.bin-refusal-origin.bin'
  refusal_residual=inventory(refused)-source_inventory-day1[3]-day2[3]-rr[-1][3]+day1[4]+day2[4]+rr[-1][4];assert abs(refusal_residual)<1e-9
  assert (nextdir/'next-day.bin').read_bytes()==(raw/f'matrix-own-day3-{opt}-098/day-final.bin-first-accepted.bin').read_bytes()
  for tail in ('-restored-initial.bin','-refusal-origin.bin'):
   assert (raw/f'matrix-current-entry-{opt}-099'/('forcing-window-day-cold-next2-final.bin'+tail)).read_bytes()==refused.read_bytes()
  run=next(iter(observe['runs'].values()));assert 'ANDELST_BOOTSTRAP_REFUSAL ADMITTED' in run['stdout'] and run['seconds']<20
  stats.append(dict(optimization=opt,source_initial_inventory_cm=source_inventory,current_prefix_end_days=2.002,
    independent_whole_period_residual_cm=whole_residual,actual_later_refusal_days=rr[-1][0],independent_initial_to_refusal_residual_cm=refusal_residual,
    end_native_sha256=sha(end),refusal_origin_sha256=sha(refused),native_seconds={**{k:v['seconds']for k,v in first['runs'].items()},
      'own-day1-cold':cold['run']['seconds'],**{k:v['seconds']for k,v in nextday['runs'].items()},'later-refusal':refusal['run']['seconds'],'isolated-refusal-observer':run['seconds']}))
 assert stats[0]['end_native_sha256']==stats[1]['end_native_sha256'] and stats[0]['refusal_origin_sha256']==stats[1]['refusal_origin_sha256']
 files=[]
 for label in labels:
  for f in (raw/label).iterdir():
   if f.is_file():files.append(('raw/'+label+'/'+f.name,f))
  for row in data[label].get('objects',[]):
   snapshot=row.get('compiled_snapshot',row.get('snapshot'))
   if snapshot:files.append(('producer/'+label+'/'+Path(snapshot).name,Path(snapshot)))
 for name in ('andelst.py','andelst_initial_case.f90','andelst_bootstrap_probe.inc','current_prefix_cold.py','current_prefix_next_day.py','current_profile_day.py','package_current_prefix.py'):
  files.append(('source/tests/macro_core/'+name,ROOT/'tests/macro_core'/name))
 archive=dest/'PRIORITY04_CURRENT_PREFIX_EVIDENCE.zip';members=set();manifest=[]
 with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for name,f in files:
   b=f.read_bytes();digest=hashlib.sha256(b).hexdigest();member='bodies/'+digest
   manifest.append(dict(path=name,bytes=len(b),sha256=digest,member=member))
   if member not in members:z.writestr(member,b);members.add(member)
  z.writestr('manifest.json',json.dumps(dict(files=manifest),indent=2))
 with zipfile.ZipFile(archive)as z:
  for row in manifest:
   b=z.read(row['member']);assert len(b)==row['bytes']and hashlib.sha256(b).hexdigest()==row['sha256']
 receipt=dict(outcome='CURRENT_PROFILE_ORIGINAL_INITIAL_PREFIX_OWN_DAY1_DAY2_NATIVE_AND_WHOLE_INVENTORY_PASS_LATER_ENTRY_REFUSAL_O0_O2',
  scope='Actual current509201K(h)profile from original source initial state to2.002and actual accepted continuation to2.044before failure. Prior old509101prefix was not relabeled. Water-only selected profile; heat/fullcalendarharvest/output/independent application remain open.',
  statistics=stats,own_cold_day1_day2_and_O0_O2_native_exact=True,
  later_refusal='Both variants reproduce a genuine ordinary-policy refusal at2.044after22acceptedouter intervals;12solverrefusals/18HeadCalc,0temporal/0mass. Isolated actual own-native replay/IOobserver preserve the full native origin exactly. Correct current K does not remove every original GEM entry-gate failure.',
  interpretation='The stale-Kinterface correction remains independently justified. The controlled old-state success was not promoted to original-initial trajectory robustness. Actual current-prefix evidence now establishes entry-gate stagnation under corrected K; distinguish source-implemented gate from manual water-Darcy law before a separately declared physical variant.',
  archive=dict(path=archive.name,bytes=archive.stat().st_size,sha256=sha(archive),identities=len(manifest),unique_bodies=len(members),all_members_fully_read_and_verified=True),
  next_batch='Define and independently qualify a parameter-free manual Darcy-gradient variant at actual stored-water contact, retaining original GEM variant as control. Separate physical reformulation from numerical Jacobian/acceptance. Test actual current refusal origin before any new prefix; no arbitrary smoothing or day-specific patch.',
  MACRO_CORE_READY=False,MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,canonical_admitted=False,full_goal_achieved=False)
 (dest/'PRIORITY04_CURRENT_PREFIX_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(dict(archive=receipt['archive'],statistics=stats)))
if __name__=='__main__':main()
