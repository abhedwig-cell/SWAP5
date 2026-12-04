"""Guarded Horner windows over the qualified immutable N40 coefficients.

The cached current newborn integral is actually computed/paid. Literal tiny
intervals use the qualified stable difference path; no clock identity from
rounded absolute times. All methods retain the one inherited work ledger.
"""
import mpmath as mp
from science03_current_group_series import CurrentGroupSeries
from derive_science03_pooled_outer_enclosure import Disc,Unsupported

class CurrentGroupPolynomial(CurrentGroupSeries):
    def __init__(self,data,text,limit=20000):
        super().__init__(data,text,limit)
        try:
            self.now=[]
            for domain in self.new:
                self.o.pay();value=self.integrated(domain,domain['Lq']);self.o.pay();self.now.append(value)
            self.preparation_work=self.o.work
        except (RuntimeError,Unsupported):self.ready=False;raise
    def integrated(self,domain,L):
        if L<=0:return Disc(0)
        LD=Disc(L,mp.mpf('1e-60')*max(1,abs(L)))
        if LD.c<=LD.r:raise Unsupported('polynomial entry disc')
        p=Disc(0)
        for n in range(self.N,-1,-1):
            self.o.pay();p=p*LD+domain['p'][n]/(n+mp.mpf('1.5'))
        value=domain['K']*LD*LD.power(mp.mpf('.5'))*p
        return Disc(value.c,value.r+L*domain['tail_rate']/(self.N+mp.mpf('2.5')))
    def _evaluate_delta(self,delta):
        delta=mp.mpf(delta)
        if delta>0 and self.q-delta==self.q:return super()._evaluate_delta(delta)
        self.o.pay()
        if delta<0 or delta>self.q-self.t0:raise Unsupported('outside current group')
        if delta==0:return mp.mpf(0),mp.mpf(0)
        # If a positive entry distance cannot be enclosed without its branch,
        # use the paid stable difference route, retaining the attempted work.
        if any(0<d['Lq']-delta<=mp.mpf('1e-60') for d in self.new):return super()._evaluate_delta(delta)
        answer=Disc(0)
        for d,(domain,now) in enumerate(zip(self.new,self.now)):
            self.o.pay();self.o.pay();answer=answer+now-self.integrated(domain,domain['Lq']-delta)
        for prefactor in self.old:
            self.o.pay();mid=self.q-delta/2;radius=delta*(4+mp.mpf(1)/4)/4
            if mid<=radius:raise Unsupported('old time contour')
            gamma2=1-(self.capacity0+self.capacity_slope*(mid-self.t0))/self.H
            if gamma2<=abs(self.capacity_slope)/self.H*radius:raise Unsupported('old Gamma contour')
            norm=mp.sqrt(abs(gamma2)+abs(self.capacity_slope)/self.H*radius)/(2*mp.sqrt(mid-radius))
            error=4*delta*abs(prefactor)*norm*mp.mpf(4)**(-28)/(1-mp.mpf(1)/4)
            value=mp.mpf(0)
            for x,w in zip(self.nodes,self.weights):
                self.o.pay();t=self.q-delta*(x+1)/2
                gamma=mp.sqrt(1-(self.capacity0+self.capacity_slope*(t-self.t0))/self.H)
                value+=w*gamma/(2*mp.sqrt(t))
            value*=prefactor*delta/2
            answer=answer+Disc(value,error+delta*mp.mpf('1e-35')*(1+abs(value)))
        allowance=answer.r+delta*mp.mpf('1e-35')*(1+abs(answer.c))
        if answer.c<0:allowance+=abs(answer.c);answer.c=mp.mpf(0)
        if allowance>mp.mpf(float(2e-15)):raise Unsupported('reference allowance')
        return answer.c,allowance
