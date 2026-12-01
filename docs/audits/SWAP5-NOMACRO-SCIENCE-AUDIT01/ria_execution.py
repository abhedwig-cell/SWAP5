"""Compile literal original/current RIA, independent driver and Decimal oracle."""
import argparse,hashlib,io,json,re,subprocess,time,zipfile
from decimal import Decimal as D,getcontext
from pathlib import Path
getcontext().prec=60
SHA=lambda b:hashlib.sha256(b).hexdigest()
PIN='306589fea3353cde0fe61d04d018d3bf93cef759'
def main():
 ap=argparse.ArgumentParser()
 for n in ['repo','provider','work','evidence']:ap.add_argument('--'+n,type=Path,required=True)
 a=ap.parse_args();repo=a.repo.resolve();provider=a.provider.resolve();ev=a.evidence.resolve();ev.mkdir(parents=True,exist_ok=True)
 selected=provider/'build/swap-selected';obj=provider/'build/swap-obj';tt=provider/'build/ttutil-obj'
 raw=(selected/'MOD_RIA.f90').read_bytes();base=(selected/'swap_base.f90').read_bytes()
 mf=repo/'reference/swap-4.3.1/patches/NOMACRO-RIA12-ACTIVE-CONSTITUTIVE-01/manifest.json'
 m=json.loads(mf.read_bytes())['files']['MOD_RIA.f90'];variant=next(x for x in m['variants'] if x['original_sha256']==SHA(raw));new=raw
 for e in m['ordered_literal_edits']:
  before=e['before'].encode('cp1252');after=e['after'].encode('cp1252')
  if variant['ending']=='CRLF':before=before.replace(b'\n',b'\r\n');after=after.replace(b'\n',b'\r\n')
  assert new.count(before)==1;new=new.replace(before,after,1)
 assert SHA(new)==variant['corrected_sha256']
 arc='integration/f-ci/nomacro-complete01/RIA12_CORRECTED_KSAT_INPUTS_V1.zip'
 zb=subprocess.check_output(['git','-C',str(repo),'show',PIN+':'+arc]);z=zipfile.ZipFile(io.BytesIO(zb));inp=z.read('water-d1-b6/swap.swp')
 (ev/'actual_input.swp').write_bytes(inp)
 record=dict(original_sha256=SHA(raw),current_sha256=SHA(new),manifest_sha256=SHA(mf.read_bytes()),input_archive=arc,input_archive_sha256=SHA(zb),input_member='water-d1-b6/swap.swp',input_sha256=SHA(inp),events=[],results=[])
 def save():(ev/'RESULT.json').write_text(json.dumps(record,indent=2,default=str)+'\n')
 def run(cmd,wd,label):
  t=time.monotonic();c=subprocess.run(cmd,cwd=wd,capture_output=True,timeout=90)
  (ev/(label+'.stdout')).write_bytes(c.stdout);(ev/(label+'.stderr')).write_bytes(c.stderr)
  record['events'].append(dict(command=list(map(str,cmd)),cwd=str(wd),returncode=c.returncode,seconds=time.monotonic()-t));save();c.check_returncode();return c.stdout
 try:
  for opt in ['O0','O2']:
   values={}
   for context,source in [('original',raw),('current',new)]:
    wd=a.work.resolve()/(opt+'-'+context);wd.mkdir(parents=True)
    (wd/'MOD_RIA.f90').write_bytes(source);(wd/'swap_base.f90').write_bytes(base);(wd/'input.swp').write_bytes(inp)
    (wd/'driver.F90').write_bytes(Path(__file__).with_name('ria_audit_driver.F90').read_bytes())
    errorraw=(selected/'swapoutput.f90').read_bytes();frag=re.search(rb'(?mi)^    subroutine swap_error \([^\r\n]*\r?\n.*?^    end[ \t]*\r?\n',errorraw,re.S);assert frag
    (wd/'swap_error.f90').write_bytes(frag[0]);flags=['-'+opt,'-ffree-line-length-none','-fallow-argument-mismatch','-finit-local-zero','-ffp-contract=off','-ffunction-sections','-fdata-sections','-fcheck=all','-I'+str(obj),'-I'+str(tt),'-I.','-J.']
    label=opt+'-'+context
    for f in ['swap_base.f90','MOD_RIA.f90','swap_error.f90','driver.F90']:
     run(['gfortran',*flags,*(['-DCORRECTED'] if context=='current' else []),'-c',f,'-o',f+'.o'],wd,label+'-'+f)
    exe=wd/'audit-ria.exe'
    run(['gfortran',*flags,'-Wl,--gc-sections',*[f+'.o' for f in ['swap_base.f90','MOD_RIA.f90','swap_error.f90','driver.F90']],str(obj/'variables.o'),str(obj/'description.o'),str(tt/'libttutil.a'),'-o',str(exe)],wd,label+'-link')
    stdout=run([str(exe),str(wd/'input.swp')],wd,label+'-run');values[context]=stdout
   parse=lambda b:[l.split() for l in b.decode().splitlines() if l.startswith('ROW ')]
   old=parse(values['original']);cur=parse(values['current']);assert len(old)==len(cur)
   corrections=[];derivatives=[];parameters={};boundaries=[];preserved=0
   for l in values['current'].decode().splitlines():
    if l.startswith('PARAM '):
     ss=l.split();parameters[tuple(map(int,ss[1:4]))]=list(map(D,ss[4:]))
   for o,c in zip(old,cur):
    flags=tuple(map(int,c[1:4]));h,k,kl,kv,theta,capacity,derivative,fd,porosity=map(D,c[5:]);original=list(map(D,o[5:]))
    if h>0 and original[3]!=0:
     corrections.append(dict(flags=flags,h=h,original_vapor=original[3],current_vapor=kv,porosity=porosity,theta=theta));assert kv==0 and theta==porosity
    if h<=0:
     assert original[:6]==[h,k,kl,kv,theta,capacity];preserved+=1
    if h<0 and abs(fd)>D('1e-50'):
     relative=abs(derivative-fd)/max(abs(derivative),abs(fd));item=dict(flags=flags,h=h,relative=relative,d=derivative,fd=fd)
     if h==parameters[flags][0]:
      item['status']='BOUNDARY_STENCIL_CROSSES_ORIGINAL_AIR_ENTRY_SWITCH';boundaries.append(item)
     else:derivatives.append(item)
   # Separate Decimal analytic liquid oracle: differentiate the constitutive
   # product in its real branch, using only dumped original parameters.
   algebra=[]
   for c in cur:
    flags=tuple(map(int,c[1:4]));h,k,kl,kv,theta,capacity,d,fd,porosity=map(D,c[5:]);ha,alpha,n,ks,gamma,tau,hj,ghae,expo,ju3,ju4,mu=parameters[flags]
    if flags[0] or not (h<ha and h>hj and kl>D('1e-20')):continue
    x=abs(alpha*h)**n;G=(1+x)**(1/n-1);A=abs(alpha*h)**expo;F=1-A*G
    kval=ks*(G/ghae)**tau*(F/ju3)**gamma
    # dG/dh derived directly, without calling production derivative.
    dg=(1/n-1)*(1+x)**(1/n-2)*n*x/h
    da=expo*A/h;df=-(da*G+A*dg)
    expected=kval*(tau*dg/G+gamma*df/F)
    algebra.append(dict(flags=flags,h=h,K_relative=abs(kval-kl)/max(abs(kl),D('1e-50')),d_relative=abs(expected-d)/max(abs(d),D('1e-50'))))
   record['results'].append(dict(opt=opt,rows=len(cur),literal_original_nonpositive_rows_preserved=preserved,positive_head_vapor_counterexamples=corrections,derivative_checks=derivatives,boundary_crossing_stencils=boundaries,independent_liquid_algebra=algebra,max_FD_relative=max((x['relative'] for x in derivatives),default=None),max_algebra_relative=max((x['d_relative'] for x in algebra),default=None)))
   save()
  record['status']='EXECUTED_INDEPENDENT_COMPONENT_COMPARISON';save()
 except Exception as e:record['status']='FAILED_OR_CENSORED';record['error']=repr(e);save();raise
if __name__=='__main__':main()
