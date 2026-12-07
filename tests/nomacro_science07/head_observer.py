"""Qualification-only export of actual accepted Richards equation operands."""
import re

MARKER='! SCIENCE07 OBSERVER'
BODY='''subroutine science07_measure()
 integer::node,unit
 real(8)::upper,lower
 if(swmacro/=0.or.NN<2)error stop 'Unsupported science07 observation'
 open(newunit=unit,file='science07-richards.txt',status='unknown',position='append',action='write')
 write(unit,'(a,1x,*(g0,1x))')'RICHARDS_STEP',t1900,dt,NN,swbotb,ftoph,fllowgwl,flboth, &
  qtop,qbot,CritDevBalCp,CritDevBalTot,CritDevh1Cp,CritDevh2Cp,hsurf,hbot,gwlinp,disnod(NN+1)
 do node=1,NN
  upper=hgrad(node);lower=hgrad(node+1)
  if(node==1.and..not.ftoph)upper=0d0
  if(node==NN)then
   if(.not.(swbotb==1.or.swbotb==5.or.swbotb==9.or.(swbotb==8.and.flboth)))lower=0d0
  end if
  write(unit,'(a,1x,i0,1x,*(es26.17e3,1x))')'RICHARDS_NODE',node,dz(node),FrArMtrx(node), &
   thetm1(node),theta(node),sink(node),source(node),qrot(node),kmean(node),kmean(node+1), &
   upper,lower,F(node),hold(node),h(node),disnod(node),z(node)
 end do
 close(unit)
end subroutine science07_measure
subroutine science07_rejected()
 integer::unit
 open(newunit=unit,file='science07-rejected-trial.txt',status='unknown',position='append',action='write')
 write(unit,'(a,1x,*(g0,1x))')'REJECTED_TRIAL',t1900,dt,numbit, &
  maxval(abs(h(1:numnod)-hm1(1:numnod))),maxval(abs(theta(1:numnod)-thetm1(1:numnod))), &
  abs(gwl-gwlm1),abs(pond-pondm1)
 close(unit)
end subroutine science07_rejected
'''

def instrument(source):
 anchor='      if (.NOT.flnonconv) then      ! convergence has been reached'
 assert source.count(anchor)==1 and MARKER not in source
 call=MARKER+' BEGIN\n         call science07_measure()\n'+MARKER+' END\n'
 target='subroutine vector_F(iTask, hgrad)';assert source.count(target)==1
 result=source.replace(anchor+'\n',anchor+'\n'+call,1).replace(target,MARKER+' BEGIN\n'+BODY+MARKER+' END\n'+target,1)
 rejected='!     reset soil state variables\n';assert result.count(rejected)==1
 result=result.replace(rejected,MARKER+' BEGIN\n      call science07_rejected()\n'+MARKER+' END\n'+rejected,1)
 assert re.sub(r'! SCIENCE07 OBSERVER BEGIN\n.*?! SCIENCE07 OBSERVER END\n','',result,flags=re.S)==source
 return result
