"""Affected Windows/Ubuntu gates; reuse actual original native physics products.

Old prepare functions only decode retained inputs. No sealed owner is executed.
"""
import argparse,io,json,os,shutil,traceback,zipfile
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H,RetainedArchive
from tests.nomacro_science120.native120 import prepare as prepare120
from tests.nomacro_science116.native116 import prepare as prepare_application116
from tests.nomacro_science121.forward_gate import run as clock_gate
from tests.nomacro_science121.run_state import run as state_gate
from tests.nomacro_science121.build_internal import build as build_internal
from tests.nomacro_science121.run_internal import run as internal_gate
from tests.nomacro_science121.inspect_internal import inspect as inspect_internal
R=Path(__file__).resolve().parents[2]
BASE='7b1e7a91eb5403dc27e51e2e2b5a45f5421e9870'

def scope():
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');s=json.loads((R/'tests/nomacro_science121/SELECT_NATIVE121.json').read_bytes())
 if os.environ.get('GITHUB_ACTIONS')=='true':git('fetch','--no-tags','--filter=blob:none','origin',*s['fetch_refs'])
 assert s['baseline']==BASE and git('show','-s','--format=%P',actor).decode().split()==[s['qualified_parent']]
 assert git('diff','--name-only',s['qualified_parent'],actor).decode().splitlines()==['tests/nomacro_science121/SELECT_NATIVE121.json']
 def tree(ref):return {p:v for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}
 old,now=tree(BASE),tree(actor);assert all(now.get(p)==v for p,v in old.items())
 allowed=['tests/nomacro_science121/','integration/nomacro-science121/'];extra=['src/process/mod_soil_tissue_clock121.f90','src/process/mod_joint_soil_tissue_state121.f90','.github/workflows/nomacro-science121.yml']
 assert all(p.startswith(tuple(allowed)) or p in extra for p in git('diff','--name-only',BASE,actor).decode().splitlines())
 for path,sha in s['source_sha256'].items():assert H(git('show',actor+':'+path))==sha and (R/path).read_bytes().replace(b'\r\n',b'\n')==git('show',actor+':'+path).replace(b'\r\n',b'\n')
 return actor,s

def prepare_core(cache):
 q=prepare120(cache)
 final=json.loads((R/'integration/nomacro-science121/CURRENT_CUSTODY_V1.json').read_bytes())['previous_actual120_recovery'];body=git('show',final['data']+':'+final['path']);assert len(body)==final['bytes'] and H(body)==final['sha256'];pin=json.loads(body)['pins']['native120'];a=RetainedArchive(pin)
 custody=a.manifest['independent_native_read']['original_custody'];rows=[r for r in custody['original_HTTPs'] if ('windows' in r['name'])==(os.name=='nt')];assert len(rows)==1;row=rows[0];logical='original-http/'+str(row['artifact'])+'.zip';body=a.read(logical);assert H(body)==row['sha256'];z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
 previous=json.loads(z.read('NATIVE120.json'));assert previous['reused_input_binding']['compiler']==q['compiler']
 for opt in ['O0','O2']:
  report=json.loads(z.read('work/science120-hash-'+opt+'-v2/EXECUTION_HASH120.json'));assert report['compiler']==q['compiler'] and report['actual_source']==previous['actual_source']
  path='src/process/mod_joint_soil_tissue_state120.f90';assert git('show',report['actual_source']+':'+path)==git('show','HEAD:'+path)
  for ext in ['.o','.mod']:
   name='mod_joint_soil_tissue_state120'+ext;member='work/science120-hash-'+opt+'-v2/'+name;body=z.read(member);(cache/opt/name).write_bytes(body);q['materialized'][opt+'/'+name]=dict(pin=pin,archive_logical=logical,member=member,bytes=len(body),sha256=H(body),actual_source=report['actual_source'])
 assert len(q['materialized'])==44
 q['unchanged_component_source']=BASE;q['unchanged_component_paths']=['src/'+('solver/' if Path(n).stem=='mod_reference_linear_solver' else 'process/')+Path(n).stem+'.f90' for n in q['materialized'] if n.startswith('O0/') and n.endswith('.o')]
 for path in q['unchanged_component_paths']:assert git('show',BASE+':'+path)==git('show','HEAD:'+path)
 q['status']='EXACT_ORIGINAL_NATIVE112_117_118_119_120_PRODUCTS_REUSED_NO_OLD_PHYSICS_COMPILE';(cache/'PREPARED121.json').write_text(json.dumps(q,indent=2)+'\n');return q

