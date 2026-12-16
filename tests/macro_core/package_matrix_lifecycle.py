"""Preserve actual active-binding refusal/retry and own native continuation."""
import argparse,hashlib,json,math,struct,zipfile,zlib
from pathlib import Path
from run import ROOT,sha

def main():
 p=argparse.ArgumentParser();p.add_argument('--work-root',type=Path,required=True);p.add_argument('--evidence-repo',type=Path,required=True);a=p.parse_args()
 raw=a.work_root/'priority04-core-evidence';dest=a.evidence_repo/'integration/macro-complete01'
 labels=[f'{kind}-{o}-{number}'for o in ('O0','O2')for kind,number in [('matrix-retry','092'),('matrix-lifecycle','094')]]+['matrix-lifecycle-O0-093']
 data={n:json.loads((raw/n/'result.json').read_text())for n in labels}
 assert all(d['complete'] for n,d in data.items()if n!='matrix-lifecycle-O0-093') and not data['matrix-lifecycle-O0-093']['complete']
 initial=json.loads((raw/'original-initialization-003/result.json').read_text());body=(raw/'original-initialization-003/initial-context.bin').read_bytes();fields={x['name']:x for x in initial['schema']}
 arrays={k:struct.unpack('<112d',body[fields[k]['offset']:fields[k]['offset']+fields[k]['bytes']])for k in ('dz','matrix_area')}
 def inventory(path):
  b=path.read_bytes();assert zlib.crc32(b[:-4])==struct.unpack('<I',b[-4:])[0]
  w=struct.unpack('<'+str((len(b)-4)//8)+'q',b[:-4]);real=lambda i:struct.unpack('<d',struct.pack('<q',w[i]))[0]
  n=w[13];start=26+2*n;nd=w[start+2];assert (n,nd,w[3])==(112,5,509201)
  water=start+7+nd+4*nd*n
  return math.fsum(arrays['dz'][i]*arrays['matrix_area'][i]*real(26+n+i)for i in range(n))+math.fsum(real(i)for i in range(water,water+nd*n))+real(24)+real(len(w)-18+3)
 stats=[]
 for opt in ('O0','O2'):
  retry=raw/f'matrix-retry-{opt}-092';life=raw/f'matrix-lifecycle-{opt}-094';rd=data[retry.name];ld=data[life.name]
  prefix='forcing-window-day-cold-next2-final.bin'
  assert (retry/(prefix+'-before.bin')).read_bytes()==(retry/(prefix+'-after.bin')).read_bytes()
  assert (retry/(prefix+'-retry.bin')).read_bytes()==(retry/(prefix+'-direct-small.bin')).read_bytes()
  rs=next(iter(rd['runs'].values()));assert 'ANDELST_MATRIX_REFUSAL            1           1' in rs['stdout']
  lines=rs['stdout'].splitlines();mass=next(list(map(float,l.split()[1:]))for l in lines if l.strip().startswith('ANDELST_MATRIX_RETRY_MASS '))
  rres=inventory(retry/(prefix+'-retry.bin'))-inventory(retry/(prefix+'-before.bin'))-mass[0]+mass[1];assert abs(rres)<=1e-9
  assert (life/'hot.bin').read_bytes()==(life/'cold.bin').read_bytes()
  assert (life/'hot.bin-first-accepted.bin').read_bytes()==(life/'cold.bin-restored-initial.bin').read_bytes()
  first=struct.unpack_from('<d',(life/'hot.bin-first-accepted.bin').read_bytes(),88)[0]
  assert first==ld['start_days']+.002 and ld['end_days']==first+.002
  hot=ld['runs']['hot'];rows=[list(map(float,l.split()[1:]))for l in hot['stdout'].splitlines()if l.strip().startswith('ANDELST_BOOTSTRAP_PERIOD ')]
  assert len(rows)==2
  last=rows[-1];res=inventory(life/'hot.bin')-inventory(life/'hot.bin-restored-initial.bin')-last[3]+last[4];assert abs(res)<=1e-9
  stats.append(dict(optimization=opt,retry_inventory_residual_cm=rres,hot_prefix_inventory_residual_cm=res,first_exact_DTMAX_endpoint_days=first,
    final_days=ld['end_days'],native_sha256=sha(life/'hot.bin'),native_seconds={**{k:v['seconds']for k,v in rd['runs'].items()},**{k:v['seconds']for k,v in ld['runs'].items()}}))
 assert stats[0]['native_sha256']==stats[1]['native_sha256']
 negative=data['matrix-lifecycle-O0-093']['runs']['hot'];assert negative['returncode']!=0 and '4.4408920985006262E-016' in negative['stdout']
 assert all(t<20 for s in stats for t in s['native_seconds'].values())
 files=[]
 for label in labels:
  for f in (raw/label).iterdir():
   if f.is_file():files.append(('raw/'+label+'/'+f.name,f))
  for row in data[label].get('objects',[]):
   snapshot=row.get('compiled_snapshot',row.get('snapshot'))
   if snapshot:files.append(('producer/'+label+'/'+Path(snapshot).name,Path(snapshot)))
 for name in ('andelst.py','andelst_initial_case.f90','andelst_bootstrap_probe.inc','matrix_lifecycle.py','package_matrix_lifecycle.py'):
  files.append(('source/tests/macro_core/'+name,ROOT/'tests/macro_core'/name))
 archive=dest/'PRIORITY04_MATRIX_LIFECYCLE_EVIDENCE.zip';members=set();manifest=[]
 with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for name,f in files:
   b=f.read_bytes();digest=hashlib.sha256(b).hexdigest();member='bodies/'+digest
   manifest.append(dict(path=name,bytes=len(b),sha256=digest,member=member))
   if member not in members:z.writestr(member,b);members.add(member)
  z.writestr('manifest.json',json.dumps(dict(files=manifest),indent=2))
 with zipfile.ZipFile(archive)as z:
  for row in manifest:
   b=z.read(row['member']);assert len(b)==row['bytes']and hashlib.sha256(b).hexdigest()==row['sha256']
 receipt=dict(outcome='MATRIX_ORIGIN_ACTIVE_REFUSAL_ROLLBACK_DIRECT_SMALL_RETRY_AND_OWN_NATIVE_PASS_O0_O2',statistics=stats,
  scope='Same actual old physical origin, explicit509201K(h)configuration transition; active negative-control refusal plus ordinary smaller retry, two current-profile DTMAXsteps and own cold secondstep. Not a current-profile trajectory from original initial state.',
  negative_control='Actual one-iteration/no-retry Newton refusal with active K binding,1HeadCalc/1solverrejection eachvariant. Fullnativebefore/after exact. Restore original30iterations/4retries; same used backend smaller retry exact to independent fresh-backend direct smaller trial. This is not a natural refusal claim under the ordinary policy.',
  native='Existing production bootstrap hot and own current509201cold continuation exact including revision, clocks and all physical/process history. Both endpointfiles exact acrossO0/O2.',
  roundoff_controls='Initial093test defined end as start+.004, leaving oneULPafter two actualDTMAXsteps and correctly refusing an attempted4.44e-16daytail. Retained as driver negative, not model nonconvergence.094defines exactly two successive DTMAXadditions, changes no production clock/dtmin/acceptance guard.',
  earlier_endpoint_scope='087first-step CLI scalar was unquoted in PowerShell and ended about5e-15dayearlier than intended. Rawidentity/inputs retained.094first accepted checkpoint uses the actual original start+.002binary endpoint, without PowerShell scalar conversion; the exact-original-endpoint positive comparison is established here.',
  archive=dict(path=archive.name,bytes=archive.stat().st_size,sha256=sha(archive),identities=len(manifest),unique_bodies=len(members),all_members_fully_read_and_verified=True),
  next_batch='Start one current509201profile prefix from the original initial state with literal original inputs, authentic rain/calendar IDs and O0/O2within20sperroute. Retain the first actual refusal/censor. Fullperiod/day65/66, independent application and calendar harvest/output/thermal scope remain open.',
  MACRO_CORE_READY=False,MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,canonical_admitted=False,full_goal_achieved=False)
 (dest/'PRIORITY04_MATRIX_LIFECYCLE_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(dict(archive=receipt['archive'],statistics=stats)))
if __name__=='__main__':main()
