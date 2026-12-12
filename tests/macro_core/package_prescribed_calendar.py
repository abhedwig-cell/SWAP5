"""Preserve original prescribed-calendar component and native integration evidence."""
import argparse,hashlib,json,zipfile
from pathlib import Path
from run import ROOT,sha

def main():
 p=argparse.ArgumentParser();p.add_argument('--work-root',type=Path,required=True);p.add_argument('--evidence-repo',type=Path,required=True);a=p.parse_args()
 raw=a.work_root/'priority04-core-evidence';dest=a.evidence_repo/'integration/macro-complete01'
 labels=['fixed-calendar-source-076',*[f'prescribed-calendar-{o}-077' for o in ('O0','O2')],
  'prescribed-continuation-O0-078','prescribed-continuation-O2-078','prescribed-continuation-O2-079','prescribed-continuation-O2-080',
  *[f'fixed-plan-mapping-{o}-081' for o in ('O0','O2')]]
 data={n:json.loads((raw/n/'result.json').read_text()) for n in labels}
 negative=['prescribed-continuation-O2-078','prescribed-continuation-O2-079']
 assert all(d['complete'] for n,d in data.items() if n not in negative)
 assert all(not data[n]['complete'] and not data[n]['runs'] for n in negative)
 assert data[negative[1]]['compile_censor']['limit_seconds']==20
 assert data['prescribed-calendar-O0-077']['files']==data['prescribed-calendar-O2-077']['files']
 assert data['fixed-plan-mapping-O0-081']['files']==data['fixed-plan-mapping-O2-081']['files']
 left=data['prescribed-continuation-O0-078'];right=data['prescribed-continuation-O2-080'];assert left['files']==right['files']
 for opt,d in [('O0',left),('O2',right)]:
  old=json.loads((raw/f'original-next-day-{opt}-072/result.json').read_text())
  assert d['files']['forcing-window-day-cold-next2-final.bin']==old['files']['forcing-window-day-cold-next-final.bin']
 times={n:{k:v['seconds'] for k,v in d.get('runs',{}).items()} for n,d in data.items()}
 assert all(t<20 for ts in times.values() for t in ts.values())
 files=[]
 for label in labels:
  for f in (raw/label).iterdir():
   if f.is_file():files.append(('raw/'+label+'/'+f.name,f))
  for row in data[label].get('objects',[])+data[label].get('compile',[]):
   snapshot=row.get('compiled_snapshot',row.get('snapshot'))
   if snapshot:files.append(('producer/'+label+'/'+Path(snapshot).name,Path(snapshot)))
 source_build=a.work_root/'priority04-original-initialization/fixed-calendar-076'
 for name in ('request_export.f90','swap_main.f90','headcalc.f90','MOD_meteo.f90'):files.append(('producer/source-oracle/'+name,source_build/name))
 files.append(('producer/censored-O2-078/andelst_initial_case.f90',a.work_root/'priority04-canonical-O2/prescribed-continuation-078/andelst_initial_case.f90'))
 for n in ('src/crop/mod_crop_prescribed_fixed_calendar.f90','tests/macro_core/prescribed_calendar.py','tests/macro_core/prescribed_calendar_case.f90',
  'tests/macro_core/original_fixed_crop_forcing.f90','tests/macro_core/capture_original_request.py','tests/macro_core/fixed_crop_mapping_case.f90',
  'tests/macro_core/andelst.py','tests/macro_core/andelst_initial_case.f90','tests/macro_core/package_prescribed_calendar.py',
  'integration/macro-core-priority04/PRESCRIBED_CALENDAR_CONTRACT.md'):
  files.append(('source/'+n,ROOT/n))
 archive=dest/'PRIORITY04_PRESCRIBED_CALENDAR_EVIDENCE.zip';members=set();manifest=[]
 with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for name,f in files:
   b=f.read_bytes();digest=hashlib.sha256(b).hexdigest();member='bodies/'+digest
   manifest.append(dict(path=name,bytes=len(b),sha256=digest,member=member))
   if member not in members:z.writestr(member,b);members.add(member)
  z.writestr('manifest.json',json.dumps(dict(files=manifest),indent=2))
 with zipfile.ZipFile(archive) as z:
  for row in manifest:
   b=z.read(row['member']);assert len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256']
 receipt=dict(outcome='SOURCE_PRESCRIBED_FIXED_CALENDAR_AND_OWN_SHORT_PRODUCTION_NATIVE_CONTINUATION_PASS_O0_O2',
  scope='Source65/66physical crop component recurrence and prescribed first harvest/bare/secondcropLCC calendar; actual cold native continuation2to2.002. Not hydrological day65/66or crop-transition/full-period qualification.',
  architecture='Read-only composition of existing calendar, fixed phenology, canopy and root modules. No second runtime/solver/commit authority. Arbitrary two-day fixture cap removed; original application delegates physical day forcing to production plan.',
  component='O0/O2 originalDVS/LAI/CF/capacity/RD/rootCDF at completed days65/66 under existing8epsinputrounding bounds; inclusive harvest/bareday, secondcropreset/LCC116 and malformed-date guards. Original unharvested componentday232 retained, not used as actual postharvestforcing.',
  native='Existing production bootstrap imports actual own day2state; original request/budgets unchanged. O0/O2 endpoint native exactly equals earlier accepted trajectory. Short continuation only, no primary period replay.',
  compiler_censors=[dict(path=n,limit_seconds=20,complete=False,native_runs=0) for n in negative],
  compiler_only_policy='Large backend/bootstrap/testcaller max60s; otherunits20s. Two earlier20scallercensors retained. No change to native20sroute cap.',
  successful_O2_caller_compile_seconds=next(x['compile']['seconds'] for x in right['objects'] if x['source'].endswith('andelst_initial_case.f90')),
  native_seconds=times,maximum_native_seconds=max(t for ts in times.values() for t in ts.values()),
  archive=dict(path=archive.name,bytes=archive.stat().st_size,sha256=sha(archive),identities=len(manifest),unique_bodies=len(members),all_members_fully_read_and_verified=True),
  open='Source exact day-end harvest canopy/output settlement and full calendar application/native/output/thermal manifest remain open. Plan supplies forcing and event flags, not daily stock settlement.',
  next_batch='One bounded original water trajectory beyond current day2checkpoint using the prescribed plan; retain actual first refusal/censor and diagnose it. No calendar-day-specific solver patches or broad parameter campaign.',
  MACRO_CORE_READY=False,MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,canonical_admitted=False,full_goal_achieved=False)
 (dest/'PRIORITY04_PRESCRIBED_CALENDAR_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
if __name__=='__main__':main()
