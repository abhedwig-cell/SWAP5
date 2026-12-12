"""Current WINDOW09 owner: exact producer inverse and actual original evidence."""
import argparse,hashlib,importlib.util,io,json,os,re,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='620cedde7ab87d857cfdd9f3cacfd4d5b1bb1f51'
SOURCE_SEAL='92abb10638f4ed7940168d86477bcb5d13219810'
PREFIX='integration/macro-window09/'
PRODUCER='src/adapter/mod_fmr_macropore_public_input08.f90'
OLD=b'    ! Scope is the first source window; clock subtraction is explicit.\n    window_end=f%source_endpoint-m%values(1)\n'
NEW=b'    ! The first source query is clipped at this exact declared local DTMAX.\n    ! Subtracting the large calendar origin invents an incomplete tiny tail.\n    window_end=m%values(3)\n'
FCI='.github/workflows/fci-canonical.yml'
HOOK='''if [[ -f tests/macro_window09/source_guard.py ]]; then
            mkdir -p "$RUNNER_TEMP/modular-feedback"
            python3 -B tests/macro_window09/source_guard.py --output "$RUNNER_TEMP/modular-feedback/macro-window09.json"
          el'''
NAV='  - Macro source window: science/MACRO_V5_SOURCE_WINDOW09.md\n'
FILES={'src/adapter/mod_fmr_macropore_source_window09.f90','app/hybrid_water/macro_window09.py','app/hybrid_water/macro_window09.f90',
 '.github/workflows/macro-window09.yml','docs/science/MACRO_V5_SOURCE_WINDOW09.md'}
