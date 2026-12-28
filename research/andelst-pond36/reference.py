from pathlib import Path as P
import shutil,json,hashlib,subprocess as sp,sys,time,os
op=sys.argv[1]
d=P('../b34').resolve()
target=int(sys.argv[3])
quarter=len(sys.argv)>4 and sys.argv[4]=='quarter'
paired=len(sys.argv)>4 and sys.argv[4]=='pair'
if paired and target!=300:
 raise ValueError('Two-day test starts on day 300 only')
if quarter and target not in (301,410):
 raise ValueError('Additional refinement applies to days 301 or 410')
cap='0.0005d0' if quarter else '0.001d0'
root=P(sys.argv[5]).joinpath('event'+str(target)+('quarter' if quarter else '')).resolve()
root.mkdir()
b=d/op/'build'
obj=b/'swap-obj'
s=(b/'swap-selected/swap.f90').read_bytes().decode('cp1252')
def add(before,after):
 global s
 assert s.count(before)==1,before
 s=s.replace(before,after.replace('\n','\r\n')+'\r\n'+before)
add('use MOD_swap_mp,         only: fldecmprat','''use MOD_grid, only: dz
use variables, only: h,theta,volact,pond,qtop,qbot,numbit
use plant_interface, only: sicact
use MOD_integral, only: cgrai,cnrai,caintc,cqrot,cqbot,cqdra,cevap,cepd,crunoff,cqtdo,cqtup
use MOD_macropore, only: NumDm,QInTopLatDm,QInTopVrtDm,WaSrMpDm,QExcMtxDmCp,QOutDrRapCp,IDecMpRat,FrArMtrx,WaSrDm1,WaSrDm2,cQMpOutDrRap,cQMpInTopLatDm1,cQMpInTopLatDm2, &
 cQMpInTopVrtDm1,cQMpInTopVrtDm2,cQMpInIntSatDm1,cQMpInIntSatDm2,cQMpInMtxSatDm1,cQMpInMtxSatDm2, &
 cQMpOutMtxSatDm1,cQMpOutMtxSatDm2,cQMpOutMtxUnsDm1,cQMpOutMtxUnsDm2''')
write="""write(981,'(*(es26.17e3,1x))') t,t1900,gwl,volact,WaSrDm1,WaSrDm2,pond,sicact,cgrai,cnrai,caintc,cqrot,cqbot,cqdra,cevap,cepd,crunoff,cqtdo,cqtup, &
 cQMpOutDrRap,cQMpInTopLatDm1,cQMpInTopLatDm2,cQMpInTopVrtDm1,cQMpInTopVrtDm2,cQMpInIntSatDm1,cQMpInIntSatDm2, &
 cQMpInMtxSatDm1,cQMpInMtxSatDm2,cQMpOutMtxSatDm1,cQMpOutMtxSatDm2,cQMpOutMtxUnsDm1,cQMpOutMtxUnsDm2, &
 h(1:numnod),theta(1:numnod),dz(1:numnod),FrArMtrx(1:numnod)
flush(981)"""
add('!  Specific for exchange when called as DLL\r\n   if (iCaller == 2) call handle_exchange(11',"""open(981,file='daily34.txt',status='replace',action='write')
open(982,file='steps36.bin',access='stream',form='unformatted',status='replace',action='write')
"""+write)
add('!        timing statistics : prevent (near) endless simulations',write)
add('      call integral(3)',"""if(abs(t1900-35795d0-300d0)<2.001d0.or.abs(t1900-35795d0-409.5d0)<0.501d0.or.abs(t1900-35795d0-103.5d0)<0.501d0.or.abs(t1900-35795d0-437.5d0)<0.501d0) then
write(982)t1900-35795d0,dt,gwl,volact,WaSrDm1+WaSrDm2,pond,sicact,qtop,qbot,real(numbit,8), &
 sum(QExcMtxDmCp(1:NumDm,1:numnod)),sum(QOutDrRapCp(1:numnod)),sum(QInTopLatDm(1:NumDm)),sum(QInTopVrtDm(1:NumDm)), &
 h(1:numnod),theta(1:numnod),sum(QExcMtxDmCp(1:NumDm,1:numnod),dim=1),WaSrMpDm(1:5),real(NumDm,8)
endif""")
if target:
 assert target in (104,301,410,438) or paired
 add('      call integral(2)',f'''if(t1900-35795d0>={target-1}d0.and.t1900-35795d0<{target+int(paired)}d0)dt=min(dt,{cap})''')
src=root/'swap.f90'
src.write_bytes(s.encode('cp1252'))
sp.run(['gfortran','-'+op,'-cpp','-Dlinux','-finit-local-zero','-ffree-line-length-none','-fallow-argument-mismatch','-I',str(obj),'-I',str(b/'ttutil-obj'),'-c',str(src),'-o',str(root/'obs.o')],cwd=root,check=True)
exe=root/'observe'
sp.run(['gfortran','-o',str(exe),str(root/'obs.o'),*[str(p) for p in sorted(obj.glob('*.o')) if p.name!='swap.o'],str(b/'ttutil-obj/libttutil.a')],cwd=root,check=True)
for name,inp in [('water',P('../b33/buildO2/macro-release06-O2/build006/input/water-view')),('original',P('../b33/input'))]:
 if name!=sys.argv[2]:continue
 p=root/('obs_'+name)
 shutil.copytree(inp,p)
 t=time.monotonic()
 with (p/'console.txt').open('wb') as f:a=sp.run([str(exe),'./swap.swp'],cwd=p,stdout=f,stderr=sp.STDOUT,timeout=1000)
 print(name,a.returncode,time.monotonic()-t,flush=True)
 assert a.returncode==100 and (p/'swap.ok').exists() and (not (p/'swap.err').exists() or not (p/'swap.err').read_bytes().strip())


 base=(d/'O2fixedwater/obs_water/daily34.txt').read_bytes().splitlines()
 rows=(p/'daily34.txt').read_bytes().splitlines()
 assert len(rows)==len(base)==482 and rows[:target or 482]==base[:target or 482]
 if not quarter:
  prior=P('../b35/event'+str(target))/'obs_water/daily34.txt'
  if prior.exists():assert rows==prior.read_bytes().splitlines()
