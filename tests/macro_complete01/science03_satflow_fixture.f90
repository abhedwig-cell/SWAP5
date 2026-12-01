! Fixture modules for the unmodified SATFLOW body from the archived distribution.
module MOD_arrays
 implicit none
 integer,parameter::macp=32,madm=4
end module
module parameters
 implicit none
 real(8),parameter::pi=3.1415926535897932384626433832795d0
end module
module MOD_grid
 use MOD_arrays
 implicit none
 integer::numnod=3,layer(macp)=1
 real(8)::z(macp)=0d0,dz(macp)=2d0
end module
module variables
 use MOD_arrays
 implicit none
 real(8)::ksatfit(macp)=.25d0,h(macp)=0d0,dt=.01d0
end module
module MOD_macropore
 use MOD_arrays
 implicit none
 real(8)::dfdhmp(macp)=0d0,ppdmcp(madm,macp)=1d0,dipocp(macp)=10d0
 real(8)::cdarcy(madm,macp)=.04d0,frreduq=1d0,shapefacmp=1d0
 real(8)::qoutmtxsatdmcp(madm,macp)=0d0,qinmtxsatdmcp(madm,macp)=0d0
 integer::ICpBtDm(madm)=3,ictopmp=1,swsep=2
end module
subroutine swap_error(where,message)
 implicit none
 character(*)::where,message
 print *,where,message
 error stop 91
end subroutine
