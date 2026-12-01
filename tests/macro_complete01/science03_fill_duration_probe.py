"""Bounded sampled-quadrature fill-duration discriminator; no phase commit.

Fixed positive coordinates retain the duration monotonicity derivation. Flow
quadrature convergence must be established separately before native admission.
"""
import math
from science03_birth_curve_oracle import BirthOracle
from science03_flux_kink_control import ridders
from science03_native_interval import I
from audit_science03_active_reference_error import gauss
from science03_coupled_path import WorkLimit


class FillProbe:
    oracle_type=BirthOracle

    def __init__(self,model,old,tick,wall_order=8,new_order=4,time_order=4):
        self.model=model;self.old=old;self.o=model.reference;self.tick=tick
        self.maximum=.00390625;self.wall_order=wall_order;self.new_order=new_order;self.time_order=time_order
        self.oracle=self.oracle_type(model,old,self.maximum,tick)
        c=model.coefficients;self.a,self.ab=c[40],c[41];self.d0=.405-old.theta
        self.need=.95*self.d0;self.z0=old.macro/.05
        self.hbar=-(1-self.ab/(self.a*self.d0)*math.log1p(self.a*self.d0/self.ab))/self.a
        self.B=.001*(.5-self.hbar);self.P=.05+self.B;self.neutral=self.need/self.P
        self.old_table=[]
        for kind,index,b in [('prefix',i,b) for i,b in enumerate(old.history.anchor.cohorts)]+[('future',i,b) for i,b in enumerate(old.history.future)]:
            low=math.sqrt(max(0.,old.time-b.born(b.right)));high=math.sqrt(old.time-b.born(b.left))
            for node,w in gauss(wall_order):
                tick();u=(low+high)/2+(high-low)*node/2;birth=old.time-u*u
                if kind=='prefix':
                    fraction=(birth-b.begin)/(b.end-b.begin);x=b.extent(fraction)
                    dx=(high-low)*w*u*b.speed(fraction)
                    Tb=b.reference0+(b.reference1-b.reference0)*fraction
                else:
                    speed=(b.right-b.left)/(b.end-b.begin);x=b.left+speed*(birth-b.begin)
                    dx=(high-low)*w*u*speed;Tb=self.oracle.curves[index].value(birth,tick)
                self.old_table.append(dict(kind=kind,frame=index,x=x,dx=dx,age=u*u,reference=Tb))
        self.new_nodes=gauss(new_order)
        self.pressure_cuts=tuple(sorted(set([0.,math.sqrt(-old.head)]+[math.sqrt(x) for x in (.1,1.,5.) if x< -old.head])))
        self.time_nodes=[]
        for left,right in zip(self.pressure_cuts,self.pressure_cuts[1:]):
            for node,w in gauss(time_order):
                s=(left+right)/2+(right-left)*node/2
                f,h,E,measure=self.at_pressure(s)
                self.time_nodes.append((f,h,E,measure*(right-left)*w/2))
        self.Darcy_coefficients=self.coefficients(16)
        self.coefficient_check=self.coefficients(24)
        self.reference_values={}

    def at_pressure(self,s):
        h=-s*s;denominator=1-self.a*s*s
        deficit=self.ab*s*s/denominator;f=1-deficit/self.d0
        capacity=self.ab/(denominator*denominator)
        E=.12*self.model.coefficients[2]*(1-(1-self.o.seed.calibration['factor'])*(deficit/self.o.seed.range)**self.o.seed.alpha)
        return f,h,E,2*s*capacity/self.d0

    def coefficients(self,order):
        result=[0.,0.,0.];mass=0.;boundary=0.
        for left,right in zip(self.pressure_cuts,self.pressure_cuts[1:]):
            for node,w in gauss(order):
                self.tick();s=(left+right)/2+(right-left)*node/2
                f,h,E,measure=self.at_pressure(s);weight=measure*(right-left)*w/2
                result[0]+=weight*E*(self.z0*self.z0/2-h*self.z0)
                result[1]+=weight*E*f*(self.z0-h);result[2]+=weight*E*f*f/2
                mass+=weight;boundary+=weight*.001*(.5-h)
        return dict(coefficients=result,fraction_integral=mass,boundary_mean=boundary)

    def geometry(self,tau):
        q=(self.P*tau-self.need)/.05
        if q<0:raise ValueError('Fill probe requires growing-side duration')
        return q

    def theory(self,tau,f):
        key=(tau,f)
        if key not in self.reference_values:
            q=self.geometry(tau);base=self.oracle.future_completed(tau*f,self.tick)
            value=float((base.lo+base.hi)/2);amount=0.
            for node,w in self.o.nodes:
                self.tick();v=(node+1)/2;deficit=self.d0*(1-f*(1-v*v))
                S0=self.o.seed.smax*(deficit/self.o.seed.range)**self.o.seed.alpha
                amount+=w*v*v*S0
            value+=self.o.gamma/.95*q*math.sqrt(tau)*f**1.5*amount
            self.reference_values[key]=value
        return self.reference_values[key]

    def darcy(self,tau):
        q=self.geometry(tau);A0,A1,A2=self.Darcy_coefficients['coefficients']
        return tau*(A0+q*A1+q*q*A2)

    def darcy_residual(self,tau):
        self.tick();return self.need-self.B*tau-self.darcy(tau)

    def evaluate(self,tau,panel=None):
        q=self.geometry(tau);old_total=0.;new_total=0.;rows=[]
        nodes=self.time_nodes if panel is None else self.time_nodes[panel*self.time_order:(panel+1)*self.time_order]
        for f,h,E,measure in nodes:
            T=self.theory(tau,f);d=self.d0*(1-f);z=self.z0+q*f;old_excess=0.;active=0
            for point in self.old_table:
                self.tick();gap=d+T-point['reference']
                if gap<0:raise WorkLimit('Fill probe old reference deficit')
                Phi=self.o.gamma*self.o.seed.smax*(gap/self.o.seed.range)**self.o.seed.alpha/(2*math.sqrt(point['age']+tau*f))
                D=E*(z-h-point['x']);old_excess+=point['dx']*max(Phi-D,0.)
                active+=Phi>D
            new_excess=0.
            for node,w in self.new_nodes:
                self.tick();u=math.sqrt(f)*(node+1)/2;birth=f-u*u
                gap=d+T-self.theory(tau,birth)
                if gap<0:raise WorkLimit('Fill probe new reference deficit')
                Phi=self.o.gamma*q*self.o.seed.smax*(gap/self.o.seed.range)**self.o.seed.alpha/math.sqrt(tau)
                D=2*q*u*E*(-h+q*u*u)
                new_excess+=math.sqrt(f)*w/2*max(Phi-D,0.)
            old_total+=tau*measure*old_excess;new_total+=tau*measure*new_excess
            rows.append(dict(fraction=f,head=h,old_Phi_dominant_points=active,old_excess=old_excess,new_excess=new_excess))
        Jd=self.darcy(tau);J=Jd+old_total+new_total;stock=self.old.macro-self.need+self.P*tau
        return self.need-self.B*tau-J,dict(duration=tau,macro=stock,old_excess=old_total,new_excess=new_total,
            integrated_darcy=Jd,integrated_exchange=J,integrated_boundary=self.B*tau,rows=rows)

    def localize(self,used):
        first=math.nextafter(self.neutral,math.inf)
        tau,_=ridders(self.darcy_residual,first,self.maximum);trace=[];last=None
        for _ in range(64):
            try:residual,info=self.evaluate(tau)
            except WorkLimit as exc:
                exc.root_trace=trace;exc.work_evaluations=used[0];exc.trial_duration=tau;raise
            trace.append(dict(duration=tau,residual=residual,work=used[0]))
            if abs(residual)<=2e-15:return info,trace
            if last is None:
                q=self.geometry(tau);A0,A1,A2=self.Darcy_coefficients['coefficients']
                slope=-self.B-(A0+q*A1+q*q*A2)-tau*(A1+2*q*A2)*self.P/.05
            else:slope=(residual-last[1])/(tau-last[0])
            if slope>=0:raise WorkLimit('Fill probe duration slope')
            last=(tau,residual);tau-=residual/slope
            if not first<tau<self.maximum:raise WorkLimit('Fill probe correction outside duration bracket')
        raise WorkLimit('Fill probe iteration cap')
