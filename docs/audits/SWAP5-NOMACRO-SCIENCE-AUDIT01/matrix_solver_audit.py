import argparse,hashlib,json,math,re,subprocess,time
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
 ap.add_argument('--attempt',default='v2')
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
  wd=args.work.resolve()/args.attempt/opt;wd.mkdir(parents=True);(wd/'tridag.f90').write_bytes(raw);(wd/'driver.f90').write_text(DRIVER)
  original=args.provider/'build/swap-selected';obj=(args.provider/'build/swap-obj').resolve();tt=(args.provider/'build/ttutil-obj/libttutil.a').resolve()
  (wd/'swap_base.f90').write_bytes((original/'swap_base.f90').read_bytes())
  frag=re.search(rb'(?mi)^    subroutine swap_error \([^\r\n]*\r?\n.*?^    end[ \t]*\r?\n',(original/'swapoutput.f90').read_bytes(),re.S);assert frag
  (wd/'swap_error.f90').write_bytes(frag[0])
  cmd=['gfortran','-'+opt,'-ffunction-sections','-fdata-sections','-ffree-line-length-none','-I'+str(obj),'swap_base.f90','tridag.f90','swap_error.f90','driver.f90',str(obj/'variables.o'),str(obj/'description.o'),str(tt),'-Wl,--gc-sections','-o','matrix.exe']
  start=time.monotonic();cproc=subprocess.run(cmd,cwd=wd,capture_output=True,timeout=60)
  (ev/(opt+'-compile.stdout')).write_bytes(cproc.stdout);(ev/(opt+'-compile.stderr')).write_bytes(cproc.stderr);data['events'].append(dict(command=cmd,returncode=cproc.returncode,seconds=time.monotonic()-start));save();cproc.check_returncode()
  data.setdefault('compiled_executable_sha256',{})[opt]=hashlib.sha256((wd/'matrix.exe').read_bytes()).hexdigest()
  for name,aa,bb,cc,rr in cases:
   rows=[[format(v,'.17e') for v in x] for x in zip(aa,bb,cc,rr)];inp=str(len(bb))+'\n'+'\n'.join(' '.join(x) for x in rows)+'\n';(ev/(opt+'-'+name+'.input')).write_text(inp)
   p=subprocess.run([str(wd/'matrix.exe')],input=inp.encode(),capture_output=True,timeout=10);(ev/(opt+'-'+name+'.stdout')).write_bytes(p.stdout);p.check_returncode();values=p.stdout.decode().split();status=int(values[0])
   # The Fortran input is binary64 after decimal READ. Reconstruct those exact
   # binary values; a high-condition matrix amplifies decimal-text roundoff.
   a,b,c,r=map(list,zip(*[[D.from_float(float(v)) for v in row] for row in rows]));oracle=gaussian(a,b,c,r);record=dict(opt=opt,case=name,original_status=status,independent_matrix_nonsingular=oracle is not None,oracle_input='EXACT_BINARY64_VALUES_RECONSTRUCTED_FROM_ROUNDTRIP_DECIMAL_INPUT')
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
