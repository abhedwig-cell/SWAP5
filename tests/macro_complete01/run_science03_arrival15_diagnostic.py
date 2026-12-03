"""Read-only actual young-cut query accounting at the integrated own14 owner."""
import json,os,shutil,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;RAW=ROOT/'arrival15-diagnostic';RAW.mkdir(exist_ok=True)
LABEL='src/process/macropore/mod_macropore_arrival_source.f90'

def source():
    x=(REPO/LABEL).read_text(encoding='utf-8');a=x.index('  subroutine evaluate_grown_arrival_front_source(');z=x.index('  end subroutine evaluate_grown_arrival_front_source',a)
    head,body,tail=x[:a],x[a:z],x[z:]
    marker='    integer::policy_kind';assert body.count(marker)==1
    body=body.replace(marker,marker+'\n    integer::young_queries')
    marker='    result=arrival_source_result_t();limit=20000;alive=.true.';assert body.count(marker)==1
    body=body.replace(marker,marker+'\n    young_queries=0')
    marker="      result%stage='grown-young-cut'";assert body.count(marker)==1
    body=body.replace(marker,marker+'''
      call capture_arrival15_owner()
      write(*,*)'ARRIVAL15_SOURCE ',end_day,dt,new_wet,oldwet,A,alpha,Dcoef,speed,result%work_used
      write(*,*)'ARRIVAL15_CLOCK ',Tnow,Terror,mean_lower,deriv_lower,deriv_upper,pending_clock_upper,uniform_mean_error
      write(*,*)'ARRIVAL15_COMPONENTS ',initial_extra,past_extra,rate_error,result%enclosed_supports,result%two_sided_supports
''')
    marker='      if(speed>0)then\n        lo=0;hi=sqrt(dt)';assert body.count(marker)==1
    body=body.replace(marker,"      write(*,*)'ARRIVAL15_CUT ',margin,whole_lower,bminus,mean_lower,result%work_used\n"+marker)
    marker='      lag=min(dt,root_age*root_age);s=lag/dt';assert body.count(marker)==1
    body=body.replace(marker,marker+"\n      young_queries=young_queries+1\n      write(*,*)'ARRIVAL15_MEAN_BEGIN ',young_queries,root_age,lag,s,result%work_used")
    marker='      result%work_used=result%work_used+mean_value%work_used';assert body.count(marker)==1
    body=body.replace(marker,marker+"\n      write(*,*)'ARRIVAL15_MEAN_END ',young_queries,mean_value%valid,mean_value%status,mean_value%work_used,result%work_used,mean_value%value,mean_value%error_allowance")
    marker='      value=A*mu**alpha-2*Dcoef*speed*root_age**(3-2*alpha)';assert body.count(marker)==1
    body=body.replace(marker,marker+"\n      write(*,*)'ARRIVAL15_H ',young_queries,mu,mu_error,value,result%work_used")
    marker='  contains\n    subroutine strict_past_darcy_bound';assert body.count(marker)==1
    helper='''  contains
    subroutine capture_arrival15_owner()
      use mod_macropore_material_codec,only:encode_macropore_material_words
      integer(int64),allocatable::words(:)
      character(2048)::path
      integer::env_status,unit
      logical::exists,encoded
      call get_environment_variable('SWAP5_ARRIVAL15_CAPTURE',path,status=env_status)
      if(env_status/=0.or.len_trim(path)==0)return
      inquire(file=trim(path)//'.macro.bin',exist=exists)
      if(exists)return
      call encode_macropore_material_words(accepted,words,encoded)
      if(.not.encoded)error stop 'diagnostic macro encode'
      open(newunit=unit,file=trim(path)//'.macro.bin',access='stream',form='unformatted',status='new',action='write')
      write(unit)words;close(unit)
    end subroutine
    subroutine strict_past_darcy_bound'''
    return head+body.replace(marker,helper)+tail

def run(opt):
    b=json.loads((ROOT/'young14-runtime'/(opt+'-dependency-build.json')).read_text());entries=b['objects'];ch=sha(COMPILER)
    dest=RAW/(opt+'-001');dest.mkdir();worker=Path(RES[opt]['path'])/'worker-science03-arrival15-diagnostic';worker.mkdir()
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
        for path,h in e['modules'].items():assert sha(path)==h;shutil.copyfile(path,worker/Path(path).name)
    e=next(e for e in entries if e['source']==LABEL);src=worker/Path(LABEL).name;src.write_text(source(),encoding='utf-8');obj=worker/(src.stem+'.o')
    flags=[f for f in e['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-J'+str(worker)]
    cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker)
    r=dict(build=b,folder=str(dest),source=str(src),source_sha256=sha(src),compile=cr)
    (dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n');assert cr['returncode']==0,cr
    for p,h in e['modules'].items():assert sha(worker/Path(p).name)==h,'Diagnostic altered public ABI'
    r.update(object=str(obj),object_sha256=sha(obj),modules={str(worker/Path(p).name):h for p,h in e['modules'].items()})
    native=json.loads((ROOT/'young14-runtime'/(opt+'-result.json')).read_text());program=native['programs']['native']
    assert sha(program['source'])==program['source_sha256'] and sha(program['object'])==program['object_sha256']
    r['driver']=program
    exe=worker/'diagnostic.exe';rsp=worker/'link.rsp'
    args=[*flags,*[obj if q['source']==LABEL else q['object'] for q in entries[:-1]],program['object'],'-o',exe]
    rsp.write_text('\n'.join('"'+str(a).replace('\\','/')+'"' for a in args)+'\n');link=command([COMPILER,'@'+str(rsp)],worker)
    assert link['returncode']==0,link;r.update(link=link,link_response=str(rsp),link_response_sha256=sha(rsp),executable=str(exe),executable_sha256=sha(exe))
    os.environ['SWAP5_ARRIVAL15_CAPTURE']=str(dest/'captured');os.environ['SWAP5_DIAG_MATERIAL_EVENTS']='1';os.environ['SWAP5_DIAG_YOUNG_BOUND']='1'
    initial=Path(native['folder'])/'native-write/checkpoint.bin';inp=ROOT/'incremental-integrated20'/(opt+'-input.txt')
    trial=command([exe,inp,'read',initial,dest],dest);r['trial']=trial
    (dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n');assert trial['returncode']==0,trial
    base=Path(native['folder'])/'native-read'
    for p in base.glob('*.bin'):assert p.read_bytes()==(dest/p.name).read_bytes(),p.name
    prefixes=('REFINE_ADMISSION','FMR_SOURCE','FMR_TRIAL')
    select=lambda s:[l for l in s.splitlines() if l.lstrip().startswith(prefixes)]
    assert select(trial['stdout'])==select(native['runs']['native-read']['stdout'])
    r.update(public_module_bytes_exact=True,all_native_bytes_and_original_source_result_lines_exact=True,
        initial_owner_sha256=sha(initial),capture_sha256=sha(dest/'captured.macro.bin'),full_macro_goal_achieved=False)
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,'ARRIVAL15_READ_ONLY_DIAGNOSTIC_NATIVE_EXACT',trial['seconds'],flush=True)

if __name__=='__main__':run(sys.argv[1])
