program checkpoint_gate91
 use MOD_grid,only:numnod
 use MOD_swap_base,only:swmacro,swsolu,swhyst,swsnow,swfrost,swdra,swhea,swcalt,swtill
 use hybrid_output_thermal_domain,only:hybrid_output_thermal_checkpoint
 implicit none
 integer::u,ios,n
 character(len=256)::arg,path,mode
 logical::restoring
 call get_command_argument(1,arg);read(arg,*,iostat=ios)n;if(ios/=0.or.n<1.or.n>2)error stop 'Bad neutral gate N'
 call get_command_argument(2,mode);call get_command_argument(3,path)
 if(trim(mode)/='write'.and.trim(mode)/='read')error stop 'Bad neutral gate operation'
 numnod=n;swmacro=0;swsolu=0;swhyst=0;swsnow=1;swfrost=0;swdra=0;swhea=1;swcalt=2;swtill=0
 restoring=trim(mode)=='read'
 if(restoring)then
  open(newunit=u,file=trim(path),form='unformatted',status='old',action='read')
 else
  open(newunit=u,file=trim(path),form='unformatted',status='new',action='write')
 endif
 call hybrid_output_thermal_checkpoint(u,restoring)
 close(u)
 print '(a)', 'ACTUAL91_THERMAL_DOMAIN_GATE_RETURNED'
end program
