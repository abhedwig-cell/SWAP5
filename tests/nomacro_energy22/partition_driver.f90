! Manufactured upstream daily interception, real original timestep routing.
! No original project period or hydraulic/tillage selection is executed.
program original_partition22
 use iso_fortran_env,only:real64
 use mod_params,only:small
 use mod_energy22_original_meteo,only:ProcessMeteoDT,fl_update_meteo,fprecnosnow, &
  swevap,peva,empreva,ptra,ptra_dry,ptra_wet,eintc,aintc,aintcdt,nraidt,graidt,wfrac
 use atmosphere_interface,only:grai
 use mod_swap_base,only:swrain,swmetdetail
 use mod_irrigation,only:gird,nird,isua
 use plant_interface,only:sw_inter
 use variables,only:dt
 implicit none
 integer::inter,mode,k
 real(real64)::amounts(7)
 amounts=[0d0,.5d0*small,nearest(small,-1d0),small,nearest(small,1d0),2d0*small,1d-4]
 do inter=1,2
  do mode=0,2
   do k=1,size(amounts)
    sw_inter=inter;swrain=0;swmetdetail=0;fl_update_meteo=.false.;fprecnosnow=1d0
    swevap=0;peva=.03d0;empreva=0d0;dt=.01d0
    grai=.01d0;gird=0d0;isua=0
    if(mode>0)gird=.005d0
    if(mode==2)isua=1
    aintc=amounts(k);eintc=.1d0;ptra_dry=.02d0;ptra_wet=.01d0;wfrac=0d0
    call ProcessMeteoDT()
    if(fl_update_meteo)error stop 'Original held upstream demand was unexpectedly changed'
    write(*,'(a,3(1x,i0),*(1x,es26.17e3))')'PARTITION22',inter,mode,k, &
      small,dt,amounts(k),grai,gird,graidt,aintcdt,nraidt,nird,wfrac,ptra,peva,empreva
   end do
  end do
 end do
end program
