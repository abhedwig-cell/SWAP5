"""Actual current source emission and bounded whole-source preservation, no model."""
from pathlib import Path
import argparse, hashlib, json, subprocess, sys, time, traceback
R=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'app/hybrid_water'))
import daily_host as host
from experimental_project import load
from external_coefficients55 import POLICY
H=lambda b:hashlib.sha256(b).hexdigest()


def main():
    p=argparse.ArgumentParser()
    for key in ('reference','inputs','output','report'):
        p.add_argument('--'+key,type=Path,required=True)
    p.add_argument('--chemical-base',type=Path)
    p.add_argument('--preserve-build',type=Path,action='append',default=[])
    p.add_argument('--selected-policies',action='store_true')
    a=p.parse_args()
    git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
    head=git('rev-parse','HEAD').decode().strip()
    assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
    q=dict(status='RUNNING_CURRENT57_SOURCE_EMISSION',actual_source=head,contexts=[],blocked_calls=[],compiler_executions=0,model_executions=0)
    save=lambda:a.report.write_text(json.dumps(q,indent=2)+'\n',encoding='utf8')
    original=subprocess.Popen
    def guarded(command,*args,**kwargs):
        if not isinstance(command,(list,tuple)) or Path(str(command[0])).name.lower() not in ('git','git.exe'):
            q['blocked_calls'].append(list(map(str,command)));raise AssertionError('Compiler/model forbidden in source-only observer')
        return original(command,*args,**kwargs)
    save();subprocess.Popen=guarded
    try:
        manifest=json.loads((a.inputs/'SOURCE.json').read_bytes())
        plans=[(a.inputs/row['name'],'O0',None) for row in manifest['rows']]
        for root in a.preserve_build:
            for bundle in sorted(root.glob('*/bundle')):
                assert a.chemical_base is not None
                plans.append((a.chemical_base/bundle.parent.name,'O0' if 'q0' in root.name else 'O2',bundle))
        for index,(inputs,opt,prior) in enumerate(plans):
            started=time.perf_counter();row=dict(inputs=str(inputs),optimization=opt,prior_bundle=str(prior) if prior else None);q['contexts'].append(row)
            try:
                if prior:
                    raw=(prior/'BUILD.json').read_bytes();meta=json.loads(raw);identity=meta['identity']
                    policies={key:identity[key] for key in ('time_step_policy','solute_step_policy','soil_table_policy','water_polish_policy')}
                else:
                    policies=dict(soil_table_policy='original-external-affine-cde-nonlinear-stock-polish56-v1' if inputs.name.endswith('reactive-cde') else POLICY)
                    if a.selected_policies:
                        from coefficient57_policies import policies as selected_policies
                        soil,water=selected_policies(inputs);policies=dict(soil_table_policy=soil,water_polish_policy=water)
                project=load(inputs,original_output=True,**policies)
                emitted=a.output/('s'+str(index));emitted.mkdir()
                actual=host.build(a.reference,emitted,budget_retry=True,runtime_checkpoint=True,kernel_opt=opt,donor_opt=opt,project=project,source_only=True)
                assert actual['compiler_executions']==actual['model_executions']==0
                from coefficient55_water_polish import validate_sources as validate_closed
                from coefficient55_affine_polish import validate_sources as validate_affine
                validate_closed(emitted,a.reference,project);validate_affine(emitted,a.reference,project)
                if prior:
                    assert actual['generated']==identity['donor_generated']
                    for filename,digest in actual['generated'].items():assert (emitted/filename).read_bytes()==(prior/filename).read_bytes() and H((emitted/filename).read_bytes())==digest
                    for key,old in [('unchanged_donor_objects','donor_objects'),('donor_modules','donor_modules'),('ttutil_modules','ttutil_modules'),('ttutil_library','ttutil_library')]:assert actual[key]==identity[old]
                    row.update(original_BUILD_sha256=H(raw),all_generated_and_unreplaced_provider_bytes_identical=True)
                row.update(status='SOURCE_EMISSION_PASS_NOT_COMPILER_QUALIFICATION',actual_emission=actual)
            except Exception as error:row.update(status='SOURCE_EMISSION_FAILURE',error=repr(error),traceback=traceback.format_exc())
            row['seconds']=time.perf_counter()-started;save();print(inputs.name,row['status'],row.get('error',''),flush=True)
        assert all(row['status']=='SOURCE_EMISSION_PASS_NOT_COMPILER_QUALIFICATION' for row in q['contexts'])
        assert not q['blocked_calls'] and git('rev-parse','HEAD').decode().strip()==head and not git('status','--porcelain=v1','--untracked-files=all','--ignored')
        q['status']='CURRENT57_SOURCE_EMISSION_AND_DECLARED_PRESERVATION_PASS_NOT_RUNTIME_QUALIFICATION'
    except Exception as error:q.update(status='FAILED_SOURCE_ONLY_OBSERVER_NOT_A_MODEL_RESULT',error=repr(error));raise
    finally:subprocess.Popen=original;save()


if __name__=='__main__':main()
