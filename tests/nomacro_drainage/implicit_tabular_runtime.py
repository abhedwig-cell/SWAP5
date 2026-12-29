"""Compose corrected original TSPACK with actual original implicit tabular conductivity."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,time,zipfile
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_scheduled_subsurface')]
from explicit_bottom9_runtime import m
from corrected_tspack import POLICY,identity
from implicit_tabular_conductivity import POLICY as IMPLICIT_POLICY, correction_identity, source as tabular_derivative_source
from implicit_saturation_derivative import source as prior_analytical_saturation_source


def main():
    p=argparse.ArgumentParser()
    for name in ['input','reference-work','build','output']:p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--days',choices=[35,1096],type=int,default=1096)
    p.add_argument('--reuse-build-from-profile',type=Path);a=p.parse_args()
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
    assert not a.output.exists();a.output.mkdir();project=m.e.load(a.input,soil_table_policy=POLICY,original_output=True)
    q=dict(status='RUNNING_ORIGINAL_IMPLICIT_TABULAR_REAL_COMPOSITION',actual_source=head,case=a.input.name,optimization=a.optimization,days=a.days,actual_input_inventory=list(project.input_inventory),input_root=str(a.input),build_root=str(a.build),correction=identity(),soil_policy=POLICY,original_output_state_owner_required_and_active=True,declared_input_selector_change='SWKIMPL0 to1 only, one byte from actual accepted explicit table deck',physical_parameters_changed=False,physical_tolerances_changed=False,prior_default_censor_relabelled=False,canonical_admission=False,scientific_equivalence='NOT_QUALIFIED')
    def save():(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n')
    save()
    try:
        command=[sys.executable,'-B','tools/solute/run_water.py','--model',m.e.MODEL,'--experimental-project',str(a.input),'--experimental-soil-table-policy',POLICY,'--experimental-time-step-policy',project.time_step_policy,'--reference-work',str(a.reference_work),'--build-only','--original-output','--donor-opt',a.optimization,'--kernel-opt',a.optimization,'--output',str(a.build)]
        if a.reuse_build_from_profile is None:
            start=time.perf_counter();child=subprocess.run(command,cwd=R,capture_output=True,timeout=240);(a.output/'build.stdout').write_bytes(child.stdout);(a.output/'build.stderr').write_bytes(child.stderr);q['build']=dict(command=command,returncode=child.returncode,seconds=time.perf_counter()-start);save();child.check_returncode()
            q['actual_binary_producer_source']=head
        else:
            prior_path=a.reuse_build_from_profile/'RESULT.json';prior=json.loads(prior_path.read_text())
            assert prior['status']=='ACTUAL_ORIGINAL_IMPLICIT_TABULAR_PHYSICAL_NATIVE_COLD_PASS_NOT_CANONICALLY_ADMITTED'
            assert prior['optimization']==a.optimization and Path(prior['build_root']).resolve()==a.build.resolve()
            assert dict(prior['actual_input_inventory'])==dict(q['actual_input_inventory'])
            q['actual_binary_producer_source']=prior.get('actual_binary_producer_source',prior['actual_source'])
            q['build']=dict(reused_without_recompile=True,original_profile=str(a.reuse_build_from_profile),
                            original_profile_sha256=hashlib.sha256(prior_path.read_bytes()).hexdigest(),
                            source_identity_rebound=False,compiler_executions=0)
            save()
        meta,case=m.validate_bundle(a.build,a.reference_work,project);assert meta['identity']['soil_table_correction']==identity()
        q['actual_BUILD_sha256']=hashlib.sha256((a.build/'BUILD.json').read_bytes()).hexdigest()
        implicit=meta['identity']['implicit_conductivity'];assert implicit['policy']==IMPLICIT_POLICY and implicit['numerical_correction']==correction_identity()
        original=(a.reference_work/'build/swap-selected/MOD_MvG_functions.f90').read_bytes()
        expected=prior_analytical_saturation_source(tabular_derivative_source(original).decode('cp1252').replace('\r\n','\n'))
        actual=(a.build/'MOD_MvG_functions.f90').read_bytes();assert actual.decode('cp1252').replace('\r\n','\n')==expected
        q['actual_implicit_conductivity']=implicit;q['actual_generated_MvG_sha256']=hashlib.sha256(actual).hexdigest();q['only_ordered_active_tabular_and_existing_inactive_analytical_derivative_edits']=True;save()
        windows=[(2,4),(19,23),(30,34)] if a.days==35 else [(2,4),(364,367),(729,732),(1094,1096)]
        cuts={d for pair in windows for d in pair}|{a.days}
        q['warm'],data=m.trajectory(a.build,a.reference_work,project,a.output/'trajectory',a.days,cuts,240);q['cold']=[];save()
        for first,last in windows:
            checkpoint=a.output/'trajectory'/('accepted-column-1-day-'+str(first)+'.zip');digest=m.sha(checkpoint);origin=a.output/('origin-'+str(first));receipt=m.h.verify_checkpoint(checkpoint,first,meta['binding'],origin)
            cold=a.output/('cold-'+str(first));cold.mkdir()
            result,seconds=m.bounded(90,lambda:m.h.run(m.h.executable(a.build,'day_donor'),m.h.executable(a.build,'day_kernel'),case,cold,last,checkpoint_day=first,origin=origin,origin_receipt=receipt,runtime=True,publish_day=last,checkpoint_binding=meta['binding'],model=project.model,project=project))
            assert result['first_refusal'] is None,result;actual=m.rows(cold);budget=m.check(actual);assert m.physical(actual)==m.physical(data[first:last])
            with zipfile.ZipFile(a.output/'trajectory'/('accepted-column-1-day-'+str(last)+'.zip')) as warm,zipfile.ZipFile(cold/('accepted-column-1-day-'+str(last)+'.zip')) as restarted:
                for name in ['result.end','macro.bin']:assert warm.read(name)==restarted.read(name),name
            assert m.sha(checkpoint)==digest;q['cold'].append(dict(first=first,last=last,seconds=seconds,exact_physical_and_complete_native=True,budgets=budget));save()
        assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()==head and not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
        q['status']='ACTUAL_ORIGINAL_IMPLICIT_TABULAR_PHYSICAL_NATIVE_COLD_PASS_NOT_CANONICALLY_ADMITTED'
    except Exception as failure:q.update(status='FAILED_OR_CENSORED_ORIGINAL_IMPLICIT_TABULAR_COMPOSITION_RETAINED_NOT_QUALIFIED',error=repr(failure));raise
    finally:save()
    print(q['status'],q['case'],a.optimization,a.days,flush=True)


if __name__=='__main__':main()
