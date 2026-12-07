"""One real serialized worker, independent off/on/off physical owners.

This is reuse/isolation, not removal of stored macro water from a live owner.
The original real-MvG fixture's physical and returned-head/mass oracles remain.
"""
import argparse,json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tests/macro_core'))
from run import FC,sha
from command import command

def fixture():
 s=(ROOT/'tests/macro_core/priority04_core_case.f90').read_text()
 def replace(a,b,count=1):
  nonlocal s
  assert s.count(a)==count,(a,s.count(a));s=s.replace(a,b)
 replace('  implicit none','  use mod_fmr_macropore_core_profile\n  implicit none')
 replace('  parameters%macropore_active=.true.',"  call configure_fmr_macropore_core_operator(parameters%macropore,0,ok,hydraulic_potential_wall=.true.)\n  call require(ok,'integration05 explicit v5 physical contract')\n  parameters%macropore_active=.true.")
 replace('  call initialize_forcing(forcing)',"  call prepare_fmr_b110_default_mvg(parameters,ok)\n  call require(ok,'integration05 actual origin conductivity')\n  call initialize_forcing(forcing)")
 replace('  call backend%initialize(top)',"  call configure_fmr_macropore_core_iteration(policy,ok)\n  call require(ok,'integration05 unchanged coupled policy')\n  call backend%initialize(top)",2)
 s=s.replace('parameters%max_iterations=64','parameters%max_iterations=30').replace('p%max_iterations=64','p%max_iterations=30').replace('p%max_backtracking=24','p%max_backtracking=4').replace('p%min_step_duration=1.0e-12_real64','p%min_step_duration=1.0e-5_real64')
 replace("  if(trim(case_name)=='matrix-only')then","  if(trim(case_name)=='off-on-off')then\n    call composition()\n    stop\n  endif\n  if(trim(case_name)=='matrix-only')then")
 replace('  subroutine matrix_only()','  subroutine matrix_only(output_override)\n    character(len=*),intent(in),optional::output_override')
 replace('    call get_command_argument(2,output)\n    parameters%macropore_active',"    call get_command_argument(2,output)\n    if(present(output_override))output=output_override\n    parameters%macropore_active")
 extra='''  subroutine composition()
    type(fmr_b110_physical_parameters_t)::saved_parameters
    type(fmr_b110_physical_state_t)::saved_physical
    type(fmr_b110_physical_forcing_t)::saved_forcing
    type(fmr_template_t)::saved_template
    type(fmr_logical_column_t)::saved_column
    type(canonical_numerical_config_t)::saved_config
    character(1024)::prefix
    integer::status
    integer(int64)::revision
    call get_command_argument(2,prefix)
    saved_parameters=parameters;saved_physical=physical;saved_forcing=forcing
    saved_template=template;saved_column=column;saved_config=config
    ! Distinct immutable material declarations; no identity is rebound.
    parameters%parameter_set_id=saved_parameters%parameter_set_id+1000000_int64
    column%parameter_ref=2_int64
    call matrix_only(trim(prefix)//'-off-before.bin')
    parameters=saved_parameters;physical=saved_physical;forcing=saved_forcing
    template=saved_template;column=saved_column;config=saved_config
    call step(committed,0d0)
    call require(committed%current_revision()==1_int64,'actual coupled macro commit')
    call write_fmr_macropore_standard_restart(trim(prefix)//'-macro-before.bin',saved_column, &
      saved_template,saved_parameters%parameter_set_id,saved_parameters%macropore,committed,status)
    call require(status==MACRO_FILE_OK,'complete accepted macro owner before off')
    revision=committed%current_revision()
    parameters=saved_parameters;physical=saved_physical;forcing=saved_forcing
    template=saved_template;column=saved_column;config=saved_config
    parameters%parameter_set_id=saved_parameters%parameter_set_id+1000000_int64
    column%parameter_ref=2_int64
    call matrix_only(trim(prefix)//'-off-after.bin')
    call require(committed%current_revision()==revision,'off does not publish to macro owner')
    call write_fmr_macropore_standard_restart(trim(prefix)//'-macro-after.bin',saved_column, &
      saved_template,saved_parameters%parameter_set_id,saved_parameters%macropore,committed,status)
    call require(status==MACRO_FILE_OK,'complete retained macro owner after off')
    print '(a)','INTEGRATION05_SHARED_BACKEND_OFF_ON_OFF_PASS'
  end subroutine
'''
 replace('contains\n','contains\n'+extra)
 return s.replace('50800','51800')

def main():
 p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 prior=json.loads(a.cache.read_text());assert prior['complete']and sha(FC)==prior['compiler_sha256']
 out=a.output.resolve();build=a.build_dir.resolve()
 for d in (out,build):assert ROOT not in d.parents and d!=ROOT;d.mkdir(parents=True,exist_ok=False)
 generated=out/'composition.f90';generated.write_text(fixture())
 flags=[x for x in prior['flags']if not x.startswith(('-I','-J'))]+['-I'+str(build)]+[x for x in prior['flags']if x.startswith('-I')]+['-J'+str(build)]
 result=dict(source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),compiler_sha256=sha(FC),harness_sha256=sha(__file__),fixture_parent_sha256=sha(ROOT/'tests/macro_core/priority04_core_case.f90'),generated_source_sha256=sha(generated),flags=flags,objects=[],runs={},complete=False,canonical_admitted=False,MACRO_INTEGRATED_READY=False)
 def persist():(out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
 persist()
 for row in prior['objects'][:-1]:
  source=ROOT/row['source'];assert sha(source)==row['source_sha256']and sha(row['object'])==row['object_sha256'];result['objects'].append(dict(row,reused_verified=True))
 for source in (ROOT/'src/runtime/mod_fmr_macropore_core_profile.f90',generated):
  obj=build/(source.stem+'.o');c=command([FC,*flags,'-c',source,'-o',obj],build,20)
  row=dict(source=str(source),source_sha256=sha(source),compile=c);result['objects'].append(row);persist();assert c['returncode']==0,c;row.update(object=str(obj),object_sha256=sha(obj))
 exe=build/'composition.exe';rsp=build/'link.rsp';rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"'for x in [*flags,*[x['object']for x in result['objects']],'-o',exe]))
 result['link']=command([FC,'@'+str(rsp)],build,20);persist();assert result['link']['returncode']==0
 result.update(executable=str(exe),executable_sha256=sha(exe));persist()
 for label,args in [('direct-off',['matrix-only',out/'direct-off.bin']),('off-on-off',['off-on-off',out/'composition'])]:
  c=command([exe,*args],out,20);result['runs'][label]=c;persist();assert c['returncode']==0,c
 assert (out/'direct-off.bin').read_bytes()==(out/'composition-off-before.bin').read_bytes()==(out/'composition-off-after.bin').read_bytes()
 assert (out/'composition-macro-before.bin').read_bytes()==(out/'composition-macro-after.bin').read_bytes()
 assert 'INTEGRATION05_SHARED_BACKEND_OFF_ON_OFF_PASS'in result['runs']['off-on-off']['stdout']
 result.update(complete=True,off_physical_diagnostics_history_exact=True,macro_complete_owner_retained_exact=True,files={p.name:dict(bytes=p.stat().st_size,sha256=sha(p))for p in out.glob('*.bin')});persist();print('CURRENT_ONE_BACKEND_OFF_ON_OFF_PASS')
if __name__=='__main__':main()
