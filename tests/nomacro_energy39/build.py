"""Compile only new atmospheric owner/caller; retain six exact numerical products."""
import argparse,hashlib,json,pathlib,subprocess,shutil,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()

def build(previous,output,opt):
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 meta=json.loads((previous/'BUILD.json').read_bytes());compiler=pathlib.Path(shutil.which('gfortran'));pin=H(compiler.read_bytes());assert pin==meta['compiler_sha256'] and opt==meta['optimization'];output.mkdir(exist_ok=False)
 for p in previous.glob('*.mod'):shutil.copyfile(p,output/p.name)
 objects={};reused={}
 for i,(source,sha) in enumerate(list(meta['sources'].items())[:6]):
  b=subprocess.check_output(['git','cat-file','blob',meta['actual_source']+':'+source],cwd=ROOT);assert sha in (H(b),H(b.replace(b'\n',b'\r\n'))) and (ROOT/source).read_bytes().replace(b'\r\n',b'\n')==b
  name=str(i)+'.o';b=(previous/name).read_bytes();assert H(b)==meta['objects'][name];p=output/name;p.write_bytes(b);objects[name]=p;reused[name]=dict(sha256=H(b),original_actual_compilation_source=meta['actual_source'],original_unit_source=source,original_flags=meta['flags'],original_BUILD_sha256=H((previous/'BUILD.json').read_bytes()))
 commands=[];flags=meta['flags'];sources=['src/process/mod_atmosphere_phase_soil39.f90','tests/nomacro_energy39/driver.f90'];record=dict(actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),compiler_sha256=pin,optimization=opt,flags=flags,sources={n:H((ROOT/n).read_bytes()) for n in sources},reused_objects=reused,old_numerical_units_compiled=False,original_B1_units_compiled=False,old_model_periods_repeated=0)
 (output/'BEFORE_COMPILE.json').write_text(json.dumps(record,indent=2)+'\n')
 def command(args,label):
  commands.append(list(map(str,args)));q=subprocess.run(args,cwd=output,capture_output=True,timeout=60);(output/(label+'.stdout')).write_bytes(q.stdout);(output/(label+'.stderr')).write_bytes(q.stderr);(output/'COMMANDS.json').write_text(json.dumps(commands,indent=2)+'\n');assert q.returncode==0,(label,q.returncode,q.stderr.decode(errors='replace'))
 for i,source in enumerate(sources,6):
  target=output/(str(i)+'.o');command([compiler,*flags,'-J'+str(output),'-I'+str(output),'-c',ROOT/source,'-o',target],str(i));objects[target.name]=target
 exe=output/('atmosphere39.exe' if sys.platform=='win32' else 'atmosphere39');command([compiler,*flags,*objects.values(),'-o',exe],'link');record.update(status='NEW_ATMOSPHERIC_PHASE_SOIL_LINKED_NOT_QUALIFIED',objects={n:H(p.read_bytes()) for n,p in objects.items()},executable_sha256=H(exe.read_bytes()),compiler_executions=len(commands),commands=commands);assert len(commands)==3 and len(objects)==8
 (output/'BUILD.json').write_text(json.dumps(record,indent=2)+'\n');print({k:record[k] for k in ['status','actual_source','compiler_executions']});return record
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--previous',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();build(a.previous,a.output,a.opt)
