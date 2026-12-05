"""Seal surface restoration, current-pond same-state and original-initial prefix."""
import argparse,hashlib,json,math,struct,zipfile,zlib
from pathlib import Path
from run import ROOT,sha

def main():
 p=argparse.ArgumentParser();p.add_argument('--work-root',type=Path,required=True);p.add_argument('--evidence-repo',type=Path,required=True);a=p.parse_args();raw=a.work_root/'priority04-core-evidence';dest=a.evidence_repo/'integration/macro-complete01'
 phases=[('surface-connected',129),('surface-mass',130),('surface-current-pond',131),('surface-current-pond-fd',132),('surface-retry',133),('surface-life',134),('surface-next-day',135),('surface-default-build',136),('surface-default',137),('surface-initial-prefix',138),('surface-prefix-cold',139),('surface-next-day',140),('surface-own-day3',141),('surface-own-cold3',142)]
 labels=[f'{kind}-{v}-{n}'for v in('O0','O2')for kind,n in phases];data={n:json.loads((raw/n/'result.json').read_text())for n in labels}
 init=json.loads((raw/'original-initialization-003/result.json').read_text());b=(raw/'original-initialization-003/initial-context.bin').read_bytes();fields={x['name']:x for x in init['schema']}
 ar={k:struct.unpack('<112d',b[fields[k]['offset']:fields[k]['offset']+fields[k]['bytes']])for k in('dz','matrix_area','theta')};iw=fields['water']
 initial=math.fsum(t*d*f for t,d,f in zip(ar['theta'],ar['dz'],ar['matrix_area']))+math.fsum(struct.unpack('<'+str(iw['bytes']//8)+'d',b[iw['offset']:iw['offset']+iw['bytes']]))
 def inventory(f):
  b=f.read_bytes();assert zlib.crc32(b[:-4])==struct.unpack('<I',b[-4:])[0];w=struct.unpack('<'+str((len(b)-4)//8)+'q',b[:-4]);real=lambda i:struct.unpack('<d',struct.pack('<q',w[i]))[0]
  n=w[13];start=26+2*n;nd=w[start+2];assert(n,nd)==(112,5);water=start+7+nd+4*nd*n
  return math.fsum(ar['dz'][i]*ar['matrix_area'][i]*real(26+n+i)for i in range(n))+math.fsum(real(i)for i in range(water,water+nd*n))+real(24)+real(len(w)-18+3)
 def rows(text):return[list(map(float,l.split()[1:]))for l in text.splitlines()if l.strip().startswith('ANDELST_BOOTSTRAP_PERIOD ')]
 def text(d):return next(iter(d['runs'].values()))['stdout']
 stats=[];prefix='forcing-window-day-cold-next2-final.bin'
 for v in('O0','O2'):
  for k,n in phases:assert data[f'{k}-{v}-{n}']['complete']==(n not in(129,130))
  oldmass=[l.split()for l in text(data[f'surface-mass-{v}-130']).splitlines()if l.strip().startswith('ANDELST_TRANSACTION_MASS ')];assert len(oldmass)==5 and all(int(x[8])==0 and int(x[9])==0 for x in oldmass)
  for n,k in[(129,'surface-connected'),(130,'surface-mass')]:
   p=raw/f'{k}-{v}-{n}';assert(p/(prefix+'-refusal-origin.bin')).read_bytes()==(p/(prefix+'-restored-initial.bin')).read_bytes()
  context=raw/f'surface-current-pond-{v}-131';cd=data[context.name];assert cd['explicit_parameter_identity_transition']==dict(old=509301,new=509401,all_other_native_words_exact=True)
  cr=rows(text(cd))[-1];cres=inventory(context/prefix)-inventory(context/'next-day-checkpoint.bin')-cr[3]+cr[4];assert abs(cres)<1e-9
  fd=raw/f'surface-current-pond-fd-{v}-132';fdtext=text(data[fd.name]);fr=[l.split()for l in fdtext.splitlines()if l.strip().startswith('ANDELST_PERCHED_FD ')];assert len(fr)==6;err=max(float(x[5])for x in fr);assert err<1e-10
  assert(fd/prefix).read_bytes()==(context/prefix).read_bytes();mr=[l.split()for l in fdtext.splitlines()if l.strip().startswith('ANDELST_TRANSACTION_MASS ')];assert len(mr)==1 and max(abs(float(mr[0][5])),abs(float(mr[0][6])))<6.25e-11
  retry=raw/f'surface-retry-{v}-133';assert(retry/'final.bin-before.bin').read_bytes()==(retry/'final.bin-after.bin').read_bytes();assert(retry/'final.bin-retry.bin').read_bytes()==(retry/'final.bin-direct-small.bin').read_bytes()
  life=raw/f'surface-life-{v}-134';assert(life/'hot.bin').read_bytes()==(life/'cold.bin').read_bytes();lr=rows(data[life.name]['runs']['hot']['stdout'])[-1];lres=inventory(life/'hot.bin')-inventory(life/'hot.bin-restored-initial.bin')-lr[3]+lr[4];assert abs(lres)<1e-9
  standard=raw/f'surface-default-{v}-137';old=raw/f'partial-default-{v}-124';od=json.loads((old/'result.json').read_text());assert len(data[standard.name]['runs'])==19
  for f in od['files']:assert(standard/f).read_bytes()==(old/f).read_bytes()
  first=data[f'surface-initial-prefix-{v}-138'];second=data[f'surface-next-day-{v}-140'];third=data[f'surface-own-day3-{v}-141']
  r1=next(x for run in first['runs'].values()for x in rows(run['stdout'])if x[0]==1);r2=next(x for run in second['runs'].values()for x in rows(run['stdout'])if x[0]==2);r3=rows(third['run']['stdout'])[-1];assert r3[0]==3.002
  final=raw/f'surface-own-day3-{v}-141/day-final.bin';whole=inventory(final)-initial-r1[3]-r2[3]-r3[3]+r1[4]+r2[4]+r3[4];assert abs(whole)<1e-9
  cold=raw/f'surface-own-cold3-{v}-142';assert(cold/'cold.bin').read_bytes()==final.read_bytes()
  stats.append(dict(optimization=v,original_defective_transfer_full_residual_cm=float(oldmass[0][5]),original_defective_transfer_half_residual_cm=float(oldmass[0][6]),corrected_full_residual_cm=float(mr[0][5]),corrected_half_residual_cm=float(mr[0][6]),allocated_transaction_budget_cm=6.25e-11,current_pond_full_macro_column_FD_error=err,actual_context_inventory_residual_cm=cres,own_two_step_inventory_residual_cm=lres,whole_original_initial_to_day3_002_inventory_residual_cm=whole,context_native_sha256=sha(context/prefix),own_initial_prefix_day3_002_sha256=sha(final),hot_cold_context_sha256=sha(life/'hot.bin'),maximum_native_seconds=max([x['seconds']for k,num in phases for x in(data[f'{k}-{v}-{num}'].get('runs',{}).values())if'seconds'in x]+[data[f'{k}-{v}-{num}']['run']['seconds']for k,num in phases if'run'in data[f'{k}-{v}-{num}']])))
 for key in('context_native_sha256','own_initial_prefix_day3_002_sha256','hot_cold_context_sha256'):assert stats[0][key]==stats[1][key]
 files=[]
 for label,d in data.items():
  files += [('raw/'+label+'/'+f.name,f)for f in(raw/label).iterdir()if f.is_file()]
  for row in d.get('objects',[]):
   snap=row.get('compiled_snapshot')
   if snap:
    f=Path(snap);assert sha(f)==row['source_sha256'];files.append(('producer/'+label+'/'+f.name,f))
 for n in ('tests/macro_core/andelst.py','tests/macro_core/andelst_initial_case.f90','tests/macro_core/matrix_lifecycle.py','tests/macro_core/perched_retry.py','tests/macro_core/current_profile_cold.py','tests/macro_core/current_prefix_cold.py','tests/macro_core/current_prefix_next_day.py','tests/macro_core/current_profile_day.py','tests/macro_core/package_surface_connection.py','src/process/macropore/mod_ppa_wu05a6_rate_bundle.f90','src/runtime/mod_macropore_standard_rate_adapter.f90','src/runtime/mod_ppa_wu05a16_inner_macropore_provider.f90','src/solver/mod_soil_water_solver_contract.f90','src/legacy/b1_10_port/headcalc.f90','integration/macro-core-priority04/SURFACE_CONNECTION_CONTRACT.md'):
  files.append(('sealing-source-not-retroactive-producer/'+n,ROOT/n))
 archive=dest/'PRIORITY04_SURFACE_CONNECTION_EVIDENCE.zip';manifest=[];members=set()
 with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for name,f in files:
   b=f.read_bytes();digest=hashlib.sha256(b).hexdigest();member='bodies/'+digest;manifest.append(dict(path=name,bytes=len(b),sha256=digest,member=member))
   if member not in members:z.writestr(member,b);members.add(member)
  z.writestr('manifest.json',json.dumps(dict(files=manifest),indent=2))
 with zipfile.ZipFile(archive)as z:
  for row in manifest:
   b=z.read(row['member']);assert len(b)==row['bytes']and hashlib.sha256(b).hexdigest()==row['sha256']
 receipt=dict(outcome='SURFACE_CONNECTION_CURRENT_POND_CONTEXT_LIFECYCLE_AND_OWN_ORIGINAL_INITIAL_THREE_DAY_PREFIX_PASS_O0_O2',scope='Explicit509401corrected physical model, source/GEM and509301defaults retained. Original input from time0to3.002with own day1/2/3cold continuations, plus controlled509301transfer at prior2.652refusal. Not day65/66, full historical period, thermal application, independent application or canonical admission.',statistics=stats,same_state='129single-condition surface fix exposed stale accepted pond in inner evaluation versus current pond in final macro candidate.130records five correctly rejected complete mass inventories.131publishes current dynamic-top pond through optional worker-local provider callback, reset at every atomic origin. Current pond and fixed-K head chain feed both inner rate and final macro candidate. No ledger compensation or accepted-state field added.',controls='132full macro column along current pond/constitutive tangent matches two-scaleFD and uninstrumented native exactly.133actual1iterationnegative-control rollback and used-backend retry versus fresh direct exact.134own hot/cold exact.181unit default coherent closure and19routes perO0/O2all prior native bytes exact. Original-initial138/139/140/141/142prefix and own cold endpoints O0/O2exact.',archive=dict(path=archive.name,bytes=archive.stat().st_size,sha256=sha(archive),identities=len(manifest),unique_bodies=len(members),all_members_fully_read_and_verified=True),next_batch='Continue this one declared509401original application from its actual own day3checkpoint toward original days65/66, with fixed immutable policy and hard20sperroute. Capture each own daily checkpoint and cumulative inventories, stop at the first natural refusal/censor; no solver parameter campaign. Keep separate representative application and canonical admission gates open.',MACRO_CORE_READY=False,MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,canonical_admitted=False,full_goal_achieved=False)
 (dest/'PRIORITY04_SURFACE_CONNECTION_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt['archive']));print(json.dumps(stats))
if __name__=='__main__':main()
