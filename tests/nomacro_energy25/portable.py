"""Reuse actual E24 native objects; compile only a new neutral caller/observer."""
import argparse,hashlib,io,json,shutil,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy25.inspect_retained import archive,DATA,SHA
from tests.nomacro_energy25.run import run
H=lambda b:hashlib.sha256(b).hexdigest()
PINS={('3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e','O0'):('16171213810','c2292b47229a4ebda042ad268a58e47fb260e0b792a163a2e7c8d67746897055'),('3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e','O2'):('16172435615','7fb5d8ab33492f2fc18ecaab6f4e88aa292d54879e89baa874aa6327ad44d41e'),('863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6','O0'):('16172280379','56286f591d705f2b01b5a71477c705b4c9a26644688713e48349702014232cc5'),('863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6','O2'):('16171756361','b1ade1142b73168f0b721e425bdd7ac1d8fb639703e24c72874191f96bd64d24')}
def main(output,opt):
 output.mkdir(exist_ok=False);pin=H(Path(shutil.which('gfortran')).read_bytes());artifact,expected=PINS[(pin,opt)]
 # Identity is the original compiled producer, never rewritten to this HEAD.
 outer=archive();body=outer.read('audit/'+artifact+'.zip');assert len(expected)==64 and H(body)==expected
 inner=zipfile.ZipFile(io.BytesIO(body));assert inner.testzip() is None;files={}
 for name in inner.namelist():
  if name.endswith('/'):continue
  wanted=(name.startswith('native/energy/') and name.endswith(('.o','.mod','BUILD.json'))) or name.startswith(('native/provider/build/swap-obj/','native/provider/build/ttutil-obj/')) or name in ('native/provider/build/swap-src/SWAP/temperature.f90','native/provider/build/swap-src/SWAP/tridag.f90','native/provider/PREPARED.json')
  if not wanted:continue
  path=Path(name);assert not path.is_absolute() and '..' not in path.parts
  b=inner.read(name);target=output/'reused'/path;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b);files[name]=dict(bytes=len(b),sha256=H(b))
 receipt=dict(original_data=DATA,original_RAW_sha256=SHA,original_HTTP_artifact=artifact,original_HTTP_sha256=expected,original_compiled_source='9a801a7e0fcb687f9c561612b8551f6c002a53a1',actual_method_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),optimization=opt,compiler_sha256=pin,files=files,production_source_compiles=0,original_legacy_compiles=0,old_project_periods_repeated=0)
 (output/'REUSED.json').write_text(json.dumps(receipt,indent=2)+'\n')
 bundle=output/'reused/native/energy';provider=output/'reused/native/provider/build'
 first=run(output/'bottom1',bundle,provider,1);second=run(output/'bottom2',bundle,provider,2,output/'bottom1')
 result=dict(status='NATIVE_PRIVATE_BYTE_CHANGE_WITH_EXACT_ACCEPTED_RETRY_AND_POISON_INDEPENDENCE',optimization=opt,compiler_sha256=pin,actual_source=receipt['actual_method_source'],original_producer=receipt['original_compiled_source'],reused=H((output/'REUSED.json').read_bytes()),bottom_results={str(k):H((output/('bottom'+str(k))/'RESULT.json').read_bytes()) for k in (1,2)},strict_all_private_bytes_restored=False,source_workspace_ownership_not_yet_admitted=True,production_source_compiles=0,original_legacy_compiles=0,original_project_periods_executed=0,new_neutral_Fortran_callers_compiled=1,new_C_units_compiled=2,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();main(a.output.resolve(),a.opt)
