! New controls distinguish the inner gross-rain threshold as well as aintcdt.
program tiny_partition22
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
 integer::inter,j,k
 real(real64)::rains(3),fractions(3)
 rains=[.5d0*small,small,nearest(small,1d0)];fractions=[0d0,.5d0,1d0]
 do inter=1,2
  do j=1,3
   do k=1,3
    sw_inter=inter;swrain=0;swmetdetail=0;fl_update_meteo=.false.;fprecnosnow=1d0
    swevap=0;peva=.03d0;empreva=0d0;dt=.01d0
    grai=rains(j);gird=0d0;isua=0;aintc=fractions(k)*grai
    eintc=.1d0;ptra_dry=.02d0;ptra_wet=.01d0;wfrac=0d0
    call ProcessMeteoDT()
    write(*,'(a,3(1x,i0),*(1x,es26.17e3))')'PARTITION22',inter,10+j,k, &
      small,dt,fractions(k)*grai,grai,gird,graidt,aintcdt,nraidt,nird,wfrac,ptra,peva,empreva
   end do
  end do
 end do
end program
