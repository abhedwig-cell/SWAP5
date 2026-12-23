program actual_hash120
 use iso_fortran_env,only:int8,int64,iostat_end
 use mod_joint_soil_tissue_state120,only:sha256120
 implicit none
 integer::unit,i,ios
 integer(int64)::count,n
 integer(int8),allocatable::body(:)
 integer(int8)::extra
 character(8)::magic
 character(1024)::path
 call get_command_argument(1,path)
 open(newunit=unit,file=trim(path),access='stream',form='unformatted',status='old',action='read')
 read(unit)magic,count
 if(magic/='S5HV1201'.or.count<1.or.count>1024)error stop 'INVALID_VECTOR_INPUT'
 do i=1,int(count)
  read(unit)n
  if(n<0_int64.or.n>1048576_int64)error stop 'INVALID_VECTOR_LENGTH'
  allocate(body(int(n)))
  if(n>0)read(unit)body
  write(*,'(a,1x,i0,1x,i0,1x,a)')'HASH120',i,n,sha256120(body)
  deallocate(body)
 enddo
 read(unit,iostat=ios)extra
 if(ios/=iostat_end)error stop 'TRAILING_VECTOR_BYTES'
 close(unit)
end program
