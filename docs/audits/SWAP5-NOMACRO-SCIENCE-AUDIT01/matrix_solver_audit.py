import argparse,hashlib,json,math,subprocess,time
from decimal import Decimal as D,getcontext
from pathlib import Path
getcontext().prec=60
DRIVER='''program audit_matrix
 implicit none
 integer::n,i,err
 real(8),allocatable::a(:),b(:),c(:),r(:),u(:)
 read(*,*)n
 allocate(a(n),b(n),c(n),r(n),u(n));u=0d0
 do i=1,n
 read(*,*)a(i),b(i),c(i),r(i)
 end do
 call tridag(n,a,b,c,r,u,err)
 write(*,'(i0)')err
 if(err==0)then
 do i=1,n
 write(*,'(es26.17e3)')u(i)
 end do
 end if
end program
'''
def gaussian(a,b,c,r):
 n=len(b);m=[[D(0)]*n for _ in range(n)]
 for i in range(n):
  m[i][i]=b[i]
  if i:m[i][i-1]=a[i]
  if i+1<n:m[i][i+1]=c[i]
 rhs=r[:]
 for k in range(n):
  p=max(range(k,n),key=lambda j:abs(m[j][k]))
  if m[p][k]==0:return None
  m[k],m[p]=m[p],m[k];rhs[k],rhs[p]=rhs[p],rhs[k]
  for i in range(k+1,n):
   if not m[i][k]:continue
   factor=m[i][k]/m[k][k]
   for j in range(k,n):m[i][j]-=factor*m[k][j]
   rhs[i]-=factor*rhs[k]
 x=[D(0)]*n
 for i in range(n-1,-1,-1):x[i]=(rhs[i]-sum(m[i][j]*x[j] for j in range(i+1,n)))/m[i][i]
 return x
def main():
 ap=argparse.ArgumentParser()
 for n in ['provider','work','evidence']:ap.add_argument('--'+n,type=Path,required=True)
 args=ap.parse_args();ev=args.evidence.resolve();ev.mkdir(parents=True,exist_ok=True);data=dict(events=[],results=[])
 raw=(args.provider/'build/swap-selected/tridag.f90').read_bytes();data['original_tridag_sha256']=hashlib.sha256(raw).hexdigest()
 cases=[]
 for n in [34,113,195]:
  for storage in [1.,1e-10]:
   conduct=[10.**((i%7)-3) for i in range(n+1)];x=[math.sin((i+1)/(n+1)*math.pi) for i in range(n)]
   a=[-conduct[i] if i else 0. for i in range(n)];c=[-conduct[i+1] if i+1<n else 0. for i in range(n)];b=[storage+conduct[i]+conduct[i+1] for i in range(n)]
   r=[b[i]*x[i]+(a[i]*x[i-1] if i else 0)+(c[i]*x[i+1] if i+1<n else 0) for i in range(n)];cases.append((f'layered-N{n}-storage{storage}',a,b,c,r))
 cases.extend([('invertible-zero-first-pivot',[0.,1.],[0.,1.],[1.,0.],[1.,2.]),('singular-zero-system',[0.,0.],[0.,0.],[0.,0.],[0.,0.])])
 def save():(ev/'RESULT.json').write_text(json.dumps(data,indent=2,default=str)+'\n')
 for opt in ['O0','O2']:
  wd=args.work.resolve()/opt;wd.mkdir(parents=True);(wd/'tridag.f90').write_bytes(raw);(wd/'driver.f90').write_text(DRIVER)
  cmd=['gfortran','-'+opt,'-ffunction-sections','-fdata-sections','-ffree-line-length-none','-I'+str((args.provider/'build/swap-obj').resolve()),'tridag.f90','driver.f90','-Wl,--gc-sections','-o','matrix.exe']
  start=time.monotonic();cproc=subprocess.run(cmd,cwd=wd,capture_output=True,timeout=60)
  (ev/(opt+'-compile.stdout')).write_bytes(cproc.stdout);(ev/(opt+'-compile.stderr')).write_bytes(cproc.stderr);data['events'].append(dict(command=cmd,returncode=cproc.returncode,seconds=time.monotonic()-start));save();cproc.check_returncode()
  for name,aa,bb,cc,rr in cases:
   rows=[[format(v,'.17e') for v in x] for x in zip(aa,bb,cc,rr)];inp=str(len(bb))+'\n'+'\n'.join(' '.join(x) for x in rows)+'\n';(ev/(opt+'-'+name+'.input')).write_text(inp)
   p=subprocess.run([str(wd/'matrix.exe')],input=inp.encode(),capture_output=True,timeout=10);(ev/(opt+'-'+name+'.stdout')).write_bytes(p.stdout);p.check_returncode();values=p.stdout.decode().split();status=int(values[0])
   a,b,c,r=map(list,zip(*[[D(v) for v in row] for row in rows]));oracle=gaussian(a,b,c,r);record=dict(opt=opt,case=name,original_status=status,independent_matrix_nonsingular=oracle is not None)
   if status==0:
    actual=list(map(D,values[1:]));assert len(actual)==len(bb) and oracle is not None
    error=max(abs(x-y) for x,y in zip(actual,oracle))/max(D(1),*map(abs,oracle));back=[]
    for i in range(len(b)):
     terms=[b[i]*actual[i]];scale=abs(terms[0])+abs(r[i])
     if i:terms.append(a[i]*actual[i-1]);scale+=abs(terms[-1])
     if i+1<len(b):terms.append(c[i]*actual[i+1]);scale+=abs(terms[-1])
     back.append(abs(sum(terms)-r[i])/max(D('1e-50'),scale))
    record.update(normalized_forward_error=error,componentwise_backward_error=max(back),predeclared_screens_pass=error<=D('1e-10') and max(back)<=D('1e-12'))
   else:record['disposition']='REFUSED_NONSINGULAR_NEEDS_PIVOT' if oracle is not None else 'SINGULAR_REFUSED'
   data['results'].append(record);save()
 print(json.dumps(data['results'],default=str))
if __name__=='__main__':main()