def prepare_application(work,host):
 z,q=prepare_application116(work,host)
 old=work/'science116-retained-energy112-cache-v1';cache=work/'science121-retained-energy112-cache-v1';assert old.is_dir() and not cache.exists();old.rename(cache)
 q['preparer_role']='Literal retained-input decoding utility116, not the sealed116 scientific owner';(cache/'MATERIALIZATION116.json').write_text(json.dumps(q,indent=2)+'\n')
 def read(logical):
  assert logical.startswith('local/');return z.read(logical.removeprefix('local/'))
 return q,read

def main(out,preflight=False):
 assert out.is_dir() and not list(out.iterdir());actor,s=scope();host='Windows' if os.name=='nt' else 'Ubuntu'
 q=dict(status='NATIVE121_SOURCE_PREFLIGHT_PASS_NO_COMPILER_OR_MODEL',actual_source=actor,baseline=BASE,host=host,whole_SWAP_energy_qualified=False,joint121_original_application_owner_selected=False,all_legacy_private_heap_qualified=False,old_physics_compiles=0,original_full_periods_reexecuted=0,excluded_pair_actual_selections=0)
 def save():(out/'NATIVE121.json').write_text(json.dumps(q,indent=2)+'\n')
 save()
 if preflight:print(q['status']);return q
 try:
  work=out/'work';work.mkdir();cache=work/'science121-clock-core-cache-v1';cache.mkdir();q['reused_core']=prepare_core(cache);save()
  clock=work/'science121-forward-clock-raw-v1';state=work/'science121-nondyadic-state-raw-v1';q['clock_reports']={};q['state_reports']={}
  for opt in ['O0','O2']:
   (work/('science121-forward-'+opt+'-v1')).mkdir();q['clock_reports'][opt]=clock_gate(work,clock,opt);save()
   (work/('science121-state-'+opt+'-v1')).mkdir();q['state_reports'][opt]=state_gate(work,state,opt,native_owner=True);save()
  q['reused_original_application'],read=prepare_application(work,host);save();raw=work/'science121-internal-application-raw-v1';negative=work/'science121-internal-negative-raw-v1';q['application_reports']={}
  for opt in ['O0','O2']:
   for omitted in [False,True]:
    mode='omitted' if omitted else 'retry';(work/('science121-internal-'+mode+'-'+opt+'-v1')).mkdir();build_internal(work,opt,omitted=omitted,native_prepared=True);q['application_reports'][opt+'-'+mode]=internal_gate(work,negative if omitted else raw,opt,omitted=omitted,original_read=read);save()
  q['independent_application_read']=inspect_internal(work,raw,negative,out/'INDEPENDENT_INTERNAL121.json',original_read=read);assert scope()[0]==actor
  q.update(status='NATIVE121_ACTUAL_FORWARD_CLOCK_WHOLE_STATE_COLD_AND_ORIGINAL_B1_INTERNAL_RETRY_FULL_ENERGY_PASS',component_thermal_prefixes=24,application_thermal_prefixes=q['independent_application_read']['thermal_prefixes'],actual_original_workers=4,accepted_changed_suffix_days=2,new_optional_owner_compiles=4,neutral_component_caller_compiles=4,observer_bridge_compiles=4,links=8);save();print(q['status']);return q
 except BaseException:q.update(status='NATIVE121_ORIGINAL_FAILURE_PRESERVED_NOT_QUALIFIED',exception=traceback.format_exc());save();raise

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--preflight-only',action='store_true');a=p.parse_args();a.output.mkdir(exist_ok=True);main(a.output.resolve(),a.preflight_only)
