"""Selected known-boundary native release; no interior event/field campaign."""
import json
import sys
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03 import command,sha,COMPILER,REPO
from run_science03_fmr_material import RAW as PREVIOUS
from run_science03_saturated_material import build as component_build
from science03_original_soil import Soil

RAW=PREVIOUS.parent/'release-material-native';RAW.mkdir(exist_ok=True)


def build(opt):
    component_build(opt,'science03_release_material_probe.f90','worker-science03-release-material',RAW)
    build_oracles(opt)


def build_oracles(opt):
    b=json.loads((RAW/(opt+'-build.json')).read_text());folder=Path(b['executable']).parent
    sources=[REPO/'tests/macro_complete01/science03_reference_gauss.f90',REPO/'tests/macro_complete01/science03_inherited_flux_oracle.f90']
    exe=folder/'oracle.exe';r=command([COMPILER,'-'+opt,'-ffree-line-length-none',*sources,'-o',exe],folder)
    assert r['returncode']==0,r
    (RAW/(opt+'-oracle-build.json')).write_text(json.dumps(dict(recipe=r,executable=str(exe),
        executable_sha256=sha(exe),source_sha256={p.relative_to(REPO).as_posix():sha(p) for p in sources}),indent=2)+'\n')
    sources[-1]=REPO/'tests/macro_complete01/science03_growing_exchange_oracle.f90'
    exe=folder/'past-oracle.exe';r=command([COMPILER,'-'+opt,'-ffree-line-length-none',*sources,'-o',exe],folder)
    assert r['returncode']==0,r
    (RAW/(opt+'-past-oracle-build.json')).write_text(json.dumps(dict(recipe=r,executable=str(exe),
        executable_sha256=sha(exe),source_sha256={p.relative_to(REPO).as_posix():sha(p) for p in sources}),indent=2)+'\n')


