"""Bounded native geometry controls; no original model period."""
import json
from pathlib import Path
import sys
from run_science03_geometry import RAW,RES,REFERENCE
from run_science03 import COMPILER,command,sha,RECORD


def run(opt):
    folder=Path(RES[opt]['path'])/'worker-science03-shrink'
    folder.mkdir(exist_ok=False)
    objects=REFERENCE/'build/swap-obj';tt=REFERENCE/'build/ttutil-obj'
    original=Path(RES[opt]['path'])/'worker-science03-geometry-history-original-capacity/macropore.o'
    probe=Path(__file__).with_name('science03_shrink_probe.f90').resolve()
    flags=['-'+opt,'-ffree-line-length-none','-I'+str(objects),'-I'+str(tt)]
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    logs=[]
    value=command([COMPILER,*flags,'-c',probe,'-o',folder/'probe.o'],folder)
    logs.append(value);(folder/'BUILD.json').write_text(json.dumps(logs,indent=2));assert value['returncode']==0,value
    pool=[p for p in sorted(objects.glob('*.o')) if p.name not in ('swap_main.o','macropore.o')]
    value=command([COMPILER,'-o',folder/'probe.exe',folder/'probe.o',original,*pool,tt/'libttutil.a'],folder)
    logs.append(value);(folder/'BUILD.json').write_text(json.dumps(logs,indent=2));assert value['returncode']==0,value
    value=command([folder/'probe.exe'],folder)
    (folder/'RUN.json').write_text(json.dumps(value,indent=2));assert value['returncode']==0,value
    rows=[[float(x) for x in line.split()] for line in value['stdout'].splitlines()]
    assert len(rows)==96
    results=[]
    for r in rows:
        il,k,direction=map(int,r[:3]);theta,vsh,mins,subs,dynamic,total,area,wall=r[3:11]
        assert 0<=dynamic and abs(total-.05-dynamic)<5e-17 and 0<wall<=1 and 0<=area<=.6
        # Manual relation applies to unconstrained positive-crack state.
        residual=dynamic-.95*(vsh-subs)/(1-subs)
        if dynamic>0:assert abs(residual)<2e-16
        # Explicit source projection is recorded separately, never presented as
        # an exact satisfaction of the unconstrained constitutive identity.
        results.append(dict(layer=il,case=k,wetting=bool(direction),theta=theta,
                            shrink=vsh,min_subsidence=mins,subsidence=subs,dynamic=dynamic,
                            manual_relation_residual=residual,wall_factor=wall))
    report=dict(optimization=opt,scope='Actual original SHRINKPAR/SHRINK/MPVOLUME(1), eight original Andelst clay parameter rows, one cell with chosen static volume .05 and fixed diameter10. Original macropore and probe named O0/O2; unchanged O2 donor dependency pool. Both dry/uncracked and wet/precracked trial origins; no actual field trajectory.',
                probe_sha256=sha(probe),module_object_sha256=sha(original),executable_sha256=sha(folder/'probe.exe'),flags=flags,
                run=value,build=logs,rows=rows,results=results,
                largest_manual_relation_residual_at_zero_crack=max(abs(x['manual_relation_residual']) for x in results if x['dynamic']==0))
    (RAW/('shrink-'+opt+'.json')).write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ('run','build','rows','results','flags')}))


def assess():
    records=[json.loads((RAW/('shrink-'+x+'.json')).read_text()) for x in ('O0','O2')]
    assert records[0]['rows']==records[1]['rows']
    r=records[0]
    report=dict(status='ORIGINAL_SHRINKAGE_GEOMETRY_96_NATIVE_CONTROLS_EXACT_O0_O2',scope=r['scope'],
                o0_o2_exact=True,cases_per_variant=96,route_seconds=[x['run']['seconds'] for x in records],route_cap=20,
                zero_crack_constitutive_residual_max=r['largest_manual_relation_residual_at_zero_crack'],
                dry_wet_dynamic_volume_difference_max=max(abs(x['dynamic']-y['dynamic']) for x,y in zip(r['results'][::2],r['results'][1::2])),
                dry_wet_subsidence_difference_max=max(abs(x['subsidence']-y['subsidence']) for x,y in zip(r['results'][::2],r['results'][1::2])),
                zero_crack_interpretation='Original minimum-subsidence/negative-volume projection does not in general satisfy the unconstrained manual identity. Hysteretic constraints and projection require a separately defined feasible geometry law; no automatic original-source patch is adopted.',
                results=r['results'],production_changed=False,original_periods_launched=0,full_macro_goal_achieved=False)
    (RECORD/'SCIENCE03_SHRINK_QUALIFICATION.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='results'}))


if __name__=='__main__':assess() if sys.argv[1]=='assess' else run(sys.argv[1])
