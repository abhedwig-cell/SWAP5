"""Actual FMR saturated continuation and separate-process own file restart.

Reuses only the freshly hash-verified full FMR dependency closure. The selected
old-stock pressure comes from the independent75decimal SPD system. Every native
invocation retains the20s bound. No fill/release event or temporal admission.
"""
import json
import sys
from decimal import Decimal as D, localcontext
from pathlib import Path
import run_science03_cold_material as cold
from run_science03 import command, sha
from run_science03_saturated_material import coefficients

HERE=Path(__file__).parent
RAW=cold.PREVIOUS.parent/'saturated-cold-native';RAW.mkdir(exist_ok=True)
PROBE=HERE/'science03_saturated_cold_probe.f90'


def generated_probe():
    text=cold.generated_probe().replace('program science03_cold_material_probe','program science03_saturated_cold_probe')
    text=text.replace('dt=2d0**(-20)','dt=2d0**(-12)')
    text=text.replace('  integer(int64)::read_parameter_id','  integer(int64)::read_parameter_id\n  integer::law\n  real(real64)::oldhead(n)')
    text=text.replace('  close(10)','  read(10,*)law,oldhead\n  close(10)',1)
    text=text.replace('heads=[-1.5d0,-.5d0]','heads=oldhead')
    text=text.replace('p%parameter_set_id=5050303','p%parameter_set_id=5050303+law')
    text=text.replace("call require(all(cap>0),'native real-soil positive capacity')",
        "call require(all(theta==.405d0).and.all(k==1d0),'native saturated soil tuple')")
    text=text.replace('reshape([0d0,0d0],[1,n]), &','reshape([.12d0,.12d0],[1,n]), &',1)
    text=text.replace('1d0,1.5d0,0,ok','1d0,1.5d0,law,ok',1)
    text=text.replace('reshape([.02d0,.05d0],[1,n])','reshape([.04d0,.05d0],[1,n])',1)
    text=text.replace('f%theta_begin=theta(i);f%theta_end=theta(i)','f%theta_begin=.404d0;f%theta_end=theta(i)',1)
    text=text.replace('  initial=physical\n  call source_check()',
        '''  call close_macropore_absorption_epochs(physical%macropore,ref,physical%pressure_head, &
    physical%water_content,[.true.,.true.],closed_macro,epoch_report)
  call require(epoch_report%valid,'initial saturated history closure')
  physical%macropore=closed_macro
  initial=physical''',1)
    # Export every committed half-step for the independent pressure/cell audit.
    text=text.replace("    call require(did_commit,'commit candidate')",'''    call require(did_commit,'commit candidate')
    call get_state(owner,unchanged)
    call require(all(unchanged%macropore%material_history%activation_epoch==0),'inactive phase preserved')
    call require(all(unchanged%water_content==.405d0),'saturated stock preserved')
    write(*,'(A,ES27.17,4ES27.17)')'SAT_FMR_STATE ',t0+dt,unchanged%pressure_head,unchanged%macropore%water_domain_cp
    do i=1,size(unchanged%macropore%material_history%frames)
      associate(f=>unchanged%macropore%material_history%frames(i))
        write(*,'(A,3I8,8ES27.17)')'SAT_FMR_FRAME ',i,f%node,int(f%activation_epoch),f%begin_day,f%end_day, &
          f%theta_begin,f%theta_end,f%capacity_begin_cm,f%capacity_end_cm,f%wet_upper_begin_cm,f%wet_upper_end_cm
      end associate
    enddo''',1)
    return text


def build(opt):
    assert PROBE.read_text()==generated_probe(),'Regenerate the tracked fixture'
    # Same complete source/object/module hash gate as the active cold route.
    cold.RAW=RAW;cold.PROBE=PROBE;cold.generated_probe=generated_probe_frozen
    cold.build(opt,'worker-science03-saturated-cold')


def generated_probe_frozen():
    return PROBE.read_text()


def route(opt,law):
    law=int(law);b=json.loads((RAW/(opt+'-build.json')).read_text());exe=b['executable']
    assert sha(exe)==b['executable_sha256']
    for e in b['objects']:
        assert sha(cold.REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
    with localcontext() as ctx:
        ctx.prec=75
        initial,_,_=coefficients(law,[D.from_float(.04),D.from_float(.05)])
        text=(cold.PREVIOUS/(opt+'-fmr-input.txt')).read_text()
        path=RAW/(opt+f'-law{law}-input.txt');path.write_text(text+f'{law} '+' '.join(map(str,initial))+'\n')
    index=1
    while (RAW/f'{opt}-law{law}-run{index:03d}').exists():index+=1
    folder=RAW/f'{opt}-law{law}-run{index:03d}';folder.mkdir();checkpoint=folder/'checkpoint.bin'
    runs=[]
    for mode in ('write','read'):
        r=command([exe,path,mode,checkpoint,folder],folder);runs.append(r)
        (RAW/(opt+f'-law{law}-progress.json')).write_text(json.dumps(dict(folder=str(folder),runs=runs),indent=2)+'\n')
        assert r['returncode']==0 and 'COLD_'+mode.upper()+'_PASS' in r['stdout'],r
    assert (folder/'direct.bin').read_bytes()==(folder/'restarted.bin').read_bytes()
    audits=[]
    with localcontext() as ctx:
        ctx.prec=75
        B=lambda x:D.from_float(float(x))
        for run in runs:
            for line in run['stdout'].splitlines():
                tok=line.split()
                if not tok or tok[0]!='SAT_FMR_STATE':continue
                time,*values=map(B,tok[1:]);h=values[:2];water=values[2:]
                oracle,a,s=coefficients(law,water)
                flux=[a[i]-s[i]*h[i] for i in range(2)]
                face=B(.95)*(h[0]-h[1]+1)
                residual=[(-face+flux[0])*D(2)**(-13),(face+flux[1])*D(2)**(-13)]
                inventory=sum(water)-B(.04)-B(.05)-(time-1)
                head_error=[h[i]-oracle[i] for i in range(2)]
                assert max(map(abs,residual))<D('2e-15') and abs(inventory)<D('2e-14')
                assert max(map(abs,head_error))<D('1e-11')
                audits.append(dict(mode=run['argv'][2],time=str(time),head_error=list(map(str,head_error)),
                    native_endpoint=list(map(str,values)),cell_residual_cm=list(map(str,residual)),
                    inventory_cm=str(inventory)))
        assert len(audits)==3
    result=dict(status='ACTUAL_FMR_SIGNED_SATURATED_COLD_RESTART_PASS',optimization=opt,swsep=law,
        folder=str(folder),input_sha256=sha(path),executable_sha256=sha(exe),runs=runs,
        checkpoint_sha256=sha(checkpoint),direct_sha256=sha(folder/'direct.bin'),restored_sha256=sha(folder/'restarted.bin'),
        independent_spd_audits=audits,
        scope='P1 fixed pooled domain, native original soil saturated branch. No located phase event or full application.',
        original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/(opt+f'-law{law}-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(opt,law,result['status'],flush=True)


if __name__=='__main__':
    if sys.argv[1]=='generate':PROBE.write_text(generated_probe())
    elif len(sys.argv)==2:build(sys.argv[1])
    else:route(*sys.argv[1:])
