"""Actual current source and original Windows wet-day evidence; no model replay."""
import argparse,hashlib,io,json,os,re,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='bea0a3188afb3197395a4c1ea59acb6819438c25'
SOURCE_SEAL='8a2c40274dc9866f81b45993c0644ad2f936f381'
PREFIX='integration/macro-wet12/'
HOOK='''if [[ -f tests/macro_wet12/source_guard.py ]]; then
            mkdir -p "$RUNNER_TEMP/modular-feedback"
            python3 -B tests/macro_wet12/source_guard.py --output "$RUNNER_TEMP/modular-feedback/macro-wet12.json"
          el'''
ARTIFACT='            ${{ runner.temp }}/modular-feedback/macro-wet12.json\n'
NAV='  - Macro full wet day: science/MACRO_V5_FULL_WET_DAY12.md\n'
FILES={'app/hybrid_water/macro_wet12.f90','.github/workflows/macro-wet12.yml','docs/science/MACRO_V5_FULL_WET_DAY12.md'}
FROZEN={'UNCACHED_RAW.zip','CACHED_RAW.zip','UNCACHED_RECORD.json','QUALIFICATION.json','RAW_CUSTODY.json'}
def env():
 e={**os.environ}
 if e.get('GITHUB_ACTIONS')=='true':e.pop('GIT_NO_LAZY_FETCH',None)
 else:e['GIT_NO_LAZY_FETCH']='1'
 return e
def git(*a):return subprocess.check_output(['git',*a],env=env(),cwd=ROOT)
H=lambda b:hashlib.sha256(b).hexdigest()
def batch(names):
 packed=subprocess.check_output(['git','cat-file','--batch'],input=''.join('HEAD:'+p+'\n'for p in names).encode(),env=env(),cwd=ROOT);bodies={};offset=0
 for name in names:
  end=packed.index(b'\n',offset);header=packed[offset:end].split();assert len(header)==3 and header[1]==b'blob';n=int(header[2]);offset=end+1;bodies[name]=packed[offset:offset+n];offset+=n+1
 return bodies
def archive(name,sha):
 raw=git('show','HEAD:'+PREFIX+name);assert H(raw)==sha
 with zipfile.ZipFile(io.BytesIO(raw))as z:
  rows=json.loads(z.read('manifest.json'))['files'];bodies={}
  for row in rows:
   b=z.read(row['member']);assert H(b)==row['sha256']and len(b)==row['bytes'];bodies[row['path']]=b
 return bodies,len(rows)
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();added=[]
 for line in git('diff','--name-status',BASE,'HEAD').decode().splitlines():
  status,name=line.split('\t');b=git('show','HEAD:'+name)
  if name=='.github/workflows/fci-canonical.yml':
   text=b.decode();assert status=='M'and text.count(HOOK)==1 and text.count(ARTIFACT)==1 and text.replace(HOOK,'',1).replace(ARTIFACT,'',1)==git('show',BASE+':'+name).decode()
  elif name=='mkdocs.yml':
   text=b.decode();assert status=='M'and text.count(NAV)==1 and text.replace(NAV,'',1)==git('show',BASE+':'+name).decode()
  else:assert status=='A'and(name in FILES or name.startswith(('tests/macro_wet12/',PREFIX))),line;added.append(name)
 assert FILES.issubset(added)
 for name in added:
  if name.startswith(PREFIX)and name[len(PREFIX):]not in FROZEN:continue
  b=git('show','HEAD:'+name);s=git('show',SOURCE_SEAL+':'+name)
  if name=='tests/macro_wet12/source_guard.py':
   pattern=br"(?m)^SOURCE_SEAL='(?:[0-9a-f]{40}|UNSEALED)'$";b=re.sub(pattern,b"SOURCE_SEAL='ANCHOR'",b);s=re.sub(pattern,b"SOURCE_SEAL='ANCHOR'",s)
  assert b==s,('sealed source/owner changed',name)
 cached,nc=archive('CACHED_RAW.zip','9bbf1d0fc4a1ae5b4fe3d0f52aee071685672add29caddd1a1cecdf30ca2e583')
 uncached,nu=archive('UNCACHED_RAW.zip','cd407f4548a5838f2da5b861278b570d7c5615ff31ed4cf67b973fd884852a2a')
 audit=json.loads(cached['INDEPENDENT_AUDIT.json']);assert audit['all_complete_O0_O2_and_original_uncached_O2_native_images_exact']and audit['original_O0_uncached_censor_retained_not_PASS']
 rows=[row for opt in ('O0','O2')for row in json.loads(cached[opt+'-build004/result.json'])['compile']];current=batch(sorted({row['source']for row in rows}))
 for row in rows:
  b=current[row['source']];assert row['source_sha256']in {H(b),H(b.replace(b'\n',b'\r\n'))},row['source'];assert row['command']['returncode']==0
 sets={}
 for opt in ('O0','O2'):
  prefix=opt+'-cached/';r=json.loads(cached[prefix+'result.json']);sets[opt]=r
  assert r['qualification']=='LOCAL_FULL_WET_DAY_AND_OWN_COLD_PASS'and r['input_custody']['commit']=='903b5720defd8a175d4a96cfbb84fadd855c8eb8'
  for label,c in r['runs'].items():assert c['returncode']==0 and not c['censored']and c['seconds']<=20 and c['limit_seconds']==20 and c['deadline_includes_process_creation']
  for name,report in r['native_files'].items():assert H(cached[prefix+name])==report['sha256']
  assert cached[prefix+'day.bin']==cached[prefix+'cold.bin']
  assert r['source_windows']==23 and r['outer_steps']==505 and abs(r['full_day_independent_mass_residual_cm'])<=1e-9
  assert H(cached['executed-control/run.py'])==r['runs']['primary']['executed_runner_sha256']
  assert H(cached['final-executables/'+opt+'.exe'])==r['executable_sha256']
 assert sets['O0']['native_files']==sets['O2']['native_files']==json.loads(uncached['O2-route/result.json'])['native_files']
 negative=json.loads(uncached['O0-route/result.json']);assert negative['qualification']=='CENSORED_NOT_QUALIFIED'and negative['runs']['primary']['censored']and negative['cold_route']=='NOT_EXECUTED_AFTER_UNSUCCESSFUL_PRIMARY'
 result=dict(status='WET12_CURRENT_SOURCE_AND_ORIGINAL_WINDOWS_EVIDENCE_PASS',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),baseline=BASE,
  predecessor_production_files_literal=len(git('ls-tree','-r',BASE,'src/').splitlines()),all_predecessor_bodies_literal_except_explicit_dispatch_nav_insertions=True,
  all_Windows_compiled_macro_dependency_images_match_current_HEAD=True,source_or_HEAD_projected=False,all_original_raw_members_verified=nc+nu,
  original_censor_preserved_not_PASS=True,independent_Windows_audit=audit,compiler_executions=0,native_executions=0,
  MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,MACRO_SCIENTIFIC_EQUIVALENCE='NOT_QUALIFIED')
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='independent_Windows_audit'}))
if __name__=='__main__':main()
