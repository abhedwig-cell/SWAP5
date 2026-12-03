"""Read-only private-body clock bounds at the already selected uncertain sign."""
import json,shutil,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
RAW=PREVIOUS.parent/'bounded-location20'

def run(opt):
    result=json.loads((RAW/(opt+'-result.json')).read_text());b=result['build']
    number=1
    while (RAW/f'{opt}-clock{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-clock{number:03d}';dest.mkdir()
    worker=Path(RES[opt]['path'])/f'worker-science03-bounded-location-clock20-{number:03d}';worker.mkdir()
    for e in b['objects']:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
    original_folder=Path(b['executable']).parent
    for name,digest in b['modules'].items():
        assert sha(original_folder/name)==digest;shutil.copyfile(original_folder/name,worker/name)
    label='src/process/macropore/mod_macropore_arrival_source.f90'
    text=(REPO/label).read_text();marker='      ratio_ready=.true.';assert text.count(marker)==1
    text=text.replace(marker,"      write(0,*)'BOUNDED_CLOCK ',end_day,frame,past_begin,past_end,past_speed,past_base,clock_min,M, &\n        Terror,Tnow,A,Dcoef,past_tau,span,E,ratio_upper\n"+marker)
    a=text.index('  subroutine evaluate_grown_arrival_front_source(');z=text.index('  end subroutine evaluate_grown_arrival_front_source',a)
    head,body,tail=text[:a],text[a:z],text[z:]
    marker="      result%valid=.true.;result%status=1;result%stage='none'";assert body.count(marker)==1
    body=body.replace(marker,marker+"\n      write(0,*)'BOUNDED_SOURCE ',end_day,result%work_used,result%rate,result%rate_error,result%past_excess, &\n        result%old_excess,result%young_excess,result%darcy")
    text=head+body+tail
    source=worker/'mod_macropore_arrival_source.f90';source.write_text(text);obj=worker/'clock.o'
    flags=[f for f in b['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-J'+str(worker)]
    compile_result=command([COMPILER,*flags,'-c',source,'-o',obj],worker)
    assert compile_result['returncode']==0,compile_result
    assert sha(worker/'mod_macropore_arrival_source.mod')==b['modules']['mod_macropore_arrival_source.mod']
    exe=worker/'clock.exe';link=command([COMPILER,*flags,*[obj if e['source']==label else e['object'] for e in b['objects']],'-o',exe],worker)
    assert link['returncode']==0,link
    runs={}
    for name in ('bounded1','bounded2'):
        old=result['runs'][name]
        native=command([exe,*old['argv'][1:]],dest)
        runs[name]=native
        assert native['stdout']==old['stdout'] and native['returncode']==old['returncode']==0
    r=dict(original=result,source=str(source),source_sha256=sha(source),object=str(obj),object_sha256=sha(obj),
        compile=compile_result,public_module_bytes_exact=True,link=link,executable=str(exe),executable_sha256=sha(exe),runs=runs,
        full_macro_goal_achieved=False)
    for p in (dest/'result.json',RAW/(opt+'-clock.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,'BOUNDED_LOCATOR_CLOCK_TRACE_EXACT',sum(len(r['stderr'].splitlines()) for r in runs.values()))

if __name__=='__main__':run(sys.argv[1])
