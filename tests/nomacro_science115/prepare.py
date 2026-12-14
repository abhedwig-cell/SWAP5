"""Recover original negative inputs and output object, bind every actual SDK byte."""
import argparse,hashlib,json,sys
from contextlib import ExitStack
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R),str(R/'tests/nomacro_drainage')]
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from tests.nomacro_science71.git_bytes import git,H
BASE='155689b1e5048f1caaa51b1c627f0b097a8a320a';M='bd9b3b2e74e93fccb8bbcc8b06822efcd740f349'
J=Path('C:/Users/Veldh012/swap5-coverage-evidence/J_windows_provider')
CASE='gardner-snow-paired9-explicit-water'

def prepare(cache,out):
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');prepared=(J/'PREPARED.json').read_bytes();assert H(prepared)=='a2f529bc5d69c9e15bdda4c7aeb643a48685b50e10c2c1fce9eb639faf8a2da5';sdk=json.loads(prepared)
 def put(path,body):
  if path.exists():assert path.read_bytes()==body,('Partial retained cache differs',str(path))
  else:path.write_bytes(body)
 for name,sha in sdk['provider_files'].items():assert H((J/name).read_bytes())==sha,('Changed original SDK',name)
 compiler=Path('C:/msys64/ucrt64/bin/gfortran.exe');assert H(compiler.read_bytes())==sdk['toolchain']['gfortran']['sha256']=='d818d364c3f0a422fc195f80539554d4ea38fdcd719046771233dbac294bc371'
 original_main=(J/'build/swap-selected/swap_main.f90').read_bytes();put(cache/'original_swap_main.f90',original_main);bindings={};case=cache/'case';case.mkdir(exist_ok=True)
 with ExitStack() as stack:
  a=Archive(GitArchiveSource(R,BASE),'CLOSED_REFERENCE_STATE17_ORIGINAL_CSV_AND_FULL_CAUSAL_RAW_V1',stack);assert a.record['sha256']=='0f77f87d43a95720a034a02e70a1e4287c874a224a23ee07537b09a8becc9b7d';refs=json.loads(a.get('inherited-input-member-references.json'));full=json.loads(a.get('observations/closure17-reference-accepted-v1/full-period-RESULT.json'));old=Archive(GitArchiveSource(R,M),'CLOSED_GARDNER_STATE12_REPAIRED_LOCAL_AND_POSTIMAGES_RAW_V1',stack);assert old.record['sha256']=='280f57ca5554a5bcd746fa3cb56460da35c668952b52f64e267d6c7aba6a8089'
  selected=next(v for v in full['observations'] if v['case']==CASE and v['optimization']=='O0');prefix='observations/closure17-reference-accepted-v1/full-period-O0-'+CASE+'/'
  for name,sha in selected['input_inventory'].items():
   locator=refs[prefix+name];assert locator['git_source']==M and locator['archive_sha256']==old.record['sha256'];body=old.get(locator['member']);assert len(body)==locator['bytes'] and H(body)==locator['sha256']==sha;p=case/name;assert p.resolve().is_relative_to(case.resolve());p.parent.mkdir(parents=True,exist_ok=True);put(p,body);bindings['case/'+name]=dict(bytes=len(body),sha256=H(body),git_source=M,archive='CLOSED_GARDNER_STATE12_REPAIRED_LOCAL_AND_POSTIMAGES_RAW_V1',archive_sha256=old.record['sha256'],member=locator['member'])
  for name in ['swap_csv_output.o','swap_csv_output.f90']:
   logical='builds/closure17-reference-accepted-O0-v1/'+name;body=a.get(logical);put(cache/name,body);bindings[name]=dict(bytes=len(body),sha256=H(body),git_source=BASE,archive='CLOSED_REFERENCE_STATE17_ORIGINAL_CSV_AND_FULL_CAUSAL_RAW_V1',archive_sha256=a.record['sha256'],member=logical)
  receipt=cache/'ORIGINAL_STATE17_FULL_RECEIPT.json'
  if receipt.exists():assert json.loads(receipt.read_bytes())==selected
  else:receipt.write_text(json.dumps(selected,indent=2)+'\n')
 import re
 text=(case/'swap.swp').read_text(encoding='cp1252')
 base=(J/'build/swap-selected/swap_base.f90').read_text(encoding='cp1252').lower();assert re.search(r'integer,\s*save\s*::\s*swtill\s*=\s*0',base) and "if (rdinqr('swtill')) call rdsinr('swtill', 0, 1, swtill)" in base
 def selector(name):
  v=re.findall(r'(?mi)^\s*'+name+r'\s*=\s*([+-]?\d+)\b',text)
  if not v and name=='SWTILL':return 0
  assert len(v)==1;return int(v[0])
 assert selector('SWMACRO')==0 and selector('SWTILL')==0 and selector('SWBOTB')==9
 result=dict(status='ACTUAL_ORIGINAL_STATE17_NEGATIVE_INPUTS_OUTPUT_OBJECT_AND_ALL_J_SDK_BYTES_BOUND_NO_MODELS',actual_preparation_source=actor,case=CASE,sdk_prepared_sha256=H(prepared),sdk_provider_files=sdk['provider_files'],compiler=sdk['toolchain']['gfortran'],original_main_sha256=H(original_main),original_input_selectors=dict(SWMACRO=0,SWTILL=0,SWBOTB=9),retained_materialized=bindings,production_component_compiles=0,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 (cache/'MATERIALIZATION115.json').write_text(json.dumps(result,indent=2)+'\n');out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(dict(status=result['status'],sdk_files=len(sdk['provider_files']),retained_files=len(bindings),model_executions=0)));return result

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();prepare(a.cache,a.output)
