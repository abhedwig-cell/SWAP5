"""Current whole sources vs actual archived predecessor emissions; no old owner."""
from pathlib import Path
from contextlib import ExitStack
import argparse,hashlib,json,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from experimental_project import load
from external_coefficients55 import POLICY
import daily_host as host
import coefficient55_water_polish as closed,coefficient55_affine_polish as affine
DATA='d97be813bc6bfb2f8a57c48e14e1216a416797e8'
STEM='COEFFICIENT56_WINDOWS_FULL35_NATIVE_CONSTITUTIVE_PUBLIC_FAILURES_AND_PRESERVATION_RAW_V4'
H=lambda b:hashlib.sha256(b).hexdigest()


def main():
    p=argparse.ArgumentParser()
    for key in ('reference','chemical-inputs','output','report'):p.add_argument('--'+key,type=Path,required=True)
    a=p.parse_args();git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
    head=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
    q=dict(status='RUNNING_CURRENT57_PRIOR_WHOLE_SOURCE_PRESERVATION',actual_current_source=head,original_accepted_archive_data=DATA,contexts=[],blocked_calls=[],compiler_executions=0,model_executions=0,old_frozen_owner_executed=False,source_or_HEAD_projected=False,original_BUILD_or_native_ids_rebound=False)
    save=lambda:a.report.write_text(json.dumps(q,indent=2)+'\n',encoding='utf8')
    original=subprocess.Popen
    def guarded(command,*args,**kwargs):
        if not isinstance(command,(list,tuple)) or Path(str(command[0])).stem.lower()!='git':
            q['blocked_calls'].append(list(map(str,command)));raise AssertionError('Compiler/model forbidden in source preservation')
        return original(command,*args,**kwargs)
    save();subprocess.Popen=guarded
    try:
        with ExitStack() as stack:
            archive=Archive(GitArchiveSource(R,DATA),STEM,stack)
            prior=json.loads(archive.get('COEFFICIENT56_WHOLE_ACTUAL_WATER55_SOURCE_EMISSIONS_V2.json'))
            assert prior['status']=='FOURTEEN_ACTUAL_QUALIFIED_WATER55_WHOLE_DONOR_SOURCE_AND_ORIGINAL_PROVIDER_KERNEL_BYTES_UNCHANGED_ON56_SOURCE_ONLY_PASS' and len(prior['contexts'])==14
            plans=[]
            for index,row in enumerate(prior['contexts']):
                root=a.output/('w'+str(index));root.mkdir();inputs=root/'inputs';inputs.mkdir();prefix='work/c56water55r2/c'+str(index)+'/inputs/'
                for name in archive.names:
                    if name.startswith(prefix):
                        path=inputs/name[len(prefix):];path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(archive.get(name))
                emitted_prefix='work/c56water55r2/c'+str(index)+'/emitted/'
                # This chooses the current explicit policy from the actual
                # archived source form. It recreates no historical BUILD or ID.
                actual_head=archive.get(emitted_prefix+'headcalc.f90').decode('cp1252')
                water=affine.POLICY if affine.EXTRA in actual_head else closed.POLICY if closed.EXTRA in actual_head else 'strict-water-always-polish-v1'
                project=load(inputs,original_output=True,soil_table_policy=POLICY,water_polish_policy=water)
                for key,value in row['actual_project_fields'].items():assert getattr(project,key)==value
                plans.append((root,project,row['optimization'],row['actual_current_emission'],emitted_prefix,'whole-water55-via-accepted56-exact-copy',row['original_BUILD_sha256']))
            for name in sorted(archive.names):
                if not (name.startswith(('work/c56q0v2/','work/c56q2v2/')) and name.endswith('/bundle/BUILD.json')):continue
                raw=archive.get(name);meta=json.loads(raw);identity=meta['identity'];case=name.split('/')[2];opt='O0' if '/c56q0v2/' in name else 'O2'
                project=load(a.chemical_inputs/case,original_output=True,**{key:identity[key] for key in ('time_step_policy','solute_step_policy','soil_table_policy','water_polish_policy')})
                assert dict(project.input_inventory)==meta['inputs']
                for key,value in meta['project'].items():assert getattr(project,key)==value
                expected=dict(generated=identity['donor_generated'],unchanged_donor_objects=identity['donor_objects'],donor_modules=identity['donor_modules'],ttutil_modules=identity['ttutil_modules'],ttutil_library=identity['ttutil_library'])
                root=a.output/('c'+str(len(plans)));root.mkdir();plans.append((root,project,opt,expected,name[:-len('BUILD.json')],'actual-CDE56-build',H(raw)))
            assert len(plans)==23
            for root,project,opt,expected,prefix,role,original_build in plans:
                started=time.perf_counter();emitted=root/'emitted';emitted.mkdir()
                actual=host.build(a.reference,emitted,budget_retry=True,runtime_checkpoint=True,kernel_opt=opt,donor_opt=opt,project=project,source_only=True)
                for key in ('generated','unchanged_donor_objects','donor_modules','ttutil_modules','ttutil_library'):assert actual[key]==expected[key],(role,key)
                for name in actual['generated']:assert (emitted/name).read_bytes()==archive.get(prefix+name)
                assert actual['compiler_executions']==actual['model_executions']==0
                q['contexts'].append(dict(role=role,optimization=opt,actual_archived_member_prefix=prefix,original_BUILD_sha256=original_build,actual_current_emission=actual,all_generated_source_and_unreplaced_provider_bytes_exact=True,seconds=time.perf_counter()-started));save();print('CURRENT57_WHOLE_PRIOR_SOURCE_PASS',len(q['contexts']),role,opt,flush=True)
        assert not q['blocked_calls'] and git('rev-parse','HEAD').decode().strip()==head and not git('status','--porcelain=v1','--untracked-files=all','--ignored')
        q['status']='CURRENT57_FOURTEEN_WATER55_AND_NINE_CDE56_WHOLE_SOURCE_PROVIDER_BYTES_PRESERVED_PASS'
    except Exception as error:q.update(status='FAILED_CURRENT_SOURCE_PRESERVATION_OBSERVER_NOT_A_MODEL_RESULT',error=repr(error),traceback=traceback.format_exc());raise
    finally:subprocess.Popen=original;save()


if __name__=='__main__':main()
