"""Preserve the minimal matrix-origin K binding and its bounded qualification."""
import argparse,hashlib,json,math,struct,zipfile,zlib
from pathlib import Path
from run import ROOT,sha

def main():
 p=argparse.ArgumentParser();p.add_argument('--work-root',type=Path,required=True);p.add_argument('--evidence-repo',type=Path,required=True);a=p.parse_args()
 raw=a.work_root/'priority04-core-evidence';dest=a.evidence_repo/'integration/macro-complete01'
 labels=[f'{kind}-{o}-{number}'for o in ('O0','O2')for kind,number in [('matrix-origin','087'),('matrix-origin-observe','088'),('matrix-default-build','089'),('matrix-default','090')]]+['matrix-origin-postcheck-091']
 data={n:json.loads((raw/n/'result.json').read_text())for n in labels};assert data['matrix-origin-postcheck-091']['complete']
 initial=json.loads((raw/'original-initialization-003/result.json').read_text());body=(raw/'original-initialization-003/initial-context.bin').read_bytes();fields={x['name']:x for x in initial['schema']}
 arrays={k:struct.unpack('<112d',body[fields[k]['offset']:fields[k]['offset']+fields[k]['bytes']])for k in ('dz','matrix_area')}
 def inventory(path):
  b=path.read_bytes();assert zlib.crc32(b[:-4])==struct.unpack('<I',b[-4:])[0]
  w=struct.unpack('<'+str((len(b)-4)//8)+'q',b[:-4]);real=lambda i:struct.unpack('<d',struct.pack('<q',w[i]))[0]
  n=w[13];start=26+2*n;nd=w[start+2];assert (n,nd)==(112,5)
  water=start+7+nd+4*nd*n
  return math.fsum(arrays['dz'][i]*arrays['matrix_area'][i]*real(26+n+i)for i in range(n))+math.fsum(real(i)for i in range(water,water+nd*n))+real(24)+real(len(w)-18+3)
 stats=[]
 for opt in ('O0','O2'):
  directory=raw/f'matrix-origin-{opt}-087';d=data[directory.name];run=next(iter(d['runs'].values()));assert run['returncode']==0 and run['seconds']<20
  s=next(l.split()for l in run['stdout'].splitlines()if l.strip().startswith('ANDELST_BOOTSTRAP_PERIOD '));values=list(map(float,s[1:]))
  v0=inventory(directory/'next-day-checkpoint.bin');v1=inventory(directory/'forcing-window-day-cold-next2-final.bin')
  residual=v1-v0-values[3]+values[4];assert abs(residual)<1e-9
  stats.append(dict(optimization=opt,native_seconds=run['seconds'],start_days=d['isolated_continuation_origin']['clock_days'],end_days=values[0],
    independent_inventory_residual_cm=residual,start_inventory_cm=v0,end_inventory_cm=v1,total_input_cm=values[3],total_output_cm=values[4],
    native_sha256=sha(directory/'forcing-window-day-cold-next2-final.bin')))
 assert stats[0]['native_sha256']==stats[1]['native_sha256']
 files=[]
 for label in labels:
  for f in (raw/label).iterdir():
   if f.is_file():files.append(('raw/'+label+'/'+f.name,f))
  for row in data[label].get('objects',[]):
   snapshot=row.get('compiled_snapshot',row.get('snapshot'))
   if snapshot:files.append(('producer/'+label+'/'+Path(snapshot).name,Path(snapshot)))
 sources=['src/process/macropore/mod_ppa_wu05a6_rate_bundle.f90','src/runtime/mod_macropore_single_column_runtime.f90',
  'integration/macro-core-priority04/MATRIX_ORIGIN_CONDUCTIVITY_CONTRACT.md']
 sources+=['tests/macro_core/'+n for n in ('andelst.py','andelst_initial_case.f90','andelst_bootstrap_probe.inc','incremental_core.py','postcheck_matrix_origin.py','package_matrix_origin.py')]
 for n in sources:files.append(('source/'+n,ROOT/n))
 archive=dest/'PRIORITY04_MATRIX_ORIGIN_EVIDENCE.zip';members=set();manifest=[]
 with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for name,f in files:
   b=f.read_bytes();digest=hashlib.sha256(b).hexdigest();member='bodies/'+digest
   manifest.append(dict(path=name,bytes=len(b),sha256=digest,member=member))
   if member not in members:z.writestr(member,b);members.add(member)
  z.writestr('manifest.json',json.dumps(dict(files=manifest),indent=2))
 with zipfile.ZipFile(archive)as z:
  for row in manifest:
   b=z.read(row['member']);assert len(b)==row['bytes']and hashlib.sha256(b).hexdigest()==row['sha256']
 receipt=dict(outcome='MATRIX_ORIGIN_CONDUCTIVITY_BINDING_SAME_PHYSICAL_STEP_CONVERGENCE_AND_STANDARD_PRESERVATION_PASS_O0_O2',
  scope='Controlled configuration transfer of actual old physical refusal origin to new509201matrixK(h)profile. Not a current-profile prefix from initial time or full-period/own-cold qualification.',
  implementation='Explicit matrix_origin_conductivity flag in existing rate bundle; existing runtime demands K once at each atomic accepted origin and updates only local template. SWKIMPL0only. DefaultconstantKprofile retained; sourceentrygate/rate/storage/history/Jacobian/budgets unchanged.',
  statistics=stats,live_context=data['matrix-origin-postcheck-091']['records'],standard_preservation='O0/O2each19routes,181unit complete coherent build. All previous standard/macro-off native artifacts byte-exact.',
  precheck='Original087raw receipts remain completefalse because an obsolete postcheck compared different declared parameter IDs. Actual native runs returned0. Separate091postcheck verifies old509101to509201changes onlyword3andCRC;088observer fully completes and endpoint bytes equal087. No altered raw receipts or replay solely to repair that observer.',
  archive=dict(path=archive.name,bytes=archive.stat().st_size,sha256=sha(archive),identities=len(manifest),unique_bodies=len(members),all_members_fully_read_and_verified=True),
  next_batch='Qualify genuine refusal/rollback/direct smaller retry and short own current509201native restart, then one short own trajectory. Original initial-prefix/fullperiod/day65/66and independent application remain open.',
  MACRO_CORE_READY=False,MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,canonical_admitted=False,full_goal_achieved=False)
 (dest/'PRIORITY04_MATRIX_ORIGIN_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(dict(archive=receipt['archive'],statistics=stats)))
if __name__=='__main__':main()
