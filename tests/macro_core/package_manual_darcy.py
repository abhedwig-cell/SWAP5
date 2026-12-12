"""Preserve the separately declared manual-gradient model and controls."""
import argparse,hashlib,json,math,struct,zipfile,zlib
from pathlib import Path
from run import ROOT,sha

def main():
 p=argparse.ArgumentParser();p.add_argument('--work-root',type=Path,required=True);p.add_argument('--evidence-repo',type=Path,required=True);a=p.parse_args()
 raw=a.work_root/'priority04-core-evidence';dest=a.evidence_repo/'integration/macro-complete01'
 labels=[f'{kind}-{o}-{number}'for o in ('O0','O2')for kind,number in [('manual-darcy','100'),('manual-context','101'),('manual-default-build','102'),('manual-default','103'),('manual-retry','104'),('manual-lifecycle','105')]]
 data={n:json.loads((raw/n/'result.json').read_text())for n in labels};assert all(d['complete']for d in data.values())
 initial=json.loads((raw/'original-initialization-003/result.json').read_text());body=(raw/'original-initialization-003/initial-context.bin').read_bytes();fields={x['name']:x for x in initial['schema']}
 arrays={k:struct.unpack('<112d',body[fields[k]['offset']:fields[k]['offset']+fields[k]['bytes']])for k in ('dz','matrix_area')}
 def words(path):
  b=path.read_bytes();assert zlib.crc32(b[:-4])==struct.unpack('<I',b[-4:])[0]
  return struct.unpack('<'+str((len(b)-4)//8)+'q',b[:-4])
 def inventory(path):
  w=words(path);real=lambda i:struct.unpack('<d',struct.pack('<q',w[i]))[0]
  n=w[13];start=26+2*n;nd=w[start+2];assert (n,nd)==(112,5)
  first=start+7+nd+4*nd*n
  return math.fsum(arrays['dz'][i]*arrays['matrix_area'][i]*real(26+n+i)for i in range(n))+math.fsum(real(i)for i in range(first,first+nd*n))+real(24)+real(len(w)-18+3)
 stats=[]
 for opt in ('O0','O2'):
  context=raw/f'manual-context-{opt}-101';d=data[context.name];run=next(iter(d['runs'].values()));assert run['returncode']==0 and run['seconds']<20
  assert d['explicit_parameter_identity_transition']==dict(old=509201,new=509301,all_other_native_words_exact=True)
  prefix='forcing-window-day-cold-next2-final.bin';before=words(context/'next-day-checkpoint.bin');after=words(context/(prefix+'-restored-initial.bin'))
  assert [i for i,(l,r)in enumerate(zip(before,after))if l!=r]==[3]
  row=next(list(map(float,l.split()[1:]))for l in run['stdout'].splitlines()if l.strip().startswith('ANDELST_BOOTSTRAP_PERIOD '))
  res=inventory(context/prefix)-inventory(context/'next-day-checkpoint.bin')-row[3]+row[4];assert abs(res)<1e-9
  default=data[f'manual-default-{opt}-103'];base=json.loads((raw/f'matrix-default-{opt}-090/result.json').read_text());assert len(default['runs'])==19
  for name in base['files']:assert (raw/f'matrix-default-{opt}-090'/name).read_bytes()==(raw/f'manual-default-{opt}-103'/name).read_bytes(),name
  retry=raw/f'manual-retry-{opt}-104';rd=data[retry.name];assert (retry/(prefix+'-before.bin')).read_bytes()==(retry/(prefix+'-after.bin')).read_bytes()
  assert (retry/(prefix+'-retry.bin')).read_bytes()==(retry/(prefix+'-direct-small.bin')).read_bytes()
  assert 'ANDELST_MATRIX_REFUSAL            1           1' in next(iter(rd['runs'].values()))['stdout']
  life=raw/f'manual-lifecycle-{opt}-105';ld=data[life.name]
  assert (life/'hot.bin').read_bytes()==(life/'cold.bin').read_bytes() and (life/'hot.bin-first-accepted.bin').read_bytes()==(life/'cold.bin-restored-initial.bin').read_bytes()
  lr=[list(map(float,l.split()[1:]))for l in ld['runs']['hot']['stdout'].splitlines()if l.strip().startswith('ANDELST_BOOTSTRAP_PERIOD ')];assert len(lr)==2
  lres=inventory(life/'hot.bin')-inventory(life/'hot.bin-restored-initial.bin')-lr[-1][3]+lr[-1][4];assert abs(lres)<1e-9
  stats.append(dict(optimization=opt,point_local_FD_maximum_error=struct.unpack('<d',(raw/f'manual-darcy-{opt}-100/point-rows.bin').read_bytes()[-8:])[0],
    actual_step_inventory_residual_cm=res,own_two_step_inventory_residual_cm=lres,actual_step_native_sha256=sha(context/prefix),own_hot_cold_native_sha256=sha(life/'hot.bin'),
    native_seconds={'context':run['seconds'],**{k:v['seconds']for k,v in rd['runs'].items()},**{k:v['seconds']for k,v in ld['runs'].items()}}))
 assert stats[0]['actual_step_native_sha256']==stats[1]['actual_step_native_sha256'] and stats[0]['own_hot_cold_native_sha256']==stats[1]['own_hot_cold_native_sha256']
 assert (raw/'manual-darcy-O0-100/point-rows.bin').read_bytes()==(raw/'manual-darcy-O2-100/point-rows.bin').read_bytes()
 assert all(t<20 for s in stats for t in s['native_seconds'].values())
 files=[]
 for label in labels:
  for f in (raw/label).iterdir():
   if f.is_file():files.append(('raw/'+label+'/'+f.name,f))
  for row in data[label].get('objects',[])+data[label].get('compile',[]):
   snapshot=row.get('compiled_snapshot',row.get('snapshot'))
   if snapshot:files.append(('producer/'+label+'/'+Path(snapshot).name,Path(snapshot)))
 sources=['src/process/macropore/mod_ppa_wu05a6_unsat_absorption_rate.f90','src/process/macropore/mod_ppa_wu05a15_exchange_derivative.f90','integration/macro-core-priority04/MANUAL_DARCY_VARIANT_CONTRACT.md']
 sources+=['tests/macro_core/'+n for n in ('andelst.py','andelst_initial_case.f90','manual_darcy.py','manual_darcy_case.f90','matrix_lifecycle.py','package_manual_darcy.py')]
 for n in sources:files.append(('source/'+n,ROOT/n))
 archive=dest/'PRIORITY04_MANUAL_DARCY_EVIDENCE.zip';members=set();manifest=[]
 with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for name,f in files:
   b=f.read_bytes();digest=hashlib.sha256(b).hexdigest();member='bodies/'+digest
   manifest.append(dict(path=name,bytes=len(b),sha256=digest,member=member))
   if member not in members:z.writestr(member,b);members.add(member)
  z.writestr('manifest.json',json.dumps(dict(files=manifest),indent=2))
 with zipfile.ZipFile(archive)as z:
  for row in manifest:
   b=z.read(row['member']);assert len(b)==row['bytes']and hashlib.sha256(b).hexdigest()==row['sha256']
 receipt=dict(outcome='SEPARATE_MANUAL_DARCY_VARIANT_COMPONENT_ACTUAL_CONTEXT_ROLLBACK_OWN_NATIVE_PASS_O0_O2',
  scope='Separately declared509301water model at actual current509201own refusal origin. Explicit model transition, not original-source/GEM equivalence or a509301prefix from time0.',
  statistics=stats,physics='Original source entry gate retained by default. Explicit entry_head_gatefalse uses existing Darcy positive gradient without arbitrary smoothing; max sorption/Darcy, empirical mobility, geometry/contact mask, common stock limiter and water ledgers retained.',
  derivative='Local manual Darcy tangent includes SorpFac(theta) derivative under held originKand fixed projector; two-epsilonFDpasses at7manufactured fixed-contact states. No global complete-stock-projector Jacobian claim.',
  controls='O0/O2each19existing standard/nonmacro routes and all previous native bytes unchanged. Same actual field step converges; fullnative model transition differs only parameterword3andCRC. Genuine1iterationnegative-control refusal restores exact owner; ordinary smaller used-backend retry equals fresh direct. Two hotsteps and own current509301cold secondstep exact.',
  archive=dict(path=archive.name,bytes=archive.stat().st_size,sha256=sha(archive),identities=len(manifest),unique_bodies=len(members),all_members_fully_read_and_verified=True),
  next_batch='One509301prefix from actual original initial state, original forcing/budgets and own daily native, O0/O2eachroute20s. Retain the first actual refusal/censor; no reuse of prior509201prefix as this physical model.',
  MACRO_CORE_READY=False,MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,canonical_admitted=False,full_goal_achieved=False)
 (dest/'PRIORITY04_MANUAL_DARCY_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(dict(archive=receipt['archive'],statistics=stats)))
if __name__=='__main__':main()
