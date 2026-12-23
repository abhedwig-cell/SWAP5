"""Actual unchanged-library clock refusal; only the neutral caller is compiled."""
import argparse,json,os,shutil,subprocess,time
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H,RetainedArchive
from tests.nomacro_science112.custody import Archive
R=Path(__file__).resolve().parents[2]

def prepare(cache):
 assert cache.is_dir() and not list(cache.iterdir()) and not git('status','--porcelain');actor=git('rev-parse','HEAD').decode().strip();p=json.loads((R/'integration/nomacro-science121/CURRENT_CUSTODY_V1.json').read_bytes())['previous_actual120_recovery'];b=git('show',p['data']+':'+p['path']);assert len(b)==p['bytes'] and H(b)==p['sha256'];f=json.loads(b);pin=f['pins']['local_hash120'];a=RetainedArchive(pin);binding=a.read('input-binding/PREPARED120.json');old=json.loads(binding);compiler=Path(shutil.which('gfortran')).resolve();assert H(compiler.read_bytes())==old['compiler']['sha256'];archives={};rows={}
 for opt in ['O0','O2']:(cache/opt).mkdir()
 for n,row in old['materialized'].items():
  p=row['pin'];key=(p['data'],p.get('path',p.get('manifest_path')))
  if key not in archives:archives[key]=Archive(p) if 'manifest_path' in p else RetainedArchive(p)
  b=archives[key].read(row['logical']);assert len(b)==row['bytes'] and H(b)==row['sha256'];(cache/n).write_bytes(b);rows[n]=dict(pin=p,logical=row['logical'],bytes=len(b),sha256=H(b),original_binding_pointer='/materialized/'+n)
 for opt in ['O0','O2']:
  source=a.manifest['reports'][opt]['actual_source']
  for ext in ['.o','.mod']:
   n='mod_joint_soil_tissue_state120'+ext;logical='products/'+opt+'/'+n;b=a.read(logical);(cache/opt/n).write_bytes(b);rows[opt+'/'+n]=dict(pin=pin,logical=logical,bytes=len(b),sha256=H(b),actual_source=source)
 paths=['src/'+('solver/' if n=='mod_reference_linear_solver' else 'process/')+n+'.f90' for n in [Path(n).stem for n in rows if n.startswith('O0/') and n.endswith('.o')]]
 for path in paths:assert git('show',source+':'+path)==git('show',actor+':'+path)
 assert len(rows)==44;body=dict(status='EXACT_RETAINED120_CLOCK_COMPONENT_PRODUCTS_PREPARED_NO_PHYSICS_COMPILE',actual_source=actor,compiler=dict(path=str(compiler),sha256=H(compiler.read_bytes())),materialized=rows,original_binding=dict(pin=pin,logical='input-binding/PREPARED120.json',bytes=len(binding),sha256=H(binding)),unchanged_component_source=source,unchanged_component_paths=paths,compiler_executions=0,model_executions=0);(cache/'PREPARED121.json').write_text(json.dumps(body,indent=2)+'\n');print(json.dumps(dict(status=body['status'],files=len(rows))));return body

