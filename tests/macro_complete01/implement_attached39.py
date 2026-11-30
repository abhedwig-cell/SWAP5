"""Apply reviewed contact-domain closure and its exact original-law gradients."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
p=ROOT/'app/hybrid_water/macro_stock_rank2.f90';s=p.read_text()
def once(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
once('use MOD_top,only:macro_top_lateral_gradient','use MOD_top,only:macro_top_lateral_gradient,macro_top_pond_gradient')
once('QOutMtxUnsDmCp,FrReduQ','QOutMtxUnsDmCp,FrReduQ,VlMpDm,ICpBtDm')
once('integer::pt,pb,pupper,plower','integer::pt,pb,pupper,plower,flow_top,flow_bottom,flow_kind\nreal(8)::flow_level,flow_valid,upperRho')
a=s.index('if(cell<2.or.cell>n)return');b=s.index('meta(13)=g;',a)
s=s[:a]+'''if(cell<1.or.cell>n)return
call macro_effective_flow_zone(2,flow_top,flow_bottom,flow_level,flow_kind,flow_valid)
if(flow_valid/=1d0)return
perched=flow_kind/=0
if(cell==1)then
 upper=1;lower=2
 if(any(h(1:n)<=0d0).or.any(theta(1:n)/=thetas(1:n)))return
 if(GwlFlCpZo==z(1)+h(1).and.GwlFlCpZo<0d0)then
  g=z(1)+h(1);g0=1d0
 else
  call macro_top_pond_gradient(g0,g,valid)
  if(valid/=1d0)return
 end if
 g1=0d0
else
 lower=cell
 if(h(cell)<0d0)then
  upper=cell;lower=cell+1
 end if
 if(lower>n)return
 if(h(upper)>=0d0.or.any(h(lower:n)<=0d0).or.any(theta(lower:n)/=thetas(lower:n)))return
 den=h(lower)-h(upper)
 g=z(lower)+h(lower)/den*(z(upper)-z(lower))
 g0=(z(upper)-z(lower))*h(lower)/den**2;g1=-(z(upper)-z(lower))*h(upper)/den**2
end if
if(abs(g-GwlFlCpZo)>1d-9)return
'''+s[b:]
once('pt=ICpTpPerZon;pb=ICpBtPerZon','pt=flow_top;pb=flow_bottom')
a=s.index(' if(pt<2.or.pb<pt.or.pb>=upper)return');b=s.index(' ! Perched outgoing SATFLOW',a)
s=s[:a]+''' if(pt<1.or.pb<pt.or.pb>=lower)return
 if(pt==1.and.h(1)>=0d0)then
  pupper=1;plower=2;pg1=0d0
  if(flow_level==z(1)+h(1).and.flow_level<0d0)then
   pg=z(1)+h(1);pg0=1d0
  else
   call macro_top_pond_gradient(pg0,pg,valid)
   if(valid/=1d0)return
  end if
 else
  pupper=pt-1;plower=pt
  if(h(pt)<0d0)then
   pupper=pt;plower=pt+1
  end if
  if(h(pupper)>=0d0.or.h(plower)<=0d0)return
  den=h(plower)-h(pupper)
  pg=z(plower)+h(plower)/den*(z(pupper)-z(plower))
  pg0=(z(pupper)-z(plower))*h(plower)/den**2
  pg1=-(z(pupper)-z(plower))*h(pupper)/den**2
 end if
 if(abs(pg-flow_level)>1d-9)return
 pdepth=pg-(z(pt)-.5d0*dz(pt))
 if(pdepth<=0d0)return
 if(pt/=1.and.pdepth>=dz(pt))return
'''+s[b:]
once(' ! Perched outgoing SATFLOW is a different derivative surface: fail closed.\n if(any(QOutMtxSatDmCp(1:NumDm,1:cell-1)/=0d0))return',''' ! SATFLOW(4) also omits outgoing Darcy from the upper contact region.
 ! Its coefficient is fixed here and has no matrix-top contact multiplier.
 do d=1,NumDm
  do i=pt,pb
   if(QOutMtxSatDmCp(d,i)<=0d0)cycle
   if(.not.macro_geometry_frozen_cell(i))return
   delta=max(0d0,cm(24,d)-z(i))-h(i)
   if(delta<=1d-8)return
   diag_extra(i)=diag_extra(i)+QOutMtxSatDmCp(d,i)/delta
  end do
 end do''')
once('if(depth<=0d0.or.depth>=dz(cell))return','if(depth<=0d0)return\nif(cell/=1.and.depth>=dz(cell))return')
once(' bl=cg*g0;bd=cg*g1',''' if(cell==1)then
  bd=cg*g0
 else
  bl=cg*g0;bd=cg*g1
 end if''')
once(' if(cm(4,d)==cm(1,d).and.d<=3)', ' if(cell==1.and.g>=z(1)+.5d0*dz(1))rhoslope=0d0\n if(cm(4,d)==cm(1,d).and.d<=3)')
once('   if(i<lower.or.h(i)<=0d0)return','''   if(h(i)<=0d0)return
   if(i<lower)then
    if(.not.perched.or.i<pt.or.i>pb)return
   end if''')
once('cm(3,1)/=cm(4,1)', '(cm(3,1)/=cm(4,1).and.cm(3,1)/=VlMpDm(1))')
once(' dUpperIn=0d0;upperBase=0d0;dUpperOut=0d0;upperContact=0d0',''' upperRho=cm(18,1)
 if(cm(3,1)==VlMpDm(1))then
  upperRho=0d0
  do i=1,ICpBtDm(1)
   if(.not.macro_geometry_frozen_cell(i))return
  end do
 end if
 dUpperIn=0d0;upperBase=0d0;dUpperOut=0d0;upperContact=0d0''')
once(' upperIn=upperIn+praw(:,1)\n dUpperIn=dUpperIn+pgrad(:,1)\n upperBase=upperBase+frIn1/dt*plocal(:,1)', ''' if(perched)then
  do i=pt,pb
   if(QOutMtxSatDmCp(1,i)<=0d0)cycle
   delta=max(0d0,cm(24,1)-z(i))-h(i)
   dUpperOut(i)=dUpperOut(i)-dt*QOutMtxSatDmCp(1,i)/delta
   upperBase(i)=upperBase(i)+QOutMtxSatDmCp(1,i)/delta
  end do
 end if
 upperIn=upperIn+praw(:,1)
 dUpperIn=dUpperIn+pgrad(:,1)
 upperBase=upperBase+frIn1/dt*plocal(:,1)''')
once('vv(upper,1)=vv(upper,1)+cm(18,1)*g0/cm(5,1)','vv(upper,1)=vv(upper,1)+upperRho*g0/cm(5,1)')
once('vv(lower,1)=vv(lower,1)+cm(18,1)*g1/cm(5,1)','vv(lower,1)=vv(lower,1)+upperRho*g1/cm(5,1)')
once('cm(1,1),cm(3,1),cm(18,1),g0,g1,depth','cm(1,1),cm(3,1),upperRho,g0,g1,depth')
once(' upperIn=upperIn+praw(:,1)\n dUpperIn=dUpperIn+pgrad(:,1)\n upperBase=upperBase+plocal(:,1)/dt',''' if(perched)then
  do i=pt,pb
   if(lowerPS(i)<=0d0)cycle
   delta=max(0d0,cm(24,1)-z(i))-h(i)
   dUpperOut(i)=dUpperOut(i)-lowerPS(i)/delta
   upperBase(i)=upperBase(i)+QOutMtxSatDmCp(1,i)/delta
  end do
 end if
 upperIn=upperIn+praw(:,1)
 dUpperIn=dUpperIn+pgrad(:,1)
 upperBase=upperBase+plocal(:,1)/dt''')
once('  lowerDL(upper)=cm(18,1)*g0;lowerDL(lower)=cm(18,1)*g1','''  if(cell/=1.or.g<z(1)+.5d0*dz(1))then
   lowerDL(upper)=cm(18,1)*g0;lowerDL(lower)=cm(18,1)*g1
  end if''')
once('n,NumDm,t1900,dt,numbit,pt,pb,pupper,plower,pg,pg0,pg1,pdepth','n,NumDm,t1900,dt,numbit,pt,pb,pupper,plower,pg,pg0,pg1,pdepth,flow_kind,ICpTpPerZon,ICpBtPerZon,pegwl')
p.write_text(s)
p=ROOT/'app/hybrid_water/macro_contact_gradient.f90';s=p.read_text()
s=s.replace('integer::lay','integer::lay,flow_top,flow_bottom,flow_kind\nreal(8)::flow_level,flow_valid')
s=s.replace('if(cell>=ICpTpPerZon.and.cell<=ICpBtPerZon)then', '''call macro_effective_flow_zone(2,flow_top,flow_bottom,flow_level,flow_kind,flow_valid)
if(flow_valid/=1d0)return
if(cell>=flow_top.and.cell<=flow_bottom)then''')
p.write_text(s)
p=ROOT/'app/hybrid_water/coupled_macro_policy.py';s=p.read_text()
s='from macro_attached_contact import render_rate as render_attached_rate,render_top as render_attached_top\n'+s
s=s.replace('perched-internal-inflow-gradient-v36','attached-saturated-contact-v39')
a="    identity['donor_generated']['macrorate.f90']=h.sha(p)";assert s.count(a)==1
s=s.replace(a,"    p.write_text(render_attached_rate(p.read_text(encoding='cp1252')),encoding='cp1252')\n"+a)
a="p.write_text(p.read_text()+Path(__file__).with_name('macro_contact_gradient.f90').read_text())";assert s.count(a)==1
s=s.replace(a,"p.write_text(p.read_text()+Path(__file__).with_name('macro_contact_gradient.f90').read_text()+Path(__file__).with_name('macro_effective_flow_zone.f90').read_text())")
a="    identity['donor_generated']['boundtop.f90']=h.sha(p)";assert s.count(a)==1
s=s.replace(a,"    p.write_text(render_attached_top(p.read_text(encoding='cp1252')),encoding='cp1252')\n"+a)
a="    identity['macro_policy']={'name':POLICY";assert s.count(a)==1
s=s.replace(a,"    identity['coupled_macro']['attached_generator_sha256']=h.sha(Path(__file__).with_name('macro_attached_contact.py'))\n    identity['coupled_macro']['flow_zone_source_sha256']=h.sha(Path(__file__).with_name('macro_effective_flow_zone.f90'))\n"+a)
a="    h.validate_restart_publisher(bundle,meta['identity']['restart_publisher'])";assert s.count(a)==1
s=s.replace(a,"    if policy['attached_generator_sha256']!=h.sha(Path(__file__).with_name('macro_attached_contact.py')) or policy['flow_zone_source_sha256']!=h.sha(Path(__file__).with_name('macro_effective_flow_zone.f90')):raise ValueError('Attached contact source differs')\n"+a)
p.write_text(s)
p=ROOT/'tests/macro_complete01/build_perched_worker.py';s=p.read_text().replace('worker-coupled-perched-gradient-v36','worker-coupled-attached-contact-v39').replace('PERCHED_V36_','ATTACHED_V39_');p.with_name('build_attached_contact_worker.py').write_text(s)
print('Original SATFLOW contact-domain closure prepared; not yet model qualified')
