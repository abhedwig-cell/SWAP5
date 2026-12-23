"""Literal incumbent arithmetic with an explicit mapped-input composition seam."""
import json,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];BASE='b41d3e09f08b03a5a4af2bbd567a2c3b76d9e748'
DAY='src/adapter/mod_fmr_macropore_day_forcing11.f90';LAUNCH='tools/solute/run_water.py'
SEAL='e44f8953d29e42e32d013302215f7185702fb2b4'
PRODUCTION=(DAY,LAUNCH)+tuple('app/hybrid_water/'+n for n in('macro_phase11.f90','macro_phase11.py','macro_phase11_run.py','macro_phase11_build.py'))
FCI='.github/workflows/fci-canonical.yml';PUB='tests/nomacro_drainage/frost_publication_scope.py';JOINT='.github/workflows/joint-rc1-admission.yml'
FCI_OLD='          if [[ -f tests/nomacro_science54/verify.py ]]; then'
FCI_HOOK='''          if [[ -f tests/macro_phase11/verify.py ]]; then
            mkdir -p "$RUNNER_TEMP/modular-feedback"
            python3 -B tests/macro_phase11/verify.py --output "$RUNNER_TEMP/modular-feedback/macro-phase11.json"
          el'''
ARTIFACT='            ${{ runner.temp }}/modular-feedback/macro-phase11.json\n'
PREFLIGHT_OLD='              python3 -B tests/macro_zero10/selection_gate.py "$SWAP5_TEST_SELECTION_RECORD"'
PREFLIGHT_NEW='              python3 -B tests/macro_phase11/selection_gate.py "$SWAP5_TEST_SELECTION_RECORD"'
PUB_HOOK='''    if (Path(__file__).resolve().parents[2]/'tests/macro_phase11/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/macro_phase11/verify.py'
        spec=importlib.util.spec_from_file_location('macro_phase11_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
'''
JOINT_OLD="          if Path('tests/nomacro_science54/verify.py').is_file():"
JOINT_HOOK='''          if Path('tests/macro_phase11/verify.py').is_file():
              commands=[['tools/solute/test_release_source_identity.py'],['tests/macro_phase11/source.py'],['tests/release_consolidation01/mc_controls.py','--report',str(out/'MC_CONTROLS.json')],['tests/macro_phase11/verify.py','--output',str(out/'RESULT.json')]]
          el'''
HOOK="if __name__ == '__main__' and '--macro-v5-crop-phase' in sys.argv:\n    from macro_phase11 import main as macro_phase11_main\n    raise SystemExit(macro_phase11_main(sys.argv[1:]))\n"
def git(*args):
 env=dict(os.environ)
 if env.get('GITHUB_ACTIONS')=='true':env.pop('GIT_NO_LAZY_FETCH',None)
 else:env['GIT_NO_LAZY_FETCH']='1'
 return subprocess.check_output(['git',*args],cwd=ROOT,env=env)
def undo_day(body):
 replacements=[('subroutine prepare_macro_day_forcing11(directory,material_id,owner,forcing,until,status, &\n   prepared_config,prepared_material,prepared_first)','subroutine prepare_macro_day_forcing11(directory,material_id,owner,forcing,until,status)'),('  type(fmr_production_application_config_t),optional,intent(in)::prepared_config\n  type(mapped_v5_water_input_t),optional,intent(in)::prepared_material\n  type(mapped_v5_first_forcing_t),optional,intent(in)::prepared_first\n',''),('logical::ok,new_window,available,prepared','logical::ok,new_window,available'),('  prepared=present(prepared_config)\n  if(prepared.neqv.present(prepared_material))return\n  if(prepared.neqv.present(prepared_first))return\n',''),('  if(.not.ieee_is_finite(time).or.time<0d0.or.time>480d0)return\n  if(time<1d0.and..not.prepared)return\n  if(prepared)then\n   config=prepared_config;m=prepared_material;first=prepared_first\n   if(.not.m%ready.or..not.first%ready.or.m%material_id/=material_id)return\n   if(.not.allocated(config%tiles))return\n   if(size(config%tiles)/=1)return\n  else\n','  if(.not.ieee_is_finite(time).or.time<1d0.or.time>480d0)return\n'),("  call read_source_bound_v5_material(trim(directory)//'/material.bin',material_id,m,s);if(s/=0)return\n  endif","  call read_source_bound_v5_material(trim(directory)//'/material.bin',material_id,m,s);if(s/=0)return"),('  if(.not.prepared)then\n',''),("   trim(directory)//'/sources/andelst_meteo.998',paths,m,first,s);if(s/=0)return\n  endif","   trim(directory)//'/sources/andelst_meteo.998',paths,m,first,s);if(s/=0)return")]
 for new,old in replacements:assert body.count(new)==1,new;body=body.replace(new,old,1)
 return body
def check():
 assert not git('status','--porcelain=v1','--untracked-files=all')and not git('for-each-ref','--format=%(refname)','refs/replace')
 git('merge-base','--is-ancestor',BASE,'HEAD')
 assert undo_day(git('cat-file','blob','HEAD:'+DAY).decode()).encode()==git('cat-file','blob',BASE+':'+DAY)
 body=git('cat-file','blob','HEAD:'+LAUNCH).decode();assert body.count(HOOK)==1 and body.replace(HOOK,'',1).encode()==git('cat-file','blob',BASE+':'+LAUNCH)
 for name in PRODUCTION:assert git('cat-file','blob','HEAD:'+name)==git('cat-file','blob',SEAL+':'+name),('Changed sealed phase implementation',name)
 for name in(FCI,PUB,JOINT):
  body=git('cat-file','blob','HEAD:'+name).decode()
  if name==FCI:
   hook=FCI_HOOK+FCI_OLD[10:];assert body.count(hook)==1 and body.count(ARTIFACT)==1 and body.count(PREFLIGHT_NEW)==1;body=body.replace(hook,FCI_OLD,1).replace(ARTIFACT,'',1).replace(PREFLIGHT_NEW,PREFLIGHT_OLD,1)
  elif name==PUB:assert body.count(PUB_HOOK)==1;body=body.replace(PUB_HOOK,'',1)
  else:
   hook=JOINT_HOOK+JOINT_OLD[10:];assert body.count(hook)==1;body=body.replace(hook,JOINT_OLD,1)
  assert body.encode()==git('cat-file','blob',BASE+':'+name),('Closed routing inverse differs',name)
 for n in git('diff','--name-only',BASE,'HEAD').decode().splitlines():
  assert n in(*PRODUCTION,FCI,PUB,JOINT,'.github/workflows/macro-phase11.yml')or n.startswith(('tests/macro_phase11/','integration/macro-phase11/','docs/')),n
 return dict(actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),baseline=BASE,original_day_composition_inverse_exact=True,all_other_src_and_closed_owners_literal=True,default_dispatch_inverse_exact=True,native_calls=0,compiler_calls=0)
if __name__=='__main__':print(json.dumps(check(),indent=2))
