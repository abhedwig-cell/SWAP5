"""Native active-candidate composition, indexed history and actual stock view."""
from decimal import Decimal as D,localcontext
import json
from pathlib import Path
import subprocess
import sys
import time
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_prefix_cache import RAW as PREVIOUS
from run_science03_growing_exchange import RAW as FLUX
from run_science03_water_supported_geometry import RAW as GEOMETRY
from run_science03_history_reference import static

RAW=PREVIOUS.parent/'material-candidate-native';RAW.mkdir(exist_ok=True)
HERE=Path(__file__).parent


def load(p):return json.loads(Path(p).read_text())


def build(opt):
    folder=Path(RES[opt]['path'])/'worker-science03-material-candidate';folder.mkdir(exist_ok=True)
    process=REPO/'src/process/macropore'
    native=[REPO/'src/runtime/mod_macropore_continuation_state.f90',process/'mod_ppa_wu05a5_top_partition.f90',
        process/'mod_ppa_wu05a5_multi_domain_process.f90',process/'mod_macropore_standard_storage.f90',
        process/'mod_macropore_material_reference.f90',process/'mod_macropore_history_reference.f90',
        process/'mod_macropore_material_age_cache.f90',process/'mod_macropore_history_prefix_cache.f90',
        process/'mod_macropore_growing_history_exchange.f90',REPO/'src/runtime/mod_macropore_material_candidate.f90',
        HERE/'science03_material_candidate_probe.f90']
    outputs={};flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-I'+str(folder),'-J'+str(folder)]
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    for kind,sources in (('native',native),('oracle',[HERE/'science03_reference_gauss.f90',HERE/'science03_history_reference_oracle.f90'])):
        exe=folder/(kind+'.exe');r=command([COMPILER,*flags,*sources,'-o',exe],folder)
        outputs[kind]=dict(recipe=r,source_sha256={str(p.relative_to(REPO)):sha(p) for p in sources},executable=str(exe))
        (RAW/(opt+'-build.json')).write_text(json.dumps(dict(compiler_sha256=sha(COMPILER),outputs=outputs),indent=2)+'\n')
        assert r['returncode']==0,r;outputs[kind]['executable_sha256']=sha(exe)
    (RAW/(opt+'-build.json')).write_text(json.dumps(dict(compiler_sha256=sha(COMPILER),outputs=outputs),indent=2)+'\n')


def child(opt,label):
    begin=time.monotonic();path=RAW/(opt+'-'+label+'-input.txt');folder=RAW/(opt+'-'+label);folder.mkdir(exist_ok=True)
    if label.isdigit():
        source=PREVIOUS/(opt+f'-source{label}-input.txt');previous=load(PREVIOUS/(opt+f'-source{label}-result.json'))
        assert sha(source)==previous['input_sha256']
        flux=load(FLUX/(opt+f'-source{label}-result.json'))
        path.write_text(source.read_text()+str(D(flux['values'][3]))+'\n')
        provenance=dict(prefix_input_sha256=sha(source),prefix_result_sha256=sha(PREVIOUS/(opt+f'-source{label}-result.json')),
            flux_result_sha256=sha(FLUX/(opt+f'-source{label}-result.json')))
        mode='retained';nodes=1
    else:
        old=GEOMETRY/(opt+'-geometry-state.bin');new=GEOMETRY/(opt+'-geometry-direct-next.bin');quadrature=static(opt,8)['nodes']
        lines=[str(old),str(new),'8']+[' '.join(str(D.from_float(x)) for x in row) for row in quadrature]
        path.write_text('\n'.join(lines)+'\n');mode='geometry';nodes=2
        provenance=dict(old_geometry_sha256=sha(old),new_geometry_sha256=sha(new),
            meaning='Actual original native geometry/stock snapshots; newly declared active history and conservative prescribed matrix transfer. No coupled hydraulic trajectory claimed.')
    b=load(RAW/(opt+'-build.json'))['outputs']
    for row in b.values():assert sha(row['executable'])==row['executable_sha256']
    r=command([b['native']['executable'],mode,path,folder],RAW)
    (RAW/(opt+'-'+label+'-native.json')).write_text(json.dumps(r,indent=2)+'\n');assert r['returncode']==0,r
    lines=r['stdout'].splitlines();assert lines[-1].split()==['CANDIDATE_CONTROLS','6']
    a=lines[0].split()
    if mode=='retained':
        assert a[0]=='RETAINED_CANDIDATE_PASS';builder,prefix,total=map(int,a[1:4]);values=list(map(D,a[4:]))
        assert len(values)==5 and total<=20000 and total==builder+prefix+previous['cached_flux_work']
        assert values[0]==D(previous['values'][1]) and values[1]==D(previous['values'][2])
        work=total;output=dict(construction_work=builder,prefix_work=prefix,total_work=total,values=list(map(str,values)))
    else:
        assert a[0]=='GEOMETRY_CANDIDATE_PASS';work=int(a[1]);values=list(map(D,a[2:]));assert len(values)==4 and abs(values[-2])<D('2e-14')
        output=dict(construction_work=work,total_work=work,values=list(map(str,values)),
            actual_relative_pressure_and_tiny_stock_controls_passed=True)
    references=[]
    for node in range(1,nodes+1):
        recipe=folder/f'node{node}.txt';reference=command([b['oracle']['executable'],recipe],RAW)
        (RAW/(opt+'-'+label+f'-node{node}-oracle.json')).write_text(json.dumps(reference,indent=2)+'\n');assert reference['returncode']==0,reference
        tokens=reference['stdout'].split();exact32,exact64=map(D,tokens[1:3]);assert abs(exact32-exact64)<D('1e-27')
        native_value=values[node-1] if mode=='geometry' else D(flux['values'][3])
        error=abs(native_value-exact64);assert error<=values[-1]
        references.append(dict(node=node,recipe_sha256=sha(recipe),real128=str(exact64),work=int(tokens[-1]),
            native_value=str(native_value),reference_error=str(error),reported_maximum_allowance=str(values[-1])))
    result=dict(status='NATIVE_ACTIVE_CONTINUATION_CANDIDATE_ACTUAL_CONTACT_VIEW_AND_NODE_INDEX_PASSED',optimization=opt,
        source_label=label,seconds=time.monotonic()-begin,input_sha256=sha(path),provenance=provenance,
        output=output,references=references,controls=6,late_partial_refusal_and_direct_retry_exact=True,
        accepted_state_exact=True,missing_or_foreign_index_refused=True,runner_sha256=sha(__file__),
        runtime_default_behavior_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',full_macro_goal_achieved=False)
    (RAW/(opt+'-'+label+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('status','optimization','source_label','seconds','output')}))


if __name__=='__main__':
    if len(sys.argv)==3 and sys.argv[1]=='regression':
        import run_science03_supported_geometry_regression as regression
        regression.RAW=RAW;regression.child(sys.argv[2])
    elif len(sys.argv)==3:
        with localcontext() as context:context.prec=70;child(*sys.argv[1:])
    else:
        for opt in ('O0','O2'):build(opt)
        for label in ('8','16','32','geometry'):
            for opt in ('O0','O2'):
                begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt,label],capture_output=True,text=True,timeout=20)
                (RAW/(opt+'-'+label+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,
                    stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
                print(r.stdout or r.stderr,flush=True);assert r.returncode==0
