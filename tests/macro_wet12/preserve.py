import argparse,hashlib,io,json,os,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];p=argparse.ArgumentParser();p.add_argument('--evidence',type=Path,required=True);p.add_argument('--phase',required=True);a=p.parse_args();H=lambda b:hashlib.sha256(b).hexdigest();env={**os.environ,'GIT_NO_LAZY_FETCH':'1'}
files=[(p.relative_to(a.evidence).as_posix(),p.read_bytes())for p in sorted(a.evidence.rglob('*'))if p.is_file()]
for o in ('O0','O2'):
 r=json.loads((a.evidence/(o+'-build003')/'result.json').read_text());files.append(('uncached-executables/'+o+'.exe',Path(r['executable']).read_bytes()))
for commit,label in [('e42363f5ffcd785502d03c8ba626d98f5e52b77b','O0-executed-runner'),('025863bc1c','O2-executed-runner')]:
 files.append((label+'.py',subprocess.check_output(['git','show',commit+':tests/macro_wet12/run.py'],env=env)))
files.append(('uncached-caller.f90',subprocess.check_output(['git','show','e42363f5ffcd785502d03c8ba626d98f5e52b77b:app/hybrid_water/macro_wet12.f90'],env=env)))
entries=[];seen=set();buf=io.BytesIO()
with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED,compresslevel=9)as z:
 for name,b in files:
  digest=H(b);member='bodies/'+digest
  if member not in seen:z.writestr(member,b);seen.add(member)
  entries.append(dict(path=name,member=member,sha256=digest,bytes=len(b)))
 z.writestr('manifest.json',json.dumps(dict(files=entries,role='Original bounded full-wet-day observations; O0 timeout is CENSORED_NOT_QUALIFIED; O2 complete/cold PASS is not promoted to O0 or broad equivalence'),indent=2)+'\n')
out=ROOT/'integration/macro-wet12';name=a.phase+'_RAW.zip';raw=buf.getvalue();(out/name).write_bytes(raw)
record=dict(archive=name,sha256=H(raw),bytes=len(raw),members=len(entries),source_as_compiled='e42363f5ffcd785502d03c8ba626d98f5e52b77b',
 O0=json.loads((a.evidence/'O0-route/result.json').read_text())['qualification'],O2=json.loads((a.evidence/'O2-route/result.json').read_text())['qualification'],
 O0_original_timeout_wait_seconds=20,O0_measured_launch_wait_cleanup_seconds=21.179266099992674,O0_full_day_not_attained=True,O0_cold_not_executed=True,
 O2_deadline_includes_process_creation=True,paired_O0_O2_full_day_qualified=False,canonically_admitted=False,MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,MACRO_SCIENTIFIC_EQUIVALENCE='NOT_QUALIFIED')
(out/(a.phase+'_RECORD.json')).write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record))
