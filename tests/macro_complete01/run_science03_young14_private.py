"""Private static-initial-seed extension with actual inherited clock derivative."""
import json,shutil,os,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'young14-private';RAW.mkdir(exist_ok=True)

def source():
    text=(REPO/'src/process/macropore/mod_macropore_growing_history_exchange.f90').read_text()
    text=text.replace('    logical::alive,old_support_done,','    logical::nonzero_seed_static\n    logical::alive,old_support_done,',1)
    marker='          if(result%old_darcy_margin<=0.and..not.old_support_done.and.initial_S0==0)then'
    assert text.count(marker)==1
    text=text.replace(marker,'''          nonzero_seed_static=.false.
          if(result%old_darcy_margin<=0.and..not.old_support_done.and.initial_S0>0)then
            nonzero_seed_static=.true.
            do id=1,candidate%num_domains
              if(.not.tick())return
              if(h%frames(first)%wet_upper_end_cm(id)/=h%frames(first)%wet_upper_begin_cm(id))nonzero_seed_static=.false.
            enddo
            if(nonzero_seed_static)call capture_static_seed_candidate()
          endif
          if(result%old_darcy_margin<=0.and..not.old_support_done.and.(initial_S0==0.or.nonzero_seed_static))then''')
    marker='        anchor=h%frames(target)%begin_day';assert text.count(marker)==1
    text=text.replace(marker,marker+'''
        if(initial_S0>0)then
          do id=1,candidate%num_domains
            if(.not.tick())return
            len=h%frames(first)%wet_upper_begin_cm(id)
            if(len==0)cycle
            age0=anchor-h%activation_begin_day(node)
            if(age0<=0)then
              result%failure_stage='initial-seed-derivative-bound';result%status=3;return
            endif
            gamma_id=4*config%nominal_wall_fraction(id,node)/diam*sqrt(1-C/cell_height)
            upper=upper+gamma_id*len*initial_S0/(2*h%matrix_reference_volume_cm(node)*sqrt(age0))
          enddo
        endif''')
    # Logging exposes actual valid/refused source work without new source queries.
    marker='      ok=.true.\n    end subroutine\n\n    function old_G'
    assert text.count(marker)==1
    text=text.replace(marker,"      write(error_unit,*)'STATIC_SEED_PAST_INTEGRATED ',result%work_used,result%initial_excess_cm_per_day, &\n        result%past_excess_cm_per_day,result%old_cut_derivative_margin,result%rate_cache_error_cm_per_day\n"+marker)
    a=text.index('  contains\n    subroutine source_clock_shape_bounds');assert a>0
    helper='''
    subroutine capture_static_seed_candidate()
      use,intrinsic::iso_fortran_env,only:int64
      use mod_macropore_material_codec,only:encode_macropore_material_words
      integer(int64),allocatable::words(:)
      character(2048)::path
      integer::env_status,unit
      logical::exists,encoded
      call get_environment_variable('SWAP5_YOUNG14_CAPTURE',path,status=env_status)
      if(env_status/=0.or.len_trim(path)==0)return
      inquire(file=trim(path)//'.macro.bin',exist=exists)
      if(exists)return
      call encode_macropore_material_words(candidate,words,encoded)
      if(.not.encoded)error stop 'diagnostic macro encode'
      open(newunit=unit,file=trim(path)//'.macro.bin',access='stream',form='unformatted',status='new',action='write')
      write(unit)words;close(unit)
      open(newunit=unit,file=trim(path)//'.parameters.txt',status='new',action='write')
      write(unit,'(*(ES27.17,1X))')matrix_head_cm,macro_head_bottom_cm,conductivity_cm_per_day,shape_factor,parallel_factor
      close(unit)
      write(error_unit,*)'STATIC_SEED_CAPTURE ',matrix_head_cm,macro_head_bottom_cm,initial_S0,result%old_darcy_margin
    end subroutine
'''
    text=text[:a]+text[a:].replace('  contains\n    subroutine source_clock_shape_bounds','  contains\n'+helper+'\n    subroutine source_clock_shape_bounds',1)
    return text

def run(opt):
    b=json.loads((PREVIOUS.parent/'sat-fd-runtime'/(opt+'-dependency-build.json')).read_text());entries=b['objects']
    number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir();worker=Path(RES[opt]['path'])/f'worker-science03-young14-private-{number:03d}';worker.mkdir()
    ch=sha(COMPILER)
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
        for path,digest in e['modules'].items():assert sha(path)==digest;shutil.copyfile(path,worker/Path(path).name)
    label='src/process/macropore/mod_macropore_growing_history_exchange.f90';e=next(e for e in entries if e['source']==label)
    src=worker/Path(label).name;src.write_text(source());obj=worker/(src.stem+'.o')
    flags=[f for f in e['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-J'+str(worker)]
    cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker);assert cr['returncode']==0,cr
    for path,digest in e['modules'].items():assert sha(worker/Path(path).name)==digest,'private source changed public ABI'
    replacement=dict(source=str(src),source_sha256=sha(src),object=str(obj),object_sha256=sha(obj),compile=cr)
    src=REPO/'tests/macro_complete01/science03_young14_private.f90';driver_obj=worker/'probe.o'
    cr=command([COMPILER,*flags,'-c',src,'-o',driver_obj],worker);assert cr['returncode']==0,cr
    exe=worker/'private.exe';rsp=worker/'link.rsp'
    args=[*flags,*[obj if q['source']==label else q['object'] for q in entries[:-1]],driver_obj,'-o',exe]
    rsp.write_text('\n'.join('"'+str(a).replace('\\','/')+'"' for a in args)+'\n')
    link=command([COMPILER,'@'+str(rsp)],worker);assert link['returncode']==0,link
    r=dict(build=b,replacement=replacement,source=str(src),source_sha256=sha(src),object=str(driver_obj),object_sha256=sha(driver_obj),compile=cr,
        link=link,link_response=str(rsp),link_response_sha256=sha(rsp),executable=str(exe),executable_sha256=sha(exe),folder=str(dest),public_module_bytes_exact=True)
    (dest/'build.json').write_text(json.dumps(r,indent=2)+'\n')
    inp=PREVIOUS.parent/'incremental-integrated20'/(opt+'-input.txt');native=PREVIOUS.parent/'sat-fd-runtime64'/f'{opt}-native001/64-policy2/write/step013.bin'
    os.environ['SWAP5_YOUNG14_CAPTURE']=str(dest/'captured');os.environ['SWAP5_DIAG_MATERIAL_EVENTS']='1';os.environ['SWAP5_DIAG_YOUNG_BOUND']='1'
    trial=command([exe,inp,'candidate',native,dest],dest);r['trial']=trial
    (dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n')
    assert trial['returncode']==0,dict(stdout=trial['stdout'][-2000:],stderr=trial['stderr'][-1500:])
    assert (dest/'step014-before.bin').read_bytes()==(dest/'step014-after.bin').read_bytes()==native.read_bytes()
    r['input_sha256']=sha(inp);r['initial_owner_sha256']=sha(native);r['result_owner_sha256']=sha(dest/'result-owner.bin')
    r['capture_sha256']=sha(dest/'captured.macro.bin');r['captured_parameters']=(dest/'captured.parameters.txt').read_text()
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,'PRIVATE_STATIC_SEED_STEP14','\n'.join(l for l in trial['stdout'].splitlines() if l.lstrip().startswith(('REFINE_ADMISSION','FMR_SOURCE','FMR_TRIAL'))),flush=True)

if __name__=='__main__':run(sys.argv[1])
