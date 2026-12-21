"""Derive a bounded successor of the authentic existing TCS6 native driver.

Retained stocks are deliberately manufactured at an accepted day8 boundary;
this tests state transport and actual subsequent execution, not residue physics.
"""
import hashlib,json,subprocess,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()
def prepare(out,input_cache):
 out.mkdir();fixture=out/'fixture';fixture.mkdir();input_cache.mkdir(exist_ok=True)
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()
 materialized={}
 for relative in ('integration/audits/evidence/SWAP431_B111_AUTHORITY.tar.gz.b64','tests/qualification/ppa-wu05-migmac10-canonical-20261006/b111-andelst_meteo.999.gz','tests/fsi/fsi04_real_headcalc_stubs.f90'):
  raw=subprocess.check_output(['git','show',head+':'+relative],cwd=R)
  target=input_cache/relative;target.parent.mkdir(parents=True,exist_ok=True)
  if target.exists():assert target.read_bytes()==raw
  else:target.write_bytes(raw)
  materialized[relative]=dict(ref=head,blob=subprocess.check_output(['git','rev-parse',head+':'+relative],cwd=R,text=True).strip(),sha256=H(raw))
 (input_cache/'CROP15_INPUTS.json').write_text(json.dumps(materialized,indent=2)+'\n')
 shell=R/'tests/fmig431/run_crop_file_weather_production.sh'
 body=shell.read_text().split("<<'PY'\n",1)[1].split('\nPY\n',1)[0]
 script=out/'authentic-fixture.py';script.write_text(body+'\n')
 p=subprocess.run([sys.executable,'-B',script,fixture],cwd=input_cache,capture_output=True,timeout=20)
 (out/'fixture.stdout').write_bytes(p.stdout);(out/'fixture.stderr').write_bytes(p.stderr)
 assert p.returncode==0,p.stderr
 sys.path[:0]=[str(R/'tests/mc-irr01'),str(R/'tests/crop-cycle'),str(R/'tests/crop-co2')]
 from oxygen_source_oracle import prepare as oxygen
 from co2_source_oracle import prepare as co2
 oxygen(input_cache,fixture/'oxygen_oracle.f90');co2(input_cache,fixture/'co2_oracle.f90')
 from tcs6_cycle_driver import prepare_native
 target=out/'crop15_joint_driver.f90';prepare_native(R,target,1,True)
 original=target.read_bytes();s=target.read_text()
 def replace(old,new):
  nonlocal s
  assert s.count(old)==1,(s.count(old),old);s=s.replace(old,new)
 replace('  implicit none\n','''  use mod_kernel_transactions,only:kernel_reconstruct_committed_state_trusted
  use mod_fmr_production_application_bootstrap,only:fmr_weather_crop_native_view_t, &
    export_weather_crop_native_view,reconstruct_weather_crop_native_view
  use mod_fmr_wofost_accepted_window_lineage,only:reconstruct_wofost_crop_event_identity_from_persistence
  implicit none
''')
 replace('  character(32)::continuation_mode,moisture_mode','  character(32)::continuation_mode,moisture_mode,crop15_stocks')
 replace('  call get_command_argument(6,moisture_mode)','  call get_command_argument(8,crop15_stocks)\n  call get_command_argument(6,moisture_mode)')
 # These accepted drivers are unchanged except for the explicit transport probe.
 replace('      prior_uptake=uptake;prior_wr=wr', '''      prior_uptake=uptake;prior_wr=wr
      if(d==8.and.trim(crop15_stocks)=='nonzero')then
        call crop15_manufacture_retained(cs)
        call crop15_check_retained(cs)
        call crop15_preopen_refusals(ta,cs)
      end if''')
 replace("        call ta%restore_weather_crop_continuation(saved,cs,st);call require(st==FMR_APP_BOOT_OK,'fresh native application restore')", "        call ta%restore_weather_crop_continuation(saved,cs,st);call require(st==FMR_APP_BOOT_OK,'fresh native application restore')\n        call crop15_check_retained(cs)")
 replace("        call read_lifecycle(cs,life)\n        call cs%snapshot(ps,ok)","        if(d>=9)call crop15_check_retained(cs)\n        call read_lifecycle(cs,life)\n        call cs%snapshot(ps,ok)")
 replace('            invalid_allocation=allocation;invalid_allocation%fraction=ieee_value(0._real64,ieee_quiet_nan)', '''            call crop15_rollback_image(ta,cs,trim(native_path)//'.rollback-before')
            invalid_allocation=allocation;invalid_allocation%fraction=ieee_value(0._real64,ieee_quiet_nan)''')
 anchor="            call require(st/=FMR_APP_BOOT_OK,'invalid trial before weekly selection rejected')"
 replace(anchor,anchor+'''
            call crop15_rollback_image(ta,cs,trim(native_path)//'.rollback-after')
            call crop15_equal_files(trim(native_path)//'.rollback-before',trim(native_path)//'.rollback-after')''')
 # Consumer input can be an immutable copied v1 image from the original adapter.
 replace("        call read_weather_irrigation_joint_restart_file(trim(native_path)//'.checkpoint',tc,native_record,native_previous,saved,st)", "        call get_command_argument(7,native_path)\n        call read_weather_irrigation_joint_restart_file(trim(native_path),tc,native_record,native_previous,saved,st)\n        call get_command_argument(0,native_path)\n        native_path=trim(native_path)//'.'//trim(phase)")
 replace('contains\n','contains\n'+HELPERS)
 target.write_text(s)
 loaded={}
 for module in list(sys.modules.values()):
  name=getattr(module,'__file__',None)
  if name and Path(name).resolve().is_relative_to(R)and Path(name).suffix=='.py':loaded[str(Path(name).resolve().relative_to(R))]=H(Path(name).read_bytes())
 manifest=dict(source_head=head,authority_shell_sha256=H(shell.read_bytes()),fixture_derivation_sha256=H(body.encode()),original_derived_driver_sha256=H(original),driver_sha256=H(target.read_bytes()),controller_sha256=H(Path(__file__).read_bytes()),helpers_sha256=H(HELPERS.encode()),python_inputs=loaded,input_materializations=materialized,scope='Manufactured retained stocks at accepted day8; actual rooted heat/water/irrigation advance9..10; no retained-residue physics admission')
 (out/'CROP15_JOINT_PREPARED.json').write_text(json.dumps(manifest,indent=2)+'\n')
 return target,fixture

