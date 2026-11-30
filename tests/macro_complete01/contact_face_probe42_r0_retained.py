"""Fixed-state two-sided discriminator of the lower contact cell-face mask.

Uses the reviewed V40 restoration harness. No physical equation is replaced.
The reported secant spans a discrete selector and is not a Jacobian test.
"""
from attached_full_jacobian_probe40 import render_head as base_render
from donor_sources import replace

def render_head(source):
 s=base_render(source)
 s=replace(s,'      if(mask==31)return','      if(mask/=0.or.abs(t1900-35859.848d0)>1d-9.or.dt/=dtmin)return')
 s=replace(s,'      kind=0;pupp=1;plow=lower', '      kind=0;pupp=1;plow=lower')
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
