"""Actual FMR fixed mixed-phase full-file continuation; no inferred phase event."""
import json
import sys
from decimal import Decimal as D,localcontext
from pathlib import Path
import run_science03_cold_material as cold
import run_science03_saturated_cold as sat
from run_science03 import command,sha

RAW=cold.PREVIOUS.parent/'mixed-cold-native';RAW.mkdir(exist_ok=True)
PROBE=Path(__file__).parent/'science03_mixed_cold_probe.f90'


def generated_probe():
    text=sat.generated_probe().replace('science03_saturated_cold_probe','science03_mixed_cold_probe')
    text=text.replace('dt=2d0**(-12)','dt=2d0**(-20)')
    text=text.replace('forcing%top_flux=0;forcing%bottom_flux=0;',
        'forcing%top_flux=.0864d0;forcing%bottom_flux=-.096d0;')
    text=text.replace('forcing%bottom_head=-.5d0',
        'forcing%bottom_head=-.5d0\n  if(law==2)then\n    forcing%top_flux=0;forcing%bottom_flux=.0336d0\n  endif')
    text=text.replace('1d0,1.5d0,law,ok','1d0,1.5d0,0,ok')
    text=text.replace('    m%icp_bottom_domain=n;',
        '    if(law==2)m%water_domain_cp=reshape([0d0,.04d0],[1,n])\n    m%icp_bottom_domain=n;')
    text=text.replace("all(theta==.405d0).and.all(k==1d0),'native saturated soil tuple'",
        "theta(1)<.405d0.and.theta(2)==.405d0.and.all(k==1d0),'native mixed soil tuple'")
    text=text.replace('f%theta_begin=.404d0;f%theta_end=theta(i)',
        'f%theta_begin=theta(i);f%theta_end=theta(i)\n          if(i==2)f%theta_begin=.404d0')
    text=text.replace('physical%water_content,[.true.,.true.],closed_macro,epoch_report)',
        'physical%water_content,[.false.,.true.],closed_macro,epoch_report)')
    text=text.replace("all(unchanged%macropore%material_history%activation_epoch==0),'inactive phase preserved'",
        "all(unchanged%macropore%material_history%activation_epoch==[1_int64,0_int64]),'mixed phases preserved'")
    text=text.replace("all(unchanged%water_content==.405d0),'saturated stock preserved'",
        "unchanged%water_content(1)<.405d0.and.unchanged%water_content(2)==.405d0,'mixed stocks preserved'")
    return text.replace('SAT_FMR_STATE','MIXED_FMR_STATE').replace('SAT_FMR_FRAME','MIXED_FMR_FRAME')


def build(opt):
    assert PROBE.read_text()==generated_probe()
    cold.RAW=RAW;cold.PROBE=PROBE;cold.generated_probe=lambda:PROBE.read_text()
    cold.build(opt,'worker-science03-mixed-cold')


