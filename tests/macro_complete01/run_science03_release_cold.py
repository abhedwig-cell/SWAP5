"""Known-boundary release through actual FMR and separate-process file continuation."""
import json
import sys
from decimal import Decimal as D,localcontext
from pathlib import Path
import run_science03_cold_material as cold
import run_science03_saturated_cold as sat
from run_science03 import command,sha

RAW=cold.PREVIOUS.parent/'release-cold-native';RAW.mkdir(exist_ok=True)
PROBE=Path(__file__).parent/'science03_release_cold_probe.f90'


def generated_probe():
    text=sat.generated_probe().replace('science03_saturated_cold_probe','science03_release_cold_probe')
    text=text.replace('dt=2d0**(-12)','dt=2d0**(-20)')
    text=text.replace('forcing%top_flux=0;forcing%bottom_flux=0;',
        'forcing%top_flux=.0384d0-.95d0+1d-4;forcing%bottom_flux=-.95d0-.156d0-1d-4;')
    text=text.replace("all(unchanged%macropore%material_history%activation_epoch==0),'inactive phase preserved'",
        "all(unchanged%macropore%material_history%activation_epoch==2),'fresh activation preserved'")
    text=text.replace("all(unchanged%water_content==.405d0),'saturated stock preserved'",
        "all(unchanged%water_content<.405d0).and.all(unchanged%pressure_head<0),'actual release phase'")
    return text.replace('SAT_FMR_STATE','RELEASE_FMR_STATE').replace('SAT_FMR_FRAME','RELEASE_FMR_FRAME')


def build(opt):
    assert PROBE.read_text()==generated_probe()
    cold.RAW=RAW;cold.PROBE=PROBE;cold.generated_probe=lambda:PROBE.read_text()
    cold.build(opt,'worker-science03-release-cold')


def route(opt,law):
    law=int(law);b=json.loads((RAW/(opt+'-build.json')).read_text());exe=b['executable']
    assert sha(exe)==b['executable_sha256']
    for e in b['objects']:
        assert sha(cold.REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
    path=RAW/(opt+f'-law{law}-input.txt')
    path.write_text((cold.PREVIOUS/(opt+'-fmr-input.txt')).read_text()+f'{law} 0 0\n')
    index=1
    while (RAW/f'{opt}-law{law}-run{index:03d}').exists():index+=1
    folder=RAW/f'{opt}-law{law}-run{index:03d}';folder.mkdir();checkpoint=folder/'checkpoint.bin'
    runs=[]
    for mode in ('write','read'):
        r=command([exe,path,mode,checkpoint,folder],folder);runs.append(r)
        (RAW/(opt+f'-law{law}-progress.json')).write_text(json.dumps(dict(folder=str(folder),runs=runs),indent=2)+'\n')
        assert r['returncode']==0 and 'COLD_'+mode.upper()+'_PASS' in r['stdout'],r
    assert (folder/'direct.bin').read_bytes()==(folder/'restarted.bin').read_bytes()
    result=dict(status='ACTUAL_FMR_RELEASE_COLD_FILE_CONTINUATION_EXACT',optimization=opt,law=law,
        folder=str(folder),runs=runs,input_sha256=sha(path),executable_sha256=sha(exe),
        checkpoint_sha256=sha(checkpoint),direct_sha256=sha(folder/'direct.bin'),restored_sha256=sha(folder/'restarted.bin'),
        scope='Actual known h0/theta_s forcing-switch release, FMR full/two-half proposals, two accepted intervals and fresh-process full-file continuation. Temporal/source/grid admission and interior-event location remain open.',
        original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    result['independent_half_step_audits']=audit(opt,law,path,runs[0],folder)
    (RAW/(opt+f'-law{law}-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(opt,law,result['status'],flush=True)


def audit(opt,law,path,run,folder):
    from run_science03_release_material import RAW as SOURCE
    b=json.loads((SOURCE/(opt+'-past-oracle-build.json')).read_text())
    assert sha(b['executable'])==b['executable_sha256']
    frames={1:{},2:{}}
    for line in run['stdout'].splitlines():
        tok=line.split()
        if tok and tok[0]=='RELEASE_FMR_FRAME' and tok[3]=='2':
            frames[int(tok[2])][int(tok[1])]=tok[4:]
    fixture=path.read_text().splitlines();quadrature=fixture[2:10];flux=fixture[11:35]
    audits=[]
    with localcontext() as ctx:
        ctx.prec=75
        B=lambda x:D.from_float(float(x))
        data={node:[list(map(B,row)) for _,row in sorted(rows.items())] for node,rows in frames.items()}
        assert len(data[1])==len(data[2])==4
        F=B(.95);C=B(.05);ts=B(.405);a=B(.09068569631381028);ab=B(1.5114065671225414e-6)
        top=B(.0384-.95+1e-4);bottom=B(-.95-.156-1e-4)
        for step in range(4):
            current=[data[node][step] for node in (1,2)]
            heads=[B(-(ts-f[3])/(ab+a*(ts-f[3]))) for f in current]
            face=F*(heads[0]-heads[1]+1);dt=current[0][1]-current[0][0];rates=[];records=[]
            for node in (1,2):
                f=current[node-1];hp=data[1][step][7]+(node-1)
                text=lambda xs:' '.join(map(str,xs))
                rows=[f'1 {step+1} 8 0',text([f[1],1,0,1,10,F,ts,B(.055),B(2.129973435840454),B(.7873493975544719),B(2e-15)]),'1',*quadrature]
                for past in data[node][:step+1]:rows.extend([text(past[:4]),text(past[4:])])
                rows.extend([text([heads[node-1],hp,1,B(1.5),B(.33),C*f[7],F*f[3],F*f[2],C*f[6],0,0,dt]),'24',*flux])
                p=folder/f'half{step+1}-node{node}-oracle-input.txt';p.write_text('\n'.join(rows)+'\n')
                r=command([b['executable'],p,'old-max'],folder)
                receipt=folder/f'half{step+1}-node{node}-oracle.json';receipt.write_text(json.dumps(r,indent=2)+'\n')
                assert r['returncode']==0,r
                tok=r['stdout'].splitlines()[0].split();assert int(tok[0])<=20000
                rates.append(D(tok[7]));records.append(dict(input_sha256=sha(p),native=r))
            mr=[F*(f[3]-f[2])-dt*((-top-face if i==0 else bottom+face)+rates[i]) for i,f in enumerate(current)]
            dw=sum(C*(f[7]-f[6]) for f in current);macro=dw-dt*(1-sum(rates))
            inventory=F*sum(f[3]-f[2] for f in current)+dw-dt*(1+bottom-top)
            assert max(map(abs,[*mr,macro,inventory]))<D('2e-15')
            audits.append(dict(step=step+1,matrix_residual_cm=list(map(str,mr)),macro_residual_cm=str(macro),
                inventory_cm=str(inventory),oracles=records,
                scope='Independent continuous old/young max law and frozen rational wet-law inverse heads from actual rounded theta; not a formal IEEE or temporal error certificate.'))
    return audits


if __name__=='__main__':
    if sys.argv[1]=='generate':PROBE.write_text(generated_probe())
    elif len(sys.argv)==2:build(sys.argv[1])
    else:route(*sys.argv[1:])
