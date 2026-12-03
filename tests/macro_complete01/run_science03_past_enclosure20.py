"""Explicit test-only source enclosure; production source/default unchanged.

Whole-support positive excess is represented by its interval midpoint/error.
No FMR/locator is linked and no physical state is reconstructed from stdout.
"""
import importlib.util,json,re,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_cold_material import PREVIOUS
from run_science03_arrival_cold import sealed
RAW=PREVIOUS.parent/'past-enclosure20';RAW.mkdir(exist_ok=True)
PROBE=Path(__file__).with_name('science03_past_enclosure20.f90')
WORKER_LABEL='worker-science03-past-enclosure20'
PRELUDE_SOURCES=()

def generated_source():
    text=(REPO/'src/process/macropore/mod_macropore_arrival_source.f90').read_text()
    old='    real(real64)::past_begin,past_end,past_tau,past_speed,past_wet_end,past_base,past_clock_upper,past_gap_lower'
    assert text.count(old)==1
    text=text.replace(old,old+'\n    real(real64)::enclosure_a,enclosure_b,enclosure_upper,enclosure_pad')
    marker="              result%stage='grown-past-clock-bound'"
    assert text.count(marker)==1
    branch='''
              ! TEST ONLY. Nonzero interval, never a zero/Darcy decision.
              ! Positive rule width/node maps lie inside the full support.
              ! Its maximum H=2uDdelta bounds every positive integrand.
              if(ieee_is_finite(domination_ratio).and.domination_ratio>=1)then
                if(.not.tick())return
                enclosure_a=sqrt(past_tau);enclosure_b=sqrt(end_day-past_begin)
                enclosure_pad=(4096+8*real(result%work_used,real64))*epsilon(1d0)
                enclosure_upper=(domination_ratio-1)*past_speed*(enclosure_b-enclosure_a)* &
                  sum(flux_weights)/2*2*enclosure_b*Dcoef* &
                  (past_base+past_speed*(enclosure_b*enclosure_b-past_tau))*(1+enclosure_pad)
                if(ieee_is_finite(enclosure_upper).and.enclosure_upper>=0)then
                  ! Fixed per-frame share of half the existing source ceiling.
                  ! No work/error reset and no deferred unreported positivepart.
                  if(dt*enclosure_upper<=1d-15/size(h%frames))then
                    past_extra=past_extra+enclosure_upper/2
                    rate_error=rate_error+enclosure_upper/2*(1+enclosure_pad)
                    write(0,*)'PAST_ENCLOSURE_SUPPORT ',end_day,idx,domination_ratio,enclosure_upper,result%work_used
                    cycle
                  endif
                endif
              endif
'''
    return text.replace(marker,branch+marker)

def run(opt,original=False):
    raw=RAW/'original' if original else RAW
    raw.mkdir(exist_ok=True)
    serial=1
    while (raw/f'{opt}-native{serial:03d}').exists():serial+=1
    dest=raw/f'{opt}-native{serial:03d}';dest.mkdir()
    worker=Path(RES[opt]['path'])/f'{WORKER_LABEL}-{"original-" if original else ""}{serial:03d}';worker.mkdir()
    source=worker/'mod_macropore_arrival_source.f90'
    source.write_text((REPO/'src/process/macropore/mod_macropore_arrival_source.f90').read_text() if original else generated_source())
    dep_spec=importlib.util.spec_from_file_location('deps',REPO/'tests/support/augment_bartholomeus_backend_sources.py')
    dep=importlib.util.module_from_spec(dep_spec);dep_spec.loader.exec_module(dep)
    dep.USE_RE=re.compile(dep.USE_RE.pattern.replace(r'use\s*',r'use\b\s*'),dep.USE_RE.flags)
    ordered,_=dep.strict_closure(REPO,[PROBE.relative_to(REPO).as_posix()],[PROBE.relative_to(REPO).as_posix()])
    # Explicit dependencies of a private-body shadow are absent from the
    # unchanged production file scanned by strict_closure. Include the named
    # intrinsic-only arithmetic module before that shadow, without reuse.
    prelude=[REPO/p for p in PRELUDE_SOURCES]
    ordered=prelude+[p for p in ordered if p not in prelude]
    flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-I'+str(worker),'-J'+str(worker)]
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    objects=[]
    for original_path in ordered:
        src=source if original_path.name==source.name else original_path
        obj=worker/(src.stem+'.o');digest=sha(src)
        cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker)
        row=dict(source=str(src),source_sha256=digest,object=str(obj),object_sha256=sha(obj) if obj.exists() else None,compile=cr)
        objects.append(row)
        (dest/'build.json').write_text(json.dumps(dict(objects=objects),indent=2)+'\n')
        assert cr['returncode']==0 and sha(src)==digest,cr
    exe=worker/'probe.exe';link=command([COMPILER,*flags,*[e['object'] for e in objects],'-o',exe],worker)
    assert link['returncode']==0,link
    # Actual captured inputs; no new query/day or field context selected.
    capture=json.loads(sealed('SCIENCE03_ARRIVAL_EIGHT_VALUES_EVIDENCE.zip',f'cost/{opt}/record.json'))
    owner=json.loads((PREVIOUS.parent/'birth-owner20'/(opt+'-result.json')).read_text())
    macro=Path(owner['folder'])/'prefix-macro.bin'
    assert sha(macro)=='2e88dc1d276df39dfc0103bf48009f35db5b442b49a4b988942793411d76b310'
    input_path=PREVIOUS.parent/'incremental-integrated20'/(opt+'-input.txt')
    runs={};fixtures={}
    for name,run in (('full',capture['runs'][0]),('half',capture['retry_runs'][1])):
        inputs={}
        for line in run['stderr'].splitlines():
            t=line.split()
            if t and t[0]=='ARRIVAL8_INPUT':inputs[t[3]]=t
        assert len(inputs)==2
        rows=list(inputs.values());horizon=max(float(t[3]) for t in rows)
        qp=dest/(name+'-queries.txt');qp.write_text(f'{len(rows)} {horizon:.17g}\n'+'\n'.join(' '.join(t[3:7]) for t in rows)+'\n')
        fixtures[name]=dict(path=str(qp),sha256=sha(qp),rows=rows)
        if original:
            for idx in (1,2):
                runs[name+str(idx)]=command([exe,input_path,macro,qp,str(idx)],dest)
                (dest/'partial-result.json').write_text(json.dumps(dict(runs=runs,fixtures=fixtures),indent=2)+'\n')
                assert runs[name+str(idx)]['returncode']==0,runs[name+str(idx)]
            continue
        runs[name]=command([exe,input_path,macro,qp],dest)
        (dest/'partial-result.json').write_text(json.dumps(dict(runs=runs,fixtures=fixtures),indent=2)+'\n')
        assert runs[name]['returncode']==0,runs[name]
    r=dict(objects=objects,modules={str(p):sha(p) for p in worker.glob('*.mod')},compiler_sha256=sha(COMPILER),flags=flags,
        link=link,executable=str(exe),executable_sha256=sha(exe),input=str(input_path),input_sha256=sha(input_path),
        macro=str(macro),macro_sha256=sha(macro),runs=runs,fixtures=fixtures,folder=str(dest),
        production_source_changed=False,original_source=original,full_macro_goal_achieved=False)
    for p in (dest/'result.json',raw/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,'PAST_ENCLOSURE_NATIVE_SOURCE',len(objects))
    for name,rn in runs.items():print(name,rn['stdout'])

if __name__=='__main__':run(sys.argv[1],len(sys.argv)>2 and sys.argv[2]=='original')
