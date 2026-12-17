program state_driver
 use iso_fortran_env,only:int64,real64,int8,int32
 use mod_b2_interval_state
 use mod_b2_restart_file
 implicit none
 type(b2_interval_state_t)::base,candidate,cold,other,sentinel
 integer::status,unit,ios,nbytes
 integer(int8),allocatable::bytes(:)
 integer(int64)::crc
 integer(int8)::byte
 integer(int64)::stamp
 character(512)::path,mode
 call get_command_argument(1,path);call get_command_argument(2,mode)
 if(b2_crc64([49_int8,50_int8,51_int8,52_int8,53_int8,54_int8,55_int8,56_int8,57_int8]) &
  /=int(z'2B9C7EE4E2780C8A',int64))stop 9
 base%identity=repeat('a',64);base%water%active_nodes=2
 base%water%pressure_head=[-500d0,-900d0];base%water%water_content=[.2d0,.3d0]
 base%water%groundwater_level=-1000d0;base%soil_temperature_c=[15d0,14d0]
 base%canopy_storage_mm=.2d0;base%canopy_temperature_c=16d0
 base%boesten%spev=.7d0;base%boesten%saev=.5d0
 if(.not.validate_b2_interval_state(base))stop 10
 if(trim(mode)=='write')then
  call stage_b2_interval_candidate(base,base%water,base%soil_temperature_c,.1d0,17d0,base%boesten, &
   900d0,.true.,candidate,status)
  if(status/=0)stop 11
  stamp=b2_state_fingerprint(base)
  call write_b2_restart(trim(path),candidate,status)
  if(status/=0)stop 12
  call write_b2_restart(trim(path),base,status)
  if(status/=B2_RESTART_IO)stop 13
  if(stamp/=b2_state_fingerprint(base))stop 14
  print *, 'STATE_NATIVE_WRITE=PASS'
  stop
 endif
 call read_b2_restart(trim(path),base%identity,cold,status)
 if(status/=0)stop 15
 call stage_b2_interval_candidate(base,base%water,base%soil_temperature_c,.1d0,17d0,base%boesten, &
  900d0,.true.,candidate,status)
 if(b2_state_fingerprint(cold)/=b2_state_fingerprint(candidate))stop 16
 if(cold%parent_fingerprint/=candidate%parent_fingerprint)stop 17
 other=base;other%water%pressure_head(1)=-501d0;sentinel=other
 call accept_b2_interval_candidate(other,cold,0_int64,status)
 if(status/=B2_STATE_STALE.or.b2_state_fingerprint(other)/=b2_state_fingerprint(sentinel))stop 18
 call accept_b2_interval_candidate(base,cold,0_int64,status)
 if(status/=0)stop 19
 call accept_b2_interval_candidate(base,cold,0_int64,status)
 if(status/=B2_STATE_STALE)stop 20
 sentinel=candidate
 call stage_b2_interval_candidate(base,base%water,base%soil_temperature_c,.3d0,18d0,base%boesten, &
  900d0,.false.,candidate,status)
 if(status/=B2_STATE_TRIAL_FAILED.or.b2_state_fingerprint(candidate)/=b2_state_fingerprint(sentinel))stop 21
 ! Wrong identity and corrupt/truncated bytes must preserve existing caller state.
 stamp=b2_state_fingerprint(base)
 call read_b2_restart(trim(path),repeat('b',64),base,status)
 if(status/=B2_RESTART_IDENTITY.or.b2_state_fingerprint(base)/=stamp)stop 22
 open(newunit=unit,file=trim(path),access='stream',form='unformatted',status='old',action='read')
 inquire(unit=unit,size=nbytes);allocate(bytes(nbytes))
 read(unit)bytes;close(unit)
 ! Valid CRC cannot make an unknown schema acceptable.
 bytes(17:20)=transfer(99_int32,bytes(17:20))
 crc=b2_crc64(bytes(:nbytes-8));bytes(nbytes-7:)=transfer(crc,bytes(nbytes-7:))
 open(newunit=unit,file=trim(path)//'.version',access='stream',form='unformatted',status='new')
 write(unit)bytes;close(unit)
 call read_b2_restart(trim(path)//'.version',base%identity,base,status)
 if(status/=B2_RESTART_FORMAT.or.b2_state_fingerprint(base)/=stamp)stop 24
 open(newunit=unit,file=trim(path)//'.truncated',access='stream',form='unformatted',status='new')
 write(unit)bytes(:nbytes-1);close(unit)
 call read_b2_restart(trim(path)//'.truncated',base%identity,base,status)
 if(status/=B2_RESTART_FORMAT.or.b2_state_fingerprint(base)/=stamp)stop 25
 open(newunit=unit,file=trim(path)//'.trailing',access='stream',form='unformatted',status='new')
 write(unit)bytes,0_int8;close(unit)
 call read_b2_restart(trim(path)//'.trailing',base%identity,base,status)
 if(status/=B2_RESTART_FORMAT.or.b2_state_fingerprint(base)/=stamp)stop 26
 open(newunit=unit,file=trim(path),access='stream',form='unformatted',status='old',action='readwrite')
 read(unit,pos=1)byte
 byte=ieor(byte,1_int8);write(unit,pos=1)byte
 close(unit)
 call read_b2_restart(trim(path),base%identity,base,status)
 if(status/=B2_RESTART_FORMAT.or.b2_state_fingerprint(base)/=stamp)stop 23
 ! A physical route is persisted in V2; a wrong/missing requested route cannot
 ! replace a caller's accepted state even with matching case identity and CRC.
 other=base;other%configuration_fingerprint=12345_int64
 call write_b2_restart(trim(path)//'.config',other,status)
 if(status/=0)stop 27
 sentinel=base;stamp=b2_state_fingerprint(sentinel)
 call read_b2_restart(trim(path)//'.config',base%identity,sentinel,status)
 if(status/=B2_RESTART_IDENTITY.or.b2_state_fingerprint(sentinel)/=stamp)stop 28
 call read_b2_restart(trim(path)//'.config',base%identity,sentinel,status,12345_int64)
 if(status/=0.or.b2_state_fingerprint(sentinel)/=b2_state_fingerprint(other))stop 29
 print *, 'STATE_NATIVE_COLD_TRANSACTION_CORRUPTION=PASS'
end program
