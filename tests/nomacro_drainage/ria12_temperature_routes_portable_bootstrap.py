"""Restore accepted original Ubuntu provider and reader without source/BUILD rebinding."""
from contextlib import ExitStack
from pathlib import Path
import argparse,hashlib,json,os,subprocess,sys
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
import user_prepare
from experimental_project import load
from daily_host import build as emit
BASE='49ce65ebbba6791eb1a9790295ea7ae28d507e4a'
ORIGINAL_PRODUCER='b5c49d1888e8f79fca53e1a80d7657cee3d11549'
EXPECTED={'O0':'22f5ebcebfa36b9871ba9514e407ecb9b608b513033926cfb171282d84307360','O2':'18cd7464f5c05e99bbdc5b120cece1440b32089cad103bfb18ae9c2c78fb68cd'}
sha=lambda b:hashlib.sha256(b).hexdigest()

def native_parent(raw):
 edits=[
  (b"if(swsnow/=0.or.swcalt/=0)error stop 'Foreign active RIA NoHeat composition'",b"if(HeatOn.or.swsnow/=0.or.swcalt/=0)error stop 'Foreign active RIA NoHeat composition'"),
  (b"if(swhea/=1.or.(swcalt/=1.and.swcalt/=2).or.swdra/=1.or.swbotb/=6)error stop 'Foreign active RIA heat composition'",b"if(swhea/=1.or.swcalt/=2.or.swdra/=1.or.swbotb/=6)error stop 'Foreign active RIA numerical heat composition'"),
 ]
 for after,before in edits:
  assert raw.count(after)==1
  raw=raw.replace(after,before,1)
 frozen=subprocess.check_output(['git','show',ORIGINAL_PRODUCER+':app/hybrid_water/ria12_active_native.f90'],cwd=R)
 assert raw==frozen,'Changed native body beyond declared domain permission guards'
 return raw

