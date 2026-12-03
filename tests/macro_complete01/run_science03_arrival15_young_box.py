"""Private bounded full-young source attempt; production arrival code untouched."""
import json,shutil,os,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;RAW=ROOT/'arrival15-young-box';RAW.mkdir(exist_ok=True)
LABEL='src/process/macropore/mod_macropore_arrival_source.f90'

def source():
    x=(REPO/LABEL).read_text(encoding='utf-8');a=x.index('  subroutine evaluate_grown_arrival_front_source(');z=x.index('  end subroutine evaluate_grown_arrival_front_source',a)
    head,body,tail=x[:a],x[a:z],x[z:]
    marker='    logical::ok,alive,whole,dominated';assert body.count(marker)==1
    body=body.replace(marker,marker+',young_boxed\n    real(real64)::young_midpoint,young_allowance')
    marker='        amount=0\n        do j=1,nq';assert body.count(marker)==1
    body=body.replace(marker,'''        young_boxed=.false.
        if(policy_kind==ARRIVAL_SOURCE_TWO_SIDED.and.whole)then
          call enclose_whole_young(young_midpoint,young_allowance,young_boxed)
          if(result%status==2)return
          write(*,*)'ARRIVAL15_YOUNG_BOX ',end_day,dt,young_boxed,young_midpoint,young_allowance,result%work_used
        endif
        if(young_boxed)then
          young_extra=young_midpoint;rate_error=rate_error+young_allowance
        else
'''+marker)
    marker='        rate_error=rate_error+young_error+128*epsilon(1d0)*abs(young_extra)';assert body.count(marker)==1
    body=body.replace(marker,marker+'\n        endif')
    marker='  contains\n    subroutine strict_past_darcy_bound';assert body.count(marker)==1
    helper=(REPO/'tests/macro_complete01/science03_arrival15_young_box.inc').read_text()
    return head+body.replace(marker,'  contains\n'+helper+'\n    subroutine strict_past_darcy_bound')+tail

def run(opt):
    b=json.loads((ROOT/'young14-runtime'/(opt+'-dependency-build.json')).read_text());entries=b['objects'];ch=sha(COMPILER)
    number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir()
    worker=Path(RES[opt]['path'])/('worker-science03-'+RAW.name+('' if number==1 else f'-{number:03d}'));worker.mkdir()
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
        for path,h in e['modules'].items():assert sha(path)==h;shutil.copyfile(path,worker/Path(path).name)
    e=next(e for e in entries if e['source']==LABEL);src=worker/Path(LABEL).name;src.write_text(source(),encoding='utf-8');obj=worker/(src.stem+'.o')
    flags=[f for f in e['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-J'+str(worker)]
    cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker)
    r=dict(build=b,folder=str(dest),source=str(src),source_sha256=sha(src),compile=cr)
    (dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n');assert cr['returncode']==0,cr
    for p,h in e['modules'].items():assert sha(worker/Path(p).name)==h,'Private body altered public ABI'
    r.update(object=str(obj),object_sha256=sha(obj),modules={str(worker/Path(p).name):h for p,h in e['modules'].items()})
    native=json.loads((ROOT/'young14-runtime'/(opt+'-result.json')).read_text());program=native['programs']['native']
    assert sha(program['source'])==program['source_sha256'] and sha(program['object'])==program['object_sha256'];r['driver']=program
    exe=worker/'private.exe';rsp=worker/'link.rsp'
    args=[*flags,*[obj if q['source']==LABEL else q['object'] for q in entries[:-1]],program['object'],'-o',exe]
    rsp.write_text('\n'.join('"'+str(a).replace('\\','/')+'"' for a in args)+'\n');link=command([COMPILER,'@'+str(rsp)],worker)
    assert link['returncode']==0,link;r.update(link=link,link_response=str(rsp),link_response_sha256=sha(rsp),executable=str(exe),executable_sha256=sha(exe))
    os.environ['SWAP5_DIAG_MATERIAL_EVENTS']='1';os.environ['SWAP5_DIAG_YOUNG_BOUND']='1'
    initial=Path(native['folder'])/'native-write/checkpoint.bin';inp=ROOT/'incremental-integrated20'/(opt+'-input.txt')
    trial=command([exe,inp,'read',initial,dest],dest);r['trial']=trial
    (dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n');assert trial['returncode']==0,trial
    assert (dest/'step015-before.bin').read_bytes()==(dest/'step015-after.bin').read_bytes()==initial.read_bytes()
    r.update(public_module_bytes_exact=True,initial_owner_sha256=sha(initial),result_owner_sha256=sha(dest/'result-owner.bin'),full_macro_goal_achieved=False)
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,'PRIVATE_ARRIVAL15_ATTEMPT',trial['seconds'],flush=True)
    print('\n'.join(l for l in trial['stdout'].splitlines() if l.lstrip().startswith(('REFINE_ADMISSION','FMR_SOURCE','FMR_TRIAL','ARRIVAL15_YOUNG_BOX')))[-5000:],flush=True)

if __name__=='__main__':run(sys.argv[1])
