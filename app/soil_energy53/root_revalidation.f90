! Optional compatibility seam for the explicitly bounded original Feddes route.
module original_root_revalidation53
 use, intrinsic::ieee_arithmetic,only:ieee_is_finite
 use MOD_grid,only:numnod
 use MOD_swap_base,only:swmacro,swfrost
 use variables,only:h,theta,gwl,pond,hm1,thetm1,gwlm1,pondm1,swkimpl,swbotb
 use plant_interface,only:sw_drought,fl_cropemergence,sw_oxygen,noddrz,rd,hlim3l,hlim3h,hlim4
 use MOD_meteo,only:ptra
 use MOD_cropdevelopment,only:sw_salinity,sw_compensate,swdmi2rd,adcrl,adcrh,cumdens_top
 use MOD_rootextraction,only:RootExtraction
 implicit none
 private
 public::revalidate_original_root53
contains
 subroutine revalidate_original_root53(status)
  integer,intent(out)::status
  status=53101
  if(swmacro/=0.or.swfrost/=0.or.swbotb/=6.or.swkimpl/=1) return
  if(sw_drought/=1.or.sw_oxygen/=0.or.sw_salinity/=0.or.sw_compensate/=0.or.swdmi2rd/=0) return
  if(.not.fl_cropemergence) return
  status=53102
  if(numnod<1.or.numnod>size(h).or.noddrz<1.or.noddrz>numnod) return
  if(noddrz+1>size(cumdens_top)) return
  if(.not.all(ieee_is_finite([rd,ptra,hlim3l,hlim3h,hlim4,adcrl,adcrh,gwl,pond]))) return
  if(.not.all(ieee_is_finite(h(1:numnod))).or..not.all(ieee_is_finite(theta(1:numnod)))) return
  if(.not.all(ieee_is_finite(cumdens_top(1:noddrz+1)))) return
  if(rd<=1d-14.or.ptra<=1d-10.or.adcrh<=adcrl) return
  if(hlim4>=hlim3l.or.hlim4>=hlim3h) return
  if(any(cumdens_top(2:noddrz+1)<cumdens_top(1:noddrz))) return
  if(cumdens_top(1)/=0d0.or.cumdens_top(noddrz+1)>1d0) return
  status=53103
  if(any(h(1:numnod)/=hm1(1:numnod)).or.any(theta(1:numnod)/=thetm1(1:numnod))) return
  if(gwl/=gwlm1.or.pond/=pondm1) return
  call RootExtraction(2)
  status=0
 end subroutine
end module
