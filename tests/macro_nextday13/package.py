"""Preserve original native runs, executables and observer roles once in Git."""
import argparse,hashlib,json,shutil,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
p=argparse.ArgumentParser();p.add_argument('evidence',type=Path);a=p.parse_args();ev=a.evidence;d=ROOT/'integration/macro-nextday13';d.mkdir(parents=True,exist_ok=True)
audit=json.loads((ev/'INDEPENDENT_AUDIT.json').read_text());assert audit['status']=='WINDOWS_O0_O2_NEXT_ORIGINAL_DAY_AND_OWN_COLD_PASS';assert(ev/'SOURCE_EXPECTATION.json').read_bytes()==(ev/'SOURCE_EXPECTATION.reproduced.json').read_bytes()
control=ev/'executed-control';control.mkdir(exist_ok=True)
for path in ('app/hybrid_water/macro_nextday13.f90','tests/macro_nextday13/audit.py','tests/macro_nextday13/source_expectation.py','tests/macro_nextday13/package.py','tests/macro_window09/build.py','tests/macro_window09/prepare.py','tests/macro_window09/audit.py','tests/macro_public08/audit.py'):
 target=control/path;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes((ROOT/path).read_bytes())
exe_dir=ev/'final-executables';exe_dir.mkdir(exist_ok=True)
for opt in ('O0','O2'):
 build=json.loads((ev/(opt+'-build001/result.json')).read_text());run=json.loads((ev/(opt+'-run001/result.json')).read_text());b=Path(build['executable']).read_bytes();assert H(b)==build['executable_sha256']==run['executable_sha256'];(exe_dir/(opt+'.exe')).write_bytes(b)
 assert all(c['executed_runner_sha256']==H((control/(opt+'-run001.py')).read_bytes())for c in run['runs'].values())
 assert H((ROOT/'app/hybrid_water/macro_nextday13.f90').read_bytes())==next(row['source_sha256']for row in build['compile']if row['source']=='app/hybrid_water/macro_nextday13.f90')
rows=[];seen=set();archive=d/'DAY_RAW.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9)as z:
 for f in sorted(ev.rglob('*')):
  if not f.is_file():continue
  b=f.read_bytes();h=H(b);member='bodies/'+h
  if h not in seen:z.writestr(member,b);seen.add(h)
  rows.append(dict(path=f.relative_to(ev).as_posix(),member=member,sha256=h,bytes=len(b)))
 z.writestr('manifest.json',json.dumps(dict(files=rows),indent=2)+'\n')
source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip();qualification=dict(work_unit='SWAP5-MACRO-NEXTDAY13',scope='Windows O0/O2 one original calendar day2->3 from accepted own Windows day2 state, plus own native cold restart',status=audit['status'],actual_native_build_source_head='6a86a5c82d6d1631d34172bf18de838c78d855e5',actual_audit_and_package_source_head=source_head,predecessor='ddf0016abd58355020553e1738301700d71d5428',input_native_sha256='ebeb54396b4dd1166b0f57513892681864473058d90cf8ae5e4ef4d1b3445355',raw_archive=dict(path='DAY_RAW.zip',sha256=H(archive.read_bytes()),bytes=archive.stat().st_size,members=len(rows)),independent_audit=audit,observer_erratum=json.loads((ev/'OBSERVER_ERRATUM.json').read_text()),source_expectation=json.loads((ev/'SOURCE_EXPECTATION.json').read_text()),native_limit_seconds=20,prior_period_replayed=False,physics_and_budget_changes=False,Ubuntu='NOT_EXECUTED',canonically_admitted=False,MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,MACRO_SCIENTIFIC_EQUIVALENCE='NOT_QUALIFIED')
(d/'QUALIFICATION.json').write_text(json.dumps(qualification,indent=2)+'\n');print(json.dumps(dict(status=audit['status'],raw=qualification['raw_archive'],native_source=qualification['actual_native_build_source_head'],prior_day_replayed=False)))
