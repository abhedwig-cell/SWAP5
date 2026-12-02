"""One-sided actual grown-prefix source, bounded native queries and real128 audit."""
import json
import sys
from decimal import Decimal as D,localcontext
import math
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_grown_clock import RAW as PREVIOUS
from run_science03_young_bound import RAW as DIAG
from run_science03_geometry import RES

RAW=PREVIOUS.parent/'grown-source';RAW.mkdir(exist_ok=True)


def oracle_source():
    text=Path(__file__).with_name('science03_arrival_source_oracle.f90').read_text()
    text=text.replace('program arrival_source_oracle','program grown_source_oracle')
    text=text.replace("if(nd/=1.or.nf/=2.or.nt/=0)error stop 'independent static-prefix source context'", "if(nd/=1.or.nf/=3.or.nt/=0)error stop 'independent actual grown-prefix context'")
    text=text.replace("if(left(1)/=right(1).or.right(1)/=left(2).or.t0(1)/=t1(1).or.t1(1)/=t0(2)) &\n    error stop 'independent first static-prefix transition'", "if(left(1)/=right(1).or.right(1)/=left(2).or.right(2)/=left(3).or.t0(1)/=t1(1).or.t1(1)/=t0(2).or.t1(2)/=t0(3)) &\n    error stop 'independent actual affine prefix'")
    text=text.replace("  if(t1(2)/=head(7).or.flow(1)/=0)", "  if(t1(nf)/=head(7).or.flow(1)/=0)")
    # All pending-frame references are explicitly nf; original first two
    # prefix identities above remain literal.
    for old,new in (('finish(2)-begin(2)','finish(nf)-begin(nf)'),('oldwet=left(2)','oldwet=left(nf)'),
        ('newwet=right(2)','newwet=right(nf)'),('t0(2))/normal','t0(nf))/normal'),('dtold=begin(2)','dtold=begin(nf)')):
        text=text.replace(old,new)
    text=text.replace('  real(real64)::input(12)', '''  real(qp)::past_extra,past_left,past_width,fcut,past_amount(2),fraction,jacobian
  real(qp)::prefix_prime,prefix_curvature,cb,cohort_birth,span_old,def_old
  integer::old_index,past_it
  real(real64)::input(12)''')
    # Uniform inherited physical contact ends at left(1), not at the last
    # grown-prefix endpoint. The remaining support is integrated below.
    text=text.replace('oldmax=phi*oldwet','oldmax=phi*left(1)')
    text=text.replace('breakpoint>=oldwet','breakpoint>=left(1)')
    text=text.replace('oldmax=Dcoef*(flow(2)*oldwet-oldwet*oldwet/2)','oldmax=Dcoef*(flow(2)*left(1)-left(1)**2/2)')
    text=text.replace('phi*(oldwet-breakpoint)','phi*(left(1)-breakpoint)')
    text=text.replace('oldDarcy=Dcoef*(flow(2)*oldwet-oldwet*oldwet/2)','oldDarcy=Dcoef*(flow(2)*left(1)-left(1)**2/2)')
    marker='  p1=0;p2=0;pe=0;eta=.05_qp'
    assert text.count(marker)==1
    text=text.replace(marker,'''  past_extra=0
  do old_index=1,nf-1
    past_left=left(old_index);past_width=right(old_index)-past_left
    if(past_width==0)cycle
    if(past_value(1.0_qp)<=0)cycle
    fcut=0
    if(past_value(0.0_qp)<0)then
      aa=0;bb=1
      do past_it=1,64
        mid=(aa+bb)/2
        if(past_value(mid)>0)then
          bb=mid
        else
          aa=mid
        endif
      enddo
      fcut=(aa+bb)/2
    endif
    panels=1
    do
      past_amount=0
      do pass=1,2
        n=4*2**pass;call gauss_rule(n,gx,gw)
        do panel=1,panels
          aa=real(panel-1,qp)/panels;bb=real(panel,qp)/panels
          do j=1,n
            x=(aa+bb)/2+(bb-aa)*gx(j)/2
            fraction=fcut+(1-fcut)*x**4/(x**4+(1-x)**4)
            jacobian=4*(1-fcut)*x**3*(1-x)**3/(x**4+(1-x)**4)**2
            past_amount(pass)=past_amount(pass)+(bb-aa)*gw(j)/2*max(past_value(fraction),0.0_qp)*past_width*jacobian
          enddo
        enddo
      enddo
      if(abs(past_amount(1)-past_amount(2))<=1e-24_qp)exit
      write(*,*)'PAST_ORACLE_RESOLUTION ',panels,work,past_amount,abs(past_amount(1)-past_amount(2))
      panels=panels*2
      if(panels>256)error stop 'independent physical past-support cap'
    enddo
    past_extra=past_extra+past_amount(2)
  enddo
'''+marker)
    old='''  Mmin=cold/(2*sqrt(now-head(2)))+(2.0_qp/3)*B*sqrt(dt)*p1
  bminus=cold/(4*dtold**1.5_qp)+B*max(0.0_qp,-p2)/sqrt(eta*dt)'''
    assert text.count(old)==1
    text=text.replace(old,'''  prefix_prime=cold/(2*sqrt(now-head(2)))
  prefix_curvature=cold/(4*dtold**1.5_qp)
  do k=1,nf-1
    span_old=finish(k)-begin(k)
    if(right(k)==left(k))cycle
    do j=1,nq
      v=(nodes(j)+1)/2
      cohort_birth=finish(k)-span_old*v*v
      def_old=(head(7)-t0(k))+(t0(k)-t1(k))*(1-v*v)
      cb=gamma/matrix_volume*(right(k)-left(k))*weights(j)*v*head(9)*(def_old/normal)**alpha
      prefix_prime=prefix_prime+cb/(2*sqrt(now-cohort_birth))
      prefix_curvature=prefix_curvature+cb/(4*(begin(nf)-cohort_birth)**1.5_qp)
    enddo
  enddo
  Mmin=prefix_prime+(2.0_qp/3)*B*sqrt(dt)*p1
  bminus=prefix_curvature+B*max(0.0_qp,-p2)/sqrt(eta*dt)''')
    text=text.replace('Tprime=cold/(2*sqrt(now-head(2)))+B*sqrt(dt)*p1','Tprime=prefix_prime+B*sqrt(dt)*p1')
    text=text.replace('rate=oldmax+Dcoef*(newwet-oldwet)**2/2+young(2)', 'rate=Dcoef*newwet**2/2+oldextra+past_extra+young(2)')
    text=text.replace("(3I8,13ES45.34E4)","(3I8,14ES45.34E4)")
    text=text.replace('p2,Mmin,cutmargin,bminus\ncontains','p2,Mmin,cutmargin,bminus,past_extra\ncontains')
    text=text.replace('contains\n  function clock', '''contains
  function past_value(f) result(value)
    real(qp),intent(in)::f
    real(qp)::value,born
    born=begin(old_index)+f*(finish(old_index)-begin(old_index))
    value=A*(Tnow-clock(born))**alpha/(2*sqrt(now-born))-Dcoef*(newwet-past_left-past_width*f)
  end function
  function clock''')
    return text


