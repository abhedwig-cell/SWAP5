"""Existing v5 bootstrap controls against the actual public production objects.

No new process equations: preserve the old fixture/include, add production grid
initialization and assertions on the additive accepted-only output interface.
"""
import argparse,hashlib,json,os,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT/'app/hybrid_water'),str(ROOT/'tests/macro_integration05'),str(ROOT/'tests/macro_core')]
from composition import fixture
H=lambda b:hashlib.sha256(b).hexdigest()
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--label',default='008');p.add_argument('--independent',action='store_true');a=p.parse_args()
build=a.root/f'macro-release06-{a.opt}/accepted-output-controls{a.label}';out=a.root/f'macro-release06-evidence/accepted-output-controls{a.label}-{a.opt}'
build.mkdir();out.mkdir();prior=json.loads((a.root/f'macro-release06-{a.opt}/build006/native-build/BUILD.json').read_text())
body=fixture();include=(ROOT/'tests/macro_core/bootstrap_probe.inc').read_text()
include_path=ROOT/'tests/macro_core/bootstrap_probe.inc'
if a.independent:
 from representative_core import fixture as independent_fixture
 body=independent_fixture(wet_wall=True)
 assert body.count('p%bottom_mode=7')==1
 body=body.replace('p%bottom_mode=7','p%bottom_mode=2',1)
 marker='wet_wall_darcy=.true.)';assert body.count(marker)==1
 body=body.replace(marker,'wet_wall_darcy=.true.,continuous_saturated_head_difference=.true.,consistent_matrix_phase=.true.,hydraulic_potential_wall=.true.)').replace('60900','61100')
 include_path=ROOT/'tests/macro_core/independent_application.inc';include=include_path.read_text()
 marker="      call require(st==0.and.size(outputs)==1,'independent production interval')";assert include.count(marker)==1
 include=include.replace(marker,marker+"\n      call require(allocated(outputs(1)%accepted_water_flux_substeps),'independent accepted-only output available')\n      call audit_component_output(outputs(1),start,finish)")
 include+='''
  subroutine audit_component_output(output,start,finish)
    type(fmr_serialized_column_result_t),intent(in)::output
    real(real64),intent(in)::start,finish
    real(real64)::elapsed,h,md,wd,e,mr,wr
    integer::i
    elapsed=start
    do i=1,size(output%accepted_water_flux_substeps)
      associate(a=>output%accepted_water_flux_substeps(i))
        call require(a%t0==elapsed,'independent actual output chronology');elapsed=a%t1;h=a%t1-a%t0
        md=sum(parameters%dz*a%matrix_area_fraction*(a%water_end-a%water_start))
        wd=sum(a%macropore_water_end-a%macropore_water_start);e=h*sum(a%macropore_matrix_exchange_domain)
        mr=md+h*a%top_flux-h*a%bottom_flux-e-h*sum(a%subsurface_source-a%root_sink-a%drainage_sink)
        wr=wd-h*sum(a%macropore_vertical_face_rate(:,1))+e+h*(sum(a%macropore_vertical_face_rate(:,numnod+1))+sum(a%macropore_external_outflow_rate))
        call require(max(abs(mr),abs(wr))<=1d-10,'independent actual accepted component balances')
        call require(abs(e-h*sum(a%macropore_matrix_exchange))<=1d-12,'independent opposite physical exchange')
      end associate
    enddo
    call require(elapsed==finish,'complete independent component output')
  end subroutine
'''
def change(old,new,count=1):
 global body
 assert body.count(old)==count,(old,body.count(old));body=body.replace(old,new)
