"""Reusable continuous old-wall guards and startup integral, sharing caller work.

These are the already qualified frozen-real formulae; no baseline results are
read at runtime. Every source/clock visit uses the caller's single tick.
"""
import math
from science03_fill_contact_partition import PartitionProbe
from science03_old_material import OldMaterial
from science03_native_interval import I,D,decimal
from science03_coupled_path import WorkLimit

def certify_middle(probe,tau,box_cap=256):
    old=probe.old;model=probe.model;tick=probe.tick;o=probe.o;q=I(probe.geometry(tau))
    material_owner=OldMaterial(probe);cohorts=material_owner.cohorts
    c=model.coefficients;a,ab=I(c[40]),I(c[41]);fmin=I('0.00001')/tau
    deficit_start=I(probe.d0)*(1-fmin);Hstart=deficit_start/(ab+a*deficit_start)
    Hmax=math.nextafter(float(Hstart.hi),math.inf);hydraulics={};tree={};visited=0
    def hydro(H):
        if H not in hydraulics:
            tick();u=Hstart if H==Hmax else I(H)
            deficit=ab*u/(1-a*u);f=1-deficit/probe.d0
            f=I(max(fmin.lo,f.lo),min(D(1),f.hi))
            E=I(.12*c[2])*(1-I(1-o.seed.calibration['factor'])*(deficit/o.seed.range)**decimal(o.seed.alpha))
            T=probe.theory_bound(tau,f)
            hydraulics[H]=(f,deficit,E,T)
        return hydraulics[H]
    queue=[(str(k),k,.1,Hmax,0.,1.) for k in range(len(cohorts))]
    try:
        while queue:
            key,k,Hlo,Hhi,rlo,rhi=queue.pop();visited+=1
            if visited>box_cap:raise WorkLimit('Continuous middle box cap')
            lowf,highd,lowE,_=hydro(Hhi);_,_,_,highT=hydro(Hlo)
            _,_,Tb=material_owner.endpoint(k,rlo);latest,xmax,_=material_owner.endpoint(k,rhi)
            age=I(old.time)+I(tau)*I(lowf.lo)-latest
            if age.lo<=0:raise WorkLimit('Continuous middle nonpositive age')
            gap=I(highd.hi)+I(highT.hi)-I(Tb.lo)
            Phi=I(o.gamma)*o.seed.smax*(gap/o.seed.range)**decimal(o.seed.alpha)/(2*I(age.lo)**D('.5'))
            Darcy=I(lowE.lo)*(I(Hlo)+probe.z0+q*I(lowf.lo)-I(xmax.hi))
            row=dict(cohort=k,pressure=[Hlo,Hhi],material_fraction=[rlo,rhi],Phi_upper=str(Phi.hi),Darcy_lower=str(Darcy.lo))
            if Phi.hi<Darcy.lo:
                row['kind']='DARCY';tree[key]=row;continue
            axis='pressure' if Hhi>1.5*Hlo else 'material'
            if axis=='pressure':
                mid=(Hlo+Hhi)/2
                if mid==Hlo or mid==Hhi:raise WorkLimit('Continuous middle pressure resolution')
                children=[(key+'L',k,Hlo,mid,rlo,rhi),(key+'R',k,mid,Hhi,rlo,rhi)]
            else:
                mid=(rlo+rhi)/2
                if mid==rlo or mid==rhi:raise WorkLimit('Continuous middle material resolution')
                children=[(key+'L',k,Hlo,Hhi,rlo,mid),(key+'R',k,Hlo,Hhi,mid,rhi)]
            row.update(kind='SPLIT',axis=axis,cut=mid,children=[child[0] for child in children]);tree[key]=row;queue.extend(children)
        status='CONTINUOUS_OLD_MIDDLE_ALL_DARCY_CERTIFIED';reason=None
    except WorkLimit as exc:
        status='REFUSED';reason=str(exc)
    return dict(status=status,reason=reason,interval_boxes=visited,tree=tree,pressure_range=[.1,Hmax],physical_pressure_maximum=Hstart.record(),cohort_count=len(cohorts))


