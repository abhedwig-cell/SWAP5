"""Direct actual production finite-domain/bracket component with original observed vectors."""
from pathlib import Path
from contextlib import ExitStack
from decimal import Decimal,localcontext
import argparse,hashlib,json,math,os,shutil,struct,subprocess,sys,time
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
import gardner_finite_backtracking as production
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
STEM='CLOSED_GARDNER_CAUSAL41_ORIGINAL_READONLY_RAW_V1'
RAW_SHA='604e12a58117678fd1f0328d6a5eb3151c7f330ff30b640a8c44ce3142f11d39'
SHA=lambda b:hashlib.sha256(b).hexdigest()
DRIVER="""program actual_production_finite_trial
 use hybrid_gardner_finite_backtracking
 use MOD_MvG,only:actual_cof=>cofgen,iHWCKmodel,swsophy,fl_use_tables,set_cofgen_pointers,watcon,moiscap
 use MOD_grid,only:numnod,actual_layer=>layer
 implicit none
 real(8)::data(44),cof(42,1),saved(42,1),previous(1),direction(1),head(1),factor,lower,upper
 integer::layer(1),models(1),u,halvings
 real(8)::dry,wet,td,cd,jd,tw,cw,jw,left,right
 logical::valid
 character(2048)::path
 call get_command_argument(1,path)
 open(newunit=u,file=trim(path),access='stream',form='unformatted',status='old',convert='little_endian')
 read(u)data
 close(u)
 previous(1)=data(1);head(1)=data(2);direction(1)=previous(1)-head(1)
 numnod=1;actual_layer(1)=1;iHWCKmodel(1)=2;swsophy=0;fl_use_tables=.false.
 actual_cof(:,1)=data(3:44);call set_cofgen_pointers
 dry=data(1);wet=-139.0203495d0
 td=watcon(1,dry);cd=moiscap(1,dry)
 left=watcon(1,dry-0.1d0);right=watcon(1,dry+0.1d0)
 jd=retention_jacobian_capacity(2,td,actual_cof(1,1),cd)
 if(td/=left.or.td/=right.or.cd<=0d0.or.jd/=0d0)error stop 'Original retention plateau mismatch'
 tw=watcon(1,wet);cw=moiscap(1,wet)
 jw=retention_jacobian_capacity(2,tw,actual_cof(1,1),cw)
 if(tw<=td.or.cw<=0d0.or.jw/=cw)error stop 'Changed original wet capacity'
 if(retention_jacobian_capacity(1,td,actual_cof(1,1),cd)/=cd)error stop 'Foreign model capacity changed'
 write(*,'(a,6(1x,es25.17e3))')'ACTUAL_ORIGINAL_RETENTION',dry,td,cd,jd,tw,cw
 if(any(actual_cof(:,1)/=data(3:44)))error stop 'Original SDK coefficients changed'
 cof(:,1)=data(3:44);saved=cof;layer=1;models=2;factor=1d0;upper=1d0
 call finite_newton_trial(previous,direction,layer,models,cof,factor,head,upper,valid,halvings)
 if(.not.valid.or.halvings<1.or..not.representable_exponential_trial(head,layer,models,cof))error stop 'Bad original overflow guard'
 if(any(cof/=saved))error stop 'Constitutive input changed'
 write(*,'(a,1x,i0,1x,i0,3(1x,es25.17e3))')'ACTUAL_VECTOR',merge(1,0,valid),halvings,factor,head(1),upper
 head=previous;direction=0d0;factor=1d0;upper=1d0
 call finite_newton_trial(previous,direction,layer,models,cof,factor,head,upper,valid,halvings)
 if(.not.valid.or.halvings/=0.or.factor/=1d0.or.any(head/=previous))error stop 'Changed finite actual state'
 cof(4,1)=0d0
 if(representable_exponential_trial(head,layer,models,cof))error stop 'Invalid original alpha admitted'
 cof=saved;models=1;head(1)=data(2)
 if(.not.representable_exponential_trial(head,layer,models,cof))error stop 'Foreign model guard applied'
 lower=0d0;upper=1d0;factor=0.5d0
 call merit_bracket_next(-1d0,1d0,1d0,lower,upper,factor)
 if(lower/=0d0.or.upper/=0.5d0.or.factor/=0.25d0)error stop 'Bad opposite-mass bracket'
 call merit_bracket_next(-1d0,-1d0,1d0,lower,upper,factor)
 if(lower/=0.25d0.or.upper/=0.5d0.or.factor/=0.375d0)error stop 'Bad same-mass bracket'
 write(*,'(a)')'FINITE_LITERAL_STATE_BAD_ALPHA_FOREIGN_MODEL_AND_NUMERICAL_BRACKET_CONTROLS_PASS'
end program
"""

