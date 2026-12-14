"""Minimal real new-owner compile and independently checked byte digest caller."""
import argparse,json,os,shutil,subprocess,time
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H
R=Path(__file__).resolve().parents[2]
def run(output,cache,opt):
 assert output.is_dir() and not list(output.iterdir()) and not git('status','--porcelain');actor=git('rev-parse','HEAD').decode().strip();prepared=json.loads((cache/'PREPARED120.json').read_bytes());compiler=Path(shutil.which('gfortran')).resolve();assert H(compiler.read_bytes())==prepared['compiler']['sha256']
 for n,row in prepared['materialized'].items():assert H((cache/n).read_bytes())==row['sha256']
 flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-march=x86-64','-mtune=generic'];q=dict(status='BEFORE_REAL120_OWNER_HASH_GATE',actual_source=actor,opt=opt,compiler=prepared['compiler'],flags=flags,events=[],old_physics_compiles=0,old_periods_reexecuted=0,new_owner_compiles=0,neutral_caller_compiles=0,links=0,hash_caller_processes=0)
 def save():(output/'EXECUTION_HASH120.json').write_text(json.dumps(q,indent=2)+'\n')
 def invoke(args,label,timeout):
  event=dict(argv=list(map(str,args)),cwd=str(output),label=label,status='BEFORE_PROCESS');q['events'].append(event);save();start=time.monotonic()
  with subprocess.Popen(event['argv'],cwd=output,stdout=subprocess.PIPE,stderr=subprocess.PIPE) as p:
   event.update(pid=p.pid,status='STARTED');save()
   try:out,err=p.communicate(timeout=timeout)
   except subprocess.TimeoutExpired:p.kill();out,err=p.communicate();event['timed_out']=True
   event.update(status='TERMINAL',returncode=p.returncode,wall_seconds=time.monotonic()-start,stdout_sha256=H(out),stderr_sha256=H(err));(output/(label+'.stdout')).write_bytes(out);(output/(label+'.stderr')).write_bytes(err);save()
  assert not event.get('timed_out') and event['returncode']==0,(label,event['returncode'],err.decode(errors='replace'));return out
 paths=['src/process/mod_joint_soil_tissue_state120.f90','tests/nomacro_science120/hash_driver.f90','integration/nomacro-science120/INPUTS/HASH_VECTORS120_V1.bin','integration/nomacro-science120/INPUTS/HASH_VECTORS120_V1.json'];q['source_sha256']={p:H(git('show',actor+':'+p)) for p in paths}
 inc=['-I',str(cache/opt),'-I',str(output),'-J',str(output)];q['new_owner_compiles']+=1;invoke([compiler,*flags,*inc,'-c',R/paths[0],'-o',output/'mod_joint_soil_tissue_state120.o'],'owner-compile',60)
 q['neutral_caller_compiles']+=1;invoke([compiler,*flags,*inc,'-c',R/paths[1],'-o',output/'hash_driver.o'],'hash-caller-compile',30)
 objects=sorted((cache/opt).glob('*.o'));assert len(objects)==10;exe=output/('hash120.exe' if os.name=='nt' else 'hash120');q['links']+=1;invoke([compiler,*flags,*objects,output/'mod_joint_soil_tissue_state120.o',output/'hash_driver.o','-o',exe],'hash-link',30)
 q['preexecution_binary_sha256']=H(exe.read_bytes());q['hash_caller_processes']+=1;raw=invoke([exe,R/paths[2]],'actual-hash-vectors',60);manifest=json.loads(git('show',actor+':'+paths[3]));body=git('show',actor+':'+paths[2]);assert H(body)==manifest['sha256'] and len(body)==manifest['bytes'];lines=raw.decode().splitlines();assert len(lines)==len(manifest['vectors'])==37
 for i,(line,row) in enumerate(zip(lines,manifest['vectors']),1):tokens=line.split();assert tokens==['HASH120',str(i),str(row['bytes']),row['sha256']],(i,tokens,row)
 assert H(exe.read_bytes())==q['preexecution_binary_sha256'];q.update(status='ACTUAL120_REAL_OWNER_O0_OR_O2_ALL37_DIGEST_VECTORS_MATCH_INDEPENDENT_HASHLIB',matched_vectors=37,input_bytes=len(body),input_sha256=H(body),actual_owner_object_sha256=H((output/'mod_joint_soil_tissue_state120.o').read_bytes()),actual_owner_module_sha256=H((output/'mod_joint_soil_tissue_state120.mod').read_bytes()),whole_state_physical_or_cold_qualified=False,whole_SWAP_energy_qualified=False,canonical_admitted=False);save();print(json.dumps({k:v for k,v in q.items() if k not in ['events','source_sha256']}));return q
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--cache',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output,a.cache,a.opt)
