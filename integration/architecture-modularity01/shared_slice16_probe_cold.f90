! Fresh-process root codec check only; full public cold context is a separate gate.
program shared_slice16_probe_cold
 use iso_fortran_env,only:int8
 use MOD_grid,only:numnod
 use MOD_re_global
 implicit none
 integer::u,n
 logical::ok
 character(4096)::path
 integer(int8),allocatable::before(:),after(:)
 call get_command_argument(1,path)
 open(newunit=u,file=trim(path),access='stream',form='unformatted',status='old')
 inquire(unit=u,size=n);allocate(before(n));read(u)before
 rewind(u);read(u)numnod
 call hps_mod_re_global_read(u,ok);close(u)
 if(.not.ok)error stop 'fresh root image refused'
 call hps_mod_re_global_apply()
 open(newunit=u,status='scratch',access='stream',form='unformatted')
 write(u)numnod;call hps_mod_re_global_write(u);inquire(unit=u,size=n)
 allocate(after(n));read(u,pos=1)after;close(u)
 if(size(before)/=size(after))error stop 'fresh root size differs'
 if(any(before/=after))error stop 'fresh root bytes differ'
 print *,'SHARED_SLICE16_FRESH_PROCESS_ROOT_CODEC_EXACT_PASS',n
end program
