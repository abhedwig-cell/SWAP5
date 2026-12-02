"""One independent real128 source check at the literal refined private event."""
import json
import sys
from decimal import Decimal as D
from pathlib import Path
from run_science03 import COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_cold_material import PREVIOUS

RAW=PREVIOUS.parent/'refined-source';RAW.mkdir(exist_ok=True)
PARENT=PREVIOUS.parent/'time-refine18'
PROBE=Path(__file__).with_name('science03_refined_source_oracle.f90')

ADAPTIVE='''  subroutine integrate_young_adaptive()
    real(qp)::lower(256),upper(256),q8(256),q16(256),err(256),middle
    integer::leaves,boxes,worst
    leaves=1;boxes=1;lower(1)=0;upper(1)=1
    call young_panel(lower(1),upper(1),q8(1),q16(1));err(1)=abs(q16(1)-q8(1))
    do
      write(*,*)'YOUNG_ADAPTIVE_RESOLUTION ',leaves,boxes,work,sum(err(:leaves))
      if(sum(err(:leaves))<=1e-24_qp)exit
      if(boxes+2>256)error stop 'independent positive source subdivision cap'
      worst=maxloc(err(:leaves),dim=1);middle=(lower(worst)+upper(worst))/2
      leaves=leaves+1;lower(leaves)=middle;upper(leaves)=upper(worst);upper(worst)=middle
      call young_panel(lower(worst),upper(worst),q8(worst),q16(worst))
      call young_panel(lower(leaves),upper(leaves),q8(leaves),q16(leaves))
      err(worst)=abs(q16(worst)-q8(worst));err(leaves)=abs(q16(leaves)-q8(leaves));boxes=boxes+2
    enddo
    young=[sum(q8(:leaves)),sum(q16(:leaves))];panels=boxes
  end subroutine
  subroutine young_panel(lower,upper,coarse,fine)
    real(qp),intent(in)::lower,upper
    real(qp),intent(out)::coarse,fine
    real(qp)::points(16),rule(16),values(2),xx,uu,ff,jac,zz
    integer::pass,jj,nrule
    values=0
    do pass=1,2
      nrule=4*2**pass;call gauss_rule(nrule,points,rule)
      do jj=1,nrule
        xx=(lower+upper)/2+(upper-lower)*points(jj)/2
        ff=xx**4/(xx**4+(1-xx)**4);jac=4*xx**3*(1-xx)**3/(xx**4+(1-xx)**4)**2
        uu=cut*ff;zz=A*(Tnow-clock(now-uu*uu))**alpha-2*Dcoef*speed*uu**3
        values(pass)=values(pass)+(upper-lower)*rule(jj)/2*cut*jac*max(zz,0.0_qp)*speed
      enddo
    enddo
    coarse=values(1);fine=values(2)
  end subroutine
'''

def generated_probe():
    s=Path(__file__).with_name('science03_grown_source_oracle.f90').read_text()
    s=s.replace('program grown_source_oracle','program refined_source_oracle')
    s=s.replace('nf/=3','nf<3')
    a=s.index('  if(left(1)/=right(1).or.right(1)/=left(2)');b=s.index('  if(t1(nf)/=head(7)',a)
    s=s[:a]+'''  if(left(1)/=right(1).or.t0(1)/=t1(1))error stop 'independent static origin'
  do i=2,nf
    if(right(i-1)/=left(i).or.t1(i-1)/=t0(i).or.finish(i-1)/=begin(i)) &
      error stop 'independent chronological affine continuity'
  enddo
'''+s[b:]
    old='''            x=(aa+bb)/2+(bb-aa)*gx(j)/2;u=cut*(3*x*x-2*x*x*x)
            z=A*(Tnow-clock(now-u*u))**alpha-2*Dcoef*speed*u**3
            young(pass)=young(pass)+(bb-aa)*gw(j)*3*cut*x*(1-x)*max(z,0.0_qp)*speed'''
    assert s.count(old)==1
    s=s.replace(old,'''            x=(aa+bb)/2+(bb-aa)*gx(j)/2
            fraction=x**4/(x**4+(1-x)**4)
            jacobian=4*x**3*(1-x)**3/(x**4+(1-x)**4)**2
            u=cut*fraction
            z=A*(Tnow-clock(now-u*u))**alpha-2*Dcoef*speed*u**3
            young(pass)=young(pass)+(bb-aa)*gw(j)/2*cut*jacobian*max(z,0.0_qp)*speed''')
    s=s.replace('    past_extra=past_extra+past_amount(2)',
        "    write(*,*)'PAST_ORACLE_ACCEPTED ',old_index,panels,work,past_amount\n    past_extra=past_extra+past_amount(2)")
    s=s.replace('      if(abs(young(1)-young(2))<=1e-24_qp)exit',
        "      write(*,*)'YOUNG_ORACLE_RESOLUTION ',panels,work,young,abs(young(1)-young(2))\n      if(abs(young(1)-young(2))<=1e-24_qp)exit")
    a=s.index('    panels=1\n    do\n      young=0');b=s.index('\n  endif\n  small_age=',a)
    s=s[:a]+'    call integrate_young_adaptive()'+s[b:]
    s=s.replace('contains\n','contains\n'+ADAPTIVE,1)
    return s


