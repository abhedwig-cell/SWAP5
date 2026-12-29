"""Actual source-only aquifer composition and unchanged old program proof."""
from contextlib import ExitStack
from pathlib import Path
import argparse,hashlib,json,subprocess,sys
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from ria12_aquifer_composition_inputs import PARENT,SHA,replace_token
from ria12_inactive_aquifer_inputs import EXPECTED
from ria12_inactive_aquifer_preflight import locations,archive_identity
from ria12_temperature_routes_portable_bootstrap import native_parent
from experimental_project import load,auxiliary_magic
from ria12_active_state import selected
from daily_host import build as emit
from implicit_ria12_source_text import attributes,indexed_text


def main():
 p=argparse.ArgumentParser()
 for name in ['inputs','reference-work','source-output','output']:p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--platform',choices=['Windows','Ubuntu'],default='Windows');p.add_argument('--optimization',choices=['O0','O2','both'],default='both')
 a=p.parse_args();optimizations=['O0','O2'] if a.optimization=='both' else [a.optimization];git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
 raw=(a.inputs/'SOURCE.json').read_bytes();source=json.loads(raw);assert source['actual_admitted_parent']==PARENT and len(source['records'])==22
 assert a.source_output.is_dir() and not any(a.source_output.iterdir());a.output.mkdir()
 q=dict(status='RUNNING_ACTUAL_AQUIFER_RIA_SOURCE_PREFLIGHT',actual_source=head,platform=a.platform,optimizations=optimizations,actual_controller_sha256=SHA(Path(__file__).read_bytes()),actual_input_SOURCE_sha256=SHA(raw),contexts=[],compiler_executions=0,model_executions=0,canonical_admission=False)
 save=lambda:(a.output/'RESULT.json').write_bytes((json.dumps(q,indent=2)+'\n').encode());save()
 try:
  for stem,digest in EXPECTED.items():
   with ExitStack() as stack:
    stores={};addresses_by_opt={}
    for opt in optimizations:
     actual_stem,actual_sha=archive_identity(stem,a.platform,opt)
     stores[opt]=Archive(GitArchiveSource(R,PARENT),actual_stem,stack);assert stores[opt].record['sha256']==actual_sha
     addresses_by_opt[opt]=locations(stores[opt],a.platform)
    for item in source['records']:
     if item['actual_original_input_archive']!=stem:continue
     case=item['case'];original_case=item['actual_original_case'];inputs=a.inputs/case
     for name,v in item['files'].items():assert SHA((inputs/name).read_bytes())==v['actual_sha256']
     project=load(inputs,original_output=True,time_step_policy=item['declared_time_policy']);domain=selected(project)
     assert domain['kind']=='cde_aquifer' and domain['drainage']==1 and domain['snow']==0 and auxiliary_magic(project)==b'S5RAQC01'
     parent_inputs=a.source_output/'parent-inputs'/case;parent_inputs.mkdir(parents=True)
     for name in item['files']:
      b=(inputs/name).read_bytes()
      if name=='swap.swp':b,_=replace_token(b,'SWBR',b'1',b'0')
      dest=parent_inputs/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b)
     parent=load(parent_inputs,original_output=True,time_step_policy=item['declared_time_policy']);prior_domain=selected(parent)
     assert prior_domain['kind']=='cde' and dict(domain,kind='cde')==prior_domain and auxiliary_magic(parent)==b'S5RAPC01'
     for opt in optimizations:
      parent_output=a.source_output/'parent-programs'/case/opt;parent_output.mkdir(parents=True)
      before=emit(a.reference_work,parent_output,budget_retry=True,runtime_checkpoint=True,kernel_opt=opt,project=parent,donor_opt=opt,source_only=True)
      # Use the actual matching optimization's accepted original archive.
      previous=stores[opt]
      address=addresses_by_opt[opt][original_case]['archive_build'];identity=json.loads(previous.get(address+'/BUILD.json'))['identity']
      assert set(before['generated'])==set(identity['donor_generated'])
      for name,digest in before['generated'].items():
       current=(parent_output/name).read_bytes();assert SHA(current)==digest;original=previous.get(address+'/'+name)
       if stem.startswith('HYDRAULIC24_') and name=='ria12_active_native.f90':assert native_parent(current)==original
       else:assert current==original,'Changed original zero-aquifer program: '+case+' '+name
      output=a.source_output/'aquifer-programs'/case/opt;output.mkdir(parents=True)
      after=emit(a.reference_work,output,budget_retry=True,runtime_checkpoint=True,kernel_opt=opt,project=project,donor_opt=opt,source_only=True)
      assert after['actual_head']==before['actual_head']==head and after['compiler_executions']==after['model_executions']==before['compiler_executions']==before['model_executions']==0
      assert all(SHA((output/name).read_bytes())==digest for name,digest in after['generated'].items())
      providers=[('mod_aquifer_solute_reservoir.f90',R/'src/process/mod_aquifer_solute_reservoir.f90'),('original_output_aquifer_domain.f90',R/'app/hybrid_water/original_output_aquifer_domain.f90'),('ria12_active_native.f90',R/'app/hybrid_water/ria12_active_native.f90'),('ria12_active_aquifer_native.f90',R/'app/hybrid_water/ria12_active_aquifer_native.f90')]
      paths=[path.relative_to(R).as_posix() for _,path in providers];attrs,commands=attributes(R,paths);provider_custody={}
      for name,path in providers:
       relative=path.relative_to(R).as_posix();working=path.read_bytes();canonical=git('show','HEAD:'+relative);blob=git('rev-parse','HEAD:'+relative).decode().strip()
       assert indexed_text(working,relative,blob,attrs[relative]),'Foreign actual working source: '+name
       # The reservoir helper is emitted through the existing text writer;
       # both native providers are copied with write_bytes. Preserve each
       # actual writer's bytes rather than rewriting the emitted program.
       expected=canonical if name=='mod_aquifer_solute_reservoir.f90' else working
       emitted=(output/name).read_bytes();assert emitted==expected,'Changed existing physical/native provider: '+name
       provider_custody[name]=dict(actual_Git_blob=blob,actual_Git_sha256=SHA(canonical),actual_working_raw_sha256=SHA(working),actual_attributes=attrs[relative],actual_emitted_sha256=SHA(emitted),actual_writer='existing-canonical-text-writer' if name=='mod_aquifer_solute_reservoir.f90' else 'existing-raw-byte-copy',emitted_bytes_exact_to_actual_writer=True,working_and_Git_byte_identities_not_conflated=True)
      reader=(output/'solute.f90').read_text(encoding='cp1252')
      assert reader.count("          call rdsdor ('cdraini',0.0d0,100.0d0,cdrain)\n          call ria12_aquifer_inputs_capture([daquif,poros,kfsat,decsat,cdrain])\n")==1
      native=(output/'macropore.f90').read_text(encoding='cp1252')
      capture='      call ria12_active_capture()\n';restore='      if (restoring) then'
      assert native.count(capture)==1
      prior_native=(parent_output/'macropore.f90').read_text(encoding='cp1252');assert prior_native.count(capture)==1
      actual_between=native[native.index(capture)+len(capture):native.index(restore,native.index(capture))]
      original_between=prior_native[prior_native.index(capture)+len(capture):prior_native.index(restore,prior_native.index(capture))]
      assert actual_between==original_between,'Changed original pre-hydration pond/other guards'
      for restoring in ['.true.','.false.']:
       assert native.count('        call ria12_aquifer_inputs_checkpoint(unit,'+restoring+')\n        call ria12_active_checkpoint(unit,'+restoring+')')==1
      for field in ['donor_flags','unchanged_donor_objects','donor_modules','ttutil_modules','ttutil_library']:assert after[field]==before[field]
      changed=sorted(name for name in set(before['generated'])|set(after['generated']) if before['generated'].get(name)!=after['generated'].get(name))
      q['contexts'].append(dict(case=case,optimization=opt,actual_domain=domain,actual_zero_aquifer_domain=prior_domain,actual_accepted_archive=previous.record['archive'],actual_accepted_archive_sha256=previous.record['sha256'],actual_original_BUILD_sha256=SHA(previous.get(address+'/BUILD.json')),complete_old_zero_aquifer_program_closure=True,zero_aquifer_input_is_program_comparison_not_old_trajectory_rebinding=True,actual_zero_aquifer_emission=before,actual_aquifer_emission=after,actual_changed_or_added_generated_sources=changed,existing_physical_AQ_and_RIA_providers_literal=True,actual_provider_custody=provider_custody,actual_provider_attribute_commands=commands));save()
      print('ACTUAL_AQUIFER_RIA_PROGRAM_SDK_AND_OLD_PROGRAM_CLOSURE_PASS',opt,case,flush=True)
  assert len(q['contexts'])==22*len(optimizations)
  q['status']='TWENTY_TWO_CURRENT_AQUIFER_RIA_DOMAINS_SOURCE_SDK_CLOSURES_OLD_PROGRAMS_EXACT_PASS_NOT_MODEL_QUALIFIED'
 except Exception as error:q.update(status='FAILED_ACTUAL_AQUIFER_RIA_SOURCE_PREFLIGHT_NOT_QUALIFIED',error=repr(error));raise
 finally:save()
 assert git('rev-parse','HEAD').decode().strip()==head and not git('status','--porcelain=v1','--untracked-files=all','--ignored')
 print(q['status'],flush=True)


if __name__=='__main__':main()
