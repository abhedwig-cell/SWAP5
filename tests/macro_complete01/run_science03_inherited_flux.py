"""Selected reactivated uniform support: actual native refusal then max-law audit."""
import json
import shutil
import sys
from decimal import Decimal as D
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_fmr_material import RAW as PREVIOUS
from audit_science03_active_reference_error import gauss
from science03_original_soil import Soil

RAW=PREVIOUS.parent/'inherited-flux-native';RAW.mkdir(exist_ok=True)
HERE=Path(__file__).parent


def input_file(opt):
    soil_receipt=json.loads((PREVIOUS.parent/'stable-retention-fit'/(opt+'-build.json')).read_text())
    soil=Soil(soil_receipt,1)
    text=lambda v:' '.join(str(D.from_float(float(x))) for x in v)
    cases=[]
    for power,wet,growing in ((16,.8,False),(20,.8,False),(24,.8,False),(24,1e-8,False),(20,.8,True),(24,.8,True)):
        dt=2.**(-power);head=-dt;theta,k,_=soil.evaluate(head)
        assert theta<.405
        cases.append([dt,head,theta,k,wet,20*dt if growing else 0.])
    rows=['8']+[text(row) for row in gauss(8)]+['24']+[text(row) for row in gauss(24)]+[str(len(cases))]
    rows += [text(row) for row in cases]
    p=RAW/(opt+'-input.txt');p.write_text('\n'.join(rows)+'\n')
    (RAW/(opt+'-input-provenance.json')).write_text(json.dumps(dict(soil=soil_receipt,cases=cases,
        input_sha256=sha(p),scope='Actual native original layer1 near-SAT relation; prescribed activation/contact histories, no hydraulic phase-event root.'),indent=2)+'\n')
    return p


def build(opt,stage):
    assert stage in ('diagnose','qualified')
    folder=Path(RES[opt]['path'])/('worker-science03-inherited-flux-'+stage);folder.mkdir(exist_ok=True)
    labels=['src/runtime/mod_macropore_continuation_state.f90',
        'src/process/macropore/mod_macropore_material_reference.f90',
        'src/process/macropore/mod_macropore_history_reference.f90',
        'src/process/macropore/mod_macropore_material_age_cache.f90',
        'src/process/macropore/mod_macropore_growing_history_exchange.f90',
        'tests/macro_complete01/science03_inherited_flux_probe.f90']
    frozen=folder/'source';frozen.mkdir(exist_ok=True)
    sources=[]
    for label in labels:
        p=frozen/Path(label).name;shutil.copyfile(REPO/label,p);assert sha(p)==sha(REPO/label);sources.append(p)
    flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-I'+str(folder),'-J'+str(folder)]
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    exe=folder/'native.exe';r=command([COMPILER,*flags,*sources,'-o',exe],folder)
    b=dict(recipe=r,compiler_sha256=sha(COMPILER),source_sha256={label:sha(REPO/label) for label in labels},
        frozen_sources={str(p):sha(p) for p in sources},executable=str(exe))
    assert r['returncode']==0,r;b['executable_sha256']=sha(exe)
    (RAW/(opt+'-'+stage+'-build.json')).write_text(json.dumps(b,indent=2)+'\n')
    return b


def run(opt,stage):
    path=input_file(opt);b=build(opt,stage)
    r=command([b['executable'],path,'diagnose' if stage=='diagnose' else 'qualify'],RAW)
    result=dict(native=r,input_sha256=sha(path),executable_sha256=b['executable_sha256'])
    receipt=RAW/(opt+'-'+stage+'-result.json');receipt.write_text(json.dumps(result,indent=2)+'\n')
    assert r['returncode']==0,r
    rows=[line.split() for line in r['stdout'].splitlines() if line.startswith('INHERITED_FLUX')]
    assert len(rows)==6
    if stage=='diagnose':
        assert rows[0][2]==rows[4][2]=='T'
        assert all(row[2]=='F' and row[-1]=='old-support-bound' for row in rows[1:4])
        assert rows[5][2]=='F' and D(rows[5][-2])<0
        result['status']='ACTUAL_NATIVE_UNIFORM_REACTIVATED_PHI_SUPPORT_REFUSED_BY_DARCY_ONLY_OLD_BOUND'
    else:
        assert all(row[2]=='T' for row in rows)
        details=[line.split() for line in r['stdout'].splitlines() if line.startswith('INHERITED_MAX_DETAILS')]
        assert [line[2] for line in details]==['F','T','T','T','F','T']
        folder=Path(b['executable']).parent;sources=[HERE/'science03_reference_gauss.f90',HERE/'science03_inherited_flux_oracle.f90']
        exe=folder/'oracle.exe';compile_result=command([COMPILER,'-'+opt,'-ffree-line-length-none',*sources,'-o',exe],folder)
        assert compile_result['returncode']==0,compile_result
        qb=dict(recipe=compile_result,source_sha256={p.relative_to(REPO).as_posix():sha(p) for p in sources},
            executable=str(exe),executable_sha256=sha(exe))
        (RAW/(opt+'-oracle-build.json')).write_text(json.dumps(qb,indent=2)+'\n')
        oracle=command([exe,path],folder)
        (RAW/(opt+'-oracle-native.json')).write_text(json.dumps(oracle,indent=2)+'\n')
        assert oracle['returncode']==0,oracle
        refs=[line.split() for line in oracle['stdout'].splitlines() if line.startswith('INHERITED_ORACLE')]
        assert len(refs)==6
        audits=[]
        for native,detail,ref in zip(rows,details,refs):
            rate,darcy,young,T,margin=map(D,native[6:11]);old,error,cut_margin,cut=map(D,detail[3:])
            qpT,qpDarcy,qpOld,qpYoung8,qpYoung16,qpCut,qpRate=map(D,ref[4:])
            allowance=32*D.from_float(sys.float_info.epsilon)*max(abs(rate),abs(darcy))+error
            assert abs(rate-qpRate)<=allowance and abs(T-qpT)<D('1e-28')
            assert abs(old-qpOld)<D('1e-23') and abs(young-qpYoung16)<D('2e-20')
            assert int(ref[2])<=20000 and int(ref[3])<=64
            if detail[2]=='T':assert old>0 and margin<0
            audits.append(dict(case=int(native[1]),work=int(native[4]),birth_queries=int(native[5]),
                values=list(map(str,[rate,darcy,young,T,margin,old,error,cut_margin,cut])),
                real128=list(map(str,[qpT,qpDarcy,qpOld,qpYoung8,qpYoung16,qpCut,qpRate])),
                actual_rate_error=str(rate-qpRate),explicit_floating_point_plus_source_allowance=str(allowance)))
        result['status']='NATIVE_UNIFORM_REACTIVATED_POINTWISE_MAX_AND_INDEPENDENT_REAL128_PASS'
        result['audits']=audits;result['oracle']=oracle
    result['rows']=rows;receipt.write_text(json.dumps(result,indent=2)+'\n')
    print(opt,result['status'],flush=True)


if __name__=='__main__':run(*sys.argv[1:])