def route(opt,law):
    law=int(law);b=json.loads((RAW/(opt+'-build.json')).read_text());assert b['complete']
    text=(PREVIOUS/(opt+'-fmr-input.txt')).read_text()+f'{law} 0 0\n'
    path=RAW/(opt+f'-law{law}-input.txt');path.write_text(text)
    assert sha(b['executable'])==b['executable_sha256']
    r=command([b['executable'],path,RAW],RAW)
    result=dict(native=r,input_sha256=sha(path),executable_sha256=b['executable_sha256'])
    result['capsules']={suffix:dict(path=str(path)+suffix,sha256=sha(str(path)+suffix)) for suffix in
        ('.macro.bin','.matrix.bin','.initial-macro.bin') if Path(str(path)+suffix).exists()}
    (RAW/(opt+f'-law{law}-result.json')).write_text(json.dumps(result,indent=2)+'\n')

    print(r['stdout'],r['stderr'],flush=True)
    assert r['returncode']==0,r
    lines=[line.split() for line in r['stdout'].splitlines()]
    state=next(line[1:] for line in lines if line[0]=='RELEASE_STATE');assert len(state)==10
    heads=next(line[1:] for line in lines if line[0]=='RELEASE_MACRO_HEAD')
    soil_receipt=json.loads((PREVIOUS.parent/'stable-retention-fit'/(opt+'-build.json')).read_text());soil=Soil(soil_receipt,1)
    text=lambda vals:' '.join(str(D.from_float(float(v))) for v in vals)
    rows=(PREVIOUS/(opt+'-fmr-input.txt')).read_text().splitlines()[1:]+['2']
    wet0=[.04/.05,1.]
    for i in range(2):
        h,theta,water,hp=map(float,(state[i],state[i+2],state[i+4],heads[i]))
        native_theta,k,_=soil.evaluate(h);assert native_theta==theta
        wet=water/.05;growth=wet-wet0[i]
        rows.append(text([2.**(-20),h,theta,k,wet0[i],growth,hp]))
    qp_input=RAW/(opt+f'-law{law}-oracle-input.txt');qp_input.write_text('\n'.join(rows)+'\n')
    qb=json.loads((RAW/(opt+'-oracle-build.json')).read_text());assert sha(qb['executable'])==qb['executable_sha256']
    qp=command([qb['executable'],qp_input,'generic'],RAW)
    (RAW/(opt+f'-law{law}-oracle-native.json')).write_text(json.dumps(qp,indent=2)+'\n');assert qp['returncode']==0,qp
    with localcontext() as ctx:
        ctx.prec=75
        B=lambda x:D.from_float(float(x))
        values=list(map(B,state));hp=list(map(B,heads));h=values[:2];theta=values[2:4];water=values[4:6];flux=values[6:8]
        oracle=[list(map(D,line.split()[4:])) for line in qp['stdout'].splitlines()]
        assert len(oracle)==2
        qflux=[a[-1] for a in oracle];dt=D(2)**(-20);F=B(.95);C=B(.05);face=F*(h[0]-h[1]+1)
        top=B(.0384-.95+1e-4);bottom=B(-.95-.156-1e-4)
        mr=[F*(theta[0]-B(.405))-dt*(-top-face+qflux[0]), F*(theta[1]-B(.405))-dt*(bottom+face+qflux[1])]
        dw=water[0]-B(.04)+water[1]-B(.05)
        macro=dw-dt*(1-sum(qflux));inventory=F*sum(t-B(.405) for t in theta)+dw-dt*(1+bottom-top)
        assert max(map(abs,[*mr,macro,inventory]))<D('2e-15')
        assert max(abs(flux[i]-qflux[i]) for i in range(2))<D('2e-16')
        assert oracle[0][2]>0 and oracle[0][4]>0
        assert abs(hp[0]-water[0]/C)<D('2e-14') and abs(hp[1]-hp[0]-1)<D('2e-14')
        result.update(status='REAL_NATIVE_FIRST_RELEASE_AND_INDEPENDENT_SOURCE_CELL_INVENTORY_PASS',
            state=state,macro_heads=heads,independent_real128=[list(map(str,a)) for a in oracle],
            independent_cell_residual_cm=list(map(str,mr)),independent_macro_residual_cm=str(macro),
            independent_inventory_cm=str(inventory),oracle_input_sha256=sha(qp_input),
            scope='Known prescribed forcing-switch common h0/theta_s boundary. Real native first release, shared work and rollback. Own follow-up reported separately, no interior event/whole FMR admission.',
            original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/(opt+f'-law{law}-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    stage_audit(opt,law,path,lines,result)

def stage_audit(opt,law,path,lines,result):
    """Independent continuous old-cohort quadrature and actual parent inventories."""
    qb=json.loads((RAW/(opt+'-past-oracle-build.json')).read_text())
    assert sha(qb['executable'])==qb['executable_sha256']
    stages=[line for line in lines if line[0]=='RELEASE_STAGE']
    assert len(stages)==4 and any(line[0]=='PAST_MAX_RETRY_PASS' for line in lines)
    assert [int(line[1]) for line in stages]==[1,2,3,4]
    assert all(sha(REPO/p)==digest for p,digest in qb['source_sha256'].items())
    soil_receipt=json.loads((PREVIOUS.parent/'stable-retention-fit'/(opt+'-build.json')).read_text())
    soil=Soil(soil_receipt,1)
    audits=[]
    with localcontext() as ctx:
        ctx.prec=75
        B=lambda x:D.from_float(float(x))
        parent_theta=[B(.405)]*2;parent_water=list(map(B,[.04,.05]));dt=D(2)**(-20);F=B(.95)
        top=B(.0384-.95+1e-4);bottom=B(-.95-.156-1e-4)
        for line in stages:
            stage,work=map(int,line[1:3]);v=list(map(B,line[3:]));assert len(v)==10 and work<=20000
            rates=[];references=[];excess=[];records=[]
            for node in (1,2):
                p=Path(str(path)+f'.stage{stage}-node{node}.txt')
                r=command([qb['executable'],p,'old-max'],RAW)
                (RAW/f'{opt}-law{law}-stage{stage}-node{node}-oracle.json').write_text(json.dumps(r,indent=2)+'\n')
                assert r['returncode']==0,r
                rows=[row.split() for row in r['stdout'].splitlines()]
                assert int(rows[0][0])<=20000
                values=list(map(D,rows[0][2:]));rates.append(values[5]);references.append(values[0])
                excess.append(D(rows[1][1]));records.append(dict(input_sha256=sha(p),native=r))
            h=v[:2];theta=v[2:4];water=v[4:6];flux=v[6:8];T=v[8:10];face=F*(h[0]-h[1]+1)
            assert all(B(soil.evaluate(float(h[i]))[0])==theta[i] for i in range(2))
            mr=[F*(theta[0]-parent_theta[0])-dt*(-top-face+rates[0]),
                F*(theta[1]-parent_theta[1])-dt*(bottom+face+rates[1])]
            dw=sum(water)-sum(parent_water);macro=dw-dt*(1-sum(rates))
            inventory=F*(sum(theta)-sum(parent_theta))+dw-dt*(1+bottom-top)
            assert max(map(abs,[*mr,macro,inventory]))<D('2e-15')
            assert max(abs(flux[i]-rates[i]) for i in range(2))<D('2e-16')
            assert max(abs(T[i]-references[i]) for i in range(2))<D('1e-28')
            if stage==2:assert excess[0]>0
            audits.append(dict(stage=stage,work=work,rate=list(map(str,rates)),past_excess=list(map(str,excess)),
                matrix_residual_cm=list(map(str,mr)),macro_residual_cm=str(macro),inventory_cm=str(inventory),oracles=records,
                capsule_sha256=sha(str(path)+f'.stage{stage}.macro.bin')))
            parent_theta=theta;parent_water=water
    result['own_stage_audits']=audits
    result['own_stage_status']='INDEPENDENT_OLD_MAX_SOURCE_INVENTORY_ROLLBACK_RETRY_PASS'
    result['own_followup_refusals']=[line for line in lines if line[0]=='RELEASE_OWN_STEP']
    (RAW/(opt+f'-law{law}-result.json')).write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    if len(sys.argv)==2:build(sys.argv[1])
    elif sys.argv[2]=='oracle':build_oracles(sys.argv[1])
    else:route(*sys.argv[1:])
