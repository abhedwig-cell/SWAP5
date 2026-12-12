! Independent reader oracle: link the byte-exact original complete MOD_RIA.
! No hydraulic formula or input quantization is reimplemented here.
program original_active_ria_input_reference
 use MOD_RIA,only:RIA_Reader
 use DoublePrec,only:dp
 use SHPvariables,only:nLayer,SWRCpars,UHCCpars,HeatOn
 use KVapor,only:VaporCond,Temp,KvapV
 use MOD_swap_base,only:unit_log
 use,intrinsic::ieee_arithmetic,only:ieee_is_finite
 implicit none
 character(len=2048)::input,dump
 real(dp),allocatable::cache(:)
 integer::ncache
 call get_command_argument(1,input);call get_command_argument(2,dump)
 if(len_trim(input)==0.or.len_trim(dump)==0)error stop 'Missing original active RIA input reference arguments'
 unit_log=6
 call rdinit(31,6,trim(input))
 call RIA_Reader()
 if(nLayer/=2.or..not.(HeatOn.or.VaporCond))error stop 'Foreign active RIA original reader reference domain'
 if(.not.all(ieee_is_finite(SWRCpars)).or..not.all(ieee_is_finite(UHCCpars)).or. &
    .not.ieee_is_finite(Temp))error stop 'Nonfinite original active RIA reader inputs'
 ncache=0
 if(VaporCond.and..not.HeatOn)ncache=4
 allocate(cache(ncache))
 if(ncache>0)cache=[KvapV%WaterDensity,KvapV%T,KvapV%SaturatedVaporDensity,KvapV%Diffusivity]
 if(.not.all(ieee_is_finite(cache)))error stop 'Nonfinite original initialized fixed RIA cache'
 open(33,file=trim(dump),status='new',form='unformatted',access='stream')
 write(33)nLayer,storage_size(0.0_dp)/8,merge(1,0,HeatOn),merge(1,0,VaporCond),ncache
 ! Preserve original column-major arrays. Independent Python maps their actual
 ! words to the distinct active native witness, with no numerical conversion.
 write(33)SWRCpars,UHCCpars,Temp,cache
 close(33)
 write(*,'(a,5(1x,i0))')'ACTUAL_ORIGINAL_ACTIVE_RIA_READER_REFERENCE',nLayer,storage_size(0.0_dp)/8, &
                      merge(1,0,HeatOn),merge(1,0,VaporCond),ncache
end program
