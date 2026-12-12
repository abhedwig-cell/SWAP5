"""Read exact original native bytes; only Git and the two current Python readers may run."""
import argparse,io,json,os,pathlib,stat,subprocess,sys,zipfile
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science79.build79 import scope,R
PIN=dict(data='301f699e5036949b9dded9f3b114fc88df805029',path='integration/nomacro-science79/RAW/SCIENCE79_FIRST_FOUR_ORIGINAL_NATIVE_HTTP_WITH_CLOCK_READER_REFUSAL_V1.zip',sha256='6e32ad116162c6b979eb8035c205cd3b0c6cb29c0adcb4ad6e1dfdb964c250c3')
PRODUCER='4eac6a0825282b46a24664048d33b50ac81d0738'
PACKAGES={16599741029:('nt','O2','de4b21e5f89c886240e60b9d1e44e84824c41ff996f99a25d0810a8f5aeaed13'),16599610769:('posix','O0','acb5f82bac6a9cf275028b562fbad6f1001723a54608da4fce6c894fdf6ef9ff'),16599545850:('nt','O0','8b751996491e9f506de1e5593d321a00ca9009bd621a5ae4ad521d2b51ebbc97'),16599231357:('posix','O2','9f21c84ab27c3ade1af97c55c8fded9269dcc5a59a91ac796a2d759829e7fea5')}

def subprocess_audit_command79(executable,command):
 # Windows exposes executable=None plus a flattened Unicode command line.
 # Decode that original representation with the Windows API before applying
 # exactly the same Git/current-reader allowlist; never grant a shell fallback.
 if isinstance(command,str):
  assert os.name=='nt'
  import ctypes
  from ctypes import wintypes
  argc=ctypes.c_int();parse=ctypes.WinDLL('shell32',use_last_error=True).CommandLineToArgvW
  parse.argtypes=[wintypes.LPCWSTR,ctypes.POINTER(ctypes.c_int)];parse.restype=ctypes.POINTER(wintypes.LPWSTR)
  free=ctypes.WinDLL('kernel32',use_last_error=True).LocalFree;free.argtypes=[ctypes.c_void_p];free.restype=ctypes.c_void_p
  argv=parse(command,ctypes.byref(argc));assert argv and argc.value>0
  try:tokens=[argv[j] for j in range(argc.value)]
  finally:assert free(ctypes.cast(argv,ctypes.c_void_p)) is None
 else:
  assert isinstance(command,(list,tuple));tokens=[os.fsdecode(v) for v in command]
 assert tokens and tokens[0]
 resolved=os.fsdecode(executable) if executable is not None else tokens[0]
 return resolved,tokens

