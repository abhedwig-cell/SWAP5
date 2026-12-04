"""Compile literal original drainflux_basic with an explicit bounded fixture."""
import hashlib,json,subprocess,sys,time
from pathlib import Path
root=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]).resolve();out.mkdir()
source=root/'build/swap-selected/drainage.f90';raw=source.read_text()
start=raw.index('      subroutine drainflux_basic ()')
end=raw.index('      end subroutine drainflux_basic',start)+len('      end subroutine drainflux_basic')
original=raw[start:end]+'\n'
functions=(root/'build/swap-selected/functions.f90').read_text()
afstart=functions.index('   real(8) function afgen (')
afend=functions.lower().index('end function afgen',afstart)+len('end function afgen')
afgen=functions[afstart:afend]+'\n'
stubs="""module parameters
 real(8),parameter::pi=3.141592653589793d0
end module
module MOD_swap_base
 integer::swmacro=0
end module
module MOD_swap_mp
 integer::numlevrapdra=0,swdrrap=0
 real(8)::zdrabas=0
end module
module variables
 real(8)::gwl=0,t1900=40000,dt=0.25d0
end module
module MOD_drain
 integer::dramet=3,nrlevs=1,swnrsrf=0,swliminf=1,ipos=1
 integer::nowltab(5)=2,swdtyp(5)=2,swallo(5)=1
 real(8)::qdrtab(50)=0,zbotdr(5)=-55,shape=1,basegw=-600,Lspacing(5)=500
 real(8)::qdrain(5)=0,diffl(5)=0,khtop=1,entres=1,wetper=1,zintf=0
 real(8)::khbot=1,kvtop=1,kvbot=1,owltab(5,1000)=0,geofac=1
 real(8)::drainl(5)=0,cofintfl=0,expintfl=1,drares(5)=750,infres(5)=2000
end module
"""
driver="""program observe_drain
 use variables
 use MOD_drain
 implicit none
 integer::i
 real(8)::head(6)=[-30d0,-55d0,-80d0,-30d0,-80d0,-80d0]
 do i=1,6
  owltab(1,1:4)=[0d0,-60d0,100000d0,-60d0]
  swallo=1;gwl=head(i)
  if(i==4)swallo=2
  if(i>=5)owltab(1,1:4)=[0d0,-40d0,100000d0,-40d0]
  if(i==6)swallo=3
  call drainflux_basic()
  write(*,'(i0,1x,3(es25.17e3,1x))') i,gwl,drainl(1),qdrain(1)
 end do
end program
subroutine swap_error(where,message)
 character(*)::where,message
 print *,where,message
 error stop 'unexpected original component refusal'
end subroutine
"""
(out/'original-component.f90').write_text(original)
(out/'fixture.f90').write_text(stubs+original+afgen+driver)
reports=[]
for opt in ('O0','O2'):
 exe=out/('drain-'+opt+'.exe')
 command=['gfortran','-'+opt,'-ffp-contract=off','-ffree-line-length-none','fixture.f90',str(root/'build/ttutil-obj/libttutil.a'),'-o',str(exe)]
 t=time.perf_counter();r=subprocess.run(command,cwd=out,capture_output=True,text=True);(out/(opt+'-compile.stdout')).write_text(r.stdout+r.stderr);r.check_returncode()
 compile_seconds=time.perf_counter()-t;t=time.perf_counter();r=subprocess.run([exe],cwd=out,capture_output=True,text=True);r.check_returncode();(out/(opt+'-stdout')).write_text(r.stdout)
 expected=[25/750,0,0,0,-15/2000,0];values=[float(v.split()[3]) for v in r.stdout.splitlines()]
 assert len(values)==6
 error=max(abs(a-b) for a,b in zip(values,expected));assert error<1e-14
 assert abs(values[0]-25/2000)>1e-3
 reports.append(dict(optimization=opt,compile_seconds=compile_seconds,execution_seconds=time.perf_counter()-t,command=command,max_error_cm_day=error,original_values=values,independent_values=expected,wrong_resistance_negative_detected=True,executable_sha256=hashlib.sha256(exe.read_bytes()).hexdigest()))
q=dict(source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),literal_subroutine_sha256=hashlib.sha256(original.encode()).hexdigest(),source_body_rewritten=False,original_afgen_used=True,original_global_interface_replaced_by_explicit_fixture=True,full_trajectory_substep_fluxes_independently_recomputed=False,profiles=reports)
(out/'RESULT.json').write_text(json.dumps(q,indent=2));print(q)
