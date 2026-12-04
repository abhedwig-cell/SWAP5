"""Finite Euler-ODE recurrence for the same guarded Abel coefficients.

Only coefficient generation differs from the quadratic convolution method.
The original analytic tail, clocks, stable/Horner windows and ledger remain.
A(D^2)b+B(Db)+Cb=-1/4; multiplying by sqrt(1+gL) gives
At D^2p+Bt Dp+Ct p=-(1+gL)^(5/2). Polynomial degrees are four.
"""
import mpmath as mp
from science03_current_group_polynomial import CurrentGroupPolynomial
from derive_science03_pooled_outer_enclosure import Disc
class CurrentGroupRecurrence(CurrentGroupPolynomial):
    def _coefficients(self,a,c,g,alpha):
        def multiply(x,y):
            z=[Disc(0) for _ in range(len(x)+len(y)-1)]
            for i,xx in enumerate(x):
                for j,yy in enumerate(y):
                    for _ in range(3):self.o.pay()
                    z[i+j]=z[i+j]+xx*yy
            return z
        def scale(x,k):
            z=[]
            for xx in x:
                self.o.pay();self.o.pay();z.append(xx*k)
            return z
        def add(x,y,k=1):
            z=[]
            for xx,yy in zip(x,y):
                for _ in range(3):self.o.pay()
                z.append(xx+k*yy)
            return z
        for _ in range(12):self.o.pay()
        u=2*c-alpha*a
        A=[Disc(1),-(a+c),a*c]
        B=[Disc(0),-((a+c)/2+u),-a*c*(alpha-3)]
        C=[Disc(-mp.mpf('.25')),-u/2,-a*c*(alpha-2)]
        Q2=[Disc(1),2*g,g*g];GQ=[Disc(0),g,g*g]
        At=scale(multiply(Q2,A),4)
        Bt=add(scale(multiply(Q2,B),4),scale(multiply(A,GQ),-4))
        Ct=add(add(scale(multiply(Q2,C),4),scale(multiply(B,GQ),-2)),multiply(A,[Disc(0),-2*g,g*g]))
        p=[];rhs=Disc(1)
        for n in range(self.N+1):
            if n:
                self.o.pay();self.o.pay();rhs=rhs*g*(mp.mpf('3.5')-n)/n
            self.o.pay();value=-rhs
            for j in range(1,min(4,n)+1):
                for _ in range(5):self.o.pay()
                value=value-(At[j]*(n-j)**2+Bt[j]*(n-j)+Ct[j])*p[n-j]
            self.o.pay();p.append(value/(4*n*n-1))
        return p