def route(opt,case=0):
    case=int(case);assert case in (0,2);tag=opt+('-dry' if case else '')
    b=json.loads((RAW/(opt+'-build.json')).read_text());exe=b['executable'];assert sha(exe)==b['executable_sha256']
    for e in b['objects']:
        assert sha(cold.REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
    path=RAW/(tag+'-input.txt');path.write_text((cold.PREVIOUS/(opt+'-fmr-input.txt')).read_text()+f'{case} -.5 .5\n')
    index=1
    while (RAW/f'{tag}-run{index:03d}').exists():index+=1
    folder=RAW/f'{tag}-run{index:03d}';folder.mkdir();checkpoint=folder/'checkpoint.bin';runs=[]
    for mode in ('write','read'):
        r=command([exe,path,mode,checkpoint,folder],folder);runs.append(r)
        (RAW/(tag+'-progress.json')).write_text(json.dumps(dict(folder=str(folder),runs=runs),indent=2)+'\n')
        assert r['returncode']==0 and 'COLD_'+mode.upper()+'_PASS' in r['stdout'],r
    assert (folder/'direct.bin').read_bytes()==(folder/'restarted.bin').read_bytes()
    result=dict(status='ACTUAL_FMR_FIXED_MIXED_PHASE_COLD_CONTINUATION_EXACT',optimization=opt,
        folder=str(folder),runs=runs,input_sha256=sha(path),executable_sha256=sha(exe),
        checkpoint_sha256=sha(checkpoint),direct_sha256=sha(folder/'direct.bin'),restored_sha256=sha(folder/'restarted.bin'),
        independent_actual_endpoint_audits=audit(opt,path,runs[0],folder,case),
        scope='Actual fixed mixed original-soil context, Youngs, FMR full/two-half proposals, two accepted intervals and full-owner fresh-process continuation. Independent each accepted interval endpoint and its final physical half-step; earlier half-step SAT head is not reconstructed from saturated theta. No interior event, mixed Ernst or temporal/grid admission.',
        original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/(tag+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(opt,result['status'],flush=True)


def audit(opt,path,run,folder,case=0):
    from run_science03_mixed_material import RAW as SOURCE
    from science03_original_soil import Soil
    qb=json.loads((SOURCE/(opt+'-oracle-build.json')).read_text());assert sha(qb['executable'])==qb['executable_sha256']
    fixture=path.read_text().splitlines();quadrature=fixture[2:10];flux=fixture[11:35]
    frames={1:{},2:{}};states=[]
    for line in run['stdout'].splitlines():
        tok=line.split()
        if tok and tok[0]=='MIXED_FMR_STATE':states.append(tok[1:])
        if tok and tok[0]=='MIXED_FMR_FRAME' and (tok[2],tok[3]) in (('1','1'),('2','0')):
            frames[int(tok[2])][int(tok[1])]=tok[4:]
    soil=Soil(json.loads((cold.PREVIOUS.parent/'stable-retention-fit'/(opt+'-build.json')).read_text()),1)
    with localcontext() as ctx:
        ctx.prec=75;B=lambda x:D.from_float(float(x));F=B(.95);C=B(.05);ts=B(.405)
        data={node:[list(map(B,row)) for _,row in sorted(rows.items())] for node,rows in frames.items()}
        assert len(data[1])==5 and len(data[2])==4 and len(states)==2
        parent_theta=[B(soil.evaluate(-.5)[0]),ts];parent_water=list(map(B,[0.,.04] if case else [.04,.05]));parent_time=D(1);audits=[]
        top,bottom=map(B,[0.,.0336] if case else [.0864,-.096])
        for interval,state in enumerate(states,1):
            time,*v=map(B,state);h=v[:2];water=v[2:];step=2*interval
            f=data[1][step];other=data[2][step-1];dt=f[1]-f[0];theta=[f[3],other[3]]
            assert f[1]==other[1]==time and theta[1]==ts
            assert all(B(soil.evaluate(float(h[i]))[0])==theta[i] for i in range(2))
            text=lambda xs:' '.join(map(str,xs))
            hp=sum(water)/C;upper_hp=max(D(0),hp-1)
            rows=[f'1 {step+1} 8 0',text([time,0,0,1,10,F,ts,B(.055),B(2.129973435840454),B(.7873493975544719),B(2e-15)]),'1',*quadrature]
            for past in data[1][:step+1]:rows.extend([text(past[:4]),text(past[4:])])
            rows.extend([text([h[0],upper_hp,1,B(1.5),B(.33),water[0],F*theta[0],F*f[2],C*f[6],0,0,dt]),'24',*flux])
            p=folder/f'interval{interval}-active-oracle-input.txt';p.write_text('\n'.join(rows)+'\n')
            r=command([qb['executable'],p,'old-max'],folder)
            (folder/f'interval{interval}-active-oracle.json').write_text(json.dumps(r,indent=2)+'\n');assert r['returncode']==0,r
            tok=r['stdout'].splitlines()[0].split();assert int(tok[0])<=20000
            wet=water[1]/C
            rates=[D(tok[7]),B(.12)*((hp-h[1])*wet-wet*wet/2)-B(.24)*(1-wet)*h[1]];face=F*(h[0]-h[1]+1)
            mr=[F*(theta[0]-f[2])-dt*(-top-face+rates[0]),-dt*(bottom+face+rates[1])]
            dw=sum(water)-C*(f[6]+other[6]);macro=dw-dt*(1-sum(rates))
            half_inventory=F*(theta[0]-f[2])+dw-dt*(1+bottom-top)
            inventory=F*(sum(theta)-sum(parent_theta))+sum(water)-sum(parent_water)-(time-parent_time)*(1+bottom-top)
            assert max(map(abs,[*mr,macro,half_inventory,inventory]))<D('2e-15')
            audits.append(dict(interval=interval,actual_heads=list(map(str,h)),rates=list(map(str,rates)),
                final_half_step_cell_residual_cm=list(map(str,mr)),final_half_macro_residual_cm=str(macro),
                final_half_inventory_cm=str(half_inventory),interval_inventory_cm=str(inventory),oracle=r))
            parent_theta=theta;parent_water=water;parent_time=time
    return audits


if __name__=='__main__':
    if sys.argv[1]=='generate':PROBE.write_text(generated_probe())
    elif len(sys.argv)==2:build(sys.argv[1])
    else:route(sys.argv[1],0 if sys.argv[2]=='route' else sys.argv[2])
