"""Compile the smallest actual production material closure; no solver periods."""
from pathlib import Path
import argparse,hashlib,subprocess,shutil,time,json,re
ROOT=Path(__file__).resolve().parents[2]
BASE='89a1069f4df86b2d0503237491eb17c3a93d7ab7'
ORACLE='tests/fci/test_fci43_restricted_soil_temperature_independent.f90'
SOURCES=['src/transaction/mod_transaction_reference.f90','src/solver/mod_soil_water_solver_contract.f90','src/solver/mod_process_hydraulic_view.f90','src/process/mod_soil_temperature_contract.f90','src/process/mod_restricted_soil_temperature.f90']
H=lambda b:hashlib.sha256(b).hexdigest()
def run(output,opt):
 output.mkdir(exist_ok=False);compiler=Path(shutil.which('gfortran'));start=time.monotonic();events=[]
 git=lambda *a:subprocess.check_output(['git',*a],cwd=ROOT)
 old=git('cat-file','blob',BASE+':'+ORACLE);assert old.decode().replace('\r\n','\n')==(ROOT/ORACLE).read_text()
 source=old.decode()
 params=source[source.index('  integer, parameter :: n ='):source.index('  type(soil_temperature_parameters_t)')]
 oracle=source[source.index('  subroutine independent_devries('):source.index('  subroutine dense_solve(')]
 (output/'qualified_material_parameters.inc').write_text(params)
 (output/'qualified_material_oracle.inc').write_text(oracle)
 target='src/process/mod_restricted_soil_temperature.f90';before=git('cat-file','blob',BASE+':'+target).decode().replace('\r\n','\n');after=(ROOT/target).read_text()
 restored=after.replace('  public :: evaluate_soil_temperature_material\n','')
 first=restored.index('  ! Read-only nodal properties, independent of a thermal trial or legacy scratch.')
 last=restored.index('  subroutine evaluate_devries(',first)
 restored=restored[:first]+restored[last:];assert restored==before,'Existing complete production owner drifted'
 def call(cmd,label):
  t=time.monotonic();p=subprocess.run(list(map(str,cmd)),cwd=output,capture_output=True,timeout=45)
  (output/(label+'.stdout')).write_bytes(p.stdout);(output/(label+'.stderr')).write_bytes(p.stderr)
  events.append(dict(command=list(map(str,cmd)),wall_seconds=time.monotonic()-t,exit=p.returncode))
  assert p.returncode==0,p.stderr.decode(errors='replace');return p
 flags=['-'+opt,'-ffp-contract=off','-ffree-line-length-none','-fcheck=all']
 for i,name in enumerate(SOURCES+['tests/nomacro_energy11/material.f90']):call([compiler,*flags,'-I',output,'-J',output,'-c',ROOT/name],str(i))
 exe=output/'material.exe';call([compiler,*flags,'-o',exe,*[output/(Path(n).stem+'.o') for n in SOURCES],output/'material.o'],'link')
 result=call([exe],'material')
 assert b'REAL_MATERIAL_INTERFACE_INDEPENDENT_ORACLE_AND_ATOMIC_REFUSAL_PASS' in result.stdout
 q=dict(status='REAL_MATERIAL_INTERFACE_INDEPENDENT_ORACLE_AND_ATOMIC_REFUSAL_PASS',actual_source=git('rev-parse','HEAD').decode().strip(),optimization=opt,compiler=str(compiler),compiler_sha256=H(compiler.read_bytes()),compiler_version=subprocess.check_output([compiler,'--version']).decode(),module_compile_closure=SOURCES,production_modules=len(SOURCES),source_sha256={n:H((ROOT/n).read_bytes()) for n in SOURCES},existing_owner_whole_body_literal_after_exact_query_inverse=True,independent_oracle_source=ORACLE,independent_oracle_sha256=H(old),independent_oracle_extracted_body_sha256=H(oracle.encode()),events=events,wall_seconds=time.monotonic()-start,model_periods=0,canonical_admitted=False,whole_scientific_equivalence='NOT_QUALIFIED',excluded_tillage_bottom9_model_and_negative_selections=0)
 (output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:q[k] for k in ('status','production_modules','optimization','wall_seconds')}));return q
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output.resolve(),a.opt)

