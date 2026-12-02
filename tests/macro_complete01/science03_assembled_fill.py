"""One shared-budget fill flux assembly; no phase commit or admission.

Original source history preparation is reused. Continuous old-support guards,
the analytic startup corner, contact-aligned old/new integrals and inventories
all run through the same caller counter.
"""
import math
from audit_science03_active_reference_error import gauss
from science03_fill_contact_partition import PartitionProbe
from science03_fill_clock_profile import FillClockProfile
from science03_fast_clock_flux import FastClockFlux
from science03_fill_old_integrals import certify_middle,certify_late,startup_integral
from science03_flux_kink_control import ridders
from science03_coupled_path import WorkLimit
from science03_native_interval import I
from science03_fill_duration_transport import transport_bound


class PilotClock:
    """Affine trial clock used only to initialize the physical root search."""
    def __init__(self,probe,tau,L):
        self.probe=probe;self.tau=tau;self.L=L;self.grid=[0.,1.];self.coefficients={'pilot':[L]}

    def difference(self,label,birth,f):
        self.probe.tick()
        return self.L*self.tau*(f-birth)


class AssembledFill(PartitionProbe):
    accepted_flux_type=FastClockFlux
    body_time_order=8
    tail_time_order=8
    startup_time_order=8

    def outer_order(self,panel,last):
        if panel==last:return self.startup_time_order
        if panel==last-1:return self.tail_time_order
        if panel==last-2:return self.body_time_order
        return 4

    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        initial=math.sqrt(self.d0/(self.ab+self.a*self.d0))
        self.pressure_cuts=self.pressure_cuts[:-1]+(initial,)
        self.Darcy_coefficients=self.coefficients(16);self.coefficient_check=self.coefficients(24)

    def pilot_excess(self,tau):
        q=self.geometry(tau);o=self.o
        S0=o.seed.smax*(self.d0/o.seed.range)**o.seed.alpha
        moment=sum((I(w)*I((x+1)/2)**2 for x,w in o.nodes),I(0))
        high=self.oracle.completed.derivative_at_origin+I(1.5)*o.gamma/.95*(q/tau)*math.sqrt(tau)*S0*moment
        low=self.completed_derivative_lower(tau);L=float((low.lo+high.hi)/2)
        T=self.theory_bound(tau,I(1));T1=float((T.lo+T.hi)/2);old=0.
        for point in self.old_table:
            cache={}
            def excess(s):
                if s not in cache:
                    self.tick();f,h,E,measure=self.at_pressure(s);gap=self.d0*(1-f)+T1-L*tau*(1-f)-point['reference']
                    Phi=o.gamma*o.seed.smax*(gap/o.seed.range)**o.seed.alpha/(2*math.sqrt(point['age']+tau*f))
                    cache[s]=Phi-E*(self.z0+q*f-h-point['x'])
                return cache[s]
            cut,_=ridders(excess,0.,math.sqrt(.1))
            for node,w in gauss(4):
                s=cut*(node+1)/2;_,_,_,measure=self.at_pressure(s)
                old+=tau*point['dx']*cut*w/2*measure*max(excess(s),0.)
        flux=FastClockFlux(self,PilotClock(self,tau,L),tau);outer,_=flux.outer_cuts('pilot');new=0.
        for panel,(left,right) in enumerate(zip(outer,outer[1:])):
            for node,w in gauss(self.outer_order(panel,len(outer)-2)):
                s=(left+right)/2+(right-left)*node/2
                rates,row=flux.rate(s,'pilot',orders=(4,))
                new+=tau*row['measure']*(right-left)*w/2*rates[4]
        self.tick();b=self.old.history.future[-1];speed=(b.right-b.left)/(b.end-b.begin)
        A=o.gamma*S0/2;D=.12*self.model.coefficients[2]*(1-(1-o.seed.calibration['factor'])*(self.d0/o.seed.range)**o.seed.alpha)*(-self.old.head)
        startup=speed*A**4/(6*D**3)
        return old+new+startup,dict(duration=tau,old_late=old,new=new,startup_leading_estimate=startup,
            scope='Approximate predictor only: affine trial clock and leading startup coefficients. Never used for physical residual acceptance.')

    def localize_complete(self,used):
        first=math.nextafter(self.neutral,math.inf)
        bulk,_=ridders(self.darcy_residual,first,self.maximum)
        pilot,pilot_record=self.pilot_excess(bulk)
        tau,_=ridders(lambda t:self.darcy_residual(t)-pilot,first,self.maximum)
        event=self.evaluate_complete(tau)
        event['pilot']=pilot_record;event['pilot_work_included']=True;event['work_at_complete_evaluation']=used[0]
        event['full_residual_within_quota']=max(map(abs,event['residual_cm']))<=2e-15
        excess=event['excess_cm']
        center=sum(excess)/2
        corrected,_=ridders(lambda t:self.darcy_residual(t)-center,first,self.maximum)
        proof=transport_bound(self,tau,corrected);error=float(proof['inventory_transport_error_upper'])
        transported=[excess[0]-error,excess[1]+error];bulk=self.darcy(corrected)
        residual=[self.darcy_residual(corrected)-transported[1],self.darcy_residual(corrected)-transported[0]]
        J=[bulk+x for x in transported];matrix_target=self.old.matrix+self.need;macro_target=self.old.macro-self.need+self.P*corrected
        return dict(duration=corrected,residual_cm=residual,exchange_cm=J,reference_evaluation=event,duration_transport=proof,
            interval_boxes=event['interval_boxes'],work_at_complete_evaluation=used[0],pilot_work_included=True,
            full_residual_within_quota=max(map(abs,residual))<=2e-15,
            inventories=dict(matrix_target_cm=matrix_target,macro_target_cm=macro_target,
                matrix_from_flux_cm=[self.old.matrix+self.B*corrected+j for j in J],
                macro_from_flux_cm=[self.old.macro+.05*corrected-j for j in reversed(J)],
                total_path_balance_cm=matrix_target+macro_target-self.old.matrix-self.old.macro-self.P*corrected),
            scope='Own duration localized from a fully evaluated continuous-support flux envelope, transported with an explicit duration Lipschitz bound. No second flux evaluation or external component budget. Quadrature/IEEE and native phase gates remain separate.')

    def evaluate_complete(self,tau):
        profile=FillClockProfile(self,tau,4);q=self.geometry(tau);o=self.o
        middle=certify_middle(self,tau)
        if middle['status']!='CONTINUOUS_OLD_MIDDLE_ALL_DARCY_CERTIFIED':raise WorkLimit(middle['reason'])
        late=certify_late(self,tau,256-middle['interval_boxes'])
        if late['status']!='CONTINUOUS_OLD_LATE_SINGLE_CUT_CERTIFIED':raise WorkLimit(late['reason'])
        startup=startup_integral(self,profile,tau)
        old={};old_rows=[]
        for coefficient in late['coefficients']:
            label,T1,L=coefficient['envelope'],coefficient['T1'],coefficient['L'];totals={8:0.}
            for point in self.old_table:
                cache={}
                def excess(s):
                    if s not in cache:
                        self.tick();f,h,E,measure=self.at_pressure(s);gap=self.d0*(1-f)+T1-L*tau*(1-f)-point['reference']
                        Phi=o.gamma*o.seed.smax*(gap/o.seed.range)**o.seed.alpha/(2*math.sqrt(point['age']+tau*f))
                        cache[s]=Phi-E*(self.z0+q*f-h-point['x'])
                    return cache[s]
                cut,_=ridders(excess,0.,math.sqrt(.1));partial={}
                for order in (8,):
                    value=0.
                    for node,w in gauss(order):
                        s=cut*(node+1)/2;_,_,_,measure=self.at_pressure(s)
                        value+=tau*point['dx']*cut*w/2*measure*max(excess(s),0.)
                    totals[order]+=value;partial[order]=value
                old_rows.append(dict(envelope=label,kind=point['kind'],frame=point['frame'],x=point['x'],cut_head=-cut*cut,integrals_cm=partial))
            old[label]=totals
        flux=self.accepted_flux_type(self,profile,tau);flux.box_cap=256-middle['interval_boxes']-late['interval_boxes']
        new={label:{4:0.,8:0.} for label in ('lower','upper')};new_rows=[];cuts={};partition_error={label:0. for label in new}
        for label in ('lower','upper'):
            outer,cut_record=flux.outer_cuts(label);cuts[label]=cut_record
            for panel,(left,right) in enumerate(zip(outer,outer[1:])):
                for node,w in gauss(self.outer_order(panel,len(outer)-2)):
                    s=(left+right)/2+(right-left)*node/2
                    rates,row=flux.rate(s,label);weight=tau*row['measure']*(right-left)*w/2
                    weighted={order:weight*value for order,value in rates.items()}
                    for order,value in weighted.items():new[label][order]+=value
                    partition_error[label]+=abs(weight)*float(row.get('rate_root_truncation_error_upper',0.))
                    new_rows.append(dict(envelope=label,panel=panel,time_weight_days=weight,rate_integrals=rates,inventory_integrals_cm=weighted,**row))
        excess=[old[label][8]+new[label][8]+float(startup['inventory_cm'][i])+(-1 if i==0 else 1)*partition_error[label] for i,label in enumerate(('lower','upper'))]
        Jd=self.darcy(tau);J=[Jd+x for x in excess]
        residual=[self.need-self.B*tau-J[1],self.need-self.B*tau-J[0]]
        matrix_target=self.old.matrix+self.need;macro_target=self.old.macro-self.need+self.P*tau
        inventories=dict(matrix_target_cm=matrix_target,macro_target_cm=macro_target,
            matrix_from_flux_cm=[self.old.matrix+self.B*tau+j for j in J],
            macro_from_flux_cm=[self.old.macro+.05*tau-j for j in reversed(J)],
            total_path_balance_cm=matrix_target+macro_target-self.old.matrix-self.old.macro-self.P*tau)
        return dict(duration=tau,residual_cm=residual,exchange_cm=J,excess_cm=excess,whole_Darcy_cm=Jd,old_late_cm=old,new_cm=new,
            complete_partition_root_error_cm=partition_error,
            startup=startup,middle_guard=middle,late_guard=late,
            interval_boxes=middle['interval_boxes']+late['interval_boxes']+getattr(flux,'interval_boxes',0),
            new_contact_interval_boxes=getattr(flux,'interval_boxes',0),
            old_rows=old_rows,new_rows=new_rows,new_endpoint_contact_heads_cm=cuts,clock_profile=profile.record(),inventories=inventories,
            scope='Complete fixed-duration flux and inventory evaluation. Analytic frozen-real support guards and startup bounds, numerical old/new clock-envelope quadrature. No complete duration root or native phase admission.')
