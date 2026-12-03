"""Private sufficient old-Darcy certificate; exact point/young law retained."""
import json,shutil,os,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
ROOT=PREVIOUS.parent;RAW=ROOT/'refinement128-private';RAW.mkdir(exist_ok=True)
LABEL='src/process/macropore/mod_macropore_growing_history_exchange.f90'

def source():
    x=(REPO/LABEL).read_text(encoding='utf-8')
    marker='    logical::nonzero_seed_static';assert x.count(marker)==1
    x=x.replace(marker,marker+'\n    logical::global_old_ready,old_certified\n    real(real64)::global_old_clock')
    marker='    query_clock_bound_valid=.false.;query_clock_bound=0;reference_error=0';assert x.count(marker)==1
    x=x.replace(marker,marker+'\n    global_old_ready=.false.;global_old_clock=0')
    marker='          if(result%old_darcy_margin<=0.and..not.result%uniform_initial_max_integrated)then';assert x.count(marker)==1
    x=x.replace(marker,'''          if(result%old_darcy_margin<=0.and..not.result%uniform_initial_max_integrated)then
            call certify_old_by_clock(old_certified)
            if(result%status==2)return
            write(error_unit,*)'REFINE128_OLD_CERT ',old_certified,global_old_ready,global_old_clock,result%old_darcy_margin,result%work_used
          endif
'''+marker)
    marker='        call coarse_clock_derivative(global_clock_bound,coarse_ok)';assert x.count(marker)==1
    x=x.replace(marker,'''        if(global_old_ready)then
          coarse_ok=.true.;global_clock_bound=global_old_clock
        else
'''+marker+'\n        endif')
    marker='    subroutine source_clock_shape_bounds';assert x.count(marker)==1
    return x.replace(marker,(REPO/'tests/macro_complete01/science03_refinement128_old_certificate.inc').read_text()+'\n'+marker,1)

def run(opt):
    prior=json.loads((ROOT/'refinement128-diagnostic'/(opt+'-result.json')).read_text());b=prior['build'];entries=b['objects'];ch=sha(COMPILER)
    dest=RAW/(opt+'-001');dest.mkdir();worker=Path(RES[opt]['path'])/'worker-science03-refinement128-private';worker.mkdir()
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
        for p,h in e['modules'].items():assert sha(p)==h;shutil.copyfile(p,worker/Path(p).name)
    e=next(e for e in entries if e['source']==LABEL);src=worker/Path(LABEL).name;src.write_text(source(),encoding='utf-8');obj=worker/(src.stem+'.o')
    flags=[f for f in e['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-J'+str(worker)]
    cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker)
    r=dict(build=b,folder=str(dest),source=str(src),source_sha256=sha(src),compile=cr)
    (dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n');assert cr['returncode']==0,cr
    for p,h in e['modules'].items():assert sha(worker/Path(p).name)==h,'Private certificate changed public ABI'
    r.update(object=str(obj),object_sha256=sha(obj),modules={str(worker/Path(p).name):h for p,h in e['modules'].items()})
    driver=prior['replacements'][-1];assert sha(driver['source'])==driver['source_sha256'] and sha(driver['object'])==driver['object_sha256'];r['driver']=driver
    exe=worker/'point18.exe';rsp=worker/'link.rsp'
    rsp.write_text('\n'.join('"'+str(a).replace('\\','/')+'"' for a in [*flags,*[obj if q['source']==LABEL else q['object'] for q in entries[:-1]],driver['object'],'-o',exe])+'\n')
    link=command([COMPILER,'@'+str(rsp)],worker);assert link['returncode']==0,link
    r.update(link=link,link_response=str(rsp),link_response_sha256=sha(rsp),executable=str(exe),executable_sha256=sha(exe))
    args=prior['trial']['argv'].copy();args[0]=str(exe);args[4]=str(dest)
    os.environ['SWAP5_DIAG_MATERIAL_EVENTS']='1';os.environ['SWAP5_DIAG_YOUNG_BOUND']='1'
    trial=command(args,dest);r['trial']=trial
    (dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n');assert trial['returncode']==0,trial
    initial=Path(args[3]);assert initial.read_bytes()==(dest/'step018-before.bin').read_bytes()==(dest/'step018-after.bin').read_bytes()
    r.update(public_module_bytes_exact=True,initial_owner_sha256=sha(initial),result_owner_sha256=sha(dest/'result-owner.bin'),full_macro_goal_achieved=False)
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,'PRIVATE_OLD_DARCY_CERTIFICATE',trial['seconds'],flush=True)
    print('\n'.join(l for l in trial['stdout'].splitlines() if l.lstrip().startswith(('REFINE_ADMISSION','FMR_SOURCE','FMR_TRIAL'))),flush=True)

if __name__=='__main__':run(sys.argv[1])
