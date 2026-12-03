program science03_pooled_stock_native_probe
  use,intrinsic::iso_fortran_env,only:int64,real64,real128
  use mod_macropore_continuation_state
  use mod_macropore_material_codec
  use mod_macropore_history_reference
  use mod_macropore_pooled_contact_path
  implicit none
  type(macropore_continuation_state_t)::s,copy,decoded,bad,endpoint,legacy,initial
  type(macropore_history_reference_config_t)::config
  type(macropore_history_reference_result_t)::reference
  type(pooled_contact_path_t)::path
  type(pooled_contact_report_t)::report
  integer(int64),allocatable::words(:),again(:),poison(:),before(:)
  real(real64)::oldcap(2,2),oldwater(2,2),c0(2),c1(2),w0(2),w1(2)
  real(real128)::cap,water,wet
  integer::unit,io,bytes,n,nd,k,node,j,i,count,base,identity_index,frame_index
  logical::ok
  character(2048)::mode,input,output,filename
  character(8)::tag
  call get_command_argument(1,mode);call get_command_argument(2,input);call get_command_argument(3,output)
  if(trim(mode)=='cold')then
    call read_words(trim(input),words);call decode_macropore_material_words(words,s,ok)
    call require(ok.and.s%material_history%schema==3,'own schema3 cold decode')
    call path_check(s)
    call encode_macropore_material_words(s,again,ok);call require(ok.and.all(again==words),'own3 cold exact words')
    call write_words(trim(output),again)
    write(*,*)'SCHEMA3_COLD_PASS';stop
  endif
  open(newunit=unit,file=trim(input),status='old',action='read');read(unit,*)count
  do k=1,count
    read(unit,'(A)')filename
    call read_words(trim(filename),words);call decode_macropore_material_words(words,legacy,ok)
    call require(ok.and.legacy%material_history%schema<3,'actual old component decode')
    call encode_macropore_material_words(legacy,again,ok)
    call require(ok.and.size(again)==size(words),'legacy exact size')
    call require(all(again==words),'legacy every word exact')
    write(filename,'(A,I3.3,A)')'legacy-roundtrip-',k,'.bin'
    call write_words(trim(filename),again)
    bad=legacy;bad%material_history%contact_path_identity=1
    call encode_macropore_material_words(bad,again,ok)
    call require(.not.ok.and..not.allocated(again),'old schema cannot hide new identity')
    bad=legacy;allocate(bad%material_history%frames(1)%water_begin_cm(bad%num_domains))
    bad%material_history%frames(1)%water_begin_cm=0
    call encode_macropore_material_words(bad,again,ok)
    call require(.not.ok.and..not.allocated(again),'old schema cannot silently drop raw water fields')
    write(*,*)'LEGACY_COMPONENT_PASS ',k,legacy%material_history%schema,size(words)
  enddo
  read(unit,'(A)')filename;close(unit)
  open(newunit=unit,file=trim(filename),access='stream',form='unformatted',status='old')
  read(unit)tag,nd,n;call require(tag=='S3WG0001'.and.nd==2.and.n==2,'source-bound endpoint geometry')
  call endpoint%initialize(nd,n,ok)
  read(unit)endpoint%icp_bottom_domain,endpoint%sorptivity,endpoint%theta_sorption_ref,endpoint%absorption_time, &
    endpoint%volume_domain_cp,endpoint%water_domain_cp,endpoint%dynamic_volume_cp
  close(unit)
  s=endpoint;oldcap(:,1)=.04d0;oldcap(:,2)=.06d0
  oldwater(:,1)=[.07d0-.06d0,0d0];oldwater(:,2)=[.06d0,.03d0]
  allocate(s%material_history)
  associate(h=>s%material_history)
    h%schema=3;h%num_domains=2;h%num_nodes=2
    h%physics_identity=1001;h%source_rule_identity=1010;h%lineage_id=7003;h%revision=1;h%accepted_day=2
    h%contact_path_identity=MACRO_CONTACT_PATH_POOLED_AFFINE_ACTUAL;h%contact_top_node=1
    h%contact_bottom_domain=[2,2];h%contact_height_cm=[1d0,1d0]
    h%activation_epoch=[1_int64,1_int64];h%common_reference=[0d0,0d0]
    h%matrix_reference_volume_cm=[.98d0,.98d0];h%activation_begin_day=[0d0,0d0]
    allocate(h%patches(0),h%frames(4),h%closed_epochs(0))
    do j=1,4
      node=mod(j-1,2)+1
      associate(f=>h%frames(j))
        f%node=node;f%frame_id=j;f%activation_epoch=1
        f%begin_day=(j-1)/2;f%end_day=f%begin_day+1;f%theta_begin=.3d0;f%theta_end=.3d0
        f%capacity_begin_cm=oldcap(:,node);f%water_begin_cm=oldwater(:,node)
        f%capacity_end_cm=oldcap(:,node);f%water_end_cm=oldwater(:,node)
        if(j>2)then
          f%capacity_end_cm=s%volume_domain_cp(:,node);f%water_end_cm=s%water_domain_cp(:,node)
        endif
        f%wet_lower_begin_cm=[0d0,0d0];f%wet_lower_end_cm=[0d0,0d0]
        f%wet_upper_begin_cm=f%water_begin_cm/f%capacity_begin_cm
        f%wet_upper_end_cm=f%water_end_cm/f%capacity_end_cm
      end associate
    enddo
  end associate
  call require(s%ready(),'schema3 exact source-derived stock history')
  copy=s;call require(copy%same_values(s),'deep copy retains all new raw bits')
  call encode_macropore_material_words(s,words,ok);call require(ok,'schema3 encode')
  before=words
  call decode_macropore_material_words(words,decoded,ok);call require(ok.and.decoded%same_values(s),'schema3 all values exact')
  call encode_macropore_material_words(decoded,again,ok);call require(ok.and.all(again==words),'schema3 every word exact')
  call write_words('schema3.bin',words);call path_check(decoded)
  call evaluate_history_reference(s%material_history,config,1,2d0,2d-15,reference)
  call require(.not.reference%valid.and.reference%status==3.and.reference%work_used==0,'old source cannot reinterpret schema3')
  base=13+nd+5*n+5*nd*n;identity_index=base+1;frame_index=base+2+nd+n+1
  do k=1,8
    poison=words
    select case(k)
    case(1);poison(2)=2
    case(2);poison(identity_index)=0
    case(3);poison(identity_index+1)=0
    case(4);poison(size(poison))=ieor(poison(size(poison)),1_int64)
    case(5);poison(frame_index+7+8*nd)=1
    case(6);poison(size(poison))=int(z'7FF0000000000001',int64)
    case(7);poison(6)=20001
    case(8);poison(identity_index)=2
    end select
    decoded=s;call decode_macropore_material_words(poison,decoded,ok)
    call require(.not.ok.and.decoded%same_values(s),'invalid decode leaves accepted target exact')
    write(*,*)'SCHEMA3_REFUSAL ',k
  enddo
  bad=s;bad%material_history%frames(3)%water_begin_cm(1)=bad%material_history%frames(3)%water_begin_cm(1)*.5d0
  call require(.not.bad%ready(),'source stock continuity mismatch refused')
  bad=s;bad%water_domain_cp(1,1)=bad%water_domain_cp(1,1)*.5d0
  call require(.not.bad%ready(),'owner endpoint mismatch refused')
  initial=s;deallocate(initial%material_history%frames);allocate(initial%material_history%frames(0))
  initial%material_history%accepted_day=0;initial%material_history%revision=0
  call require(initial%ready(),'explicit zero-time initial owner')
  call encode_macropore_material_words(initial,again,ok);call require(ok,'schema3 initial encode')
  call decode_macropore_material_words(again,decoded,ok);call require(ok.and.decoded%same_values(initial),'schema3 initial roundtrip')
  call encode_macropore_material_words(s,again,ok);call require(ok.and.all(again==before),'all codec controls leave source exact')
  ! Manufactured codec-only closed-epoch metadata, not a physical cycle claim.
  bad=s;deallocate(bad%material_history%closed_epochs);allocate(bad%material_history%closed_epochs(1))
  associate(h=>bad%material_history)
    h%activation_epoch(1)=2;h%activation_begin_day(1)=1;h%frames(3)%activation_epoch=2
    h%closed_epochs(1)%node=1;h%closed_epochs(1)%epoch_id=1;h%closed_epochs(1)%source_rule_identity=1010
    h%closed_epochs(1)%begin_day=0;h%closed_epochs(1)%end_day=1;h%closed_epochs(1)%reference=0
  end associate
  call require(bad%ready(),'schema3 closed-epoch format fixture')
  call encode_macropore_material_words(bad,again,ok);call require(ok,'schema3 closed-epoch encode')
  call decode_macropore_material_words(again,decoded,ok);call require(ok.and.decoded%same_values(bad),'closed source identity exact')
  call write_words('schema3-closed-format.bin',again)
  write(*,*)'SCHEMA3_CLOSED_FORMAT_PASS ',size(again)
  write(*,*)'SCHEMA3_NATIVE_PASS ',size(words),s%payload_bytes()