def env():
 e={**os.environ}
 if e.get('GITHUB_ACTIONS')=='true':e.pop('GIT_NO_LAZY_FETCH',None)
 else:e['GIT_NO_LAZY_FETCH']='1'
 return e
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT,env=env())
def H(b):return hashlib.sha256(b).hexdigest()
def batch(paths):
 paths=sorted(set(paths));assert all(re.fullmatch(r'[A-Za-z0-9_./-]+',p)for p in paths)
 raw=subprocess.check_output(['git','cat-file','--batch'],input=''.join('HEAD:'+p+'\n'for p in paths).encode(),cwd=ROOT,env=env())
 bodies={};offset=0
 for path in paths:
  end=raw.index(b'\n',offset);header=raw[offset:end].split();assert len(header)==3 and header[1]==b'blob'
  size=int(header[2]);offset=end+1;bodies[path]=raw[offset:offset+size];offset+=size;assert raw[offset:offset+1]==b'\n';offset+=1
 assert offset==len(raw);return bodies
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 assert not git('status','--porcelain=v1','--untracked-files=all');assert not git('for-each-ref','--format=%(refname)','refs/replace')
 git('merge-base','--is-ancestor',BASE,'HEAD');assert SOURCE_SEAL!='0'*40;git('merge-base','--is-ancestor',SOURCE_SEAL,'HEAD')
 added=[]
 for line in git('diff','--name-status',BASE,'HEAD').decode().splitlines():
  status,name=line.split('\t')
  if name==PRODUCER:
   b=git('show','HEAD:'+name);assert status=='M'and b.count(NEW)==1 and b.replace(NEW,OLD,1)==git('show',BASE+':'+name)
  elif name==FCI:
   b=git('show','HEAD:'+name).decode();artifact='            ${{ runner.temp }}/modular-feedback/macro-window09.json\n'
   assert status=='M'and b.count(HOOK)==1 and b.count(artifact)==1 and b.replace(HOOK,'',1).replace(artifact,'',1)==git('show',BASE+':'+name).decode()
  elif name=='mkdocs.yml':
   b=git('show','HEAD:'+name).decode();assert status=='M'and b.count(NAV)==1 and b.replace(NAV,'',1)==git('show',BASE+':'+name).decode()
  else:
   assert status=='A'and(name in FILES or name.startswith(('tests/macro_window09/',PREFIX))),line;added.append(name)
 assert FILES.issubset(added)
 for name in [PRODUCER,*added]:
  if name.startswith(PREFIX)and name not in (PREFIX+'LOCAL_GATES.json',PREFIX+'WINDOW_RAW.zip'):continue
  b=git('show','HEAD:'+name);s=git('show',SOURCE_SEAL+':'+name)
  if name=='tests/macro_window09/source_guard.py':
   pattern=br"(?m)^SOURCE_SEAL='[0-9a-f]{40}'$";b=re.sub(pattern,b"SOURCE_SEAL='ANCHOR'",b);s=re.sub(pattern,b"SOURCE_SEAL='ANCHOR'",s)
  assert b==s,('sealed source/owner changed',name)
 receipt=json.loads(git('show','HEAD:'+PREFIX+'LOCAL_GATES.json'));raw=git('show','HEAD:'+PREFIX+receipt['archive']);assert H(raw)==receipt['sha256']
 z=zipfile.ZipFile(io.BytesIO(raw));manifest=json.loads(z.read('manifest.json'));bodies={}
 for row in manifest['files']:
  b=z.read(row['member']);assert H(b)==row['sha256']and len(b)==row['bytes'];bodies[row['path']]=b
 compile_rows=[]
 for opt in ('O0','O2'):
  for kind in ('clock001','producer002','window004'):compile_rows.extend(dict(row,evidence_role=kind)for row in json.loads(bodies[opt+'-'+kind+'/result.json'])['compile'])
 compiled=batch(row['source']for row in compile_rows);old_producer=git('show',BASE+':'+PRODUCER)
 for row in compile_rows:
  b=compiled[row['source']];allowed={H(b),H(b.replace(b'\n',b'\r\n'))}
  if row['source']==PRODUCER and row['evidence_role']=='clock001':allowed|={H(old_producer),H(old_producer.replace(b'\n',b'\r\n'))}
  assert row['source_sha256']in allowed,row['source'];assert row['command']['returncode']==0
 spec=importlib.util.spec_from_file_location('window09_native_audit',ROOT/'tests/macro_window09/audit.py');reader=importlib.util.module_from_spec(spec);spec.loader.exec_module(reader)
 checks={};readback=a.output.parent/'window09-readback'
 for opt in ('O0','O2'):
  prefix=opt+'-window-run004/';r=json.loads(bodies[prefix+'result.json']);assert r['complete']and len(r['runs'])==7
  assert all(c['returncode']==0 and c['limit_seconds']==20 and c['seconds']<=20 for c in r['runs'].values())
  directory=readback/opt;directory.mkdir(parents=True,exist_ok=True)
  (directory/'result.json').write_bytes(bodies[prefix+'result.json'])
  for name in r['files']:(directory/name).write_bytes(bodies[prefix+name])
  checks[opt]=reader.inspect(directory,bodies[opt+'-window004/input/material.bin'])
  original=bodies[opt+'-clock-proof/original.bin'];assert H(original)=='a3dbc5f83001cf5524c5b44333eb64abe565456459bbd0d6ed9ea92908c67548'
  assert bodies[opt+'-clock-proof/retained.bin']==original
  proof=json.loads(bodies[opt+'-clock-proof/result.json']);assert proof['complete']and proof['native']['returncode']==0 and proof['native']['limit_seconds']==20 and proof['native']['seconds']<=20
  producer=json.loads(bodies[opt+'-corrected-producer/result.json']);assert producer['complete']and producer['native']['returncode']==0 and producer['native']['limit_seconds']==20 and producer['native']['seconds']<=20
  import struct
  words=lambda b:struct.unpack('<'+'q'*((len(b)-4)//8),b[:-4])
  ow=words(original);nw=words(bodies[opt+'-corrected-producer/corrected.bin']);assert [i for i,(x,y)in enumerate(zip(ow,nw))if x!=y]==[3181]
  public=json.loads(bodies[opt+'-public/result.json']);assert public['complete']and public['old_refusal_no_partial_output']
  assert all(c['limit_seconds']==20 and c['seconds']<=20 and not c['censored']for c in public['runs'].values())
  assert public['runs']['wet']['returncode']==0 and public['runs']['old-refusal']['returncode']!=0
  cold=json.loads(bodies[opt+'-producer-cold/result.json']);assert cold['complete']and cold['native']['returncode']==0 and cold['native']['limit_seconds']==20 and cold['native']['seconds']<=20
  assert bodies[opt+'-producer-cold/cold.bin']==bodies[opt+'-corrected-producer/corrected.bin']
 assert checks['O0']['files']==checks['O2']['files']
 result=dict(status='WINDOW09_CURRENT_SOURCE_AND_ORIGINAL_EVIDENCE_PASS',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),
  baseline=BASE,existing_production_files_exact_except_explicit_producer_inverse=len(git('ls-tree','-r',BASE,'src/').splitlines())-1,
  producer_whole_inverse_exact=True,all_other_predecessor_bodies_literal=True,source_or_HEAD_projected=False,
  raw_archive_sha256=H(raw),all_raw_members_verified=len(manifest['files']),independent_native_audit=checks,
  compiler_executions=0,native_executions=0,MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,MACRO_SCIENTIFIC_EQUIVALENCE='NOT_QUALIFIED')
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
