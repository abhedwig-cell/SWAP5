"""Literal incumbent-owner preservation for the opt-in composition seam."""
import json,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='63ca89974a4b2d0552c462d410a18ea977a0eaed'
def guard():
 env=dict(os.environ)
 if env.get('GITHUB_ACTIONS')=='true':env.pop('GIT_NO_LAZY_FETCH',None)
 else:env['GIT_NO_LAZY_FETCH']='1'
 def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT,env=env)
 def old(name):return git('cat-file','blob',BASE+':'+name).decode().replace('\r\n','\n')
 path='src/adapter/mod_fmr_macropore_public_input08.f90';prior=old(path);current=(ROOT/path).read_text()
 start=prior.index('  n=size(m%z);allocate(c%tiles(1))');stop=prior.index('\n end subroutine',start);tail=prior[start:stop]
 assert tail in current,'Incumbent configuration arithmetic changed'
 prefix=prior[:start].replace('public::prepare_public_macro_application08','public::prepare_public_macro_application08,compose_mapped_macro_application08')
 assert current.startswith(prefix+'  call compose_mapped_macro_application08(m,f,v,expected_id,configuration,status)\n end subroutine')
 changed=git('diff','--name-only',BASE,'HEAD','--','src').decode().splitlines();assert changed==[path],changed
 path='tools/solute/run_water.py';line="if __name__ == '__main__' and '--macro-v5-crop-project' in sys.argv:\n    from macro_crop09 import main as macro_crop09_main\n    raise SystemExit(macro_crop09_main(sys.argv[1:]))\n"
 current=(ROOT/path).read_text();assert line in current;assert current.replace(line,'',1)==old(path)
 return dict(baseline=BASE,original_configuration_assignments_literal=True,all_other_src_blobs_literal=True,default_dispatch_inverse_literal=True,physics_changes=False,budget_changes=False)
if __name__=='__main__':print(json.dumps(guard(),indent=2))