contains
  subroutine require(valid,label)
    logical,intent(in)::valid
    character(*),intent(in)::label
    if(.not.valid)then
      write(*,*)'POOLED_STOCK_NATIVE_FAIL ',label
      error stop 1
    endif
  end subroutine
  subroutine read_words(path,data)
    character(*),intent(in)::path
    integer(int64),allocatable,intent(out)::data(:)
    integer::u,nbytes
    inquire(file=path,size=nbytes);call require(nbytes>0.and.mod(nbytes,8)==0,'bounded word file')
    allocate(data(nbytes/8));open(newunit=u,file=path,access='stream',form='unformatted',status='old')
    read(u)data;close(u)
  end subroutine
  subroutine write_words(path,data)
    character(*),intent(in)::path
    integer(int64),intent(in)::data(:)
    integer::u
    open(newunit=u,file=path,access='stream',form='unformatted',status='new');write(u)data;close(u)
  end subroutine
  subroutine path_check(owner)
    type(macropore_continuation_state_t),intent(in)::owner
    integer::node,paid
    do node=1,2
      c0(node)=owner%material_history%frames(2+node)%capacity_begin_cm(2)
      c1(node)=owner%material_history%frames(2+node)%capacity_end_cm(2)
      w0(node)=owner%material_history%frames(2+node)%water_begin_cm(2)
      w1(node)=owner%material_history%frames(2+node)%water_end_cm(2)
    enddo
    call build_pooled_contact_path(1d0,2d0,[1d0,1d0],c0,c1,w0,w1,path,report);paid=report%work_used
    call require(report%valid,'native actual-stock path after decode')
    call evaluate_pooled_contact_path(path,1,.5_real128,cap,water,wet,report,20000-paid);paid=paid+report%work_used
    call require(report%valid.and.water==0.and.wet==0,'native midpoint stays physically dry')
    write(*,'(A,3ES46.35E4,I10)')'SCHEMA3_POOLED_PATH ',cap,water,wet,paid
  end subroutine
end program
