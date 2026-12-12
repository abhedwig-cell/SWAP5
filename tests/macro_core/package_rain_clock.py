"""Seal original rain clock correction, source amounts and native boundary controls."""
import argparse,hashlib,json,math,struct,zipfile,zlib
from pathlib import Path
from run import ROOT,sha

def main():
 p=argparse.ArgumentParser();p.add_argument('--work-root',type=Path,required=True);p.add_argument('--evidence-repo',type=Path,required=True);a=p.parse_args();raw=a.work_root/'priority04-core-evidence';dest=a.evidence_repo/'integration/macro-complete01'
 phases=[('rain-clock-component',145),('rain-clock-context',146),('rain-clock-retry',147),('rain-clock-life',148),('rain-clock-mapping',149)];labels=[f'{k}-{v}-{n}'for v in('O0','O2')for k,n in phases];data={n:json.loads((raw/n/'result.json').read_text())for n in labels};assert all(d['complete']for d in data.values())
 init=json.loads((raw/'original-initialization-003/result.json').read_text());b=(raw/'original-initialization-003/initial-context.bin').read_bytes();fields={x['name']:x for x in init['schema']};ar={k:struct.unpack('<112d',b[fields[k]['offset']:fields[k]['offset']+fields[k]['bytes']])for k in('dz','matrix_area')}
 def inventory(f):
  b=f.read_bytes();assert zlib.crc32(b[:-4])==struct.unpack('<I',b[-4:])[0];w=struct.unpack('<'+str((len(b)-4)//8)+'q',b[:-4]);real=lambda i:struct.unpack('<d',struct.pack('<q',w[i]))[0];n=w[13];start=26+2*n;nd=w[start+2];assert(n,nd,w[3])==(112,5,509401);water=start+7+nd+4*nd*n
  return math.fsum(ar['dz'][i]*ar['matrix_area'][i]*real(26+n+i)for i in range(n))+math.fsum(real(i)for i in range(water,water+nd*n))+real(24)+real(len(w)-18+3)
 def rows(text):return[list(map(float,l.split()[1:]))for l in text.splitlines()if l.strip().startswith('ANDELST_BOOTSTRAP_PERIOD ')]
 stats=[];prefix='forcing-window-day-cold-next2-final.bin'
 for v in('O0','O2'):
  c=data[f'rain-clock-component-{v}-145'];assert c['absolute_baseline_bitexact']and c['event_day19_002_exact']and abs(c['integral_residual_cm'])<1e-10
  context=raw/f'rain-clock-context-{v}-146';d=data[context.name];assert d['origin_aware_rain_clock'];run=next(iter(d['runs'].values()));rr=rows(run['stdout']);assert rr[-1][0]==19.004
  origin=context/'next-day-checkpoint.bin';assert(context/(prefix+'-restored-initial.bin')).read_bytes()==origin.read_bytes();res=inventory(context/prefix)-inventory(origin)-rr[-1][3]+rr[-1][4];assert abs(res)<1e-9
  parts=[list(map(float,l.split()[1:]))for l in run['stdout'].splitlines()if l.strip().startswith('ANDELST_BOOTSTRAP_MASS ')];assert len(parts)==3 and all(1e-5<=x[2]<=.002 for x in parts)
  retry=raw/f'rain-clock-retry-{v}-147';assert(retry/'final.bin-before.bin').read_bytes()==(retry/'final.bin-after.bin').read_bytes();assert(retry/'final.bin-retry.bin').read_bytes()==(retry/'final.bin-direct-small.bin').read_bytes()
  life=raw/f'rain-clock-life-{v}-148';assert(life/'hot.bin').read_bytes()==(life/'cold.bin').read_bytes();lr=rows(data[life.name]['runs']['hot']['stdout'])[-1];lres=inventory(life/'hot.bin')-inventory(life/'hot.bin-restored-initial.bin')-lr[3]+lr[4];assert abs(lres)<1e-9
  old=json.loads((raw/f'surface-default-{v}-137/result.json').read_text());assert len(old['objects'])==181 and len(old['runs'])==19
  for x in old['objects']:assert sha(ROOT/x['source'])==x['source_sha256']and sha(x['object'])==x['object_sha256']
  stats.append(dict(optimization=v,absolute_table_sha256=sha(raw/f'rain-clock-component-{v}-145/absolute.bin'),local_table_sha256=sha(raw/f'rain-clock-component-{v}-145/local.bin'),independent_lexical_amount_integral_residual_cm=c['integral_residual_cm'],old_projected_event_days=c['old_absolute_projected_event_days'],new_local_event_days=c['new_local_event_days'],actual_context_end_days=rr[-1][0],actual_outer_step_durations_days=[x[2]for x in parts],actual_context_inventory_residual_cm=res,own_hot_cold_inventory_residual_cm=lres,context_native_sha256=sha(context/prefix),own_hot_cold_native_sha256=sha(life/'hot.bin'),default_181unit_source_object_surface_unchanged=True,maximum_native_seconds=max([x['seconds']for k,num in phases for x in data[f'{k}-{v}-{num}'].get('runs',{}).values()]+[data[f'{k}-{v}-{num}']['run']['seconds']for k,num in phases if'run'in data[f'{k}-{v}-{num}']])))
 for key in('absolute_table_sha256','local_table_sha256','context_native_sha256','own_hot_cold_native_sha256'):assert stats[0][key]==stats[1][key]
 files=[]
 for label,d in data.items():
  files += [('raw/'+label+'/'+f.name,f)for f in(raw/label).iterdir()if f.is_file()]
  for row in d.get('objects',[]):
   snap=row.get('compiled_snapshot')
   if snap:
    f=Path(snap);assert sha(f)==row['source_sha256'];files.append(('producer/'+label+'/'+f.name,f))
  for row in d.get('compile',[]):
   if 'source' in row:files.append(('producer/'+label+'/'+Path(row['source']).name,Path(row['source'])))
 for n in ('tests/macro_core/andelst.py','tests/macro_core/andelst_initial_case.f90','tests/macro_core/andelst_bootstrap_probe.inc','tests/macro_core/rain_clock_component.py','tests/macro_core/package_rain_clock.py','tests/macro_core/matrix_lifecycle.py','tests/macro_core/perched_retry.py','src/adapter/mod_swap_detailed_rain_file_adapter.f90','integration/macro-core-priority04/RAIN_CLOCK_SCHEDULING_CONTRACT.md'):
  files.append(('sealing-source-not-retroactive-producer/'+n,ROOT/n))
 archive=dest/'PRIORITY04_RAIN_CLOCK_EVIDENCE.zip';manifest=[];members=set()
 with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for name,f in files:
   b=f.read_bytes();digest=hashlib.sha256(b).hexdigest();member='bodies/'+digest;manifest.append(dict(path=name,bytes=len(b),sha256=digest,member=member))
   if member not in members:z.writestr(member,b);members.add(member)
  z.writestr('manifest.json',json.dumps(dict(files=manifest),indent=2))
 with zipfile.ZipFile(archive)as z:
  for row in manifest:
   b=z.read(row['member']);assert len(b)==row['bytes']and hashlib.sha256(b).hexdigest()==row['sha256']
 receipt=dict(outcome='ORIGIN_AWARE_RAIN_FRAME_LEXICAL_AMOUNT_BOUNDARY_RETRY_AND_OWN_NATIVE_PASS_O0_O2',scope='Explicit numerical rainfall coordinate origin and feasible outer-window planning. Same509401physical model. Actual original own day19boundary context, not a new original-initial long prefix or day65/66qualification.',statistics=stats,contract='Optional clock_origin_t1900constructs integer date difference before source fraction, computes interval rates on that same frame, conserves lexical amounts, retains default absolute table bitexact. New Rutter source-window IDnamespace distinguishes the input frame. Feasible outer scheduler splits a remaining interval only when both pieces respect unchangedDTMIN/DTMAX; actual subminimum requests retain refusal.',controls='Full original absolute table preserved. Independent Decimal0..480dayrain integral, O0/O2full tables exact. Original actual19to19.004passes with3feasible intervals; complete native import exact, real1iterationnegative-control rollback/directsmaller retry and own hot/cold native exact.149mapping asserts tail partition and actual subminimum request remains unmodified. All181sources/objects of prior137default19routes unchanged; no redundant model rerun.',archive=dict(path=archive.name,bytes=archive.stat().st_size,sha256=sha(archive),identities=len(manifest),unique_bodies=len(members),all_members_fully_read_and_verified=True),next_batch='Fresh original-initial509401prefix under explicit origin-aware rainfall frame, own daily/cold states, all original numerical budgets and20sperroute. Then resume this one fixed original trajectory toward65/66and stop at first actual refusal/censor/balance failure.',MACRO_CORE_READY=False,MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,canonical_admitted=False,full_goal_achieved=False)
 (dest/'PRIORITY04_RAIN_CLOCK_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt['archive']));print(json.dumps(stats))
if __name__=='__main__':main()
