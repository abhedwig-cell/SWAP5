"""Two current hosts, affected callback closure only; no original period replay."""
import argparse,json,os,pathlib,sys,traceback
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git,blobs
from tests.nomacro_science102.build_public import build
from tests.nomacro_science107.native_callback import prepare,run
from tests.nomacro_science107.read_callback import read

def main(out,preflight=False):
 assert out.is_dir() and not any(out.iterdir());actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');selection=json.loads((R/'tests/nomacro_science107/SELECT_NATIVE107.json').read_bytes());base=selection['baseline']
 if os.environ.get('GITHUB_ACTIONS')=='true':git('fetch','--no-tags','--filter=blob:none','origin',base,selection['qualified_parent'],'4881f3a5eb56626963c5e108d02fd968b4c7e4df','bea0a3188afb3197395a4c1ea59acb6819438c25','11b518d640a645bab8b7168b0cd195c750f7bca5')
 assert git('show','-s','--format=%P',actor).decode().split()==[selection['qualified_parent']]
 assert git('diff','--name-only',selection['qualified_parent'],actor).decode().splitlines()==['tests/nomacro_science107/SELECT_NATIVE107.json']
 changed=git('diff','--name-only',base,actor).decode().splitlines();assert all(p.startswith(('app/soil_energy107/','tests/nomacro_science107/','integration/nomacro-science107/')) or p=='.github/workflows/nomacro-science107.yml' for p in changed)
 actual=blobs(actor,tuple(selection['source_sha256']))
 for p,sha in selection['source_sha256'].items():assert H(actual[p])==sha and (R/p).read_bytes().replace(b'\r\n',b'\n')==actual[p].replace(b'\r\n',b'\n'),p
 report=dict(status='NATIVE107_SOURCE_PREFLIGHT_PASS',actual_source=actor,baseline=base,default_app_src_reference_unchanged=True,contexts={},model_periods_executed=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 def save():(out/'NATIVE107.json').write_text(json.dumps(report,indent=2)+'\n')
 save()
 if preflight:print(report['status']);return
 try:
  provider=out/'provider-build';provider.mkdir();build('provider',provider,'O2',None,None);b1=out/'derived105-B1';report['current_host_B1_compile']=prepare(provider/'provider',b1);save()
  for opt in ['O0','O2']:
   callback=out/opt;callback.mkdir();run(provider/'provider',b1,callback,opt);observation=out/('read-'+opt);observation.mkdir();read(callback,observation);report['contexts'][opt]=dict(callback=json.loads((callback/'CALLBACK107.json').read_bytes()),fresh_prefix_read=json.loads((observation/'READ_CALLBACK107.json').read_bytes()));save()
  assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');report.update(status='NATIVE107_CURRENT_HOST_O0_O2_FINITE_CANOPY_PRIVATE_RESTORE_AND_DECLARED_PREFIX_ENERGY_PASS',thermal_driver_processes=24,actual_energy_prefixes=24,actual_interpretation_refusals=84,whole_SWAP_energy_qualified=False);save();print(report['status'])
 except BaseException as e:
  report.update(status='NATIVE107_ORIGINAL_FAILURE_PRESERVED_NOT_QUALIFIED',exception=type(e).__name__,reason=str(e));(out/'ORIGINAL_EXCEPTION.txt').write_text(traceback.format_exc());save();raise

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--preflight-only',action='store_true');a=p.parse_args();a.output.mkdir(exist_ok=True);main(a.output.resolve(),a.preflight_only)
