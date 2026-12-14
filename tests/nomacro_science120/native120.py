"""Fresh host gates; original old native objects are reused byte for byte."""
import argparse,io,json,os,traceback,zipfile
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H,RetainedArchive
from tests.nomacro_science119.native119 import prepare_native as prepare119
from tests.nomacro_science120.run_hash import run as hash_gate
from tests.nomacro_science120.run_state import run as state_gate
from tests.nomacro_science120.inspect import inspect
R=Path(__file__).resolve().parents[2]

def scope():
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');s=json.loads((R/'tests/nomacro_science120/SELECT_NATIVE120.json').read_bytes())
 if os.environ.get('GITHUB_ACTIONS')=='true':git('fetch','--no-tags','--filter=blob:none','origin',*s['fetch_refs'])
 assert [r.split()[1] for r in git('cat-file','commit',actor).decode().splitlines() if r.startswith('parent ')]==[s['qualified_parent']]
 assert git('diff','--name-only',s['qualified_parent'],actor).decode().splitlines()==['tests/nomacro_science120/SELECT_NATIVE120.json']
 def tree(ref):return {p:v for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}
 old,now=tree(s['baseline']),tree(actor);assert all(now.get(p)==v for p,v in old.items())
 changed=git('diff','--name-only',s['baseline'],actor).decode().splitlines();assert all(p.startswith(('tests/nomacro_science120/','integration/nomacro-science120/')) or p in ['src/process/mod_joint_soil_tissue_state120.f90','.github/workflows/nomacro-science120.yml'] for p in changed)
 for p,sha in s['source_sha256'].items():assert H(git('show',actor+':'+p))==sha and (R/p).read_bytes().replace(b'\r\n',b'\n')==git('show',actor+':'+p).replace(b'\r\n',b'\n')
 ar=RetainedArchive(s['local_state120']);assert ar.manifest['thermal_prefixes']==24 and ar.manifest['directed_cold_refusals']==48
 return actor,s

def prepare(cache):
 q=prepare119(cache);pins=json.loads((R/'integration/nomacro-science119/CURRENT_CUSTODY_V1.json').read_bytes());pin=pins['native119'];a=RetainedArchive(pin);custody=a.manifest['independent_native_read']['original_custody'];rows=[r for r in custody['original_HTTPs'] if ('windows' in r['name'])==(os.name=='nt')];assert len(rows)==1;row=rows[0];logical='original-http/'+str(row['artifact'])+'.zip';body=a.read(logical);assert H(body)==row['sha256'];z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
 previous=json.loads(z.read('NATIVE119.json'));assert previous['host']==q['host'] and previous['reused_input_binding']['compiler']==q['compiler'];assert git('show',previous['actual_source']+':src/process/mod_soil_tissue_energy119.f90')==git('show','HEAD:src/process/mod_soil_tissue_energy119.f90')
 for opt in ['O0','O2']:
  report=json.loads(z.read('work/science119-coupled-'+opt+'-v1/EXECUTION119.json'));assert report['compiler']==q['compiler'] and report['actual_source']==previous['actual_source']
  for ext in ['.o','.mod']:
   n='mod_soil_tissue_energy119'+ext;member='work/science119-coupled-'+opt+'-v1/'+n;b=z.read(member);(cache/opt/n).write_bytes(b);q['materialized'][opt+'/'+n]=dict(pin=pin,archive_logical=logical,member=member,bytes=len(b),sha256=H(b),origin=dict(actual_source=previous['actual_source'],generation_event=report['events'][0],compiler_sha256=q['compiler']['sha256']))
 assert len(q['materialized'])==40;q['status']='EXACT_ORIGINAL_NATIVE112_117_118_119_PRODUCTS_RECOVERED_NO_OLD_PHYSICS_COMPILE';(cache/'PREPARED120.json').write_text(json.dumps(q,indent=2)+'\n');return q

def main(out,preflight=False):
 assert out.is_dir() and not list(out.iterdir());actor,s=scope();q=dict(status='NATIVE120_SOURCE_PREFLIGHT_PASS_NO_MODEL_OR_COMPILER',actual_source=actor,baseline=s['baseline'],local_state120=s['local_state120'],old_physics_compiles=0,old_original_periods_reexecuted=0,whole_SWAP_energy_qualified=False,joint_original_application_native_publication_qualified=False,excluded_pair_actual_selections=0)
 def save():(out/'NATIVE120.json').write_text(json.dumps(q,indent=2,allow_nan=False)+'\n')
 save()
 if preflight:print(q['status']);return q
 try:
  work=out/'work';work.mkdir();cache=work/'science120-retained-coupled-inputs-v2';cache.mkdir();q['reused_input_binding']=prepare(cache);save();raw=out/'raw';raw.mkdir();q['hash_reports']={};q['state_reports']={}
  for opt in ['O0','O2']:
   owner=work/('science120-hash-'+opt+'-v2');owner.mkdir();q['hash_reports'][opt]=hash_gate(owner,cache,opt);save();(work/('science120-state-'+opt+'-v1')).mkdir();q['state_reports'][opt]=state_gate(work,raw,opt,native_hash=True);save()
  q['independent_read']=inspect(raw,raw/'INDEPENDENT120.json');assert scope()[0]==actor
  q.update(status='NATIVE120_ACTUAL_HASH_JOINT_STATE_EXACT_COLD_ATOMIC_REFUSAL_AND_FULL_PREFIX_ENERGY_PASS',host=q['reused_input_binding']['host'],thermal_prefixes=24,directed_cold_refusals=48,directed_cold_accepted=8,new_joint_owner_compiles=2,neutral_caller_compiles=4,links=4,actual_hash_processes=2,actual_state_processes=62);save();print(q['status']);return q
 except BaseException:q.update(status='NATIVE120_ORIGINAL_FAILURE_PRESERVED_NOT_QUALIFIED',exception=traceback.format_exc());save();raise
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--preflight-only',action='store_true');a=p.parse_args();a.output.mkdir(exist_ok=True);main(a.output.resolve(),a.preflight_only)
