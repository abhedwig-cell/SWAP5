"""Private explicit policy2 source enclosures; fresh complete198-source ABI."""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;RAW=ROOT/'bounded-policy';RAW.mkdir(exist_ok=True)
BASE_CACHE=ROOT/'refinement128-runtime'
GROW='src/process/macropore/mod_macropore_growing_history_exchange.f90'
PROVIDER='src/runtime/mod_macropore_pooled_material_provider.f90'
RUNTIME='src/runtime/mod_macropore_single_column_runtime.f90'

def sources():
    prior=json.loads((ROOT/'old-enclosure-private/O0-result.json').read_text());assert sha(prior['source'])==prior['source_sha256']
    x=Path(prior['source']).read_text(encoding='utf-8')
    lines=x.splitlines(keepends=True)
    removed=[l for l in lines if "write(error_unit,*)'OLD_ENCLOSURE '" in l or "write(error_unit,*)'REFINE21_CUT_BOX '" in l]
    assert len(removed)==2;x=''.join(l for l in lines if l not in removed)
    marker='past_begin_cache,current_receipt,paid_prefix)';assert x.count(marker)==1
    x=x.replace(marker,'past_begin_cache,current_receipt,paid_prefix,bounded_source_enclosures)')
    marker='    integer,intent(in),optional::paid_prefix';assert x.count(marker)==1
    x=x.replace(marker,marker+'\n    logical,intent(in),optional::bounded_source_enclosures\n    logical::use_bounded_source')
    marker='    global_old_ready=.false.;global_old_clock=0';assert x.count(marker)==1
    x=x.replace(marker,marker+'\n    use_bounded_source=.false.\n    if(present(bounded_source_enclosures))use_bounded_source=bounded_source_enclosures')
    marker='          if(global_old_ready.and.result%old_darcy_margin<=0.and..not.result%uniform_initial_max_integrated)then';assert x.count(marker)==1
    x=x.replace(marker,marker.replace('if(global_old_ready','if(use_bounded_source.and.global_old_ready'))
    marker='        if(global_old_ready)then\n          call enclose_current_young_cut';assert x.count(marker)==1
    x=x.replace(marker,'        if(use_bounded_source.and.global_old_ready)then\n          call enclose_current_young_cut')
    assert 'REFINE21_' not in x
    y=(REPO/PROVIDER).read_text(encoding='utf-8')
    marker='    logical::inactive_saturated=.false.';assert y.count(marker)==1
    y=y.replace(marker,marker+'\n    logical::bounded_source_enclosures=.false.')
    # All three public/private entrypoints forward the optional selection, also
    # through the original charged known-SAT-boundary release fallback.
    for sub in ('configure_pooled','execute_pooled_material_step','execute_pooled_material_branch'):
        a=y.index('  subroutine '+sub+'(');z=y.index('  end subroutine',a)
        head,body,tail=y[:a],y[a:z],y[z:]
        body=body.replace('work_limit,saturated)','work_limit,saturated,bounded_source_enclosures)',1)
        marker='    type(signed_saturated_config_t),intent(in),optional::saturated';assert body.count(marker)==1
        body=body.replace(marker,marker+'\n    logical,intent(in),optional::bounded_source_enclosures')
        if sub=='configure_pooled':
            marker='    workspace%limit=20000';assert body.count(marker)==1
            body=body.replace(marker,'    self%bounded_source_enclosures=.false.\n    if(present(bounded_source_enclosures))self%bounded_source_enclosures=bounded_source_enclosures\n'+marker)
        elif sub=='execute_pooled_material_step':
            body=body.replace('result,work_limit,saturated)','result,work_limit,saturated,bounded_source_enclosures)')
            body=body.replace('active_result,limit-used,saturated)','active_result,limit-used,saturated,bounded_source_enclosures)')
        else:
            marker='workspace,ok,work_limit,saturated)';assert body.count(marker)==1
            body=body.replace(marker,'workspace,ok,work_limit,saturated,bounded_source_enclosures)')
        y=head+body+tail
    marker='        current_receipt,self%work%work_used)';assert y.count(marker)==1
    y=y.replace(marker,'        current_receipt,self%work%work_used,bounded_source_enclosures=self%bounded_source_enclosures)')
    z=(REPO/RUNTIME).read_text(encoding='utf-8')
    marker='owned%flux_nodes,owned%flux_weights,step,remaining,saturated)';assert z.count(marker)==1
    z=z.replace(marker,'owned%flux_nodes,owned%flux_weights,step,remaining,saturated, &\n          bounded_source_enclosures=owned%arrival_source_policy==ARRIVAL_SOURCE_TWO_SIDED)')
    marker='owned%flux_nodes,owned%flux_weights,step,remaining)';assert z.count(marker)==1
    z=z.replace(marker,'owned%flux_nodes,owned%flux_weights,step,remaining, &\n          bounded_source_enclosures=owned%arrival_source_policy==ARRIVAL_SOURCE_TWO_SIDED)')
    return {GROW:x,PROVIDER:y,RUNTIME:z}