def main():
 p=argparse.ArgumentParser();p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--admission-source',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
 receipt=json.loads(git('show',a.admission_source+':integration/f-ci/nomacro-complete01/RIA12_ACTIVE_CONSTITUTIVE23_MERGE_RECEIPT_V1.json'))
 assert receipt['actual_merge']==BASE and receipt['canonical_admission'] is True and receipt['coadmission']['contexts']==1644
 assert not git('diff','--name-only',ORIGINAL_PRODUCER,head,'--','app/hybrid_water/user_prepare.py','tools/vq/b0_source_runner.py','tools/solute/prepare_saltfarm.py','reference/swap-4.3.1/source-archives','tests/nomacro_drainage/ria12_active_input_reference.f90','tests/nomacro_drainage/ria12_active_component.py','reference/swap-4.3.1/patches/NOMACRO-RIA12-ACTIVE-CONSTITUTIVE-01')
 temporary=Path(os.environ['RUNNER_TEMP']).resolve();assert str(temporary)=='/home/runner/work/_temp'
 provider=temporary/'provider';proof=temporary/'proof';a.output.mkdir()
 assert not provider.exists() and not proof.exists()
 copied={}
 with ExitStack() as stack:
  archive=Archive(GitArchiveSource(R,BASE),'RIA12_ACTIVE_CONSTITUTIVE23_FIRST_UBUNTU_'+a.optimization+'_ORIGINAL_V1',stack)
  assert archive.record['sha256']==EXPECTED[a.optimization]
  component=json.loads(archive.get('component/RESULT.json'));oracle=json.loads(archive.get('reader/RESULT.json'))
  original_inputs=json.loads(archive.get('inputs/SOURCE.json'));mean2=[v for v in original_inputs['records'] if v['mean']==2];assert len(mean2)==30
  inherited_cases={v['case'] for v in mean2}
  assert component['actual_observer']==oracle['actual_source']==ORIGINAL_PRODUCER
  assert component['optimization']==oracle['optimization']==a.optimization
  assert component['whole_original_module_inverse'] and component['all_other_original_rows_exact']
  assert component['unchanged_original_physical_branch_rows']==6960 and component['declared_positive_pressure_reference_correction_rows']==48
  assert archive.get('component/ria12_active_component.py')==(R/'tests/nomacro_drainage/ria12_active_component.py').read_bytes()
  driver=(R/'tests/nomacro_drainage/ria12_active_input_reference.f90').read_bytes()
  assert sha(driver)==oracle['actual_driver_raw_sha256'] and archive.get('reader/ria12_active_input_reference.f90')==driver
  assert component['actual_compiler']['sha256']==user_prepare.toolchain()['gfortran']['sha256']
  for name in sorted(archive.names):
   target=None
   if name.startswith('original-provider/'):target=provider/name.removeprefix('original-provider/')
   elif name.startswith('reader/'):target=proof/name
   elif name.startswith('compiled-reader/') and '/' not in name.removeprefix('compiled-reader/'):target=proof/name
   elif name.startswith('inputs/') and name.split('/')[1] in inherited_cases:target=proof/name
   if target is None:continue
   assert not name.endswith('/') and target.resolve().is_relative_to(temporary)
   raw=archive.get(name);target.parent.mkdir(parents=True,exist_ok=True)
   with target.open('xb') as f:f.write(raw)
   assert target.read_bytes()==raw;copied[name]=dict(path=str(target),bytes=len(raw),sha256=sha(raw))
  executable=Path(oracle['executable']);assert executable==proof/'compiled-reader/original_reader.exe'
  assert sha(executable.read_bytes())==oracle['executable_sha256'] and executable.read_bytes()==archive.get('reader/original_reader.exe')
  executable.chmod(executable.stat().st_mode|0o111)
  for path,item in oracle['actual_original_module_interfaces'].items():assert sha((executable.parent/path).read_bytes())==item['sha256']
  # Strict existing SDK validation checks exact original sources, all provider
  # bytes, preparation code and current GNU compiler/library toolchain.
  user_prepare.validate(provider)
  source_contexts=[]
  for item in mean2:
   case=item['case'];inputs=proof/'inputs'/case
   for name,record in item['files'].items():assert sha((inputs/name).read_bytes())==record['actual_sha256']
   project=load(inputs,original_output=True,time_step_policy=item['declared_time_policy'])
   output=a.output/'mean2-source-preservation'/case;output.mkdir(parents=True)
   actual=emit(provider,output,budget_retry=True,runtime_checkpoint=True,kernel_opt=a.optimization,project=project,donor_opt=a.optimization,source_only=True)
   assert actual['actual_head']==head and actual['compiler_executions']==actual['model_executions']==0 and 'functions.f90' not in actual['generated']
   for name,digest in actual['generated'].items():
    raw=(output/name).read_bytes();assert sha(raw)==digest
    parent=native_parent(raw) if name=='ria12_active_native.f90' else raw
    assert parent==archive.get('compiled-runtime/'+case+'/bundle/'+name)
   source_contexts.append(dict(case=case,actual_emission=actual,original_equation_state_program_bytes_exact_except_explicit_native_permission_guards=True))
  q=dict(status='ACCEPTED_ORIGINAL_UBUNTU_PROVIDER_AND_ORACLE_REUSED_WITH_EXACT_BYTES_NO_REBINDING',actual_source=head,original_component_and_reader_source=ORIGINAL_PRODUCER,actual_admitted_parent=BASE,actual_admission_source=a.admission_source,optimization=a.optimization,original_archive_sha256=archive.record['sha256'],original_provider_record_sha256=sha((provider/'PREPARED.json').read_bytes()),original_oracle_record_sha256=sha((proof/'reader/RESULT.json').read_bytes()),original_executable_path_preserved=str(executable),original_executable_sha256=sha(executable.read_bytes()),original_provider_and_reader_dependency_source_unchanged=True,current_native_permission_guards_qualified_separately=True,original_BUILD_or_metadata_rewritten=False,current_toolchain_exact=True,restored=copied,compiler_executions=0,model_executions=0,unchanged_original_component_models_replayed=0)
  q['actual_mean2_source_preservation']=source_contexts;q['unchanged_original_mean2_contexts_not_replayed']=30
  # Restore three accepted M24 reference profiles at their REAL old paths.
  # Their source, BUILD, original runtime and scientific roles stay untouched.
  admitted=json.loads(git('show','HEAD:integration/f-ci/nomacro-complete01/HYDRAULIC24_MERGE_RECEIPT_V1.json'))
  assert admitted['actual_merge']=='0805908fc55c5c74951053a4803a6e6134311523' and admitted['canonical_admission'] is True
  prior_root=temporary/'proof24';assert not prior_root.exists()
  cases={'noheat-water-d1-b6-mean1-i1-h0-v1','thermal-water-snow0-mean6-i0-h1-v0','thermal-cde-snow1-mean6-i1-h1-v1'}
  restored={}
  with ExitStack() as prior_stack:
   old=Archive(GitArchiveSource(R,admitted['actual_merge']),'HYDRAULIC24_FIRST_UBUNTU_'+a.optimization+'_ORIGINAL_V1',prior_stack)
   expected={'O0':'8d9cf5a658ffe87db3e61e60e3c74e902393f5dd45d9d80bb9b9adfb9e975002','O2':'7fbe64c5b879db755ca3fa58a4f297a8f211eb0edeab8ab4decb099f6b293d27'}
   assert old.record['sha256']==expected[a.optimization]
   original=json.loads(old.get('runtime/BATCH.json'));assert len(original['contexts'])==54 and original['actual_source']=='b211e133cc657d53b13c1a2a26f25050bd425afa'
   chosen={item['case']:item for item in original['contexts'] if item['case'] in cases};assert set(chosen)==cases
   for case,item in chosen.items():assert item['original_runtime_profile']==str(prior_root/'runtime/current'/case)
   for name in sorted(old.names):
    keep=name=='runtime/BATCH.json' or any(name.startswith('runtime/current/'+case+'/') or name.startswith('inputs/'+case+'/') for case in cases)
    if not keep:continue
    target=prior_root/name;assert target.resolve().is_relative_to(prior_root)
    raw=old.get(name);target.parent.mkdir(parents=True,exist_ok=True)
    with target.open('xb') as f:f.write(raw)
    assert target.read_bytes()==raw;restored[name]=dict(bytes=len(raw),sha256=sha(raw))
   for case,item in chosen.items():
    profile=Path(item['original_runtime_profile']);runtime=json.loads((profile/'RESULT.json').read_bytes())
    assert runtime['input_root']==str(prior_root/'inputs'/case) and runtime['status']=='ACTUAL_IMPLICIT_RIA12_PHYSICAL_NATIVE_COLD_PASS_NOT_ADMITTED'
   q['actual_original_M24_prior_reference_archive_sha256']=old.record['sha256']
  q['actual_original_M24_prior_references_restored_without_rebinding']=restored
  (a.output/'RESULT.json').write_bytes((json.dumps(q,indent=2)+'\n').encode())
 assert git('rev-parse','HEAD').decode().strip()==head and not git('status','--porcelain=v1','--untracked-files=all','--ignored')
 print(q['status'],a.optimization,len(copied),flush=True)
if __name__=='__main__':main()