def main(cache,output,opt,artifact=None):
 actor=scope();assert not cache.exists() and not output.exists()
 observed=[]
 def audit(event,args):
  if event!='subprocess.Popen':return
  executable,command,cwd,env=args;resolved,tokens=subprocess_audit_command79(executable,command);name=pathlib.Path(resolved).name.lower()
  allowed_git=name in ['git','git.exe']
  allowed_reader=pathlib.Path(resolved).resolve()==pathlib.Path(sys.executable).resolve() and tokens[1:3]==['-B','-m'] and len(tokens)>3 and tokens[3] in ['tests.nomacro_science79.read79','tests.nomacro_science79.temporal79']
  assert allowed_git or allowed_reader,('Non-reader subprocess forbidden',name,tokens[:4]);observed.append(dict(executable_name=name,audit_executable_was_None=executable is None,command_representation='WINDOWS_COMMAND_LINE' if isinstance(command,str) else 'ARGUMENT_VECTOR',command=tokens,role='GIT_BYTES' if allowed_git else 'CURRENT_INDEPENDENT_PYTHON_READER'))
 sys.addaudithook(audit)
 if artifact is None:
  ids=[aid for aid,(host,optimization,_) in PACKAGES.items() if host==os.name and optimization==opt];assert len(ids)==1;artifact=ids[0]
 host,optimization,sha=PACKAGES[artifact];assert optimization==opt
 ar=RetainedArchive(PIN);mf=ar.manifest;assert mf['actual_producer']==PRODUCER and mf['original_Ubuntu_O2_clock_assertion_job_still_failure'] and mf['all_four_original_build_and_model_steps_terminal_success']
 raw=ar.read('original-http/'+str(artifact)+'.zip');assert H(raw)==sha;z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
 members=mf['original_HTTP_members'][str(artifact)];assert set(members)=={v.filename for v in z.infolist() if not v.is_dir()}
 cache.mkdir(parents=True);output.mkdir(parents=True);read_rows={}
 for info in z.infolist():
  pure=pathlib.PurePosixPath(info.filename);assert not pure.is_absolute() and '..' not in pure.parts and '\\' not in info.filename and ':' not in info.filename and not stat.S_ISLNK(info.external_attr>>16)
  if info.is_dir():continue
  body=z.read(info.filename);row=members[info.filename];assert len(body)==row['bytes'] and H(body)==row['sha256'];p=cache.joinpath(*pure.parts);assert p.resolve().is_relative_to(cache.resolve());p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(body)
  read_rows[info.filename]=dict(bytes=len(body),sha256=H(body),original_HTTP_member='original-http/'+str(artifact)+'.zip',nested_member=info.filename)
 b=json.loads((cache/'BUILD.json').read_bytes());assert b['actual_source']==PRODUCER and b['native_actor'] and b['optimization']==opt and b['actual_model_processes']==20 and b['committed_intervals']==104
 assert {p:H(v) for p,v in blobs(actor,b['source_sha256']).items()}==b['source_sha256']
 commands=[('BALANCE_READER', ['-B','-m','tests.nomacro_science79.read79','--directory',str(cache),'--output',str(output/'BALANCE79.json')]),('TEMPORAL_READER',['-B','-m','tests.nomacro_science79.temporal79','--directory',str(cache),'--balance-report',str(output/'BALANCE79.json'),'--output',str(output/'TEMPORAL79.json')])]
 events=[]
 for label,args in commands:
  q=subprocess.run([sys.executable,*args],cwd=R,capture_output=True,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PYTHONUTF8':'1'});(output/(label+'.stdout')).write_bytes(q.stdout);(output/(label+'.stderr')).write_bytes(q.stderr)
  events.append(dict(kind=label,command=[sys.executable,*args],returncode=q.returncode,stdout_sha256=H(q.stdout),stderr_sha256=H(q.stderr)));assert q.returncode==0,(label,q.stderr.decode(errors='replace')[-2500:])
 balance=json.loads((output/'BALANCE79.json').read_bytes());temporal=json.loads((output/'TEMPORAL79.json').read_bytes());assert balance['actual_reader']==temporal['actual_reader']==actor and balance['actual_producer']==temporal['actual_producer']==PRODUCER
 assert balance['clock_oracle_uses_exact_integer_rounding_no_ULP_tolerance'] and balance['original79_Ubuntu_O2_clock_assertion_job_still_failure']
 result=dict(status='CURRENT79_READ_ONLY_ORIGINAL_NATIVE_PACKAGE_PASS',actual_reader=actor,actual_model_producer=PRODUCER,original_model_run=48932985153,original_artifact=artifact,original_host=host,optimization=opt,original_HTTP_sha256=sha,original_retained_package=PIN,original_failed_job_still_failure=True,exact_original_members_materialized_and_hashed=read_rows,events=events,observed_parent_subprocesses=observed,only_Git_and_current_readers_permitted=True,compiler_executions=0,model_executions=0,original_104_subintervals_read=104,short_coarse_model_replays=0,all_macro_endpoint_clocks_exact=True,all_physical_and_primitive_limits_unchanged=True,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',absolute_continuum_accuracy_certified=False,excluded_pair_actual_selections=0)
 assert actor==scope();(output/'READ_ONLY_CUSTODY79.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ['exact_original_members_materialized_and_hashed','events','observed_parent_subprocesses']}))

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--cache',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--artifact',type=int);a=p.parse_args();main(a.cache.resolve(),a.output.resolve(),a.optimization,a.artifact)
