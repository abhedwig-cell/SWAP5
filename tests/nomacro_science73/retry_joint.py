"""Reuse actual unchanged censored binaries with the original120s process cap."""
import argparse,json,os,subprocess,time
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science73.source_scope import check,BASE
ROOT=Path(__file__).resolve().parents[2]
def main(output,opt):
 scope=check();actual=scope['actual_head']
 select=json.loads((ROOT/'tests/nomacro_science73/SELECT_JOINT_V1.json').read_bytes())
 assert select['model_timeout_seconds']==120
 pins=json.loads((ROOT/'integration/nomacro-science73/FIRST_JOINT_CENSOR_CUSTODY_V1.json').read_bytes())
 pin=pins[opt];archive=RetainedArchive(pin);prefix='first-'+opt+'-build/'
 old=json.loads(archive.read(prefix+'BUILD.json'))
 assert old['status']=='FAILED_OR_CENSORED_model_original_hot' and old['events'][-1]['censored_timeout_seconds']==45
 assert old['events'][-1]['returncode'] is None
 compiled=[e for e in old['events'] if e['kind'].startswith('compile')]
 assert len(compiled)==8 and all(e['returncode']==0 for e in compiled)
 assert len(old['reused_objects'])==36 and all(e['returncode']==0 for e in old['events'][:-1])
 models=old['model_source_sha256'];assert {p:H(v) for p,v in blobs(actual,models).items()}==models
 assert {p:H(v) for p,v in blobs(old['actual_source'],models).items()}==models
 for e in compiled:
  index=e['kind'][len('compile'):];archive.read(prefix+index+'.o')
 exe_bytes=archive.read(prefix+'original_profile73.exe');assert H(exe_bytes)==old['executable_sha256']
 output.mkdir(exist_ok=False);exe=output/'original_profile73.exe';exe.write_bytes(exe_bytes)
 compiler=Path('C:/msys64/ucrt64/bin/gfortran.exe');assert H(compiler.read_bytes())==old['compiler_sha256']
 runtime={name:H((compiler.parent/name).read_bytes()) for name in ['libgfortran-5.dll','libquadmath-0.dll','libgcc_s_seh-1.dll','libwinpthread-1.dll','libgomp-1.dll'] if (compiler.parent/name).is_file()}
 assert all(runtime[k]==v for k,v in old['adjacent_GNU_runtime_files'].items())
 env={**os.environ,'PATH':str(compiler.parent)+os.pathsep+os.environ.get('PATH',''),'OMP_NUM_THREADS':'1','OMP_DYNAMIC':'false'}
 report={**old,'status':'REUSING_UNCHANGED_CENSORED_COMPILER_PROVIDER','actual_source':actual,'scope':scope,
  'events':[],'completed_variants':[],'inputs':{},'first_censor_custody':pin,'compiler_provider_source':old['actual_source'],
  'compiler_provider_actual_compiles':8,'actual_compiles':0,'actual_links':0,'reused_exact_objects':36,
  'adjacent_GNU_runtime_files':runtime,'original_first_libgomp_identity':'UNKNOWN_NOT_RECORDED',
  'model_timeout_seconds':120}
 def save():(output/'BUILD.json').write_text(json.dumps(report,indent=2)+'\n')
 save()
 material=git('show',actual+':integration/nomacro-science73/INPUTS/material-original34.bits')
 assert H(material)==select['material_input_sha256'];matfile=output/'material.bits';matfile.write_bytes(material)
 matid=H(b'MATERIAL73\0'+material+json.dumps(models,sort_keys=True).encode());assert matid==old['material_identity']
 for variant in select['variants']:
  ip='integration/nomacro-science72/INPUTS/profile513-'+variant+'.bits'
  body=git('show',BASE+':'+ip);ipin=json.loads(git('show',BASE+':'+ip+'.json'));assert H(body)==ipin['input_sha256']
  inp=output/(variant+'.bits');inp.write_bytes(body);report['inputs'][variant]=ipin
  case=output/variant;case.mkdir();checkpoint=case/'checkpoint.bin'
  identity=[H(tag.encode()+b'\0'+body+b'\0'+material+b'\0'+json.dumps(models,sort_keys=True).encode()) for tag in ['JOINT73','THERMAL73','SOIL73']]
  for mode in ['hot','cold']:
   cwd=case/mode;cwd.mkdir();kind='model_'+variant+'_'+mode
   argv=[str(v) for v in [exe,mode,inp,checkpoint,*identity,case/'hot/accepted.bin','negative' if variant=='original' and mode=='hot' else 'none',matfile,matid]]
   save();start=time.monotonic()
   try:
    q=subprocess.run(argv,cwd=cwd,env=env,capture_output=True,timeout=120)
    stdout,stderr=q.stdout,q.stderr;event=dict(returncode=q.returncode)
   except subprocess.TimeoutExpired as e:stdout,stderr=e.stdout or b'',e.stderr or b'';event=dict(returncode=None,censored_timeout_seconds=120)
   (output/(kind+'.stdout')).write_bytes(stdout);(output/(kind+'.stderr')).write_bytes(stderr)
   event.update(kind=kind,command=argv,working_directory=str(cwd),seconds=time.monotonic()-start,
    stdout_sha256=H(stdout),stderr_sha256=H(stderr),actual_execution_actor=actual)
   report['events'].append(event)
   if event['returncode']!=0:report['status']='FAILED_OR_CENSORED_'+kind
   save();assert event['returncode']==0,event
  assert (case/'hot/before.bin').read_bytes()==(case/'cold/before.bin').read_bytes()
  assert (case/'hot/accepted.bin').read_bytes()==(case/'cold/accepted.bin').read_bytes()==(case/'cold/terminal-cold.bin').read_bytes()
  report['completed_variants'].append(variant);save()
 (output/'COMPILER_PROVIDER_CUSTODY.json').write_text(json.dumps(dict(pin=pin,exact_member_locators=archive.read_rows),indent=2)+'\n')
 assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 report.update(status='ACTUAL_MATERIAL73_JOINT_HOT_COLD_EXECUTED_INDEPENDENT_READ_PENDING',actual_model_processes=2*len(select['variants']))
 save();print(json.dumps({k:report[k] for k in ['status','actual_source','actual_compiles','actual_links','actual_model_processes']}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True)
 a=p.parse_args();main(a.output.resolve(),a.optimization)
