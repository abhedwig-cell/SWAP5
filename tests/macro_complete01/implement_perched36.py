"""One-shot source transformation for the original perched/internal-flow gradient."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
p=ROOT/'app/hybrid_water/macro_stock_rank2.f90'
s=p.read_text()
def once(old,new):
 global s
 assert s.count(old)==1,(old,s.count(old))
 s=s.replace(old,new)
# Domain slots, existing main contact slot, and one perched-top geometry row.
s=s.replace('madm+2','madm+3').replace('madm+1','madm+2')
once('integer::d,k,i,cell,upper,lower','''real(8)::praw(macp,madm),pgrad(macp,madm),plocal(macp,madm),pgeom(macp,madm)
real(8)::pg,pg0,pg1,pdepth,fi
integer::pt,pb,pupper,plower
logical::perched
integer::d,k,i,cell,upper,lower''')
once('integer,save::proof_count=0,proof_unit,upper_count=0,upper_unit,lower_count=0,lower_unit',
     'integer,save::proof_count=0,proof_unit,upper_count=0,upper_unit,lower_count=0,lower_unit,perch_count=0,perch_unit')
once('if(cell<2.or.cell>n.or.ICpTpPerZon/=cell.or.ICpBtPerZon/=-1.or.pegwl<990d0)return', '''if(cell<2.or.cell>n)return
perched=ICpBtPerZon>=ICpTpPerZon.and.ICpTpPerZon>0.and.pegwl<990d0
if(.not.perched.and.(ICpTpPerZon/=cell.or.ICpBtPerZon/=-1.or.pegwl<990d0))return''')
once('if(any(QInIntSatDmCp(1:NumDm,1:n)/=0d0))return', '''! SATFLOW(4) is called for the main zone only, so native dFdhMp contains
! no QInIntSat derivative. Add that contribution exactly once here.
praw=0d0;pgrad=0d0;plocal=0d0;pgeom=0d0
pt=0;pb=0;pupper=0;plower=0;pg=0d0;pg0=0d0;pg1=0d0;pdepth=0d0
if(perched)then
 pt=ICpTpPerZon;pb=ICpBtPerZon
 if(pt<2.or.pb<pt.or.pb>=upper)return
 pupper=pt-1;plower=pt
 if(h(pt)<0d0)then
  pupper=pt;plower=pt+1
 end if
 if(h(pupper)>=0d0.or.h(plower)<=0d0)return
 den=h(plower)-h(pupper)
 pg=z(plower)+h(plower)/den*(z(pupper)-z(plower))
 if(abs(pg-pegwl)>1d-9)return
 pg0=(z(pupper)-z(plower))*h(plower)/den**2
 pg1=-(z(pupper)-z(plower))*h(pupper)/den**2
 pdepth=pg-(z(pt)-.5d0*dz(pt))
 if(pdepth<=0d0.or.pdepth>=dz(pt))return
 ! Perched outgoing SATFLOW is a different derivative surface: fail closed.
 if(any(QOutMtxSatDmCp(1:NumDm,1:cell-1)/=0d0))return
 do d=1,NumDm
  fi=cm(8,d)
  if(any(QInIntSatDmCp(d,1:pt-1)/=0d0).or.any(QInIntSatDmCp(d,pb+1:n)/=0d0))return
  if(abs(dt*sum(QInIntSatDmCp(d,1:n))-fi*cm(11,d))>256d0*epsilon(1d0)*max(abs(fi*cm(11,d)),tiny(1d0)))return
  if(fi==0d0)cycle
  praw(1:n,d)=dt*QInIntSatDmCp(d,1:n)/fi
  do i=pt,pb
   if(praw(i,d)<=0d0)cycle
   if(.not.macro_geometry_frozen_cell(i))return
   hm=max(0d0,cm(24,d)-z(i));if(hm<1d-8)hm=0d0
   delta=h(i)-hm
   if(h(i)<=0d0.or.delta<=1d-8)return
   plocal(i,d)=praw(i,d)/delta
  end do
  pgeom(pupper,d)=praw(pt,d)/pdepth*pg0
  pgeom(plower,d)=praw(pt,d)/pdepth*pg1
  pgrad(:,d)=plocal(:,d)+pgeom(:,d)
  diag_extra=diag_extra+fi/dt*plocal(:,d)
  vv(1:n,NumDm+2)=vv(1:n,NumDm+2)+fi/dt*pgeom(1:n,d)
 end do
 uu(pt,NumDm+2)=1d0
else
 if(any(QInIntSatDmCp(1:NumDm,1:n)/=0d0))return
end if''')
once('cm(9,d)+cm(10,d)+cm(12,d)', 'cm(9,d)+cm(10,d)+cm(11,d)+cm(12,d)')
once('.or.cm(11,d)/=0d0)return', ')return')
once(' vv(1:n,k)=dI(1:n)/cm(6,d)', ' dI=dI+pgrad(:,d)\n vv(1:n,k)=dI(1:n)/cm(6,d)')
once('any(cm(9:11,1)/=0d0)', 'any(cm(9:10,1)/=0d0)')
once('if(cm(5,1)/=cm(12,1).or.cm(5,1)/dt<=1d-7)return', '''if(abs(cm(5,1)-cm(12,1)-cm(11,1))>256d0*epsilon(1d0)*max(cm(5,1),tiny(1d0)))return
 if(cm(5,1)/dt<=1d-7)return''')
once('if(abs(sum(upperIn(1:n))-cm(5,1))>128d0*epsilon(1d0)*max(cm(5,1),tiny(1d0)))return',
     'if(abs(sum(upperIn(1:n))-cm(12,1))>128d0*epsilon(1d0)*max(cm(12,1),tiny(1d0)))return')
once(' uu(1:n,1)=upperIn(1:n)/dt', ''' upperIn=upperIn+praw(:,1)
 dUpperIn=dUpperIn+pgrad(:,1)
 upperBase=upperBase+frIn1/dt*plocal(:,1)
 upperContact=upperContact+frIn1/dt*pgeom(:,1)
 uu(1:n,1)=upperIn(1:n)/dt''')
once(' if(cm(11,1)/=0d0.or.any(QInIntSatDmCp(1,1:n)/=0d0))return\n','')
once(' uu(1:n,1)=-(lowerPS(1:n)+lowerPU(1:n))/dt', ''' upperIn=upperIn+praw(:,1)
 dUpperIn=dUpperIn+pgrad(:,1)
 upperBase=upperBase+plocal(:,1)/dt
 upperContact=upperContact+pgeom(:,1)/dt
 uu(1:n,1)=-(lowerPS(1:n)+lowerPU(1:n))/dt''')
once('meta(1)=1d0;eligible=.true.', '''meta(1)=1d0;eligible=.true.
if(perched)then
 perch_count=perch_count+1
 if(perch_count<=64)then
  if(perch_count==1)open(newunit=perch_unit,file='macro_perched_terms.txt',status='replace')
  write(perch_unit,*)n,NumDm,t1900,dt,numbit,pt,pb,pupper,plower,pg,pg0,pg1,pdepth
  write(perch_unit,*)h(1:n),theta(1:n),thetas(1:n),z(1:n),dz(1:n),cm(:,1:NumDm), &
   praw(1:n,1:NumDm),pgrad(1:n,1:NumDm),plocal(1:n,1:NumDm),pgeom(1:n,1:NumDm), &
   QInIntSatDmCp(1:NumDm,1:n),QInMtxSatDmCp(1:NumDm,1:n)
 end if
end if''')
once('write(proof_unit,*)n,NumDm+1,t1900,dt,numbit','write(proof_unit,*)n,NumDm+2,t1900,dt,numbit')
once('proof_base=proof_base+ordinary_base(:,d)', 'proof_base=proof_base+ordinary_base(:,d)+cm(8,d)/dt*pgrad(:,d)')
once('res=-1d0;nr=NumDm+1','res=-1d0;nr=NumDm+2')
# Retain separate actual linear systems at the perched event (not only day start).
once('use MOD_macropore,only:NumDm\n', 'use MOD_macropore,only:NumDm,QInIntSatDmCp\n')
once('integer,save::tu,systems_unit=0,active_count=0','integer,save::tu,systems_unit=0,active_count=0,p_systems=0,p_count=0')
once('if(handled)then\n active_count=active_count+1', '''if(handled.and.any(QInIntSatDmCp(1:NumDm,1:n)>0d0))then
 p_count=p_count+1
 if(p_count<=64)then
  if(p_count==1)open(newunit=p_systems,file='macro_perched_systems.txt',status='replace')
  write(p_systems,*)n,nr,t1900,dt,numbit
  write(p_systems,*)aa,bb,c,r,uu(1:n,1:nr),vv(1:n,1:nr),x
 end if
end if
if(handled)then
 active_count=active_count+1''')
once('if(cell<2.or.cell>=n.or.ICpTpPerZon/=cell.or.ICpBtPerZon/=-1)return','if(cell<2.or.cell>=n)return')
p.write_text(s)
p=ROOT/'app/hybrid_water/macro_contact_gradient.f90'
s=p.read_text().replace(' SorpMax,SorpAlfa,',' ICpTpPerZon,ICpBtPerZon,SorpMax,SorpAlfa,')
needle='if(.not.macro_geometry_frozen_cell(cell))return'
assert s.count(needle)==1
s=s.replace(needle,'''! Preserve the original ABSORPTION exclusion in the perched matrix region.
if(cell>=ICpTpPerZon.and.cell<=ICpBtPerZon)then
 if(pu==0d0)valid=1d0
 return
end if
'''+needle)
p.write_text(s)
p=ROOT/'app/hybrid_water/coupled_macro_policy.py'
s=p.read_text().replace('original-inactive-geometry-gradient-v33','perched-internal-inflow-gradient-v36')
p.write_text(s)
p=ROOT/'tests/macro_complete01/build_original_geometry_worker.py'
s=p.read_text().replace('worker-coupled-original-geometry-v33','worker-coupled-perched-gradient-v36').replace('GEOMETRY_V33_','PERCHED_V36_')
(p.parent/'build_perched_worker.py').write_text(s)
print('Perched/internal-flow gradient source transformation complete; not yet qualified')
