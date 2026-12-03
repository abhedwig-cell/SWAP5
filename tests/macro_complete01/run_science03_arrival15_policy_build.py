"""Private explicit policy dispatch, fresh complete198source ABI per profile.

New optional completion argument defaults to the incumbent compressed route.
Only policy2 requests retention of already validated exact positive roots.
Production files are never edited by this builder.
"""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_cold_material import PREVIOUS
from run_science03_arrival15_young_box import source as young_source
ROOT=PREVIOUS.parent;RAW=ROOT/'arrival15-policy';RAW.mkdir(exist_ok=True)
SOURCE='src/process/macropore/mod_macropore_arrival_source.f90'
LOCATION='src/runtime/mod_macropore_arrival_location.f90'

def sources():
    x=young_source()
    marker='  subroutine complete_grown_arrival_context(context,report,work_limit)';assert x.count(marker)==1
    x=x.replace(marker,marker[:-1]+',retain_exact_prefix)')
    a=x.index('  subroutine complete_grown_arrival_context(');z=x.index('  subroutine prepare_birth_derivative_plan',a)
    head,body,tail=x[:a],x[a:z],x[z:]
    marker='    integer,intent(in),optional::work_limit';assert body.count(marker)==1
    body=body.replace(marker,marker+'\n    logical,intent(in),optional::retain_exact_prefix\n    logical::keep_exact')
    marker='    local=context';assert body.count(marker)==1
    body=body.replace(marker,marker+'\n    keep_exact=.false.\n    if(present(retain_exact_prefix))keep_exact=retain_exact_prefix')
    marker='    call complete_material_age_cache(local%prefix,report,limit)';assert body.count(marker)==1
    body=body.replace(marker,'''    if(keep_exact)then
      ! Only a validated bound-only context can reach this branch. Its opaque
      ! prefix retains all original positive roots and exact-root allowances.
      ! Physical source capability still requires BOTH original birth plans.
      if(.not.local%prefix%ready())return
      report%valid=.true.;report%status=1
    else
      call complete_material_age_cache(local%prefix,report,limit)
    endif''')
    x=head+body+tail
    y=(REPO/LOCATION).read_text(encoding='utf-8')
    marker='          call complete_grown_arrival_context(grown_context,context_report,remaining)';assert y.count(marker)==1
    y=y.replace(marker,marker[:-1]+', &\n            retain_exact_prefix=policy_kind==ARRIVAL_SOURCE_TWO_SIDED)')
    return {SOURCE:x,LOCATION:y}

def run(opt):
    prior=json.loads((ROOT/'young14-runtime'/(opt+'-dependency-build.json')).read_text());entries=prior['objects'];compiler_sha=sha(COMPILER)
    worker=Path(RES[opt]['path'])/'worker-science03-arrival15-policy';worker.mkdir(exist_ok=True)
    path=RAW/(opt+'-dependency-build.json')
    result=json.loads(path.read_text()) if path.exists() else dict(objects=[],complete=False,worker=str(worker),compiler_sha256=compiler_sha,
        scope='Fresh complete198sourceprivate closure; changed optional public interface, no cached dependent objects reused.',full_macro_goal_achieved=False)
    assert result['compiler_sha256']==compiler_sha
    changed=sources();assert len(entries)==198
    for i,e in enumerate(entries):
        label=e['source'];assert sha(REPO/label)==e['source_sha256'],'baseline source moved'
        src=REPO/label
        if label in changed:
            src=worker/Path(label).name
            data=changed[label]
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
            (RAW/(opt+'-failure.json')).write_text(json.dumps(dict(index=i,source=str(src),compile=cr),indent=2)+'\n')
            raise RuntimeError(cr['stderr'])
        modules={str(worker/Path(p).name):sha(worker/Path(p).name) for p in e['modules']}
        r=dict(source=str(src) if label in changed else label,original_source=label,source_sha256=sha(src),object=str(obj),object_sha256=sha(obj),
            compiler_sha256=compiler_sha,flags=flags,recipe=cr,compiler_preparation_timeout_seconds=timeout,modules=modules)
        result['objects'].append(r);path.write_text(json.dumps(result,indent=2)+'\n')
        if i%40==0 or i in (131,139,192,197):print(opt,'FRESH_PRIVATE_ABI',i+1,198,label,flush=True)
    result['complete']=True;result['fresh_compilations']=198;result['new_optional_argument_default']='retain_exact_prefix absent/false: incumbent compression'
    result['policy_dispatch']='Only policy2 requests exact-positive-root physical completion; policies0/1 unchanged.'
    path.write_text(json.dumps(result,indent=2)+'\n');print(opt,'FRESH_CURRENT198_PRIVATE_POLICY_ABI_COMPLETE',flush=True)

if __name__=='__main__':run(sys.argv[1])
