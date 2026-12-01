"""Additive audit-only HeadCalc output; independent discrete residual algebra."""
import argparse,csv,hashlib,json,re,shutil,subprocess,time
from decimal import Decimal as D,getcontext
from pathlib import Path
getcontext().prec=60
SHA=lambda b:hashlib.sha256(b).hexdigest()
def main():
 ap=argparse.ArgumentParser()
 for n in ['work','evidence']:ap.add_argument('--'+n,type=Path,required=True)
 ap.add_argument('--attempt',default='v2')
 a=ap.parse_args();root=a.work.resolve();ev=a.evidence.resolve();ev.mkdir(parents=True,exist_ok=True);summary=[];commands=[]
 def save():(ev/'RESULT.json').write_text(json.dumps(dict(commands=commands,results=summary),indent=2,default=str)+'\n')
 def run(cmd,wd,label,input=None,expected=0):
  start=time.monotonic();c=subprocess.run(list(map(str,cmd)),cwd=wd,input=input,capture_output=True,timeout=120)
  (ev/(label+'.stdout')).write_bytes(c.stdout);(ev/(label+'.stderr')).write_bytes(c.stderr)
  commands.append(dict(label=label,command=list(map(str,cmd)),cwd=str(wd),returncode=c.returncode,seconds=time.monotonic()-start));save()
  if c.returncode!=expected:raise RuntimeError('Unexpected return '+label+': '+str(c.returncode))
  return c
 try:
  for case in ['grass','hupsel','saltfarm']:
   build=root/(case+'-dt0.04-grid1-build');inp=root/(case+'-dt0.04-grid1-input');provider=root/'refine-provider';obj=provider/'build/swap-obj';tt=provider/'build/ttutil-obj'
   wd=root/(case+'-audit-richards-'+a.attempt);wd.mkdir()
   headcalc=build/'headcalc.f90'
   if not headcalc.exists():headcalc=provider/'build/swap-selected/headcalc.f90'
   original=headcalc.read_bytes();text=original.decode('cp1252').replace('\r\n','\n')
   encode=lambda s:(s.replace('\n','\r\n') if b'\r\n' in original else s).encode('cp1252')
   declaration='   integer :: audit_u, audit_i\n';anchor='   implicit none\n';assert text.count(anchor)>=1;text=text.replace(anchor,anchor+declaration,1)
   base=int(re.search(r'window_start /= (\d+)d0\+window',(build/'swap_main.f90').read_text()).group(1))+1
   insertion=f'''\n         if(t1900<{base+3}d0.or.(t1900>={base+149}d0.and.t1900<{base+152}d0))then
          open(newunit=audit_u,file='audit-richards.txt',status='unknown',position='append',action='write')
          write(audit_u,'(a,2(1x,es26.17e3),2(1x,i0),2(1x,l1),4(1x,es26.17e3))') &
           'A',t1900,dt,NN,swbotb,ftoph,flboth,CritDevBalCp,CritDevBalTot,qtop,qbot
          do audit_i=1,NN
           write(audit_u,'(a,1x,i0,12(1x,es26.17e3))')'N',audit_i,theta(audit_i),thetm1(audit_i), &
            dz(audit_i),FrArMtrx(audit_i),sink(audit_i),source(audit_i),qrot(audit_i), &
            kmean(audit_i),hgrad(audit_i),kmean(audit_i+1),hgrad(audit_i+1),F(audit_i)
          end do
          close(audit_u)
         end if
'''
   anchor='      if (.NOT.flnonconv) then      ! convergence has been reached';assert text.count(anchor)==1;text=text.replace(anchor,anchor+insertion,1)
   rollback='''
       open(newunit=audit_u,file='audit-rollback.txt',status='unknown',position='append',action='write')
       write(audit_u,'(a,2(1x,es26.17e3),1x,i0,4(1x,es26.17e3))')'R',t1900,dt,numnod,pond,pondm1,gwl,gwlm1
       do audit_i=1,numnod
        write(audit_u,'(a,1x,i0,4(1x,es26.17e3))')'V',audit_i,h(audit_i),hm1(audit_i),theta(audit_i),thetm1(audit_i)
       end do
       close(audit_u)
'''
   anchor='      fldecdt = .TRUE.';assert text.count(anchor)==1;text=text.replace(anchor,rollback+anchor,1)
   inverse=text.replace(insertion,'',1).replace(rollback,'',1).replace(declaration,'',1)
   assert encode(inverse)==original
   (wd/'headcalc.f90').write_bytes(encode(text));(ev/(case+'-observed-headcalc.f90')).write_bytes(encode(text))
   meta=json.loads((build/'BUILD.json').read_text());flags=meta['identity']['donor_flags']
   run(['gfortran',*flags,'-I'+str(build),'-I'+str(obj),'-I'+str(tt),'-c','headcalc.f90','-o','headcalc.o'],wd,case+'-compile')
   donorobjects=sorted(obj.glob('*.o'));inputs=[]
   for p in donorobjects:
    q=wd/'headcalc.o' if p.name=='headcalc.o' else build/p.name if (build/p.name).exists() else p;inputs.append(q)
   originalnames={p.name for p in donorobjects};inputs += sorted(p for p in build.glob('*.o') if p.name not in originalnames)
   exe=wd/'observed.exe';run(['gfortran','-o',exe,*inputs,tt/'libttutil.a'],wd,case+'-link')
   requests=(''.join(f'{day} -1\n' for day in range(1,153))+'0 -1\n').encode();(ev/(case+'-stdin.txt')).write_bytes(requests)
   observed={}
   for kind,binary in [('control',build/'day_donor.exe'),('observer',exe)]:
    output=wd/kind;shutil.copytree(inp,output)
    # Use the actual public worker's prepared output requests. The retained
    # unprepared S_CONC failure is not relabelled; physical cards stay bound.
    executed=root/(case+'-dt0.04-grid1-full')/'original'
    for path in inp.rglob('*'):
     if path.is_file():
      rel=path.relative_to(inp);(output/rel).write_bytes((executed/rel).read_bytes())
    run([binary],output,case+'-'+kind,input=requests,expected=100);observed[kind]=output
   parsecsv=lambda p:[x for x in p.read_bytes().splitlines() if x.strip() and not x.startswith(b'*')]
   equal=parsecsv(observed['control']/'result_output.csv')==parsecsv(observed['observer']/'result_output.csv')
   native={n:(observed['control']/n).read_bytes()==(observed['observer']/n).read_bytes() for n in ['result.end','macro.bin'] if (observed['control']/n).exists() and (observed['observer']/n).exists()}
   residuals=[];differences=[];limits=[];cancellations=[];steps=0;nodes=0
   with (observed['observer']/'audit-richards.txt').open() as f:
    for line in f:
     s=line.split()
     if s[0]=='A':
      t,dt=map(D,s[1:3]);nn,bottom=map(int,s[3:5]);tophead=s[5]=='T';bothead=s[6]=='T';cp,total,qtop,qbot=map(D,s[7:]);steps+=1;sumrate=D(0)
     elif s[0]=='N':
      i=int(s[1]);theta,old,dz,fraction,sink,source,root_flux,ka,ha,kb,hb,F=map(D,s[2:]);rate=(theta-old)*fraction*dz/dt+sink-source+root_flux
      if i==1:rate+=(-ka*ha if tophead else qtop)+kb*hb
      elif i==nn:
       rate-=ka*ha
       if bottom in [1,5,9] or (bottom==8 and bothead):rate+=kb*hb
       elif bottom in [-2,2,3,4,6,7,8]:rate-=qbot
       else:raise ValueError('Unimplemented independent bottom algebra: '+str(bottom))
      else:rate+=-ka*ha+kb*hb
      residuals.append(abs(dt*rate));differences.append(abs(rate-F));limits.append(abs(rate)<=cp);sumrate+=rate;nodes+=1
      if i==nn:cancellations.append(abs(sumrate)<=total)
   rejects=0;rollback_ok=True;rb=observed['observer']/'audit-rollback.txt'
   if rb.exists():
    for line in rb.read_text().splitlines():
     s=line.split()
     if s[0]=='R':rejects+=1;rollback_ok &= D(s[4])==D(s[5]) and D(s[6])==D(s[7])
     else:rollback_ok &= D(s[2])==D(s[3]) and D(s[4])==D(s[5])
   item=dict(project=case,status='EXECUTED',original_generated_sha256=SHA(original),observer_generated_sha256=SHA(encode(text)),whole_source_inverse=True,
      object_sha256={str(p):SHA(p.read_bytes()) for p in inputs},printed_data_exact=equal,native_bytes_exact=native,successful_solver_steps=steps,node_equations=nodes,
      max_discrete_Richards_residual_cm=max(residuals),max_independent_minus_captured_F_cm_day=max(differences),all_original_cell_limits_met=all(limits),all_original_total_limits_met=all(cancellations),
      rejected_water_trials_observed=rejects,original_water_rollback_exact=rollback_ok if rejects else 'NOT_TESTED_NO_REJECTION',
      state_scope='theta,h,pond,gwl water rollback only; not all coupled process state',
      wrapper_day_acceptance='Separate public runs; direct donor requests here do not certify wrapper acceptance')
   summary.append(item);save()
 except Exception as e:commands.append(dict(status='FAILED_OR_CENSORED',error=repr(e)));save();raise
if __name__=='__main__':main()
