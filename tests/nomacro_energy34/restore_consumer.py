"""Additional native decoder controls on unchanged original CI executables.

No recompilation or repetition of any accepted scientific model day.
"""
import argparse,hashlib,json,pathlib,shutil,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy34.decoder import run as decoder
H=lambda b:hashlib.sha256(b).hexdigest()
BASE='d3371a24dfde57df504fb4dd2d59c27bc7093b07'
ADDED={'tests/nomacro_energy34/decoder.py','tests/nomacro_energy34/read_http.py','tests/nomacro_energy34/restore_consumer.py','.github/workflows/nomacro-energy34-restore.yml','integration/nomacro-energy34/ORIGINAL_NATIVE_INPUTS.json'}
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def tree(ref):return {n:h for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for h,n in [row.split(b'\t',1)]}
def run(original,context,output):
 assert not git('status','--porcelain=v1','--untracked-files=all') and not git('for-each-ref','--format=%(refname)','refs/replace')
 old,current=tree(BASE),tree('HEAD')
 for n,h in old.items():assert current.get(n)==h,n
 assert {n.decode() for n in set(current)-set(old)}==ADDED
 manifest=json.loads((ROOT/'integration/nomacro-energy34/ORIGINAL_NATIVE_INPUTS.json').read_bytes());assert manifest['original_source']==BASE and manifest['original_run']==48218157890
 record=manifest['contexts'][context];actual={p.relative_to(original).as_posix():dict(bytes=p.stat().st_size,sha256=H(p.read_bytes())) for p in original.rglob('*') if p.is_file()};assert actual==record['files']
 build=json.loads((original/'build/BUILD.json').read_bytes());pin=H(pathlib.Path(shutil.which('gfortran')).read_bytes());assert pin==build['compiler_sha256']
 if sys.platform!='win32':
  for name in ['energy34-donor','day_kernel']:
   p=original/'build'/name;p.chmod(p.stat().st_mode|0o111)
 output.mkdir(exist_ok=False)
 source=dict(status='EXACT_ORIGINAL_E34_SCIENTIFIC_INPUTS_AND_WHOLE_SCIENCE_TREE_LITERAL_ONLY_ZERO_DAY_CONSUMER_ADDED',actual_head=git('rev-parse','HEAD').decode().strip(),original_source=BASE,original_run=manifest['original_run'],original_artifact=record['artifact'],original_HTTP_sha256=record['original_HTTP_sha256'],original_input_files=len(actual),actual_new_paths=sorted(ADDED),old_entries_preserved=len(old),compiler_sha256=pin,optimization=build['optimization'],compiler_executions=0,model_day_executions=0,old_owner_executed=False,old_owner_HEAD_projected=False,excluded_pair_actual_selections=0)
 (output/'SOURCE.json').write_text(json.dumps(source,indent=2)+'\n')
 r=decoder(original/'build',original/'scenario/case',original/'scenario/energy34.dat',original/'full',output/'controls')
 assert actual=={p.relative_to(original).as_posix():dict(bytes=p.stat().st_size,sha256=H(p.read_bytes())) for p in original.rglob('*') if p.is_file()}
 r.update(original_scientific_source=BASE,original_native_artifact=record['artifact'],original_HTTP_sha256=record['original_HTTP_sha256'],original_input_files=len(actual),all_original_input_bytes_unchanged=True,compiler_sha256=pin,optimization=build['optimization'])
 (output/'RESULT.json').write_text(json.dumps(r,indent=2)+'\n');print({k:v for k,v in r.items() if k!='controls'});return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--original',type=pathlib.Path,required=True);p.add_argument('--context',required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();run(a.original,a.context,a.output)
