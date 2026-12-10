"""Compile two prospective owner/codec units only; no link, driver or model."""
import argparse,hashlib,json,os,pathlib,shutil,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy52.source import check,git
H=lambda b:hashlib.sha256(b).hexdigest()

def build(previous,terminal,output):
 scope=check();actor=scope['actual_source'];assert not output.exists();output.mkdir()
 compiler=pathlib.Path(shutil.which('gfortran')or'C:/msys64/ucrt64/bin/gfortran.exe');pin=H(compiler.read_bytes())
 sources={}
 for root in [previous,terminal]:
  b=(root/'BUILD.json').read_bytes();m=json.loads(b);assert m['compiler_sha256']==pin and m['optimization']=='O0'
  (output/('RETAINED_'+root.parent.name+'.json')).write_bytes(b)
  names=dict(m['retained_interfaces']);names.update(m['produced_interfaces'])
  for name,sha in names.items():
   body=(root/name).read_bytes();assert H(body)==sha
   if(output/name).exists():assert(output/name).read_bytes()==body
   else:(output/name).write_bytes(body)
   sources[name]=dict(sha256=sha,actual_build_source=m['actual_source'])
 for path in ['src/process/mod_partial_phase_soil51.f90','src/process/mod_soil_energy08.f90','src/process/mod_open_water_phase33.f90','app/soil_energy48/words.f90']:
  assert git('cat-file','blob','HEAD:'+path)==git('cat-file','blob',json.loads((previous/'BUILD.json').read_bytes())['actual_source']+':'+path)
 assert git('cat-file','blob','HEAD:src/process/mod_terminal_explicit_soil52.f90')==git('cat-file','blob',json.loads((terminal/'BUILD.json').read_bytes())['actual_source']+':src/process/mod_terminal_explicit_soil52.f90')
 flags=['-O0','-std=f2008','-ffree-line-length-none','-fno-fast-math','-ffp-contract=off','-J'+str(output),'-I'+str(output),'-g','-fcheck=all','-ffpe-trap=invalid,zero,overflow']
 m=dict(status='BEFORE_UNQUALIFIED_E52_OWNER_COMPILE_ONLY',actual_source=actor,compiler_sha256=pin,flags=flags,optimization='O0',retained_interfaces=sources,source_scope=scope,model_executions=0,compiler_executions=0,link_executions=0,whole_transition_owner_qualified=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 (output/'BEFORE_COMPILE.json').write_text(json.dumps(m,indent=2)+'\n');calls=[]
 for name in ['owner','codec']:
  src=ROOT/('app/soil_energy52/'+name+'.f90');argv=[str(compiler),*flags,'-c',str(src),'-o',str(output/(name+'52.o'))]
  q=subprocess.run(argv,cwd=output,capture_output=True,timeout=60,env={**os.environ,'PATH':str(compiler.parent)+os.pathsep+os.environ.get('PATH','')})
  (output/(name+'.stdout')).write_bytes(q.stdout);(output/(name+'.stderr')).write_bytes(q.stderr)
  calls.append(dict(argv=argv,returncode=q.returncode,actual_source_sha256=H(src.read_bytes()),stdout_sha256=H(q.stdout),stderr_sha256=H(q.stderr)))
  m.update(status='E52_OWNER_UNQUALIFIED_COMPILE_PROGRESS'if q.returncode==0 else'E52_OWNER_COMPILE_REFUSAL_UNQUALIFIED',compiler_executions=len(calls),invocations=calls);(output/'BUILD.json').write_text(json.dumps(m,indent=2)+'\n');assert q.returncode==0,q.stderr.decode(errors='replace')
 assert git('rev-parse','HEAD').decode().strip()==actor
 m.update(status='E52_OWNER_CODEC_COMPILE_ONLY_PASS_NO_EXECUTION_OR_QUALIFICATION',objects={p.name:H(p.read_bytes())for p in output.glob('*52.o')},produced_interfaces={p.name:H(p.read_bytes())for p in output.glob('mod_transition52*.mod')})
 (output/'BUILD.json').write_text(json.dumps(m,indent=2)+'\n');print(m['status']);return m
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--previous',type=pathlib.Path,required=True);p.add_argument('--terminal',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();build(a.previous,a.terminal,a.output)
