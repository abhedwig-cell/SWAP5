! Isolated fixtures, NOT replacement SWAP physics or an alternative runtime.
module MOD_arrays
 implicit none
 integer,parameter::macp=1024
end module
module MOD_swap_base
 implicit none
 integer::swmacro=1,i_instance=1
end module
module MOD_grid
 use MOD_arrays
 implicit none
 integer::numnod
 real(8)::dz(macp),z(macp),zbotcp(macp),disnod(macp+1)
end module
module MOD_swap_mp
 implicit none
 real(8)::CritUndSatVol=.1d0,gwlflcpzo
 integer::nodgwlflcpzo
end module
module variables
 use MOD_arrays
 implicit none
 integer::swbotb=5,nodgwl,bpegwl,npegwl
 real(8)::gwlinp=0d0,pond=0d0,t1900=0d0,gwl,pegwl,pegwl_bot,gwlm1=-5d0,gwlconv=1d9
 real(8)::h(macp),theta(macp),thetas(macp)
end module
subroutine swap_error(where,message)
 implicit none
 character(*)::where,message
 print *,where,message
 error stop 91
end subroutine
subroutine swap_warning(where,message)
 implicit none
 character(*)::where,message
 print *,where,message
 error stop 92
end subroutine
subroutine dtdpst(form,t,s)
 implicit none
 character(*)::form,s
 real(8)::t
 s='fixture'
end subroutine
