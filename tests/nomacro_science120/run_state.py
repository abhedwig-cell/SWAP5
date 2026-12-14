"""Compile only the state caller; reuse the exact verified120 and old physics."""
import argparse,json,os,shutil,subprocess,time
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H,RetainedArchive
from tests.nomacro_science120.cold_fixtures import fixtures
R=Path(__file__).resolve().parents[2]
def run(work,raw,opt,native_hash=False):
 assert not git('status','--porcelain');actor=git('rev-parse','HEAD').decode().strip();cache=work/'science120-retained-coupled-inputs-v2';prepared=json.loads((cache/'PREPARED120.json').read_bytes());build=work/('science120-state-'+opt+'-v1');assert build.is_dir() and not list(build.iterdir());root=raw/opt;root.mkdir();compiler=Path(shutil.which('gfortran')).resolve();assert H(compiler.read_bytes())==prepared['compiler']['sha256']
 owner=work/('science120-hash-'+opt+'-v2');source='src/process/mod_joint_soil_tissue_state120.f90'
 if native_hash:
  generation=json.loads((owner/'EXECUTION_HASH120.json').read_bytes());pin=dict(role='Actual same-host new120 hash gate in this original job',execution=str(owner/'EXECUTION_HASH120.json'),sha256=H((owner/'EXECUTION_HASH120.json').read_bytes()))
  assert generation['actual_source']==actor and generation['matched_vectors']==37 and generation['compiler']==prepared['compiler']
  for n,key in [('mod_joint_soil_tissue_state120.o','actual_owner_object_sha256'),('mod_joint_soil_tissue_state120.mod','actual_owner_module_sha256')]:assert H((owner/n).read_bytes())==generation[key]
 else:
  pin=json.loads((R/'integration/nomacro-science120/CURRENT_CUSTODY_V1.json').read_bytes())['local_hash120'];ar=RetainedArchive(pin);generation=ar.manifest['reports'][opt]
  for n in ['mod_joint_soil_tissue_state120.o','mod_joint_soil_tissue_state120.mod']:assert (owner/n).read_bytes()==ar.read('products/'+opt+'/'+n)
 assert git('show',actor+':'+source)==git('show',generation['actual_source']+':'+source)
 for n,row in prepared['materialized'].items():assert H((cache/n).read_bytes())==row['sha256']
 flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-march=x86-64','-mtune=generic'];q=dict(status='BEFORE_ACTUAL120_JOINT_STATE_CALLER_GATE',actual_source=actor,opt=opt,compiler=prepared['compiler'],flags=flags,actual_owner_generation_source=generation['actual_source'],actual_owner_generation_event=generation['events'][0],actual_owner_custody=pin,events=[],old_physics_compiles=0,new_joint_owner_compiles=0,neutral_state_caller_compiles=0,links=0,actual_state_caller_processes=0,original_periods_reexecuted=0)
 def save():(raw/('EXECUTION_'+opt+'120.json')).write_text(json.dumps(q,indent=2)+'\n')
 def invoke(args,cwd,label,timeout):
  e=dict(argv=list(map(str,args)),cwd=str(cwd),label=label,status='BEFORE_PROCESS');q['events'].append(e);save();start=time.monotonic()
  with subprocess.Popen(e['argv'],cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.PIPE) as p:
   e.update(pid=p.pid,status='STARTED');save()
   try:out,err=p.communicate(timeout=timeout)
   except subprocess.TimeoutExpired:p.kill();out,err=p.communicate();e['timed_out']=True
   e.update(status='TERMINAL',returncode=p.returncode,wall_seconds=time.monotonic()-start,stdout_sha256=H(out),stderr_sha256=H(err));stem='run' if cwd!=build else label;(cwd/(stem+'.stdout')).write_bytes(out);(cwd/(stem+'.stderr')).write_bytes(err);save()
  assert not e.get('timed_out') and e['returncode']==0,(label,e['returncode'],out[-3000:].decode(errors='replace'),err.decode(errors='replace'));return out
 paths=[source,'tests/nomacro_science120/state_driver.f90','tests/nomacro_science120/fixture_identity.inc','tests/nomacro_science120/emit119.inc','tests/nomacro_science120/STATE_FIXTURE120_V1.json','tests/nomacro_science119/capture119.inc','tests/nomacro_energy20/fixture.f90'];q['source_sha256']={p:H(git('show',actor+':'+p)) for p in paths}
 caller=git('show',actor+':tests/nomacro_energy20/fixture.f90')+b'\n'+git('show',actor+':tests/nomacro_science120/state_driver.f90');(build/'caller120.f90').write_bytes(caller)
 inc=['-I',str(owner),'-I',str(cache/opt),'-I',str(build),'-I',str(R/'tests/nomacro_science120'),'-J',str(build)];q['neutral_state_caller_compiles']+=1;invoke([compiler,*flags,*inc,'-c',build/'caller120.f90','-o',build/'caller120.o'],build,'state-caller-compile',40)
 objects=[*sorted((cache/opt).glob('*.o')),owner/'mod_joint_soil_tissue_state120.o',build/'caller120.o'];assert len(objects)==12;exe=build/('state120.exe' if os.name=='nt' else 'state120');q['links']+=1;q['actual_link_input_sha256']={str(p):H(p.read_bytes()) for p in objects};invoke([compiler,*flags,*objects,'-o',exe],build,'state-link',30)
 q['preexecution_binary_sha256']=H(exe.read_bytes())
 def process(name,args):
  d=root/name;d.mkdir(parents=True);q['actual_state_caller_processes']+=1;return invoke([exe,*args],d,name,20)
 process('warm',['warm']);origin=(root/'warm/STATE_4.bin').read_bytes();sha=H(origin);q['actual_accepted_prefix4_sha256']=sha
 process('cold',['cold',str(root/'warm/STATE_4.bin'),sha]);process('omitted',['omitted',str(root/'warm/STATE_4.bin'),sha])
 decoder=root/'decode';decoder.mkdir();cases=fixtures(origin,decoder);(root/'COLD_FIXTURES120.json').write_text(json.dumps(cases,indent=2)+'\n')
 for row in cases:
  d=decoder/row['name'];p=d/'INPUT.bin';before=H(p.read_bytes());q['actual_state_caller_processes']+=1;invoke([exe,'decode',p,row['trusted_sha256']],d,'decode/'+row['name'],20);assert H(p.read_bytes())==before==row['sha256']
 assert len(cases)==28 and q['actual_state_caller_processes']==31 and H(exe.read_bytes())==q['preexecution_binary_sha256'];assert H((root/'warm/STATE_4.bin').read_bytes())==sha
 q.update(status='ACTUAL120_WARM_COLD_OMITTED_LIVE_RESTORE_AND28_DIRECTED_CODEC_CALLERS_RETURNED_INDEPENDENT_READ_PENDING',actual_directed_cold_inputs=28,new_joint_physical_or_cold_qualified=False,whole_SWAP_energy_qualified=False,joint_original_application_native_publication_qualified=False,canonical_admitted=False,excluded_pair_actual_selections=0);save();print(json.dumps({k:v for k,v in q.items() if k not in ['events','source_sha256','actual_link_input_sha256','actual_owner_generation_event']}));return q
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--raw',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.work,a.raw,a.opt)