def certify_late(probe,tau,box_cap=256):
    old=probe.old;model=probe.model;tick=probe.tick;material=OldMaterial(probe);o=probe.o
    q=I(probe.geometry(tau));a,ab=I(probe.a),I(probe.ab);alpha=decimal(o.seed.alpha)
    assert a.lo>=0 and ab.lo>0 and (1-a*I('.1')).lo>0
    C=I(o.gamma)*o.seed.smax/(2*I(o.seed.range)**alpha);E0=I(.12*model.coefficients[2]);factor=I(1-o.seed.calibration['factor'])
    S0=o.seed.smax*(probe.d0/o.seed.range)**o.seed.alpha
    moment=sum((I(w)*I((x+1)/2)**2 for x,w in o.nodes),I(0))
    Lhi=probe.oracle.completed.derivative_at_origin+I(1.5)*o.gamma/.95*(q/tau)*math.sqrt(tau)*S0*moment
    Llo=probe.completed_derivative_lower(tau);Tend=probe.theory_bound(tau,I(1))
    envelopes=[('lower',I(math.nextafter(float(Tend.lo),-math.inf)),I(math.nextafter(float(Lhi.hi),math.inf))),
        ('upper',I(math.nextafter(float(Tend.hi),math.inf)),I(math.nextafter(float(Llo.lo),-math.inf)))]
    epsilon=I('.001');Hmax=I('.1');H=I(epsilon.lo,Hmax.hi);capacity=ab/(1-a*H)**2
    assert (1-q*capacity/probe.d0).lo>0
    def hydraulic(H):
        d=ab*H/(1-a*H);f=1-d/probe.d0;E=E0*(1-factor*(d/o.seed.range)**alpha)
        return d,f,E
    de,fe,Ee=hydraulic(epsilon);dm,fm,Em=hydraulic(Hmax);dh,fh,Eh=hydraulic(H)
    queue=[(str(j)+'-'+str(k),j,k,0.,1.) for j in range(2) for k in range(len(material.cohorts))]
    tree={};visited=0
    try:
        while queue:
            key,j,k,left,right=queue.pop();visited+=1
            if visited>box_cap:raise WorkLimit('Continuous late material box cap')
            tick();label,T1,L=envelopes[j];born,x,Tb=material.enclosure(k,left,right);gap0=T1-Tb
            m=1-L*tau/probe.d0;assert gap0.lo>0 and m.lo>0
            age0=I(old.time)-born
            minPhi=C*I(gap0.lo)**alpha/(I(age0.hi)+tau)**D('.5')
            maxDarcy=E0*(probe.z0+q*fe+epsilon-I(x.lo));positive=minPhi-maxDarcy
            gapmax=gap0+m*dm;agemax=age0+tau*fm
            maxPhi=C*I(gapmax.hi)**alpha/I(agemax.lo)**D('.5')
            minDarcy=Em*(probe.z0+q*fm+Hmax-I(x.hi));negative=maxPhi-minDarcy
            gap=gap0+m*dh;age=age0+tau*fh
            Phi=C*gap**alpha/age**D('.5');length=probe.z0+q*fh+H-x
            Eprime=-E0*factor*alpha/o.seed.range*(dh/o.seed.range)**(alpha-1)*capacity
            derivative=Phi*(alpha*m*capacity/gap+I(tau)*capacity/(2*probe.d0*age))-(Eprime*length+Eh*(1-q*capacity/probe.d0))
            row=dict(envelope=label,cohort=k,material_fraction=[left,right],positive_margin=positive.record(),
                negative_margin=negative.record(),late_derivative=derivative.record())
            if positive.lo>0 and negative.hi<0 and derivative.hi<0:row['kind']='ONE_CROSSING';tree[key]=row;continue
            mid=(left+right)/2
            if mid==left or mid==right:raise WorkLimit('Continuous late unresolved material endpoint')
            row.update(kind='SPLIT',cut=mid,children=[key+'L',key+'R']);tree[key]=row
            queue.append((key+'L',j,k,left,mid));queue.append((key+'R',j,k,mid,right))
        status='CONTINUOUS_OLD_LATE_SINGLE_CUT_CERTIFIED';reason=None
    except WorkLimit as exc:
        status='REFUSED';reason=str(exc)
    coefficients=[dict(envelope=label,T1=float(T1.lo),L=float(L.lo)) for label,T1,L in envelopes]
    return dict(status=status,reason=reason,interval_boxes=visited,tree=tree,cohort_count=len(material.cohorts),coefficients=coefficients)


