"""Read-only final same-state convergence witness for the BLOCK43 candidate."""
from donor_sources import replace

def render_head(source):
 s=source.replace('\r\n','\n')
 s=replace(s,'      if (dabs(sum1) > CritDevBalTot) flnonconv = .TRUE.',
   '      if (dabs(sum1) > CritDevBalTot) flnonconv = .TRUE.\n      call observe_fresh_accept44()')
 routine="\n   subroutine observe_fresh_accept44()\n      use MOD_macropore,only:FrReduQ\n      implicit none\n      integer,save::u=0\n      if(u==0)open(newunit=u,file='macro_fresh_accept44.txt',status='replace')\n      write(u,*)t1900,dt,numbit,maxval(abs(F(1:NN))),CritDevBalCp,sum1,CritDevBalTot, &\n         flnonconv,IDecMpRat,FrReduQ,flunsatok\n      flush(u)\n   end subroutine\n"
 return replace(s,'   subroutine solve_stock_gradient()',routine+'\n   subroutine solve_stock_gradient()')
