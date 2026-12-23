"""Seal the partial-top Jacobian qualification and first subsequent real refusal."""
import argparse,hashlib,json,math,struct,zipfile,zlib
from pathlib import Path
from run import ROOT,sha

def main():
 p=argparse.ArgumentParser();p.add_argument('--work-root',type=Path,required=True);p.add_argument('--evidence-repo',type=Path,required=True);a=p.parse_args()
 raw=a.work_root/'priority04-core-evidence';dest=a.evidence_repo/'integration/macro-complete01'
 phases=[('partial-perched',117),('partial-perched-fd',118),('partial-perched-fd',119),('partial-perched-retry',120),('partial-perched-life',121),('partial-perched-day3',122),('partial-default-build',123),('partial-default',124),('partial-next-refusal',125)]
 labels=[f'{kind}-{v}-{n}'for v in ('O0','O2')for kind,n in phases];data={n:json.loads((raw/n/'result.json').read_text())for n in labels}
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
  for k,n in phases:assert data[f'{k}-{v}-{n}']['complete']==(n not in(118,122,125))
  fd=data[f'partial-perched-fd-{v}-119'];fr=[l.split()for l in text(fd).splitlines()if l.strip().startswith('ANDELST_PERCHED_FD ')];assert len(fr)==24
  fine=max(float(l[5])for l in fr if float(l[2])==.0001);coarse=max(float(l[5])for l in fr if float(l[2])==.001);assert fine<1e-8 and coarse<1e-6 and fine<coarse/50
  assert(raw/f'partial-perched-fd-{v}-119'/prefix).read_bytes()==(raw/f'partial-perched-{v}-117'/prefix).read_bytes()
  retry=raw/f'partial-perched-retry-{v}-120';assert(retry/'final.bin-before.bin').read_bytes()==(retry/'final.bin-after.bin').read_bytes();assert(retry/'final.bin-retry.bin').read_bytes()==(retry/'final.bin-direct-small.bin').read_bytes()
  life=raw/f'partial-perched-life-{v}-121';assert(life/'hot.bin').read_bytes()==(life/'cold.bin').read_bytes();assert(life/'hot.bin-first-accepted.bin').read_bytes()==(life/'cold.bin-restored-initial.bin').read_bytes()
  lr=rows(data[life.name]['runs']['hot']['stdout'])[-1];lres=inventory(life/'hot.bin')-inventory(life/'hot.bin-restored-initial.bin')-lr[3]+lr[4];assert abs(lres)<1e-9
  context=raw/f'partial-perched-{v}-117';cr=rows(text(data[context.name]))[-1];cres=inventory(context/prefix)-inventory(context/'next-day-checkpoint.bin')-cr[3]+cr[4];assert abs(cres)<1e-9
  old=raw/f'manual-default-{v}-103';standard=raw/f'partial-default-{v}-124';od=json.loads((old/'result.json').read_text());assert len(data[standard.name]['runs'])==19
  for f in od['files']:assert(old/f).read_bytes()==(standard/f).read_bytes()
  first=json.loads((raw/f'manual-initial-prefix-{v}-106/result.json').read_text());second=json.loads((raw/f'manual-next-day-{v}-108/result.json').read_text())
  r1=next(x for run in first['runs'].values()for x in rows(run['stdout'])if x[0]==1);r2=next(x for run in second['runs'].values()for x in rows(run['stdout'])if x[0]==2)
  day=raw/f'partial-perched-day3-{v}-122';dr=rows(data[day.name]['run']['stdout'])[-1];assert abs(dr[0]-2.652)<1e-10
  origin=day/'final.bin-refusal-origin.bin';whole=inventory(origin)-initial-r1[3]-r2[3]-dr[3]+r1[4]+r2[4]+dr[4];assert abs(whole)<1e-9
  diag=raw/f'partial-next-refusal-{v}-125';assert(diag/(prefix+'-refusal-origin.bin')).read_bytes()==origin.read_bytes();assert(diag/(prefix+'-restored-initial.bin')).read_bytes()==origin.read_bytes()
  stats.append(dict(optimization=v,partial_top_FD_columns=[25,26,27],full_step_observations=4,FD_rows=24,coarse_maximum_error=coarse,fine_maximum_error=fine,original_step_work=[1,0,1,0,0,0,3,10,10],actual_step_inventory_residual_cm=cres,own_two_step_inventory_residual_cm=lres,whole_initial_to_refusal_inventory_residual_cm=whole,first_subsequent_refusal_days=dr[0],natural_refusal_owner_and_restore_exact=True,context_native_sha256=sha(context/prefix),own_hot_cold_native_sha256=sha(life/'hot.bin'),natural_refusal_origin_sha256=sha(origin)))
 for key in('context_native_sha256','own_hot_cold_native_sha256','natural_refusal_origin_sha256'):assert stats[0][key]==stats[1][key]
 files=[]
 for label,d in data.items():
  files += [('raw/'+label+'/'+f.name,f)for f in(raw/label).iterdir()if f.is_file()]
  for row in d.get('objects',[]):
   snap=row.get('compiled_snapshot')
   if snap:
    f=Path(snap);assert sha(f)==row['source_sha256'];files.append(('producer/'+label+'/'+f.name,f))
 for n in ('tests/macro_core/andelst.py','tests/macro_core/andelst_initial_case.f90','tests/macro_core/matrix_lifecycle.py','tests/macro_core/perched_retry.py','tests/macro_core/package_partial_perched.py','src/process/macropore/mod_ppa_wu05a15_exchange_derivative.f90','src/process/macropore/mod_ppa_wu05a6_saturated_exchange_rate.f90','src/runtime/mod_macropore_standard_rate_adapter.f90','integration/macro-core-priority04/PERCHED_TANGENT_CONTRACT.md'):
  files.append(('sealing-source-not-retroactive-producer/'+n,ROOT/n))
 archive=dest/'PRIORITY04_PARTIAL_PERCHED_EVIDENCE.zip';manifest=[];members=set()
 with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for name,f in files:
   b=f.read_bytes();digest=hashlib.sha256(b).hexdigest();member='bodies/'+digest;manifest.append(dict(path=name,bytes=len(b),sha256=digest,member=member))
   if member not in members:z.writestr(member,b);members.add(member)
  z.writestr('manifest.json',json.dumps(dict(files=manifest),indent=2))
 with zipfile.ZipFile(archive)as z:
  for row in manifest:
   b=z.read(row['member']);assert len(b)==row['bytes']and hashlib.sha256(b).hexdigest()==row['sha256']
 receipt=dict(outcome='ACTIVE_PARTIAL_TOP_TANGENT_CONTEXT_ROLLBACK_OWN_NATIVE_AND_STANDARD_PASS_O0_O2',scope='Same actual509301own origin2.206, same physical rates and budget; existing numerical policy opt-in only. Actual own day2trajectory now reaches2.652and refuses at surface node1. Full day3, full period, day65/66, independent application and canonical admission remain open.',statistics=stats,physics='Exact source/GEM and manual-gradient rate equations retained. Added recomputed active-branch level gradient and one low-rank Jacobian term for uncapped partial-top domains; existing default option remains false. No global complete-stock/topology Jacobian claim.',negative_controls='Actual one-iteration negative-control refusal, byte-exact rollback, used-backend retry equals fresh direct. Own two hotsteps equal cold.118observer incorrectly perturbed saturated theta above thetaS and refused; raw preserved.119uses exact constant theta for positive heads and constitutive tangent for negative heads, matches117native exactly.125natural subsequent refusal keeps exact entire origin despite one internal accepted substep.',standard='181unit coherent closure, O0/O2each19routes, all previous standard/native bytes exact.',archive=dict(path=archive.name,bytes=archive.stat().st_size,sha256=sha(archive),identities=len(manifest),unique_bodies=len(members),all_members_fully_read_and_verified=True),next_batch='Diagnose the actual surface-node1refusal at2.652with unchanged physical model, source/budget policy and20sroute cap. Preserve the active-branch derivative contract; no day-specific solver patch.',MACRO_CORE_READY=False,MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,canonical_admitted=False,full_goal_achieved=False)
 (dest/'PRIORITY04_PARTIAL_PERCHED_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt['archive']));print(json.dumps(stats))
if __name__=='__main__':main()
