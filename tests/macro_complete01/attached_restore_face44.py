"""Fixed-state two-sided discriminator of the lower contact cell-face mask.

Uses the reviewed V40 restoration harness. No physical equation is replaced.
The reported secant spans a discrete selector and is not a Jacobian test.
"""
from attached_full_jacobian_probe40 import render_head as base_render
from donor_sources import replace

def render_head(source):
 s=base_render(source)
 s=replace(s,'      use MOD_macropore,only:NumDm,ICpTpSatZon,QInIntSatDmCp',
     '      use MOD_macropore,only:NumDm,ICpTpSatZon,QInIntSatDmCp,SorpDmCp')
 s=replace(s,'      logical::eligible','      logical::eligible\n      real(8)::sorp_saved(madm,macp)')
 s=replace(s,'      hs(1:NN)=h(1:NN);', '      sorp_saved=SorpDmCp\n      hs(1:NN)=h(1:NN);')
 s=replace(s,'           h(col)=hs(col)+dble(side)*pdelta',
     '           SorpDmCp=sorp_saved\n           h(col)=hs(col)+dble(side)*pdelta')
 s=replace(s,"      write(tag,'(A,I1,A)')'fd_',kind,'_after'", "      SorpDmCp=sorp_saved\n      write(tag,'(A,I1,A)')'fd_',kind,'_after'")
 s=replace(s,'      if(mask==31)return','      if(mask/=0.or.t1900<35859.84d0.or.h(30)<=0d0.or.h(31)>=0d0)return')
 s=replace(s,'      kind=0;pupp=1;plow=lower', '      if(fkind/=2.or.ftop>31.or.fbot<30.or.fbot>31)return\n      kind=0;pupp=1;plow=lower')
 s=replace(s,'      cols=[pupp,plow,lower]','      cols=[31,31,31]')
 s=replace(s,'         if(eps<=1d-12)cycle','         eps=10d0**(-jj-2)')
 s=replace(s,'           h(col)=hs(col)+dble(side)*pdelta', '''           ! Original linear zero-pressure interface equals the face below cell30.
           ! Solve its interpolation exactly for h31, holding every other head fixed.
           h(col)=-hs(col-1)*(z(col)-z(col-1)+.5d0*dz(col-1))/(-.5d0*dz(col-1)) &
              +dble(side)*pdelta''')
 s=replace(s,'           call vector_F(2,hgrad)','''           call vector_F(2,hgrad)
           call macro_effective_flow_zone(2,ftop,fbot,flevel,fkind,pvalid)
           write(cu,*)col,pdelta,side,h(col),hs(col-1),ftop,fbot,fkind,F(col),QExcMpMtx(col)
           flush(cu)''')
 return s
