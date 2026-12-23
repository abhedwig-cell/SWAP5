import argparse,hashlib,importlib.util,io,json,os,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];p=argparse.ArgumentParser();p.add_argument('evidence',type=Path);a=p.parse_args();H=lambda b:hashlib.sha256(b).hexdigest()
spec=importlib.util.spec_from_file_location('day11_audit',ROOT/'tests/macro_day11/audit.py');reader=importlib.util.module_from_spec(spec);spec.loader.exec_module(reader)
checks={o:reader.inspect(a.evidence/(o+'-run003'),(a.evidence/(o+'-build003')/'input/material.bin').read_bytes())for o in ('O0','O2')};assert checks['O0']['files']==checks['O2']['files']
files=[(p.relative_to(a.evidence).as_posix(),p.read_bytes())for p in sorted(a.evidence.rglob('*'))if p.is_file()]
env={**os.environ,'GIT_NO_LAZY_FETCH':'1'}
files.append(('executed-local-runner.py',subprocess.check_output(['git','show','1c7d694a8f80e6fcf0852f9082fe3b5270de9965:tests/macro_day11/run.py'],env=env,cwd=ROOT)))
for o in ('O0','O2'):
 build=json.loads((a.evidence/(o+'-build003')/'result.json').read_text());files.append(('final-executables/'+o+'.exe',Path(build['executable']).read_bytes()))
entries=[];seen=set();buf=io.BytesIO()
with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED,compresslevel=9)as z:
 for name,b in files:
  sha=H(b);member='bodies/'+sha
  if member not in seen:z.writestr(member,b);seen.add(member)
  entries.append(dict(path=name,member=member,sha256=sha,bytes=len(b)))
 z.writestr('manifest.json',json.dumps(dict(files=entries,role='Original local observations; O0-run001 pre-solver packet refusal and O0-run002 half-step rounded-tail failure stay FAIL; successful build/run003 stays its actual source'),indent=2)+'\n')
raw=buf.getvalue();out=ROOT/'integration/macro-day11';(out/'DAY_RAW.zip').write_bytes(raw)
receipt=dict(archive='DAY_RAW.zip',sha256=H(raw),bytes=len(raw),members=len(entries),native_limit_seconds=20,compiled_science_source='1c7d694a8f80e6fcf0852f9082fe3b5270de9965',
 executed_local_runner_source='1c7d694a8f80e6fcf0852f9082fe3b5270de9965',later_runner_delta='Pin identical already recorded input commit instead of resolving its retained local branch; no native dependency change',
 independent_native_audit=checks,all_complete_Windows_O0_O2_native_images_exact=True,canonically_admitted=False,Ubuntu='PENDING',MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,MACRO_SCIENTIFIC_EQUIVALENCE='NOT_QUALIFIED')
(out/'LOCAL_GATES.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(dict(sha256=H(raw),members=len(entries),max_native_seconds=max(r['maximum_native_route_seconds']for r in checks.values()))))