def startup_integral(probe,profile,tau):
    old=probe.old;model=probe.model;tick=probe.tick
    o=probe.o;b=old.history.future[-1];curve=probe.oracle.curves[-1];assert b.end==old.time and b.right==probe.z0
    assert b.theta1>b.theta0 and probe.oracle.source_time_positive.lo>0
    duration=I(b.end)-b.begin;speed=(I(b.right)-b.left)/duration
    age_max=I('0.000001');elapsed_max=I('0.00001');assert age_max.hi<duration.lo and elapsed_max.hi<decimal(tau)
    past_end=curve.enclosure(I(b.end),tick);offset=probe.oracle.completed.base-past_end
    Lfuture=max(x.hi for x in profile.bounds);Lpast=curve.derivative_upper.hi
    deficit=I(probe.d0)*(1-I(0,elapsed_max.hi)/tau)
    gap=I(deficit.lo+offset.lo,deficit.hi+offset.hi+Lfuture*elapsed_max.hi+Lpast*age_max.hi)
    assert gap.lo>0
    a,ab=I(probe.a),I(probe.ab);Hlo=I(deficit.lo)/(ab+a*deficit.lo);Hhi=I(deficit.hi)/(ab+a*deficit.hi)
    alpha=decimal(o.seed.alpha);assert D('.5')<alpha<1
    E=I(.12*model.coefficients[2])*(1-I(1-o.seed.calibration['factor'])*(deficit/o.seed.range)**alpha)
    q=I(probe.geometry(tau));length=I(Hlo.lo,Hhi.hi)+I(0,q.hi)*elapsed_max/tau+speed*I(0,age_max.hi)
    Darcy=E*length;assert Darcy.lo>0
    C=I(o.gamma)*o.seed.smax/(2*I(o.seed.range)**alpha);A=C*gap**alpha
    cutoff_upper=(I(A.hi)/Darcy.lo)**2
    assert cutoff_upper.hi<min(age_max.lo,elapsed_max.lo)
    lower=speed*I(A.lo)**4/(6*I(Darcy.hi)**3)
    upper=speed*I(A.hi)**4/(6*I(Darcy.lo)**3)
    assert 0<lower.lo<upper.hi
    # Outside the rectangle's age extent, subadditivity supplies a global tail.
    Abar=C*I(deficit.hi+offset.hi+Lfuture*elapsed_max.hi)**alpha
    tail=Abar/age_max**D('.5')+C*I(Lpast)**alpha*duration**(alpha-D('.5'))
    assert tail.hi<Darcy.lo
    min_birth=min([old.history.anchor.reference]+[min(c.reference0,c.reference1) for c in old.history.anchor.cohorts])
    assert min_birth>=0
    old_upper_clock=probe.oracle.completed.base+I(0,Lfuture*elapsed_max.hi)
    older_Phi=C*I(deficit.hi+old_upper_clock.hi-decimal(min_birth))**alpha/duration**D('.5')
    assert older_Phi.hi<Darcy.lo
    return dict(inventory_cm=[str(lower.lo),str(upper.hi)],width_cm=str(upper.hi-lower.lo),total_age_support_upper=cutoff_upper.record(),outer_last_frame_Phi_upper=tail.record(),earlier_frames_Phi_upper=older_Phi.record(),Darcy_lower=str(Darcy.lo))