def run(opt):
    prior=json.loads((BASE_CACHE/(opt+'-dependency-build.json')).read_text());entries=prior['objects'];compiler_sha=sha(COMPILER)
    worker=Path(RES[opt]['path'])/('worker-science03-'+RAW.name);worker.mkdir(exist_ok=True)
    path=RAW/(opt+'-dependency-build.json')
    result=json.loads(path.read_text()) if path.exists() else dict(objects=[],complete=False,worker=str(worker),compiler_sha256=compiler_sha,
        scope='Fresh complete198sourceprivate closure; changed optional public source/step/provider arguments, no cached dependent objects reused.',full_macro_goal_achieved=False)
    assert result['compiler_sha256']==compiler_sha
    changed=sources();assert len(entries)==198
    for i,e in enumerate(entries):
        label=e['source'];assert sha(REPO/label)==e['source_sha256'],'baseline source moved'
        src=REPO/label
        if label in changed:
            src=worker/Path(label).name;data=changed[label]
            if src.exists():assert src.read_text(encoding='utf-8')==data
            else:src.write_text(data,encoding='utf-8')
        if i<len(result['objects']):
            r=result['objects'][i]
            assert r['original_source']==label and sha(src)==r['source_sha256'] and sha(r['object'])==r['object_sha256']
            for p,h in r['modules'].items():assert sha(p)==h
            continue
        flags=[f for f in e['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-J'+str(worker)]
        obj=worker/f'{i:03d}-{src.stem}.o';timeout=60 if label.endswith('mod_fmr_serialized_reference_backend.f90') else 20
        cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker,timeout=timeout)
        if cr['returncode']!=0:
            (RAW/(opt+'-failure.json')).write_text(json.dumps(dict(index=i,source=str(src),compile=cr),indent=2)+'\n');raise RuntimeError(cr['stderr'])
        modules={str(worker/Path(p).name):sha(worker/Path(p).name) for p in e['modules']}
        r=dict(source=str(src) if label in changed else label,original_source=label,source_sha256=sha(src),object=str(obj),object_sha256=sha(obj),
            compiler_sha256=compiler_sha,flags=flags,recipe=cr,compiler_preparation_timeout_seconds=timeout,modules=modules)
        result['objects'].append(r);path.write_text(json.dumps(result,indent=2)+'\n')
        if i%40==0 or i in (131,139,192,197):print(opt,'FRESH_PRIVATE_ABI',i+1,198,label,flush=True)
    result.update(complete=True,fresh_compilations=198,new_optional_argument_default='bounded_source_enclosures absent/false: incumbent growing source path',
        policy_dispatch='Only existing explicit ARRIVAL_SOURCE_TWO_SIDED policy2 enables new growing all-old/current-young enclosures; policies0/1 untouched. No native state/schema/default change.')
    path.write_text(json.dumps(result,indent=2)+'\n');print(opt,'FRESH_CURRENT198_PRIVATE_BOUNDED_POLICY_ABI_COMPLETE',flush=True)
if __name__=='__main__':run(sys.argv[1])