def run(opt):
    assert PROBE.read_text()==generated_probe()
    prior=json.loads((PARENT/(opt+'-adjacent-candidate.json')).read_text())
    frames=[]
    for line in prior['native']['stdout'].splitlines():
        t=line.split()
        if t and t[0]=='ARRIVAL_FMR_FRAME' and t[2]=='1':
            v=t[4:];assert len(v)==8
            frames.append([*v[:4],*v[4:6],*v[6:8]])
    assert len(frames)==3
    # The literal private first half is emitted by the existing interval
    # diagnostic before the succeeding private event. Its raw frame follows
    # the native builder's stock/capacity contact conversion.
    lines=[x.split() for x in prior['native']['stderr'].splitlines()]
    halves=[t for t in lines if t and t[0]=='MATERIAL_INTERVAL_DIAGNOSTIC' and float(t[3])==1+2**-18 and float(t[4])==1+3*2**-19]
    assert len(halves)==1
    t=halves[0]
    assert float(t[7])==float(frames[-1][3])
    wet=repr(float(t[15])/.05)
    assert float(frames[-1][7])==float(t[13])/.05
    frames.append([t[3],t[4],t[7],t[11],repr(.05),repr(.05),frames[-1][7],wet])
    root=next(t for t in lines if t and t[0]=='REFINE_ROOT_PREPARATION')
    day=root[3]
    source=[t for t in lines if t and t[0]=='REFINE_SOURCE_QUERY' and t[2]==day]
    assert source
    point=source[-1];assert point[6]=='T'
    frames.append([t[4],day,t[11],repr(.405),repr(.05),repr(.05),wet,point[3]])
    template=(PREVIOUS.parent/'grown-source'/(opt+'-case5-oracle-input.txt')).read_text().splitlines()
    header=template[1].split();header[0]=day
    rows=['1 5 8 0',' '.join(header),template[2],*template[3:11]]
    for f in frames:rows.extend([' '.join(f[:4]),' '.join(f[4:])])
    rows.extend([' '.join(['0',point[3],'1','1.5',repr(.33),'0','0','0','0','0','0',repr(float(day)-float(t[4]))]),*template[18:]])
    path=RAW/(opt+'-input.txt');path.write_text('\n'.join(rows)+'\n')
    folder=Path(RES[opt]['path'])/'worker-science03-refined-source';folder.mkdir(exist_ok=True)
    exe=folder/'oracle.exe';flags=['-'+opt,'-std=f2008','-ffree-line-length-none']
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    rule=Path(__file__).with_name('science03_reference_gauss.f90')
    build=command([COMPILER,*flags,rule,PROBE,'-o',exe],folder);assert build['returncode']==0,build
    native=command([exe,path],folder)
    r=dict(native=native,build=build,executable=str(exe),executable_sha256=sha(exe),input_sha256=sha(path),
        source_sha256=sha(PROBE),source_point=point,physical_frames=frames,full_macro_goal_achieved=False)
    if native['returncode']==0:
        values=native['stdout'].splitlines()[-1].split();q=list(map(D,values[3:]))
        assert int(values[0])<=20000 and int(values[1])<=64 and int(values[2])<=256
        r['reference_error']=str(abs(q[0]-D(point[10])));r['rate_error']=str(abs(q[4]-D(point[9])))
        assert D(r['reference_error'])<D('2e-19') and D(r['rate_error'])<D('2e-18'),r
        r['status']='INDEPENDENT_REFINED_EVENT_SOURCE_PASS'
    else:r['status']='INDEPENDENT_REFINED_EVENT_SOURCE_REFUSED_REQUIRES_DIAGNOSIS'
    (RAW/(opt+'-result.json')).write_text(json.dumps(r,indent=2)+'\n')
    print(opt,r['status'],native['stdout'],native['stderr'])


if __name__=='__main__':
    if sys.argv[1]=='generate':PROBE.write_text(generated_probe())
    else:run(sys.argv[1])
