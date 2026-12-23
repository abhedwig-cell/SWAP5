"""Actual current source and original local daily-handoff evidence, no replay."""
import argparse,hashlib,importlib.util,io,json,os,re,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='2739b34b1240f093c4068bd11326f6f8c0fb9103'
SOURCE_SEAL='d98291941d967c5d3006b402ce89cd9068ecbab3'
PREFIX='integration/macro-day11/'
HOOK='''if [[ -f tests/macro_day11/source_guard.py ]]; then
            mkdir -p "$RUNNER_TEMP/modular-feedback"
            python3 -B tests/macro_day11/source_guard.py --output "$RUNNER_TEMP/modular-feedback/macro-day11.json"
          el'''
ARTIFACT='            ${{ runner.temp }}/modular-feedback/macro-day11.json\n'
NAV='  - Macro daily forcing: science/MACRO_V5_DAILY_FORCING11.md\n'
FILES={'src/adapter/mod_fmr_macropore_day_forcing11.f90','app/hybrid_water/macro_day11.f90','app/hybrid_water/macro_day11.py','.github/workflows/macro-day11.yml','docs/science/MACRO_V5_DAILY_FORCING11.md'}
def env():
 e={**os.environ}
 if e.get('GITHUB_ACTIONS')=='true':e.pop('GIT_NO_LAZY_FETCH',None)
 else:e['GIT_NO_LAZY_FETCH']='1'
 return e
def git(*a):return subprocess.check_output(['git',*a],env=env(),cwd=ROOT)
H=lambda b:hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();added=[]
 for line in git('diff','--name-status',BASE,'HEAD').decode().splitlines():
  status,name=line.split('\t');b=git('show','HEAD:'+name)
  if name=='.github/workflows/fci-canonical.yml':
   text=b.decode();assert status=='M'and text.count(HOOK)==1 and text.count(ARTIFACT)==1 and text.replace(HOOK,'',1).replace(ARTIFACT,'',1)==git('show',BASE+':'+name).decode()
  elif name=='mkdocs.yml':
   text=b.decode();assert status=='M'and text.count(NAV)==1 and text.replace(NAV,'',1)==git('show',BASE+':'+name).decode()
  else:assert status=='A'and(name in FILES or name.startswith(('tests/macro_day11/',PREFIX))),line;added.append(name)
 assert FILES.issubset(added)
 for name in added:
  if name.startswith(PREFIX)and name not in (PREFIX+'DAY_RAW.zip',PREFIX+'LOCAL_GATES.json'):continue
  b=git('show','HEAD:'+name);s=git('show',SOURCE_SEAL+':'+name)
  if name=='tests/macro_day11/source_guard.py':
   pattern=br"(?m)^SOURCE_SEAL='(?:[0-9a-f]{40}|UNSEALED)'$";b=re.sub(pattern,b"SOURCE_SEAL='ANCHOR'",b);s=re.sub(pattern,b"SOURCE_SEAL='ANCHOR'",s)
  assert b==s,('sealed source/owner changed',name)
 receipt=json.loads(git('show','HEAD:'+PREFIX+'LOCAL_GATES.json'));raw=git('show','HEAD:'+PREFIX+receipt['archive']);assert H(raw)==receipt['sha256']
 z=zipfile.ZipFile(io.BytesIO(raw));manifest=json.loads(z.read('manifest.json'));bodies={}
 for row in manifest['files']:
  b=z.read(row['member']);assert H(b)==row['sha256']and len(b)==row['bytes'];bodies[row['path']]=b
 rows=[row for opt in ('O0','O2')for row in json.loads(bodies[opt+'-build003/result.json'])['compile']]
 paths=sorted({row['source']for row in rows});packed=subprocess.check_output(['git','cat-file','--batch'],input=''.join('HEAD:'+p+'\n'for p in paths).encode(),env=env(),cwd=ROOT)
 current={};offset=0
 for name in paths:
  end=packed.index(b'\n',offset);header=packed[offset:end].split();assert len(header)==3 and header[1]==b'blob';n=int(header[2]);offset=end+1;current[name]=packed[offset:offset+n];offset+=n+1
 for row in rows:
  b=current[row['source']];assert row['source_sha256']in {H(b),H(b.replace(b'\n',b'\r\n'))},row['source'];assert row['command']['returncode']==0
 spec=importlib.util.spec_from_file_location('day11_native_audit',ROOT/'tests/macro_day11/audit.py');reader=importlib.util.module_from_spec(spec);spec.loader.exec_module(reader)
 checks={};readback=a.output.parent/'day11-readback'
 for opt in ('O0','O2'):
  prefix=opt+'-run003/';d=readback/opt;d.mkdir(parents=True,exist_ok=True)
  for name,b in bodies.items():
   if name.startswith(prefix)and('/'not in name[len(prefix):]):(d/name[len(prefix):]).write_bytes(b)
  checks[opt]=reader.inspect(d,bodies[opt+'-build003/input/material.bin'])
  r=json.loads(bodies[prefix+'result.json']);assert r['original_input_custody']['commit']=='610fb009199e047cb0d2c0810f40f95e9605ca37'
  custody=r['original_input_custody'];assert custody['record']['sha256']=='ebaf5c0483389eb2fd31f48410896cbbebd68a9406154c672588f87647697052'
  assert custody['record']['Windows_only']and not custody['record']['canonically_admitted']and custody['member']['path']=='O0/day.bin'
  assert H(bodies[prefix+'original-day.bin'])==custody['member']['sha256']
  build=json.loads(bodies[opt+'-build003/result.json']);assert H(bodies['final-executables/'+opt+'.exe'])==build['executable_sha256']
 assert checks['O0']['files']==checks['O2']['files']
 failed=json.loads(bodies['O0-run001/result.json']);assert not failed['complete']and failed['runs']['wet']['returncode']!=0 and 'DAY11_STEP'not in failed['runs']['wet']['stdout']
 failed=json.loads(bodies['O0-run002/result.json']);assert not failed['complete']and failed['runs']['wet']['returncode']==0 and failed['runs']['wet-two']['returncode']!=0
 result=dict(status='DAY11_CURRENT_SOURCE_AND_ORIGINAL_EVIDENCE_PASS',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),baseline=BASE,
  predecessor_production_files_literal=len(git('ls-tree','-r',BASE,'src/').splitlines()),all_predecessor_bodies_literal_except_explicit_dispatch_nav_insertions=True,
  source_or_HEAD_projected=False,raw_archive_sha256=H(raw),all_raw_members_verified=len(manifest['files']),independent_native_audit=checks,
  original_failures_preserved=True,compiler_executions=0,native_executions=0,MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,MACRO_SCIENTIFIC_EQUIVALENCE='NOT_QUALIFIED')
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='independent_native_audit'}))
if __name__=='__main__':main()