def run(work,raw,opt):
 assert not git('status','--porcelain');actor=git('rev-parse','HEAD').decode().strip();cache=work/'science121-clock-core-cache-v1';prepared=json.loads((cache/'PREPARED121.json').read_bytes());build=work/('science121-clock-'+opt+'-v1');assert build.is_dir() and not list(build.iterdir());root=raw/opt;root.mkdir();compiler=Path(shutil.which('gfortran')).resolve();assert H(compiler.read_bytes())==prepared['compiler']['sha256']
 for n,row in prepared['materialized'].items():assert H((cache/n).read_bytes())==row['sha256']
 flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-march=x86-64','-mtune=generic'];q=dict(status='BEFORE_ACTUAL_UNCHANGED_LIBRARY_CLOCK_CONTRACT_PROBE',actual_source=actor,opt=opt,compiler=prepared['compiler'],flags=flags,events=[],old_physics_compiles=0,original_periods_reexecuted=0,new_neutral_caller_compiles=0,links=0,actual_clock_caller_processes=0,actual_original_application_models=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def save():(root/'EXECUTION121.json').write_text(json.dumps(q,indent=2)+'\n')
 def invoke(args,label,cwd):
  e=dict(label=label,argv=list(map(str,args)),cwd=str(cwd),status='BEFORE_PROCESS');q['events'].append(e);save();start=time.monotonic()
  with subprocess.Popen(e['argv'],cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.PIPE) as p:
   e.update(pid=p.pid,status='STARTED');save()
   try:out,err=p.communicate(timeout=40)
   except subprocess.TimeoutExpired:p.kill();out,err=p.communicate();e['timed_out']=True
   e.update(status='TERMINAL',returncode=p.returncode,wall_seconds=time.monotonic()-start,stdout_sha256=H(out),stderr_sha256=H(err));(root/(label+'.stdout')).write_bytes(out);(root/(label+'.stderr')).write_bytes(err);save()
  assert not e.get('timed_out') and e['returncode']==0,(label,e['returncode'],out[-2000:].decode(errors='replace'),err.decode(errors='replace'));return out
 paths=['tests/nomacro_energy20/fixture.f90','tests/nomacro_science121/clock_driver.f90','tests/nomacro_science120/fixture_identity.inc','tests/nomacro_science119/capture119.inc','integration/nomacro-science121/CLOCK_INPUTS_V1.json'];q['actual_source_sha256']={p:H(git('show',actor+':'+p)) for p in paths};body=git('show',actor+':'+paths[0])+b'\n'+git('show',actor+':'+paths[1]);(build/'caller121.f90').write_bytes(body);q['new_neutral_caller_compiles']+=1;invoke([compiler,*flags,'-I',cache/opt,'-I',R/'tests/nomacro_science120','-J',build,'-c',build/'caller121.f90','-o',build/'caller121.o'],'compile',build)
 objects=[*sorted((cache/opt).glob('*.o')),build/'caller121.o'];assert len(objects)==12;exe=build/('clock121.exe' if os.name=='nt' else 'clock121');q['actual_link_input_sha256']={str(p):H(p.read_bytes()) for p in objects};q['links']+=1;invoke([compiler,*flags,*objects,'-o',exe],'link',build);q['binary_sha256']=H(exe.read_bytes());q['actual_clock_caller_processes']+=1;out=invoke([exe],'clock',root);assert H(exe.read_bytes())==q['binary_sha256'];lines=out.decode().splitlines();observations=[r.split() for r in lines if r.startswith('CLOCK121')];unchanged=[r.split() for r in lines if r.startswith('UNCHANGED121')];assert len(observations)==len(unchanged)==3
 for i,r in enumerate(observations,1):
  assert int(r[1])==i and r[5]=='T';assert r[7:]==(['11901','11901','F','F','F'] if i==2 else ['0','0','T','T','T']);assert r[6]==('F' if i==2 else 'T');assert unchanged[i-1][1]==str(i) and unchanged[i-1][2]==unchanged[i-1][3]
 q.update(status='ACTUAL_UNCHANGED119_ABSOLUTE_CLOCK_DT_CONTRACT_REFUSAL_WITH_DYADIC_AND_EXPLICIT_COUNTERFACTUAL_CONTROLS',observations=observations,unchanged_states=unchanged,component_trial_calls=3,component_trials_produced=2,pre_physics_time_contract_refusals=1,accepted_application_periods=0,original_physical_duration_counterfactual_not_a_workaround=True);save();print(json.dumps({k:v for k,v in q.items() if k not in ['events','actual_source_sha256','actual_link_input_sha256']}));return q
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--cache',type=Path);p.add_argument('--work',type=Path);p.add_argument('--raw',type=Path);p.add_argument('--opt',choices=['O0','O2']);a=p.parse_args();prepare(a.cache) if a.cache else run(a.work,a.raw,a.opt)
