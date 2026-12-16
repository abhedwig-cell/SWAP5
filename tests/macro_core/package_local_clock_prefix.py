"""Seal fixed origin-aware original-initial prefix and failed preliminary cold wrapper."""
import argparse,hashlib,json,math,struct,zipfile,zlib
from pathlib import Path
from run import ROOT,sha

def main():
 p=argparse.ArgumentParser();p.add_argument('--work-root',type=Path,required=True);p.add_argument('--evidence-repo',type=Path,required=True);a=p.parse_args();raw=a.work_root/'priority04-core-evidence';dest=a.evidence_repo/'integration/macro-complete01'
 phases=[('local-clock-initial-prefix',150),('local-clock-prefix-cold',151),('local-clock-fixed-prefix',152),('local-clock-fixed-cold1',153),('local-clock-fixed-day2',154),('local-clock-fixed-day3',155),('local-clock-fixed-cold3',156)];labels=[f'{k}-{v}-{n}'for v in('O0','O2')for k,n in phases];data={n:json.loads((raw/n/'result.json').read_text())for n in labels}
 init=json.loads((raw/'original-initialization-003/result.json').read_text());b=(raw/'original-initialization-003/initial-context.bin').read_bytes();fields={x['name']:x for x in init['schema']};ar={k:struct.unpack('<112d',b[fields[k]['offset']:fields[k]['offset']+fields[k]['bytes']])for k in('dz','matrix_area','theta')};iw=fields['water']
 initial=math.fsum(t*d*m for t,d,m in zip(ar['theta'],ar['dz'],ar['matrix_area']))+math.fsum(struct.unpack('<'+str(iw['bytes']//8)+'d',b[iw['offset']:iw['offset']+iw['bytes']]))
 def inventory(f):
  b=f.read_bytes();assert zlib.crc32(b[:-4])==struct.unpack('<I',b[-4:])[0];w=struct.unpack('<'+str((len(b)-4)//8)+'q',b[:-4]);real=lambda i:struct.unpack('<d',struct.pack('<q',w[i]))[0];n=w[13];start=26+2*n;nd=w[start+2];assert(n,nd,w[3])==(112,5,509401);water=start+7+nd+4*nd*n
  return math.fsum(ar['dz'][i]*ar['matrix_area'][i]*real(26+n+i)for i in range(n))+math.fsum(real(i)for i in range(water,water+nd*n))+real(24)+real(len(w)-18+3)
 def rows(text):return[list(map(float,l.split()[1:]))for l in text.splitlines()if l.strip().startswith('ANDELST_BOOTSTRAP_PERIOD ')]
 stats=[]
 for v in('O0','O2'):
  for k,n in phases:assert data[f'{k}-{v}-{n}']['complete']==(n!=151)
  first=raw/f'local-clock-fixed-prefix-{v}-152';fd=data[first.name];assert fd['origin_aware_rain_clock'];mapping=fd['runs']['mapping']['stdout'];assert 'ANDELST_FEASIBLE_WINDOW_PLAN'in mapping
  cold=raw/f'local-clock-fixed-cold1-{v}-153';assert(cold/'cold.bin').read_bytes()==(first/'forcing-window-day-final.bin').read_bytes()
  second=raw/f'local-clock-fixed-day2-{v}-154';sd=data[second.name];assert(second/'cold2.bin').read_bytes()==(second/'next-day.bin').read_bytes()
  third=raw/f'local-clock-fixed-day3-{v}-155';td=data[third.name];assert(raw/f'local-clock-fixed-cold3-{v}-156/cold.bin').read_bytes()==(third/'day-final.bin').read_bytes()
  r1=next(x for run in fd['runs'].values()for x in rows(run['stdout'])if x[0]==1);r2=next(x for run in sd['runs'].values()for x in rows(run['stdout'])if x[0]==2);r3=rows(td['run']['stdout'])[-1];assert r3[0]==3.002
  whole=inventory(third/'day-final.bin')-initial-r1[3]-r2[3]-r3[3]+r1[4]+r2[4]+r3[4];assert abs(whole)<1e-9
  old=data[f'local-clock-prefix-cold-{v}-151'];assert old['run']['returncode']!=0 and 'production bootstrap completes selected original day and daily event'in old['run']['stdout'];assert not(raw/f'local-clock-prefix-cold-{v}-151/cold.bin').exists()
  statistics=dict(optimization=v,original_initial_to_day3_002_inventory_residual_cm=whole,day1_own_cold_sha256=sha(cold/'cold.bin'),day2_own_cold_sha256=sha(second/'cold2.bin'),day3_own_cold_sha256=sha(third/'day-final.bin'),maximum_native_seconds=max([x['seconds']for num,k in[(152,'local-clock-fixed-prefix'),(154,'local-clock-fixed-day2')]for x in data[f'{k}-{v}-{num}']['runs'].values()]+[data[f'{k}-{v}-{num}']['run']['seconds']for num,k in[(153,'local-clock-fixed-cold1'),(155,'local-clock-fixed-day3'),(156,'local-clock-fixed-cold3')]]))
  stats.append(statistics)
 for key in('day1_own_cold_sha256','day2_own_cold_sha256','day3_own_cold_sha256'):assert stats[0][key]==stats[1][key]
 files=[]
 for label,d in data.items():
  files += [('raw/'+label+'/'+f.name,f)for f in(raw/label).iterdir()if f.is_file()]
  for row in d.get('objects',[]):
   snap=row.get('compiled_snapshot')
   if snap:
    f=Path(snap);assert sha(f)==row['source_sha256'];files.append(('producer/'+label+'/'+f.name,f))
 for n in ('tests/macro_core/andelst.py','tests/macro_core/andelst_initial_case.f90','tests/macro_core/andelst_bootstrap_probe.inc','tests/macro_core/current_prefix_cold.py','tests/macro_core/current_prefix_next_day.py','tests/macro_core/current_profile_day.py','tests/macro_core/current_profile_cold.py','tests/macro_core/original_daily_prefix.py','tests/macro_core/package_local_clock_prefix.py','integration/macro-core-priority04/RAIN_CLOCK_SCHEDULING_CONTRACT.md'):
  files.append(('sealing-source-not-retroactive-producer/'+n,ROOT/n))
 archive=dest/'PRIORITY04_LOCAL_CLOCK_PREFIX_EVIDENCE.zip';manifest=[];members=set()
 with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for name,f in files:
   b=f.read_bytes();digest=hashlib.sha256(b).hexdigest();member='bodies/'+digest;manifest.append(dict(path=name,bytes=len(b),sha256=digest,member=member))
   if member not in members:z.writestr(member,b);members.add(member)
  z.writestr('manifest.json',json.dumps(dict(files=manifest),indent=2))
 with zipfile.ZipFile(archive)as z:
  for row in manifest:
   b=z.read(row['member']);assert len(b)==row['bytes']and hashlib.sha256(b).hexdigest()==row['sha256']
 receipt=dict(outcome='FIXED_ORIGIN_AWARE_ORIGINAL_INITIAL_THREE_DAY_PREFIX_AND_OWN_DAILY_COLD_PASS_O0_O2',scope='Same509401physical model and original rain/crop/weather/drainage inputs, new explicit origin-aware rainfall frame and rounded-endpoint-aware feasible scheduler. Actual original-initial0to3.002and own day1/2/3cold; no relabelled previous prefix, day65/66/full period admission remains open.',statistics=stats,preliminary_failure='150hot prefix used preliminary remaining-only partition.151cold route accepted one half-step then correctly failed its endpoint-completion assertion. Raw preserved, not a physical or mass guard pass.152tests actual rounded start+proposedDTbefore partition, includes1to1.002and genuine subminimum controls.153/154/156own cold states exactly match hot states.',archive=dict(path=archive.name,bytes=archive.stat().st_size,sha256=sha(archive),identities=len(manifest),unique_bodies=len(members),all_members_fully_read_and_verified=True),next_batch='Continue one fixed original trajectory from this own day3checkpoint through days65/66using origin-aware frame. Every native route20s, originalDTMAX/DTMINand budgets unchanged; stop first refusal/censor or original-initial cumulative1e-9inventory failure.',MACRO_CORE_READY=False,MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,canonical_admitted=False,full_goal_achieved=False)
 (dest/'PRIORITY04_LOCAL_CLOCK_PREFIX_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt['archive']));print(json.dumps(stats))
if __name__=='__main__':main()
