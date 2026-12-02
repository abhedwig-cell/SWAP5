"""Known single-cell release in actual FMR plus full-owner separate-process continuation."""
import json
import sys
from decimal import Decimal as D,localcontext
from pathlib import Path
import run_science03_cold_material as cold
import run_science03_mixed_cold as mixed
from run_science03 import command,sha

RAW=cold.PREVIOUS.parent/'node-release-cold-native';RAW.mkdir(exist_ok=True)
PROBE=Path(__file__).parent/'science03_node_release_cold_probe.f90'


def generated_probe():
    text=mixed.generated_probe().replace('science03_mixed_cold_probe','science03_node_release_cold_probe')
    text=text.replace('forcing%top_flux=.0864d0;forcing%bottom_flux=-.096d0;',
        'forcing%top_flux=.0384d0+1d-4;forcing%bottom_flux=-.036d0;')
    text=text.replace("theta(1)<.405d0.and.theta(2)==.405d0.and.all(k==1d0),'native mixed soil tuple'",
        "all(theta==.405d0).and.all(k==1d0),'native SAT boundary tuple'")
    text=text.replace('if(i==2)f%theta_begin=.404d0','if(i>0)f%theta_begin=.404d0')
    text=text.replace('physical%water_content,[.false.,.true.],closed_macro,epoch_report)',
        'physical%water_content,[.true.,.true.],closed_macro,epoch_report)')
    text=text.replace('activation_epoch==[1_int64,0_int64]','activation_epoch==[2_int64,0_int64]')
    return text.replace('MIXED_FMR_STATE','NODE_RELEASE_FMR_STATE').replace('MIXED_FMR_FRAME','NODE_RELEASE_FMR_FRAME')


def build(opt):
    assert PROBE.read_text()==generated_probe()
    cold.RAW=RAW;cold.PROBE=PROBE;cold.generated_probe=lambda:PROBE.read_text()
    cold.build(opt,'worker-science03-node-release-cold')


def route(opt):
    b=json.loads((RAW/(opt+'-build.json')).read_text());exe=b['executable'];assert sha(exe)==b['executable_sha256']
    for e in b['objects']:
        assert sha(cold.REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
    path=RAW/(opt+'-input.txt');path.write_text((cold.PREVIOUS/(opt+'-fmr-input.txt')).read_text()+'0 0 1\n')
    index=1
    while (RAW/f'{opt}-run{index:03d}').exists():index+=1
    folder=RAW/f'{opt}-run{index:03d}';folder.mkdir();checkpoint=folder/'checkpoint.bin';runs=[]
    for mode in ('write','read'):
        r=command([exe,path,mode,checkpoint,folder],folder);runs.append(r)
        (RAW/(opt+'-progress.json')).write_text(json.dumps(dict(folder=str(folder),runs=runs),indent=2)+'\n')
        assert r['returncode']==0 and 'COLD_'+mode.upper()+'_PASS' in r['stdout'],r
    assert (folder/'direct.bin').read_bytes()==(folder/'restarted.bin').read_bytes()
    result=dict(status='ACTUAL_FMR_SINGLE_NODE_RELEASE_COLD_CONTINUATION_EXACT',optimization=opt,
        folder=str(folder),runs=runs,input_sha256=sha(path),executable_sha256=sha(exe),
        checkpoint_sha256=sha(checkpoint),direct_sha256=sha(folder/'direct.bin'),restored_sha256=sha(folder/'restarted.bin'),
        independent_actual_endpoint_audits=audit(opt,path,runs[0],folder),
        scope='Actual known h0 forcing-switch upper-cell release, lower cell retains SAT, full/two-half proposals, two accepted intervals and full-owner fresh-process continuation. Independent each accepted endpoint/final physical half-step; earlier half-step SAT head is not inferred from theta_s. No interior event, mixed Ernst or temporal/grid admission.',
        original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(opt,result['status'],flush=True)


def audit(opt,path,run,folder):
    from run_science03_node_release import RAW as SOURCE
    from science03_original_soil import Soil
    qb=json.loads((SOURCE/(opt+'-oracle-build.json')).read_text());assert sha(qb['executable'])==qb['executable_sha256']
    fixture=path.read_text().splitlines();quadrature=fixture[2:10];flux=fixture[11:35]
    frames={1:{},2:{}};states=[]
    for line in run['stdout'].splitlines():
        tok=line.split()
        if tok and tok[0]=='NODE_RELEASE_FMR_STATE':states.append(tok[1:])
        if tok and tok[0]=='NODE_RELEASE_FMR_FRAME' and (tok[2],tok[3]) in (('1','2'),('2','0')):
            frames[int(tok[2])][int(tok[1])]=tok[4:]
    soil=Soil(json.loads((cold.PREVIOUS.parent/'stable-retention-fit'/(opt+'-build.json')).read_text()),1)
    with localcontext() as ctx:
        ctx.prec=75;B=lambda x:D.from_float(float(x));F=B(.95);C=B(.05);ts=B(.405)
        data={node:[list(map(B,row)) for _,row in sorted(rows.items())] for node,rows in frames.items()}
        assert len(data[1])==len(data[2])==4 and len(states)==2
        parent_theta=[ts,ts];parent_water=[B(.04),B(.05)];parent_time=D(1);audits=[]
        top=B(.0384+1e-4);bottom=B(-.036)
        for interval,state in enumerate(states,1):
            time,*v=map(B,state);h=v[:2];water=v[2:];step=2*interval
            f=data[1][step-1];other=data[2][step-1];dt=f[1]-f[0];theta=[f[3],other[3]]
            assert f[1]==other[1]==time and theta[1]==ts and h[0]<0<h[1]
            assert all(B(soil.evaluate(float(h[i]))[0])==theta[i] for i in range(2))
            text=lambda xs:' '.join(map(str,xs))
            rows=[f'1 {step} 8 0',text([time,1,0,1,10,F,ts,B(.055),B(2.129973435840454),B(.7873493975544719),B(2e-15)]),'1',*quadrature]
            for past in data[1][:step]:rows.extend([text(past[:4]),text(past[4:])])
            rows.extend([text([h[0],water[0]/C,1,B(1.5),B(.33),water[0],F*theta[0],F*f[2],C*f[6],0,0,dt]),'24',*flux])
            p=folder/f'interval{interval}-active-oracle-input.txt';p.write_text('\n'.join(rows)+'\n')
            r=command([qb['executable'],p,'old-max'],folder)
            (folder/f'interval{interval}-active-oracle.json').write_text(json.dumps(r,indent=2)+'\n');assert r['returncode']==0,r
            tok=r['stdout'].splitlines()[0].split();assert int(tok[0])<=20000
            rates=[D(tok[7]),B(.12)*(sum(water)/C-h[1]-D('.5'))];face=F*(h[0]-h[1]+1)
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
    else:route(sys.argv[1])
