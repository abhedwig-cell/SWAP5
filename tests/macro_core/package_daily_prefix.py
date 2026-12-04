"""Preserve one bounded original prefix and its actual subminimum clock refusal."""
import argparse,hashlib,json,struct,zipfile
from pathlib import Path
from run import ROOT,sha

def main():
 p=argparse.ArgumentParser();p.add_argument('--work-root',type=Path,required=True);p.add_argument('--evidence-repo',type=Path,required=True);a=p.parse_args();raw=a.work_root/'priority04-core-evidence';dest=a.evidence_repo/'integration/macro-complete01';files=[];stats=[]
 for v in('O0','O2'):
  root=raw/f'surface-original-prefix-{v}-143';d=json.loads((root/'result.json').read_text());assert not d['complete']and d['outcome']=='MODEL_REFUSAL'and d['failed_day']==19
  passed=[x for x in d['days']if x['outcome']=='COMPLETED'];assert len(passed)==16
  failed=json.loads((root/'day-019/result.json').read_text());ls=failed['run']['stdout'].splitlines();failure=next(l.split()for l in ls if l.strip().startswith('ANDELST_BOOTSTRAP_FAILURE '));assert float(failure[2])==19+.002 and 0<float(failure[3])<1e-5
  origin=root/'day-019/day-final.bin-refusal-origin.bin';assert origin.read_bytes()==(root/'day-019/day-final.bin-first-accepted.bin').read_bytes();assert sha(origin)==passed[-1]['endpoint_sha256']
  baseline=raw/f'rain-clock-baseline-{v}-144';bd=json.loads((baseline/'result.json').read_text());assert bd['complete'];b=(baseline/'absolute.bin').read_bytes();n=struct.unpack_from('<q',b)[0];e=struct.unpack_from('<'+str(n)+'d',b,8);endpoint=next(x-35795 for x in e if abs(x-35795-(19+.002))<1e-9);assert endpoint-(19+.002)==float(failure[3])
  maximum=max(x['maximum_original_initial_observed_interval_residual_cm']for x in passed);assert maximum<1e-9
  stats.append(dict(optimization=v,completed_original_days=list(range(3,19)),actual_accepted_end_days=float(failure[2]),refused_duration_days=float(failure[3]),original_DTMIN_days=1e-5,original_DTMAX_days=.002,maximum_native_seconds=max(x['native_seconds']for x in passed),maximum_original_initial_observed_interval_inventory_residual_cm=maximum,actual_refusal_origin_sha256=sha(origin),last_completed_boundary_sha256=passed[-1]['boundary_sha256'],absolute_rain_table_sha256=sha(baseline/'absolute.bin')))
  for folder in(root,baseline):files += [('raw/'+folder.name+'/'+f.relative_to(folder).as_posix(),f)for f in folder.rglob('*')if f.is_file()]
  for x in bd['compile']:files.append(('producer/'+baseline.name+'/'+Path(x['source']).name,Path(x['source'])))
 assert stats[0]['actual_refusal_origin_sha256']==stats[1]['actual_refusal_origin_sha256']and stats[0]['absolute_rain_table_sha256']==stats[1]['absolute_rain_table_sha256']
 for day in range(3,19):
  l=json.loads((raw/f'surface-original-prefix-O0-143/day-{day:03d}/result.json').read_text());r=json.loads((raw/f'surface-original-prefix-O2-143/day-{day:03d}/result.json').read_text())
  for key in('endpoint_sha256','boundary_sha256'):assert data_equal(l,r,key,day,raw)
 for n in('tests/macro_core/original_daily_prefix.py','tests/macro_core/current_profile_day.py','tests/macro_core/rain_clock_component.py','tests/macro_core/package_daily_prefix.py','integration/macro-core-priority04/RAIN_CLOCK_SCHEDULING_CONTRACT.md','src/adapter/mod_swap_detailed_rain_file_adapter.f90'):
  files.append(('source/'+n,ROOT/n))
 archive=dest/'PRIORITY04_ORIGINAL_PREFIX_CLOCK_EVIDENCE.zip';manifest=[];members=set()
 with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for name,f in files:
   b=f.read_bytes();digest=hashlib.sha256(b).hexdigest();member='bodies/'+digest;manifest.append(dict(path=name,bytes=len(b),sha256=digest,member=member))
   if member not in members:z.writestr(member,b);members.add(member)
  z.writestr('manifest.json',json.dumps(dict(files=manifest),indent=2))
 with zipfile.ZipFile(archive)as z:
  for x in manifest:
   b=z.read(x['member']);assert len(b)==x['bytes']and hashlib.sha256(b).hexdigest()==x['sha256']
 receipt=dict(outcome='FIXED_ORIGINAL_PREFIX_THROUGH_DAY19_002_CONSERVATIVE_OWN_NATIVE_EXACT_SUBMINIMUM_CLOCK_REFUSAL_O0_O2',scope='One fixed declared509401original application, completed original-initial prefix to19.002. Attempt toward65/66stopped at first actual clock refusal. No day65/66, full480dayperiod or canonical admission claim.',statistics=stats,diagnosis='Original rain20January1998fraction0.00200is added to a large epoch and later subtracted. Local offset differs from19+.002by4.0856e-13day, producing an illegal sub-DTMINtail. Existing refusal remains correct; repair input-frame/scheduler rather than relax solver gates.',archive=dict(path=archive.name,bytes=archive.stat().st_size,sha256=sha(archive),identities=len(manifest),unique_bodies=len(members),all_members_fully_read_and_verified=True),next_batch='Implement and component-check explicit origin-aware rain frame plus feasible outer tail partition. Preserve full absolute/default table, lexical rain amounts, native semantics and all original numerical budgets. Requalify own source-clock boundaries before a fresh original-initial prefix.',MACRO_CORE_READY=False,MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,canonical_admitted=False,full_goal_achieved=False)
 (dest/'PRIORITY04_ORIGINAL_PREFIX_CLOCK_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt['archive']));print(json.dumps(stats))
def data_equal(l,r,key,day,raw):
 # The day driver records exact physical files; compare the two qualified native owners.
 name='day-final.bin'if key=='endpoint_sha256'else f'day-final.bin-day-{day+1}.bin'
 return(raw/f'surface-original-prefix-O0-143/day-{day:03d}'/name).read_bytes()==(raw/f'surface-original-prefix-O2-143/day-{day:03d}'/name).read_bytes()
if __name__=='__main__':main()
