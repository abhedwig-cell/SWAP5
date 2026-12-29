"""Fresh non-dyadic prefixes using exact retained121/120 object products."""
import argparse,json,os,shutil,subprocess,time
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H,RetainedArchive
from tests.nomacro_science121.cold_fixtures import fixtures
from tests.nomacro_science121.inspect_state import read_profile
R=Path(__file__).resolve().parents[2]

def run(work,raw,opt,native_owner=False):
 assert not git('status','--porcelain');actor=git('rev-parse','HEAD').decode().strip()
 cache=work/'science121-clock-core-cache-v1';prepared=json.loads((cache/'PREPARED121.json').read_bytes())
 owner=work/('science121-forward-'+opt+'-v1');build=work/('science121-state-'+opt+'-v1');assert build.is_dir() and not list(build.iterdir())
 root=raw/opt;root.mkdir(parents=True);compiler=Path(shutil.which('gfortran')).resolve();assert H(compiler.read_bytes())==prepared['compiler']['sha256']
 if native_owner:
  record=work/'science121-forward-clock-raw-v1'/opt/'EXECUTION121.json';report=json.loads(record.read_bytes());assert report['actual_source']==actor and report['compiler']==prepared['compiler'];pin=dict(role='Actual same-host optional121 owners in this original job',execution=str(record),sha256=H(record.read_bytes()))
 else:
  pin=json.loads((R/'integration/nomacro-science121/CURRENT_CUSTODY_V1.json').read_bytes())['forward_clock121'];archive=RetainedArchive(pin);report=json.loads(archive.read('raw/'+opt+'/EXECUTION121.json'))
 for name in ['mod_soil_tissue_clock121','mod_joint_soil_tissue_state121']:
  assert git('show',actor+':src/process/'+name+'.f90')==git('show',report['actual_source']+':src/process/'+name+'.f90')
  for ext in ['.o','.mod']:
   body=(owner/(name+ext)).read_bytes()
   if native_owner:assert H(body)==report['actual_owner_product_sha256'][name+ext]
   else:assert body==archive.read('products/'+opt+'/'+name+ext)
 for name,row in prepared['materialized'].items():assert H((cache/name).read_bytes())==row['sha256']
 for path in prepared['unchanged_component_paths']:assert git('show',actor+':'+path)==git('show',prepared['unchanged_component_source']+':'+path)
 flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-march=x86-64','-mtune=generic']
 q=dict(status='BEFORE_ACTUAL121_NON_DYADIC_PREFIXES',actual_source=actor,opt=opt,compiler=prepared['compiler'],flags=flags,actual_owner_custody=pin,events=[],old_physics_compiles=0,new_joint_owner_compiles=0,neutral_state_caller_compiles=0,links=0,actual_state_caller_processes=0,original_periods_reexecuted=0,actual_original_application_models=0)
 def save():(root/'EXECUTION121.json').write_text(json.dumps(q,indent=2)+'\n')
 def invoke(args,cwd,label,stem,timeout=30):
  e=dict(argv=list(map(str,args)),cwd=str(cwd),label=label,status='BEFORE_PROCESS');q['events'].append(e);save();start=time.monotonic()
  with subprocess.Popen(e['argv'],cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.PIPE) as p:
   e.update(pid=p.pid,status='STARTED');save()
   try:out,err=p.communicate(timeout=timeout)
   except subprocess.TimeoutExpired:p.kill();out,err=p.communicate();e['timed_out']=True
   e.update(status='TERMINAL',returncode=p.returncode,wall_seconds=time.monotonic()-start,stdout_sha256=H(out),stderr_sha256=H(err))
   for stream,b in [('stdout',out),('stderr',err)]:
    path=cwd/(stem+'.'+stream);path.write_bytes(b);e[stream+'_path']=str(path)
   save()
  assert not e.get('timed_out') and e['returncode']==0,(label,e['returncode'],out[-2000:].decode(errors='replace'),err[-2000:].decode(errors='replace'))
 paths=['tests/nomacro_energy20/fixture.f90','tests/nomacro_science121/state_driver.f90','tests/nomacro_science120/fixture_identity.inc','tests/nomacro_science120/emit119.inc','tests/nomacro_science119/capture119.inc','tests/nomacro_science121/run_state.py','tests/nomacro_science121/inspect_state.py','tests/nomacro_science121/cold_fixtures.py','integration/nomacro-science121/NONDYADIC_PREFIX_SOURCE_INVERSE_V1.json']
 q['source_sha256']={p:H(git('show',actor+':'+p)) for p in paths}
 caller=build/'caller121.f90';caller.write_bytes(git('show',actor+':'+paths[0])+b'\n'+git('show',actor+':'+paths[1]))
 q['neutral_state_caller_compiles']+=1;invoke([compiler,*flags,'-I',owner,'-I',cache/opt,'-I',build,'-I',R/'tests/nomacro_science120','-J',build,'-c',caller,'-o',build/'caller121.o'],build,'state-caller-compile','compile',45)
 objects=[*sorted((cache/opt).glob('*.o')),owner/'mod_soil_tissue_clock121.o',owner/'mod_joint_soil_tissue_state121.o',build/'caller121.o'];assert len(objects)==14
 exe=build/('state121.exe' if os.name=='nt' else 'state121');q['actual_link_input_sha256']={str(p):H(p.read_bytes()) for p in objects};q['links']+=1;invoke([compiler,*flags,*objects,'-o',exe],build,'state-link','link')
 q['binary_sha256']=H(exe.read_bytes())
 def process(name,args):
  folder=root/name;folder.mkdir(parents=True);q['actual_state_caller_processes']+=1;invoke([exe,*args],folder,name,'run')
 process('warm',['warm']);origin=(root/'warm/STATE_4.bin').read_bytes();sha=H(origin);q['actual_accepted_prefix4_sha256']=sha
 process('cold',['cold',str(root/'warm/STATE_4.bin'),sha]);process('omitted',['omitted',str(root/'warm/STATE_4.bin'),sha])
 decoder=root/'decode';decoder.mkdir();cases=fixtures(origin,decoder);(root/'COLD_FIXTURES121.json').write_text(json.dumps(cases,indent=2)+'\n')
 for row in cases:
  folder=decoder/row['name'];path=folder/'INPUT.bin';before=H(path.read_bytes());q['actual_state_caller_processes']+=1;invoke([exe,'decode',path,row['trusted_sha256']],folder,'decode/'+row['name'],'run');assert H(path.read_bytes())==before==row['sha256']
 assert len(cases)==28 and q['actual_state_caller_processes']==31 and H(exe.read_bytes())==q['binary_sha256']
 independent=read_profile(lambda n:(raw/n).read_bytes(),opt);(root/'INDEPENDENT121.json').write_text(json.dumps(independent,indent=2)+'\n')
 q.update(status=independent['status'],whole_SWAP_energy_qualified=False,joint_original_application_native_publication_qualified=False,canonical_admitted=False,excluded_pair_actual_selections=0);save()
 print(json.dumps(dict(status=q['status'],opt=opt,thermal_prefixes=independent['thermal_prefixes'],directed_cold_refusals=independent['directed_cold_refusals'],whole_SWAP_energy_qualified=False)))
 return q

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--raw',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.work,a.raw,a.opt)