HELPERS='''  subroutine crop15_manufacture_retained(committed)
    type(kernel_committed_state_t),intent(inout)::committed
    type(kernel_committed_state_t)::candidate
    type(fmr_wofost_crop_transaction_persistence_t)::v
    type(fmr_wofost_crop_transaction_state_t)::crop
    class(transaction_state_t),allocatable::physical,decoded
    logical::ok
    integer::st
    real(real64)::time
    call committed%snapshot(physical,ok);call require(ok,'crop15 snapshot accepted crop')
    select type(physical)
    type is(fmr_wofost_crop_transaction_state_t)
      call export_fmr_wofost_crop_transaction_persistence(physical,v,ok,st)
      call require(ok.and.st==0,'crop15 export real typed owner')
    class default
      call require(.false.,'crop15 crop owner type')
    end select
    call require(allocated(v%owner%biomass).and.allocated(v%potential_shadow%biomass),'crop15 actual/potential physical owners')
    v%owner%biomass%retained_dead_biomass=[3d0,4d0]
    v%potential_shadow%biomass%retained_dead_biomass=[5d0,6d0]
    call reconstruct_fmr_wofost_crop_transaction_from_persistence(v,crop,ok,st)
    call require(ok.and.st==0.and.crop%ready(),'crop15 valid manufactured state')
    allocate(decoded,source=crop)
    call committed%current_time(time,ok);call require(ok,'crop15 bound accepted time')
    call kernel_reconstruct_committed_state_trusted(candidate,committed%current_lineage_id(), &
      committed%current_revision(),decoded,time,committed%time_is_bound(),ok,st)
    call require(ok.and.st==0,'crop15 preserve accepted provenance')
    committed=candidate
  end subroutine
  subroutine crop15_preopen_refusals(ta,cs)
    type(fmr_production_application_bootstrap_t),intent(in)::ta
    type(kernel_committed_state_t),intent(in)::cs
    type(fmr_weather_crop_application_continuation_t)::saved,bad
    type(fmr_weather_crop_native_view_t)::native
    type(fmr_wofost_crop_transaction_persistence_t)::v,source
    type(fmr_wofost_crop_transaction_state_t)::crop
    type(kernel_committed_state_t)::committed
    class(transaction_state_t),allocatable::physical,decoded
    logical::ok
    integer::st,mode,u
    real(real64)::time
    character(16)::sentinel
    call ta%capture_weather_crop_continuation(cs,saved,st)
    call require(st==FMR_APP_BOOT_OK,'crop15 preopen accepted capture')
    call cs%snapshot(physical,ok);call require(ok,'crop15 preopen physical')
    select type(physical)
    type is(fmr_wofost_crop_transaction_state_t)
      call export_fmr_wofost_crop_transaction_persistence(physical,source,ok,st)
      call require(ok.and.st==0,'crop15 preopen valid source')
    class default
      call require(.false.,'crop15 preopen crop type')
    end select
    do mode=1,2
      committed=kernel_committed_state_t()
      v=source
      if(mode==1)then
        v%grass_management_present=.true.
      else
        call require(allocated(v%receipt%potential_root_sink_integral),'crop15 actual layered receipt')
        v%receipt%root_layer_reduction_clipped=.true.
        call reconstruct_wofost_crop_event_identity_from_persistence(v%receipt,v%lifecycle%last_event_identity,st)
        call require(st==0,'crop15 valid clipped event identity')
      end if
      call require(v%ready(),'crop15 unsupported framing remains valid owning state')
      call reconstruct_fmr_wofost_crop_transaction_from_persistence(v,crop,ok,st)
      call require(ok.and.st==0,'crop15 valid unsupported reconstructed owner')
      if(allocated(decoded))deallocate(decoded)
      allocate(decoded,source=crop)
      call cs%current_time(time,ok);call require(ok,'crop15 unsupported accepted time')
      call kernel_reconstruct_committed_state_trusted(committed,cs%current_lineage_id(), &
        cs%current_revision(),decoded,time,cs%time_is_bound(),ok,st)
      call require(ok.and.st==0,'crop15 unsupported committed owner')
      call export_weather_crop_native_view(saved,native,st)
      call require(st==FMR_APP_BOOT_OK,'crop15 unsupported native view')
      call export_kernel_committed_state(committed,904001_int64,native%crop,ok,st)
      call require(ok.and.st==0,'crop15 unsupported kernel carrier')
      call reconstruct_weather_crop_native_view(native,bad,st)
      call require(st==FMR_APP_BOOT_OK,'crop15 valid unsupported generic continuation')
      open(newunit=u,file='crop15-sentinel.bin',access='stream',form='unformatted',status='replace')
      write(u)'KEEP-DESTINATION';close(u)
      call write_weather_irrigation_joint_restart_file('crop15-sentinel.bin',bad,st)
      call require(st/=0,'crop15 unsupported framing refused before open')
      open(newunit=u,file='crop15-sentinel.bin',access='stream',form='unformatted',status='old')
      sentinel='';read(u)sentinel(:16);close(u)
      call require(sentinel=='KEEP-DESTINATION','crop15 existing destination sentinel preserved')
    end do
    print '(a)','CROP15_JOINT_GRASS_CLIPPED_PREOPEN_SENTINEL_PASS'
  end subroutine
  subroutine crop15_check_retained(committed)
    type(kernel_committed_state_t),intent(in)::committed
    type(fmr_wofost_crop_transaction_persistence_t)::v
    class(transaction_state_t),allocatable::physical
    logical::ok
    integer::st
    real(real64)::actual(2),potential(2)
    actual=0d0;potential=0d0
    if(trim(crop15_stocks)=='nonzero')then
      actual=[3d0,4d0];potential=[5d0,6d0]
    end if
    call committed%snapshot(physical,ok);call require(ok,'crop15 live loaded snapshot')
    select type(physical)
    type is(fmr_wofost_crop_transaction_state_t)
      call export_fmr_wofost_crop_transaction_persistence(physical,v,ok,st)
      call require(ok.and.st==0.and.v%ready(),'crop15 live valid exported state')
    class default
      call require(.false.,'crop15 live crop type')
    end select
    call require(allocated(v%owner%biomass).and.allocated(v%potential_shadow%biomass),'crop15 live actual/potential owners')
    call require(all(v%owner%biomass%retained_dead_biomass==actual),'crop15 live actual retained exact')
    call require(all(v%potential_shadow%biomass%retained_dead_biomass==potential),'crop15 live potential retained exact')
    print '(a)','CROP15_JOINT_LIVE_RETAINED_EXACT=PASS'
  end subroutine
  subroutine crop15_rollback_image(ta,cs,path)
    type(fmr_production_application_bootstrap_t),intent(in)::ta
    type(kernel_committed_state_t),intent(in)::cs
    character(*),intent(in)::path
    type(fmr_weather_crop_application_continuation_t)::saved
    integer::st
    integer(int64)::tick0,tick1,rate
    call ta%capture_weather_crop_continuation(cs,saved,st)
    call require(st==FMR_APP_BOOT_OK,'crop15 actual rollback capture')
    call system_clock(tick0,rate)
    call write_weather_irrigation_joint_restart_file(path,saved,st)
    call system_clock(tick1)
    call require(st==0,'crop15 actual rollback disk image')
    write(*,'(a,es24.16)')'CROP15_JOINT_FILE_WRITE_SECONDS=',real(tick1-tick0,real64)/real(rate,real64)
  end subroutine
  subroutine crop15_equal_files(left,right)
    character(*),intent(in)::left,right
    character(:),allocatable::a,b
    integer::u,n,m,st
    inquire(file=left,size=n);inquire(file=right,size=m)
    call require(n==m,'crop15 rollback image sizes')
    allocate(character(n)::a,b)
    open(newunit=u,file=left,access='stream',form='unformatted',status='old',iostat=st)
    call require(st==0,'crop15 before open');read(u)a;close(u)
    open(newunit=u,file=right,access='stream',form='unformatted',status='old',iostat=st)
    call require(st==0,'crop15 after open');read(u)b;close(u)
    call require(a==b,'crop15 entire actual water crop heat irrigation rollback bytes')
    print '(a)','CROP15_JOINT_REFUSAL_ROLLBACK_BYTE_EXACT=PASS'
  end subroutine
'''