def audit(opt):
    source=Path(__file__).with_name('science03_grown_source_oracle.f90')
    assert source.read_text()==oracle_source()
    folder=Path(RES[opt]['path'])/'worker-science03-grown-source'
    rule_source=Path(__file__).with_name('science03_reference_gauss.f90')
    exe=folder/'oracle.exe'
    compiled=command([COMPILER,'-'+opt,'-std=f2008','-ffree-line-length-none',rule_source,source,'-o',exe],folder)
    assert compiled['returncode']==0,compiled
    native=json.loads((RAW/(opt+'-result.json')).read_text())
    data=(RAW/(opt+'-input.txt')).read_text().splitlines();header=data[1].split()[:11]
    source_rule=[s.split() for s in data[2:10]];frames=[s.split() for s in data[10:12]]
    cases={}
    for line in native['native']['stdout'].splitlines():
        s=line.split()
        if not s or s[0]!='GROWN_SOURCE':continue
        label=s[1];values=s[6:];assert len(values)==12,s
        day,wet=values[:2];head=list(header);head[0]=day
        f=[list(r) for r in frames]
        f.append([header[0],day,f[-1][3],repr(.405),repr(.05),repr(.05),'0','0',f[-1][9],wet])
        rows=[['1','3','8','0'],head,['1'],*source_rule]
        for r in f:rows.extend([r[:4],[r[4],r[5],r[8],r[9]]])
        flow=['0',wet,'1','1.5',repr(.33),'0','0','0','0','0','0',repr(float(day)-float(header[0]))]
        rows.extend([flow,['24']])
        rows.extend(zip(data[-2].split(),data[-1].split()))
        path=RAW/(opt+'-case'+label+'-oracle-input.txt');path.write_text('\n'.join(' '.join(r) for r in rows)+'\n')
        run=command([exe,path],folder)
        rec=dict(native=run,input_sha256=sha(path),source_values=values)
        (RAW/(opt+'-case'+label+'-oracle.json')).write_text(json.dumps(rec,indent=2)+'\n')
        assert run['returncode']==0,run
        tok=run['stdout'].splitlines()[-1].split();assert len(tok)==17,tok
        q=list(map(D,tok[3:]));v=list(map(D,values))
        # Native returns initial+past old excess; independent output keeps
        # continuous past support separate, with a different integration map.
        errors=dict(reference=str(abs(v[2]-q[0])),rate=str(abs(v[3]-q[4])),
            old_excess=str(abs(v[4]-(q[1]+q[13]))),past_excess=str(abs(v[5]-q[13])),young_excess=str(abs(v[6]-q[3])))
        assert D(errors['reference'])<D('2e-19')
        assert D(errors['rate'])<v[10]+D('2e-18'),errors
        assert max(D(errors[k]) for k in ('old_excess','past_excess','young_excess'))<D('2e-20'),errors
        assert int(tok[0])<=20000 and int(tok[1])<=64 and int(tok[2])<=256
        rec['errors']=errors;cases[label]=rec
    assert len(cases)==5
    root=next(s.split()[4:] for s in native['native']['stdout'].splitlines() if s.startswith('GROWN_SOURCE_ROOT '))
    assert len(root)==9 and math.nextafter(float(root[0]),math.inf)==float(root[1])
    assert float(root[2])>0>float(root[3])
    previous_path=RAW/(opt+'-previous-oracle-input.txt')
    previous=(RAW/(opt+'-case5-oracle-input.txt')).read_text().splitlines()
    row=previous[1].split();row[0]=root[0];previous[1]=' '.join(row)
    stock=float(frames[-1][4])*float(frames[-1][9]);duration=float(root[0])-float(header[0])
    previous_wet=(stock+(duration-float(root[8])))/.05
    frame_index=3+len(source_rule)+2*2
    row=previous[frame_index].split();row[1]=root[0];previous[frame_index]=' '.join(row)
    row=previous[frame_index+1].split();row[-1]=repr(previous_wet);previous[frame_index+1]=' '.join(row)
    row=previous[frame_index+2].split();row[1]=repr(previous_wet);row[-1]=repr(duration);previous[frame_index+2]=' '.join(row)
    previous_path.write_text('\n'.join(previous)+'\n')
    previous_run=command([exe,previous_path],folder)
    assert previous_run['returncode']==0,previous_run
    prior=list(map(D,previous_run['stdout'].splitlines()[-1].split()[3:]))
    actual=list(map(D,cases['5']['native']['stdout'].splitlines()[-1].split()[3:]))
    with localcontext() as ctx:
        ctx.prec=80;B=lambda x:D.from_float(float(x));F=B(.95);C=B(.05);E=D('.12')
        def balances(day,wet,rate):
            t=B(day)-B(header[0]);w=B(wet);h=(F+E*(w+D('.5')))/(F+E)
            upper=B(root[8])-t*(F*(h-1)+rate)
            lower=t*(F*(h-1)-E*(w+D('.5')-h))
            macro=C*w-B(stock)-t*(1-rate-E*(w+D('.5')-h))
            inventory=B(root[8])+C*w-B(stock)-t
            return dict(matrix_upper=str(upper),matrix_lower=str(lower),macro=str(macro),inventory=str(inventory),lower_head=str(h))
        left=balances(root[0],repr(previous_wet),prior[4]);right=balances(root[1],root[4],actual[4])
        assert D(left['matrix_upper'])>0>D(right['matrix_upper'])
        assert max(abs(D(right[k])) for k in ('matrix_upper','matrix_lower','macro','inventory'))<D('2e-15')
    root_audit=dict(previous_native=previous_run,previous_input_sha256=sha(previous_path),left=left,right=right,
        previous_day=root[0],day=root[1],scope='Adjacent native days and literal native callback amount; independent real128 upper source, Decimal80 signed lower pressure/rows and inventories. Prototype scalar family only; no native event receipt or FMR publication.')
    result=dict(compile=compiled,executable=str(exe),executable_sha256=sha(exe),
        source_sha256={str(p.relative_to(REPO)):sha(p) for p in (rule_source,source)},cases=cases,root_audit=root_audit)
    (RAW/(opt+'-audit.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(opt,'REAL128_CONTINUOUS_PAST_AND_PENDING_ENDPOINT_SOURCE_PASS')


def build(opt):
    folder=Path(RES[opt]['path'])/'worker-science03-grown-source';folder.mkdir(exist_ok=True)
    process=REPO/'src/process/macropore'
    sources=[REPO/'src/runtime/mod_macropore_continuation_state.f90',process/'mod_macropore_material_reference.f90',
        process/'mod_macropore_history_reference.f90',process/'mod_macropore_material_age_cache.f90',
        process/'mod_macropore_history_prefix_cache.f90',process/'mod_macropore_arrival_source.f90',
        Path(__file__).with_name('science03_grown_source_probe.f90')]
    flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-I'+str(folder),'-J'+str(folder)]
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    exe=folder/'native.exe';compiled=command([COMPILER,*flags,*sources,'-o',exe],folder)
    result=dict(compile=compiled,source_sha256={str(p.relative_to(REPO)):sha(p) for p in sources})
    (RAW/(opt+'-build.json')).write_text(json.dumps(result,indent=2)+'\n')
    assert compiled['returncode']==0,compiled
    diag=json.loads((DIAG/'before'/(opt+'-result.json')).read_text())
    rows=[s.split() for r in diag['runs'] for s in r['stderr'].splitlines()]
    rule=[s[1:] for s in rows if s and s[0]=='GROWING_YOUNG_FLUX_RULE']
    assert len(rule)==24
    path=RAW/(opt+'-input.txt')
    path.write_text((PREVIOUS/(opt+'-input.txt')).read_text()+' '.join(r[0] for r in rule)+'\n'+' '.join(r[1] for r in rule)+'\n')
    result.update(executable=str(exe),executable_sha256=sha(exe),input_sha256=sha(path),native=command([exe,path],folder))
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    assert result['native']['returncode']==0,result['native']
    print(result['native']['stdout'])


if __name__=='__main__':
    if sys.argv[1]=='generate':Path(__file__).with_name('science03_grown_source_oracle.f90').write_text(oracle_source())
    elif len(sys.argv)>2:audit(sys.argv[1])
    else:build(sys.argv[1])