def main():
 p=argparse.ArgumentParser();p.add_argument('--provider',type=Path,required=True);p.add_argument('--build-root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);a=p.parse_args()
 git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all')
 assert a.build_root.is_dir() and not list(a.build_root.iterdir());a.output.mkdir()
 compiler=Path(shutil.which('gfortran'));expected='d818d364c3f0a422fc195f80539554d4ea38fdcd719046771233dbac294bc371' if os.name=='nt' else '3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e';assert SHA(compiler.read_bytes())==expected
 module=a.build_root/(production.MODULE+'.f90');module.write_text(production.source(),encoding='cp1252');driver=a.build_root/'driver.f90';driver.write_text(DRIVER,encoding='cp1252');exe=a.build_root/('probe.exe' if os.name=='nt' else 'probe')
 flags=['-'+a.optimization,'-ffp-contract=off','-march=x86-64','-mtune=generic','-fcheck=all','-ffree-line-length-none'];sdk=a.provider/'build';objects=sorted(p for p in (sdk/'swap-obj').glob('*.o') if p.name!='swap_main.o')+sorted((sdk/'ttutil-obj').glob('*.o'));assert objects
 command=[str(compiler),*flags,'-I',str(sdk/'swap-obj'),'-I',str(sdk/'ttutil-obj'),'-J',str(a.build_root),str(module),str(driver),*map(str,objects),'-o',str(exe)]
 start=time.perf_counter();child=subprocess.run(command,cwd=a.build_root,capture_output=True,timeout=60);(a.output/'compile.stdout').write_bytes(child.stdout);(a.output/'compile.stderr').write_bytes(child.stderr);child.check_returncode();compile_seconds=time.perf_counter()-start;results=[]
 with ExitStack() as stack:
  raw=Archive(GitArchiveSource(R,head),STEM,stack);assert raw.record['sha256']==RAW_SHA
  for case in ['gardner-snow-paired9-explicit-water','gardner-mixed2-1-snow-paired9-explicit-cde']:
   def event(role,name):
    prefix=name.encode()+b' ';body=raw.get('actual-observations/'+role+'/'+case+'/gdb.stdout');return json.loads(next(v[len(prefix):] for v in body.splitlines() if v.startswith(prefix)))
   observed=event('read-only-exp-return-v4','FIRST_EXCESSIVE_ORIGINAL_GARDNER_EXP_ARGUMENT41');state=event('read-only-state-v2','FIRST_OBSERVED_NONFINITE_ORIGINAL_PHYSICAL_STATE41')
   cof=list(struct.unpack('<42d',bytes.fromhex(observed['actual_original_cofgen_node1_raw64_hex'])));previous=state['previous_finite']['actual_state']['arrays']['h']['values'][0];proposed=observed['head'];direction=previous-proposed;fixture=struct.pack('<44d',previous,proposed,*cof);path=a.build_root/(case+'.bin');path.write_bytes(fixture)
   start=time.perf_counter();run=subprocess.run([str(exe),str(path)],cwd=a.build_root,capture_output=True,timeout=10);elapsed=time.perf_counter()-start;(a.output/(case+'.stdout')).write_bytes(run.stdout);(a.output/(case+'.stderr')).write_bytes(run.stderr);run.check_returncode();assert not run.stderr
   line=next(v.split() for v in run.stdout.decode().splitlines() if v.startswith('ACTUAL_VECTOR '));valid,halvings=int(line[1]),int(line[2]);factor,actual_head,upper=map(float,line[3:]);assert valid==1 and factor==2.0**(-halvings) and actual_head==previous-factor*direction and upper>factor
   with localcontext() as c:
    c.prec=100;d=Decimal.from_float;alpha=d(cof[3]);extent=d(cof[1])-d(cof[0]);ksat=d(cof[2]);scale=max(Decimal(1),abs(extent),abs(alpha*extent),abs(ksat),abs(alpha*ksat));bound=(d(sys.float_info.max)/scale).ln();maximum=(bound/alpha-d(previous))/(-d(direction));assert d(factor)<=maximum<d(2*factor);assert alpha*Decimal.from_float(actual_head)<=bound
   results.append(dict(case=case,actual_original_fixture_sha256=SHA(fixture),actual_original_alpha=cof[3],halvings=halvings,factor=factor,actual_numerical_trial_head=actual_head,independent_maximum_representable_factor=str(maximum),independent_exponential_range_bound=str(bound),all_original_constitutive_inputs_unchanged=True,finite_literal_state_and_unit_corruption_controls=True,numerical_bracket_unit_controls_only_not_scientific_forcing=True,seconds=elapsed))
 q=dict(status='ACTUAL_ORIGINAL_SDK_RETENTION_PLATEAU_AND_FINITE_COMPONENT_PASS_NOT_HOST_QUALIFICATION',actual_source=head,actual_compiler_sha256=SHA(compiler.read_bytes()),compiler_version=subprocess.check_output([str(compiler),'--version']).decode().splitlines()[0],optimization=a.optimization,actual_production_source_sha256=SHA(Path(production.__file__).read_bytes()),actual_generated_source_sha256=SHA(module.read_bytes()),actual_driver_sha256=SHA(driver.read_bytes()),actual_executable_sha256=SHA(exe.read_bytes()),actual_original_raw_sha256=RAW_SHA,compile_command=command,compile_seconds=compile_seconds,compiler_invocations=1,Fortran_translation_units=2,link_invocations=1,model_executions=0,physical_model_days=0,original_SDK_objects={str(p.relative_to(a.provider)):SHA(p.read_bytes()) for p in objects},actual_provider_PREPARED_sha256=SHA((a.provider/'PREPARED.json').read_bytes()),contexts=results,canonical_admission=False,whole_host_qualified=False)
 (a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8',newline='\n');print(q['status'],a.optimization,compile_seconds,flush=True)
if __name__=='__main__':main()