change('  implicit none','  use mod_fmr_production_application_bootstrap\n  use mod_fmr_serialized_multiswap_runtime,only:fmr_serialized_column_result_t\n  use solute_column_context,only:initialize_column_context\n  use MOD_grid,only:legacy_z=>z,legacy_distance=>disnod\n  implicit none')
marker="  call require(ok,'macropore policy configured independently')";change(marker,marker+'\n  call '+('independent_application'if a.independent else'bootstrap_case')+'()\n  stop')
change('  call initialize_parameters(parameters)','  call initialize_column_context(dz)\n  legacy_z=z;legacy_distance=disnod\n  call initialize_parameters(parameters)')
include=include.replace("      call app%copy_committed_for_crop(1,actual,st);call require(st==0,'bootstrap rejected owner preserved')","      call require(.not.allocated(outputs(1)%accepted_water_flux_substeps),'failed trial publishes no accepted fluxes')\n      call app%copy_committed_for_crop(1,actual,st);call require(st==0,'bootstrap rejected owner preserved')")
include=include.replace("    call require(abs(outputs(1)%mass%residual)<=1d-9,'bootstrap hard mass')","    call require(allocated(outputs(1)%accepted_water_flux_substeps),'committed macro publishes existing accepted fluxes')\n    call require(abs(outputs(1)%mass%residual)<=1d-9,'bootstrap hard mass')")
include=include.replace("      if(trim(action)=='incumbent')then\n        call require(st==0", "      call require(.not.allocated(outputs(1)%accepted_water_flux_substeps),'macro-off output remains absent')\n      if(trim(action)=='incumbent')then\n        call require(st==0")
change('contains\n','contains\n'+include+'\n');source=build/'accepted_output_controls.f90';source.write_text(body)
compiler=prior['compile'][0]['command']['argv'][0]
# Current providers compiled later in the topological closure must precede
# predecessor module images. A mere lexical directory sort selects stale ABI.
roots=list(dict.fromkeys(Path(x['object']).parent for x in reversed(prior['compile'])))
flags=[x for x in prior['flags']if not x.startswith(('-I','-J'))]+['-I'+str(build),'-J'+str(build)]+['-I'+str(x)for x in roots];env={**os.environ,'PATH':str(Path(compiler).parent)+os.pathsep+os.environ.get('PATH','')}
r=dict(scope='Existing two-cell v5 module/application verification, accepted-output isolation and stricter one-Newton rollback/direct smaller retry; not independent historical field data.',independent_application=a.independent,source_head=__import__('source_identity').source_commit(ROOT),optimization=a.opt,compiler_sha256=prior['compiler_sha256'],generated_source_sha256=H(source.read_bytes()),fixture_source_sha256=H((ROOT/'tests/macro_core/priority04_core_case.f90').read_bytes()),include_sha256=H(include_path.read_bytes()),objects=[],commands=[],complete=False)
def persist():(out/'RESULT.json').write_text(json.dumps(r,indent=2)+'\n')
def command(argv,limit=20):
 start=time.monotonic();q=subprocess.Popen(list(map(str,argv)),cwd=out,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 try:stdout,stderr=q.communicate(timeout=max(0,limit-(time.monotonic()-start)));censored=False
 except subprocess.TimeoutExpired:q.kill();stdout,stderr=q.communicate();censored=True
 c=dict(argv=list(map(str,argv)),returncode=q.returncode,censored=censored,seconds=time.monotonic()-start,limit_seconds=limit,stdout=stdout.decode(errors='replace'),stderr=stderr.decode(errors='replace'));r['commands'].append(c);persist();assert q.returncode==0 and not censored,c
objects=[]
for row in prior['compile']:
 assert H((ROOT/row['source']).read_bytes())==row['source_sha256'],row['source']
 if row['source']=='app/hybrid_water/project_window.f90':continue
 obj=Path(row['object']);assert H(obj.read_bytes())==row['object_sha256'];objects.append(obj);r['objects'].append(row)
obj=build/'main.o';command([compiler,*flags,'-c',source,'-o',obj]);objects.append(obj);exe=build/'controls.exe';rsp=build/'link.rsp';rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"'for x in[*flags,*objects,'-o',exe]));command([compiler,'@'+str(rsp)]);r['executable_sha256']=H(exe.read_bytes())
if a.independent:
 for action in ['hot','cold']:command([exe,'drainage',action,out/action,out/'hot-checkpoint.bin'])
 assert(out/'cold-initial.bin').read_bytes()==(out/'hot-checkpoint.bin').read_bytes()
 assert(out/'cold-final.bin').read_bytes()==(out/'hot-final.bin').read_bytes()
cases=[]if a.independent else[('exchange','incumbent'),('rain','positive'),('rain','allocated'),('rain','reject'),('rain','typed-native')]
for case,action in cases:
 label=case+'-'+action;prefix=out/label;command([exe,case,prefix,action])
 if action=='incumbent':assert Path(str(prefix)+'-bootstrap-physical.bin').read_bytes()==Path(str(prefix)+'-kernel-physical.bin').read_bytes()
 else:assert Path(str(prefix)+'-bootstrap.bin').read_bytes()==Path(str(prefix)+'-kernel.bin').read_bytes()
 if action=='reject':assert Path(str(prefix)+'-before.bin').read_bytes()==Path(str(prefix)+'-after.bin').read_bytes();assert Path(str(prefix)+'-bootstrap.bin').read_bytes()==(out/'rain-positive-bootstrap.bin').read_bytes()
r.update(complete=True,files={x.name:H(x.read_bytes())for x in out.glob('*.bin')});persist();print(json.dumps(dict(complete=True,optimization=a.opt,native_cases=2 if a.independent else 5)))
