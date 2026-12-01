! Manufactured smooth wet-end constitutive data, original exchange bodies.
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
 real(8)::thetas(macp)=.4d0,thetar(macp)=.05d0,theta(macp)=.4d0,k(macp+1)=.25d0
end module
module MOD_MvG
 use MOD_arrays
 implicit none
 real(8)::cofgen(40,macp)=0d0
contains
 real(8) function moiscap(ic,head)
  integer,intent(in)::ic
  real(8),intent(in)::head
  moiscap=merge(.001d0,0d0,head<0d0)
 end function
end module
module MOD_macropore
 use MOD_arrays
 implicit none
 real(8)::dfdhmp(macp)=0d0,ppdmcp(madm,macp)=1d0,dipocp(macp)=10d0
 real(8)::cdarcy(madm,macp)=.04d0,frreduq=1d0,shapefacmp=1d0
 real(8)::qoutmtxsatdmcp(madm,macp)=0d0,qinmtxsatdmcp(madm,macp)=0d0
 real(8)::qoutmtxunsdmcp(madm,macp)=0d0
 integer::ICpBtDm(madm)=3,ictopmp=1,swsep=2
 logical::FlEndSrpEvt(madm,macp)=.true.
 integer::ICpTpSatZon=4,ICpTpWaSrDm(madm)=1,icpbtperzon=-1,icptpperzon=-1
 real(8)::TimAbsCumDmCp(madm,macp)=1d0,ThtSrpRefDmCp(madm,macp)=.4d0
 real(8)::SorpDmCp(madm,macp)=.1d0,SorpMax(macp)=.3d0,SorpAlfa(macp)=.5d0
 real(8)::AwlCorFac(macp)=1d0,FrMpWalWet(madm,macp)=1d0,ZWaLevDm(madm)=0d0
 real(8)::SorpFacParl(macp)=.33d0,DiMtxSat(macp)=.25d0,VlMpDmCp(madm,macp)=.04d0
 integer::SwDarcy=1,SwMbF=1,SwAbs=1,ICpBtDmPot(madm)=3
end module
subroutine swap_error(where,message)
 implicit none
 character(*)::where,message
 print *,where,message
 error stop 91
end subroutine
