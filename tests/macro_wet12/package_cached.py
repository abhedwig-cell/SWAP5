import argparse,hashlib,io,json,os,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];p=argparse.ArgumentParser();p.add_argument('evidence',type=Path);p.add_argument('analysis',type=Path);a=p.parse_args();H=lambda b:hashlib.sha256(b).hexdigest();env={**os.environ,'GIT_NO_LAZY_FETCH':'1'}
audit=json.loads((a.evidence/'INDEPENDENT_AUDIT.json').read_text());assert audit['status']=='WINDOWS_O0_O2_FULL_ORIGINAL_WET_DAY_AND_OWN_NATIVE_RESTART_PASS'
files=[]
for name in ('O0-build004','O2-build004','O0-cached','O2-cached'):
 files.extend((q.relative_to(a.evidence).as_posix(),q.read_bytes())for q in sorted((a.evidence/name).rglob('*'))if q.is_file())
files.append(('INDEPENDENT_AUDIT.json',(a.evidence/'INDEPENDENT_AUDIT.json').read_bytes()))
for name in ('reconciliation.json','reconcile.py','executed_slow_audit.py'):files.append(('analysis/'+name,(a.analysis/name).read_bytes()))
for name in ('run.py','audit.py','package_cached.py'):files.append(('executed-control/'+name,(ROOT/'tests/macro_wet12'/name).read_bytes()))
files.append(('executed-caller.f90',(ROOT/'app/hybrid_water/macro_wet12.f90').read_bytes()))
for opt in ('O0','O2'):
 r=json.loads((a.evidence/(opt+'-build004')/'result.json').read_text());b=Path(r['executable']).read_bytes();assert H(b)==r['executable_sha256'];files.append(('final-executables/'+opt+'.exe',b))
entries=[];seen=set();buf=io.BytesIO()
with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED,compresslevel=9)as z:
 for name,b in files:
  sha=H(b);member='bodies/'+sha
  if member not in seen:z.writestr(member,b);seen.add(member)
  entries.append(dict(path=name,member=member,sha256=sha,bytes=len(b)))
 z.writestr('manifest.json',json.dumps(dict(files=entries,role='Actual selected cached Windows O0/O2 full wet day and own cold; no Ubuntu or canonical-admission promotion; original uncached censor retained separately'),indent=2)+'\n')
raw=buf.getvalue();out=ROOT/'integration/macro-wet12';(out/'CACHED_RAW.zip').write_bytes(raw)
record=dict(archive='CACHED_RAW.zip',sha256=H(raw),bytes=len(raw),members=len(entries),native_source='89a4c77f5cc727014a3ca8eaa663f56e399ee404',production_source_base=audit['production_source_base'],
 status=audit['status'],period=[1,2],native_primary_period=[1.002,2],whole_period_prefix='Existing admitted1->1.002 record, not replayed',
 O0=audit['reports']['O0']['routes_seconds'],O2=audit['reports']['O2']['routes_seconds'],native_deadline_seconds=20,deadline_includes_process_creation=True,
 independent_full_day_mass_residual_cm=audit['reports']['O0']['full_day_independent_residual_cm'],
 original_detailed_rain_cm=audit['reports']['O0']['detailed_rain_cm'],source_windows=23,outer_steps=505,
 all_complete_O0_O2_uncached_O2_native_images_exact=True,all505_step_traces_and23_rain_windows_exact=True,
 original_O0_uncached='CENSORED_NOT_QUALIFIED; preserved in UNCACHED_RAW.zip, no cold route and no relabel',
 physics_and_solver_budget_changes=False,only_immutable_source_loading_changed=True,qualification_platform='Windows',Ubuntu='NOT_EXECUTED',canonically_admitted=False,
 MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,MACRO_SCIENTIFIC_EQUIVALENCE='NOT_QUALIFIED')
(out/'QUALIFICATION.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record))
