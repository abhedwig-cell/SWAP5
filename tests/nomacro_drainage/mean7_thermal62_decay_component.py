"""Compile the literal original CDE thermal-decay block; independently check Decimal laws."""
from pathlib import Path
from decimal import Decimal,localcontext
import argparse,hashlib,json,math,shutil,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'app/hybrid_water')]
from mean7_constituents61_chemical_state import parent,PARENT
H=lambda b:hashlib.sha256(b).hexdigest()

def main():
 p=argparse.ArgumentParser()
 for n in ('build','work','output'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--optimization',choices=['O0','O2'],required=True);a=p.parse_args();assert a.work.is_dir() and not list(a.work.iterdir()) and not a.output.exists();a.output.mkdir()
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip();br=(a.build/'BUILD.json').read_bytes();identity=json.loads(br)['identity'];production=(a.build/'solute.f90').read_bytes();assert H(production)==identity['donor_generated']['solute.f90'];original=parent(production.decode('cp1252'));assert H(original.encode('cp1252'))==PARENT
 begin='! ---          solute decomposition';end='! ---          solute uptake by plant roots';assert original.count(begin)==original.count(end)==1
 block=original.split(begin,1)[1].split(end,1)[0];assert block==production.decode('cp1252').replace('\r\n','\n').split(begin,1)[1].split(end,1)[0]
 source="""program original_decay_component
implicit none
integer::i,k,swhea,mode,ig,it,ih
real(8)::gampar,rtheta,bexp,cref,frexp,dtsolu,ftemp,ftheta,decact,ctrans,dectot,imdectot
real(8)::tsoil(1),theta(1),cml(1),bdenskfcref(1),decpotfdepth(1),dz(1)
real(8),parameter::gammas(3)=[0d0,0.05d0,0.5d0]
real(8),parameter::temperatures(10)=[-50d0,-10d0,0d0,10d0,19.5d0,20d0,34.9d0,35d0,35.1d0,50d0]
real(8),parameter::moisture(5)=[0d0,0.01d0,0.15d0,0.3d0,0.45d0]
i=1;k=0;rtheta=0.3d0;bexp=0.7d0;cref=1d0;frexp=0.9d0;dtsolu=0.01d0
dz=5d0;cml=0.02d0;decpotfdepth=0.001d0
do swhea=0,1
do mode=0,1
bdenskfcref=0d0;if(mode==1)bdenskfcref=0.15d0
do ig=1,3
gampar=gammas(ig)
do it=1,10
tsoil=temperatures(it)
do ih=1,5
theta=moisture(ih);dectot=0d0;imdectot=0d0
"""+block+"""
k=k+1
write(*,'(3(i0,1x),18(es26.17e3,1x))')k,swhea,mode,gampar,tsoil(i),theta(i),rtheta,bexp,cml(i),cref,frexp,bdenskfcref(i),decpotfdepth(i),dtsolu,dz(i),ftemp,ftheta,decact,ctrans,dectot,imdectot
end do
end do
end do
end do
end do
end program
"""
 q=dict(status='RUNNING_LITERAL_ORIGINAL_CDE_THERMAL_DECAY_COMPONENT_A_NOT_FULL_MODEL_QUALIFICATION',actual_observer=head,actual_production_BUILD_sha256=H(br),actual_production_solute_sha256=H(production),whole_original_CDE_inverse_sha256=PARENT,literal_original_equation_block_sha256=H(block.encode('cp1252')),selected_component_fixture='600 original-block cases: heat0/1, sorption0/1, gamma0/0.05/0.5, ten temperatures including35 cap, five moistures including zero and saturation; not a historical calibration or full parameter-domain qualification',optimization=a.optimization,commands=[],physical_model_days=0,full_original_model_object_execution_claimed=False,production_source_or_BUILD_rebound=False,canonical_admission=False)
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');save()
 try:
  path=a.work/'literal-original-decay.f90';path.write_bytes(source.encode('cp1252'));(a.output/path.name).write_bytes(path.read_bytes());(a.output/'actual-production-solute.f90').write_bytes(production);compiler=shutil.which('gfortran');assert compiler and H(Path(compiler).read_bytes())==identity['compiler_sha256'];q['compiler_sha256']=identity['compiler_sha256']
  obj=a.work/'literal-original-decay.o';exe=a.work/('literal-original-decay.exe' if sys.platform=='win32' else 'literal-original-decay')
  commands=[([compiler,*[f for f in identity['donor_flags'] if f not in ('-O0','-O1','-O2','-O3')],'-'+a.optimization,'-c',path,'-o',obj],'compile'),([compiler,'-o',exe,obj],'link'),([exe],'component')]
  for cmd,role in commands:
   started=time.perf_counter();v=subprocess.run(list(map(str,cmd)),cwd=a.work,capture_output=True,timeout=60);(a.output/(role+'.stdout')).write_bytes(v.stdout);(a.output/(role+'.stderr')).write_bytes(v.stderr);q['commands'].append(dict(role=role,command=list(map(str,cmd)),returncode=v.returncode,seconds=time.perf_counter()-started,stdout_sha256=H(v.stdout),stderr_sha256=H(v.stderr)));save();v.check_returncode()
  rows=(a.output/'component.stdout').read_text().splitlines();assert len(rows)==600;max_errors=[Decimal(0)]*6;cap={}
  with localcontext() as ctx:
   ctx.prec=80;eps=Decimal(2)**-52
   for ordinal,line in enumerate(rows,1):
    fields=line.split();assert len(fields)==21 and int(fields[0])==ordinal;heat,mode=map(int,fields[1:3]);values=list(map(float,fields[3:]));assert all(math.isfinite(v) for v in values);v=list(map(Decimal.from_float,values));gamma,temp,theta,rtheta,bexp,cml,cref,frexp,bk,decpot,dt,dz=v[:12]
    ftemp=(gamma*(min(temp,Decimal(35))-20)).exp() if heat else Decimal(0);ftheta=min(Decimal(1),(theta/rtheta)**bexp);dec=decpot*ftemp*ftheta;ctrans=dec*theta*cml+dec*bk*(cml/cref)**frexp;loss=ctrans*dt*dz;expected=[ftemp,ftheta,dec,ctrans,loss,loss]
    for i,(actual,want) in enumerate(zip(v[12:],expected)):
     err=abs(actual-want);max_errors[i]=max(max_errors[i],err);assert err<=128*eps*max(abs(want),Decimal('1e-300')),(ordinal,i,str(err),str(want))
    assert abs(v[-1]-loss)<=Decimal('1e-10') and abs(v[-2]-loss)<=Decimal('1e-10')
    if heat and temp>=35:
     key=(mode,gamma,theta);value=values[12];assert key not in cap or cap[key]==value;cap[key]=value
  assert len(cap)==30 and (a.build/'BUILD.json').read_bytes()==br and (a.build/'solute.f90').read_bytes()==production
  q.update(status='SIX_HUNDRED_LITERAL_ORIGINAL_CDE_TEMPERATURE_MOISTURE_SORPTION_DECAY_COMPONENT_CASES_DECIMAL80_PASS',selected_cases=600,absolute_error_max=list(map(str,max_errors)),module_roundoff_comparison='128 binary64 eps times independently reconstructed quantity; owning absolute1e-10 integrated chemical budget remains checked unchanged',Fortran_compiler_commands=2,Fortran_component_executions=1,physical_model_days=0,object_sha256=H(obj.read_bytes()),executable_sha256=H(exe.read_bytes()),interpretation='Module A only; full production object/native/temperature/flux/acceptance interfaces require their separate actual B/C evidence')
 except Exception as error:q.update(status='FAILED_LITERAL_ORIGINAL_CDE_THERMAL_DECAY_COMPONENT_A_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(q['status'],a.optimization,flush=True)
if __name__=='__main__':main()
