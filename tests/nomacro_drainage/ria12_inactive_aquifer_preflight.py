"""Actual inactive-input admission and complete emitted-program dependency proof."""
from contextlib import ExitStack
from pathlib import Path
import argparse,hashlib,json,subprocess,sys
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from ria12_inactive_aquifer_inputs import PARENT,EXPECTED
from ria12_temperature_routes_portable_bootstrap import native_parent
from ria12_active_state import selected,text_domain
from experimental_project import load
from daily_host import build as emit
SHA=lambda b:hashlib.sha256(b).hexdigest()


def main():
 p=argparse.ArgumentParser()
 for name in ['inputs','reference-work','output','source-output']:p.add_argument('--'+name,type=Path,required=True)
 a=p.parse_args();git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
 manifest_raw=(a.inputs/'SOURCE.json').read_bytes();manifest=json.loads(manifest_raw)
 assert manifest['actual_admitted_parent']==PARENT and len(manifest['records'])==24
 assert a.source_output.is_dir() and not any(a.source_output.iterdir());a.output.mkdir()
 q=dict(status='RUNNING_INACTIVE_CARD_ORIGINAL_SOURCE_PREFLIGHT',actual_source=head,actual_controller_sha256=SHA(Path(__file__).read_bytes()),actual_input_SOURCE_sha256=SHA(manifest_raw),contexts=[],active_CDE_aquifer_refusals=[],compiler_executions=0,model_executions=0,canonical_admission=False)
 save=lambda:(a.output/'RESULT.json').write_bytes((json.dumps(q,indent=2)+'\n').encode());save()
 try:
  with ExitStack() as stack:
   proof=GitArchiveSource(R,PARENT)
   for stem in EXPECTED:
    with ExitStack() as current:
     store=Archive(proof,stem,current);assert store.record['sha256']==EXPECTED[stem]
     locations={v['case']:v for v in json.loads(store.get('observations/EXACT_ORIGINAL_PATH_TO_ARCHIVE_LOCATIONS_V1.json'))['locations']}
     opt_stem=stem.replace('_O0_','_O2_');other=Archive(proof,opt_stem,current)
     expected={'HYDRAULIC24_WINDOWS_O2_FULL54_RAW_V1':'5be4a87f97df30ca97ef732d638787546856075f67ee55fb90839b3177323837','HYDRAULIC25_WINDOWS_O2_FULL40_RAW_V1':'1861a9e0e2532ecf6ac755a437856368c82623e2dbdd6fc0e1da767ecc1f91b7'}
     assert other.record['sha256']==expected[opt_stem]
     other_locations={v['case']:v for v in json.loads(other.get('observations/EXACT_ORIGINAL_PATH_TO_ARCHIVE_LOCATIONS_V1.json'))['locations']}
     for item in manifest['records']:
      if item['actual_immutable_input_archive']!=stem:continue
      case=item['case'];variant=item['variant'];inputs=a.inputs/variant/case;location=locations[case]
      for name,record in item['files'].items():assert SHA((inputs/name).read_bytes())==record['actual_sha256']
      project=load(inputs,original_output=True,time_step_policy=item['declared_time_policy'])
      actual_domain=selected(project);original_runtime=json.loads(store.get(location['archive_profile']+'/RESULT.json'))
      assert actual_domain==original_runtime['selected'] and actual_domain['kind']=='water'
      for opt in ['O0','O2']:
       # Use the actual matching optimization's accepted immutable manifest;
       # SHA pairs and full source bytes are read independently per group.
       if opt=='O0':old=store;old_location=location
       else:
        old=other;old_location=other_locations[case]
       build=old_location['archive_build'];old_identity=json.loads(old.get(build+'/BUILD.json'))['identity']
       output=a.source_output/variant/case/opt;output.mkdir(parents=True)
       emitted=emit(a.reference_work,output,budget_retry=True,runtime_checkpoint=True,kernel_opt=opt,project=project,donor_opt=opt,source_only=True)
       assert emitted['actual_head']==head and emitted['compiler_executions']==emitted['model_executions']==0
       assert set(emitted['generated'])==set(old_identity['donor_generated'])
       bridges=[]
       for name,digest in emitted['generated'].items():
        raw=(output/name).read_bytes();assert SHA(raw)==digest
        before=old.get(build+'/'+name)
        if stem.startswith('HYDRAULIC24_') and name=='ria12_active_native.f90':
         assert native_parent(raw)==before;bridges.append(name)
        else:assert raw==before,'Changed actual generated program: '+case+' '+name
       for field,old_field in [('donor_flags','donor_flags'),('unchanged_donor_objects','donor_objects'),('donor_modules','donor_modules'),('ttutil_modules','ttutil_modules'),('ttutil_library','ttutil_library')]:assert emitted[field]==old_identity[old_field]
       q['contexts'].append(dict(case=case,variant=variant,optimization=opt,actual_domain_original_exact=True,actual_emission=emitted,actual_accepted_archive=old.record['archive'],actual_accepted_archive_sha256=old.record['sha256'],actual_original_BUILD_sha256=SHA(old.get(build+'/BUILD.json')),complete_existing_M25_native_guard_inverse=bridges,old_BUILD_rebound=False));save()
       print('INACTIVE_CARD_ACTUAL_SOURCE_CLOSURE_PASS',opt,variant,case,flush=True)
     # The independent original private-reader condition must not be used to
     # admit a genuinely active CDE aquifer on this water-only extension.
     source=json.loads(store.get('inputs/SOURCE.json'));cde=next(v for v in source['records'] if '-cde-' in v['case'])
     raw=store.get('inputs/'+cde['case']+'/swap.swp');assert text_domain(raw.decode('cp1252'),True)['kind']=='cde'
     import re
     matches=list(re.finditer(rb'(?mi)^[ \t]*SWBR[ \t]*=[ \t]*(0)(?!\d)',raw));assert len(matches)==1;m=matches[0]
     changed=raw[:m.start(1)]+b'1'+raw[m.end(1):]
     try:text_domain(changed.decode('cp1252'),True)
     except ValueError as error:
      assert 'bounded original primary daily water/CDE state domain' in str(error)
      q['active_CDE_aquifer_refusals'].append(dict(actual_input_archive=stem,case=cde['case'],original_sha256=SHA(raw),mutant_sha256=SHA(changed),actual_error=str(error)))
      (a.output/(stem+'-CDE-SWBR1-refused.swp')).write_bytes(changed)
     else:raise AssertionError('Unqualified active CDE aquifer was admitted')
  assert len(q['contexts'])==48 and len(q['active_CDE_aquifer_refusals'])==2
  q['status']='TWENTY_FOUR_LITERAL_INACTIVE_CARD_DOMAINS_AND48_CURRENT_PROGRAM_SDK_CLOSURES_PASS_ACTIVE_CDE_STILL_REFUSED'
 except Exception as error:q.update(status='FAILED_ACTUAL_INACTIVE_CARD_PREFLIGHT_NOT_QUALIFIED',error=repr(error));raise
 finally:save()
 assert git('rev-parse','HEAD').decode().strip()==head and not git('status','--porcelain=v1','--untracked-files=all','--ignored')
 print(q['status'],flush=True)


if __name__=='__main__':main()
