"""Stable SAME signed-canopy quadrature on owned copies, not core source.

For negative b and an uncapped endpoint, replace subtraction of large nearly
equal terms by the positive exponential moments already defining this ODE.
No inventory, physical gate or tolerance is changed.
"""
from pathlib import Path

def once(s,old,new):
 if s.count(old)!=1:raise ValueError(('signed quadrature anchor',old[:100],s.count(old)))
 return s.replace(old,new,1)

def patch_canopy_interval(path):
 p=Path(path);s=p.read_text()
 s=once(s,'  real(real64),intent(out)::phi,psi\n',
  '''  real(real64),intent(out)::phi,psi
  real(real64)::tp,tq,np,nq,d
  integer::k
  if(x<0.and.x>=-1)then
   ! Positive series: phi=sum(d**k/(k+1)!), psi=sum(d**k/(k+2)!).
   ! No cancellation or physical cutoff; termination is rounded-sum equality.
   d=-x;phi=1;tq=.5d0;psi=tq;tp=1
   do k=1,64
    tp=tp*d/real(k+1,real64);tq=tq*d/real(k+2,real64)
    np=phi+tp;nq=psi+tq
    if(np==phi.and.nq==psi)exit
    phi=np;psi=nq
   enddo
   return
  endif
''')
 s=once(s,'''    else
     if(d<1d-4)then
      call moments(-d,p,q)
      store=s0*exp(d)+a*p;meanstore=s0*p+a*q
''','''    else
     if(d<=1d0)then
      call moments(-d,p,q)
      store=s0*exp(d)+a*p;meanstore=s0*p+a*q
''')
 s=once(s,'  real(real64)::a,b,d,u,initial_rate,cap_rate,store,meanstore,z,p,q,logratio\n',
  '  real(real64)::a,b,d,u,initial_rate,cap_rate,store,meanstore,z,p,q,logratio,y,hit_ratio\n')
 s=once(s,'''     logratio=log(cap_rate)-log(initial_rate)
     u=logratio/d
''','''     if(d<=1d0.and.(capacity-s0)*.5d0<=initial_rate)then
      ! phi(d)<=phi(1)<2: this bounded ratio covers every first hit
      ! within this interval when d<=1, without a difference of logarithms.
      y=d*((capacity-s0)/initial_rate)
      call growth_hit_moment(y,hit_ratio)
      u=((capacity-s0)/initial_rate)*hit_ratio
     else
      logratio=log(cap_rate)-log(initial_rate)
      u=logratio/d
     endif
''')
 s=once(s,'''    if(u<=1)then
     store=capacity
     if(d<1d-4)then
''','''    if(u<=1)then
     store=capacity
     if(d<=1d0)then
''')
 s=once(s,'\n pure subroutine moments(x,phi,psi)\n','''
 pure subroutine growth_hit_moment(y,value)
  real(real64),intent(in)::y
  real(real64),intent(out)::value
  real(real64)::term,next
  integer::k
  if(y<=.5d0)then
   value=1;term=1
   do k=1,64
    term=-term*y;next=value+term/real(k+1,real64)
    if(next==value)exit
    value=next
   enddo
  else
   value=log(1+y)/y
  endif
 end subroutine
 pure subroutine moments(x,phi,psi)
''')
 p.write_text(s,newline='\n')
