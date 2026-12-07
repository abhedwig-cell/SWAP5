"""Exact whole-predecessor preservation; no predecessor-owner HEAD projection."""
import argparse,hashlib,io,json,os,re,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='a20d2a2f62c7d7e261892d051c41a02d36c9ed64'
SOURCE_SEAL='ea81ddf7e81f27cfc296be6e13de48cdaa959fed'
FILES={'app/hybrid_water/macro_public08.py','app/hybrid_water/macro_public08.f90',
 'src/adapter/mod_fmr_macropore_public_input08.f90'}
PREFIXES=('tests/macro_public08/','integration/macro-public08/')
FCI='.github/workflows/fci-canonical.yml'
HOOK='''if [[ -f tests/macro_public08/source_guard.py ]]; then
            mkdir -p "$RUNNER_TEMP/modular-feedback"
            python3 -B tests/macro_public08/source_guard.py --output "$RUNNER_TEMP/modular-feedback/macro-public08.json"
          el'''
NAV='  - Macro v5 public bootstrap: science/MACRO_V5_PUBLIC_BOOTSTRAP08.md\n'
def git(*a):
 env={**os.environ}
 if env.get('GITHUB_ACTIONS')=='true':env.pop('GIT_NO_LAZY_FETCH',None)
 else:env['GIT_NO_LAZY_FETCH']='1'
 return subprocess.check_output(['git',*a],cwd=ROOT,env=env)
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 assert not git('status','--porcelain=v1','--untracked-files=all')
 assert not git('for-each-ref','--format=%(refname)','refs/replace')
 git('merge-base','--is-ancestor',BASE,'HEAD')
 rows=git('diff','--name-status',BASE,'HEAD').decode().splitlines();added=[]
 for row in rows:
  status,name=row.split('\t')
  if name in (FCI,'mkdocs.yml'):
   assert status=='M'
   current=git('show','HEAD:'+name).decode();parent=git('show',BASE+':'+name).decode()
   if name==FCI:
    artifact='            ${{ runner.temp }}/modular-feedback/macro-public08.json\n'
    assert current.count(HOOK)==1 and current.count(artifact)==1
    assert current.replace(HOOK,'',1).replace(artifact,'',1)==parent
   else:assert current.count(NAV)==1 and current.replace(NAV,'',1)==parent
   continue
  assert status=='A'and(name in FILES or name.startswith(PREFIXES)or name in ('.github/workflows/macro-public08.yml','docs/science/MACRO_V5_PUBLIC_BOOTSTRAP08.md')),row
  added.append(name)
 assert FILES.issubset(added)
 # These production input paths must never import test preparation/oracle state.
 for path in FILES:
  body=git('show','HEAD:'+path).lower()
  for word in (b'tests/',b'initial-context.bin',b'first-request.bin',b'509801',b'original_packet'):
   assert word not in body,(path,word)
 assert SOURCE_SEAL!='0'*40
 git('merge-base','--is-ancestor',SOURCE_SEAL,'HEAD')
 for name in added:
  if name.startswith('integration/macro-public08/')and name not in ('integration/macro-public08/LOCAL_GATES.json','integration/macro-public08/PUBLIC_RAW.zip'):continue
  current=git('show','HEAD:'+name);sealed=git('show',SOURCE_SEAL+':'+name)
  if name=='tests/macro_public08/source_guard.py':
   pattern=br"(?m)^SOURCE_SEAL='[0-9a-f]{40}'$";current=re.sub(pattern,b"SOURCE_SEAL='ANCHOR'",current);sealed=re.sub(pattern,b"SOURCE_SEAL='ANCHOR'",sealed)
  assert current==sealed,('sealed source/owner changed',name)
 H=lambda b:hashlib.sha256(b).hexdigest()
 receipt=json.loads(git('show','HEAD:integration/macro-public08/LOCAL_GATES.json'))
 raw=git('show','HEAD:integration/macro-public08/PUBLIC_RAW.zip');assert H(raw)==receipt['sha256']
 z=zipfile.ZipFile(io.BytesIO(raw));manifest=json.loads(z.read('manifest.json'));bodies={}
 for row in manifest['files']:
  b=z.read(row['member']);assert H(b)==row['sha256']and len(b)==row['bytes'];bodies[row['path']]=b
 sys.path.insert(0,str(ROOT/'tests/macro_public08'));from audit import audit
 checks={};readback=a.output.parent/'public08-readback'
 for opt in ('O0','O2'):
  prefix=opt+'-007/';r=json.loads(bodies[prefix+'result.json']);assert r['complete']
  assert all(q['returncode']==0 and q['limit_seconds']==20 and q['seconds']<=20 for q in r['runs'].values())
  for row in r['compile']:
   b=git('show','HEAD:'+row['source']);assert row['source_sha256']in {H(b),H(b.replace(b'\n',b'\r\n'))},row['source']
  folder=readback/opt;(folder/'input').mkdir(parents=True,exist_ok=True)
  (folder/'input/material.bin').write_bytes(bodies[prefix+'input/material.bin'])
  (folder/'result.json').write_bytes(bodies[prefix+'result.json'])
  for name in r['outputs']:(folder/name).write_bytes(bodies[prefix+name])
  checks[opt]=audit(folder)
  neg=json.loads(bodies[opt+'-refusals002/result.json']);assert neg['complete']and neg['no_partial_publication']and len(neg['runs'])==5
 assert checks['O0']['files']==checks['O2']['files']
 old=git('ls-tree','-r',BASE,'src/').splitlines()
 result=dict(status='PUBLIC08_EXACT_PREDECESSOR_SOURCE_PASS',actual_head=git('rev-parse','HEAD').decode().strip(),baseline=BASE,
  actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),old_production_files_exact=len(old),
  added_paths=added,source_or_HEAD_projected=False,native_executions=0,compiler_executions=0,
  canonical_admitted=False,MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,
  local_archive_sha256=H(raw),all_raw_members_verified=len(manifest['files']),independent_native_audit=checks)
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
