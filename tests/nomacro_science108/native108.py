"""Only affected paired public full/cold and34-node private/energy composition."""
import argparse,json,os,pathlib,subprocess,sys,traceback
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git,blobs
from tests.nomacro_science102.build_public import build as provider_build
from tests.nomacro_science108.inputs import prepare
from tests.nomacro_science108.build import build
from tests.nomacro_science108.application import main as application
from tests.nomacro_science108.rollback import main as rollback
from tests.nomacro_science108.witness import main as witness
from tests.nomacro_science108.inspect import binding,public,rollback as read_rollback,witness as read_witness

def scope():
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');s=json.loads((R/'tests/nomacro_science108/SELECT_NATIVE108.json').read_bytes());base=s['baseline']
 if os.environ.get('GITHUB_ACTIONS')=='true':git('fetch','--no-tags','--filter=blob:none','origin',base,s['qualified_parent'],s['local108']['data'],'a30a638b49c09b4b0f4c42a3719aac2854bde57a','690e5b9c10a2b9052207613c50ca2f4ae9d5385e','4881f3a5eb56626963c5e108d02fd968b4c7e4df','bea0a3188afb3197395a4c1ea59acb6819438c25','11b518d640a645bab8b7168b0cd195c750f7bca5')
 assert git('show','-s','--format=%P',actor).decode().split()==[s['qualified_parent']] and git('diff','--name-only',s['qualified_parent'],actor).decode().splitlines()==['tests/nomacro_science108/SELECT_NATIVE108.json']
 changed=git('diff','--name-only',base,actor).decode().splitlines();assert all(p.startswith(('app/soil_energy108/','tests/nomacro_science108/','integration/nomacro-science108/')) or p in ['.github/workflows/nomacro-science108.yml','.github/workflows/fci-canonical.yml'] for p in changed)
 old=git('show',base+':.github/workflows/fci-canonical.yml');now=git('show',actor+':.github/workflows/fci-canonical.yml')
 for chunk in [b'            !/integration/**/*.tar.xz*\n',b'            !/integration/**/*.tar.xz\n            !/integration/**/*.tar.xz.part*\n']:assert now.count(chunk)==1;now=now.replace(chunk,b'',1)
 assert now==old,'Changed more than the two explicit source-checkout exclusion additions'
 for p in ['src','reference','app/hybrid_water']:assert git('rev-parse',actor+':'+p)==git('rev-parse',base+':'+p)
 values=blobs(actor,tuple(s['source_sha256']))
 for p,sha in s['source_sha256'].items():assert H(values[p])==sha and (R/p).read_bytes().replace(b'\r\n',b'\n')==values[p].replace(b'\r\n',b'\n'),p
 return actor,s

def main(out,preflight=False):
 assert out.is_dir() and not any(out.iterdir());actor,s=scope();report=dict(status='NATIVE108_SOURCE_PREFLIGHT_PASS_NO_COMPILERS_OR_MODELS',actual_source=actor,baseline=s['baseline'],local_qualified_custody=s['local108'],contexts={},whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',universal_private_water_crop_rollback_qualified=False,excluded_pair_actual_selections=0)
 def save():(out/'NATIVE108.json').write_text(json.dumps(report,indent=2)+'\n')
 save()
 if preflight:print(report['status']);return
 try:
  inputs=out/'inputs';report['actual_original_inputs']=prepare(inputs,s['local108']);case=inputs/'case';forcing=inputs/'energy24.dat';provider=out/'provider-build';provider.mkdir();provider_build('provider',provider,'O2',None,None);save()
  for opt in ['O0','O2']:
   root=out/opt;root.mkdir();bundle=root/'build';bundle.mkdir();build(provider/'provider',bundle,opt,case,forcing);observed=root/'public';observed.mkdir();application(bundle,case,forcing,observed);shape=root/'rollback';shape.mkdir();rollback(bundle,provider/'provider',shape);gap=root/'witness';gap.mkdir();witness(bundle,provider/'provider',shape,gap)
   read=lambda n:(root/n).read_bytes();fresh=dict(binding=binding(read,'build',lambda n:(case/n).read_bytes()),public=public(read,'public'),rollback=read_rollback(read,'rollback'),witness=read_witness(read,'witness','rollback'));(root/'FRESH_NATIVE108.json').write_text(json.dumps(fresh,indent=2)+'\n');report['contexts'][opt]=fresh;save()
  assert scope()[0]==actor;report.update(status='NATIVE108_CURRENT_HOST_O0_O2_PUBLIC_FULL_COLD_ENERGY_LITERAL_PRESERVATION_AND_N34_PRIVATE_GAP_RESTORE_PASS',actual_public_model_child_processes=16,actual_thermal_shape_driver_processes=24,unchanged_completed_original_periods_reexecuted=0);save();print(report['status'])
 except BaseException as e:report.update(status='NATIVE108_ORIGINAL_FAILURE_PRESERVED_NOT_QUALIFIED',exception=type(e).__name__,reason=str(e));(out/'ORIGINAL_EXCEPTION108.txt').write_text(traceback.format_exc());save();raise

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--preflight-only',action='store_true');a=p.parse_args();a.output.mkdir(exist_ok=True);main(a.output.resolve(),a.preflight_only)
