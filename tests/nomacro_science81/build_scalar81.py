"""One scalar kernel, two interface fixtures, exact original module/object reuse."""
import argparse,json,os,struct,subprocess,time
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
R=Path(__file__).resolve().parents[2];BASE='3286261986168fdaa86bb1aa21cee56e1b4e5d7d'
SP='src/process/mod_surface_port_energy71.f90';OB='src/adapter/mod_reference_water_energy_observer66.f90'
WATER=dict(data='a84f8af4a8ed48b17cbb3565e7a8ba0751e7b021',path='integration/nomacro-science81/RAW/SCIENCE81_LOCAL_FROZEN_DYNAMIC_SURFACE_WATER_INTERFACE_AND_AFFECTED_PRESERVATION_V1.zip',sha256='567f9219bfec9ee8b4f0d3d8c7b4b59b593e2d5c2b459161515dc94354aadac1')

def scope():
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
 assert all(p.startswith(('tests/nomacro_science81/','integration/nomacro-science81/')) or p in [SP,OB] for p in git('diff','--name-only',BASE,actor).decode().splitlines())
 for name in ['OBSERVER_DERIVATION_V1.json','SCALAR_DERIVATION_V1.json','SCALAR_FIXTURE_DERIVATION_V1.json']:
  d=json.loads(git('show',actor+':tests/nomacro_science81/'+name));body=git('show',BASE+':'+d['original_path']).decode();assert H(body.encode())==d['original_sha256']
  for row in d['replacements']:
   assert body.count(row['old'])==row['count']
   if row.get('replace_last_occurrence_only'):head,tail=body.rsplit(row['old'],1);body=head+row['new']+tail
   else:body=body.replace(row['old'],row['new'])
  assert H(body.encode())==d['new_sha256'] and body.encode()==git('show',actor+':'+d.get('new_path',d['original_path']))
 return actor

def main(output,opt,preflight):
 actor=scope();pin=json.loads(git('show',actor+':integration/nomacro-science71/SCALAR_ENERGY_CUSTODY.json'));ar=RetainedArchive(pin);prefix='science71-scalar-surface-energy-'+opt+'-v1/compiled/';old=json.loads(ar.read(prefix+'BUILD.json'))
 paths=list(old['model_source_sha256']);assert len(paths)==11 and paths[-1]=='tests/nomacro_science71/surface_energy_driver71.f90'
 cold='tests/nomacro_science81/surface_energy_driver81.f90';source={p:H(b) for p,b in blobs(actor,paths+[cold]).items()}
 assert all(source[p]==old['model_source_sha256'][p] for p in paths if p!=SP)
 selected=json.loads(git('show',actor+':tests/nomacro_science81/SELECT_COLD_SCALAR_V1.json'));assert source==selected['source_sha256']
 fc=Path('C:/msys64/ucrt64/bin/gfortran.exe');assert H(fc.read_bytes())==old['compiler_sha256']
 flags=[s for s in old['flags'] if not s.startswith(('-J','-I'))]
 runtime={n:H((fc.parent/n).read_bytes()) for n in ['libgfortran-5.dll','libquadmath-0.dll','libgcc_s_seh-1.dll']}
 if preflight:print(json.dumps(dict(status='COLD_SCALAR81_PREFLIGHT_PASS',actual_source=actor,reused_objects=9,new_compiles=3,new_links=2,scalar_processes=2,water_model_executions=0)));return
 assert output.is_dir() and not list(output.iterdir())
 water=RetainedArchive(WATER);inputs=[];records=[]
 for n in [2,4]:
  name='water-O0/frozen_N'+str(n)+'.stdout';raw=water.read(name);assert raw==water.read('water-O2/frozen_N'+str(n)+'.stdout')
  for case,block in enumerate(raw.decode().split('CASE ')[1:5],1):
   lines=block.splitlines();assert lines[0].split()==[str(n),str(case)]
   def values(label):return [struct.unpack('>d',bytes.fromhex(v))[0] for v in next(s for s in lines if s.startswith(label+' ')).split()[1:]]
   forcing=values('FORCING');mass=values('SURFACE_MASS');assert len(mass)==7 and mass[4]==0
   inputs.append(' '.join(map(str,[n,case,forcing[0],*mass])));records.append(dict(nodes=n,case=case,dt_day=forcing[0],surface_mass=mass,retained_member=name,retained_member_sha256=H(raw)))
 data=('\n'.join(inputs)+'\n').encode();(output/'COLD_ACTUAL_WATER_INPUT.txt').write_bytes(data)
 custody=dict(pin=WATER,rows=records,input_sha256=H(data),actual_new_water_model_executions=0)
 (output/'COLD_WATER_INPUT_CUSTODY.json').write_text(json.dumps(custody,indent=2)+'\n')
 warmdata=ar.read(prefix+'ACTUAL_WATER_INPUT.txt');(output/'WARM_ORIGINAL_INPUT.txt').write_bytes(warmdata)
 report=dict(status='BUILDING',actual_source=actor,optimization=opt,source_sha256=source,compiler_sha256=old['compiler_sha256'],adjacent_GNU_runtime_files=runtime,flags=flags,original_scalar71_pin=pin,water81_pin=WATER,reused_objects={},original_modules={},events=[],actual_compiles=0,actual_links=0,actual_scalar_processes=0,actual_water_model_processes=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def flush():(output/'BUILD.json').write_text(json.dumps(report,indent=2)+'\n')
 objects=[]
 for j,p in enumerate(paths[:-1]):
  if p==SP:continue
  name=prefix+str(j)+'.o';b=ar.read(name);target=output/(str(j)+'.o');target.write_bytes(b);objects.append(target);report['reused_objects'][p]=dict(member=name,sha256=H(b))
 for name in ar.manifest['files']:
  if name.startswith(prefix) and name.endswith(('.mod','.smod')):
   b=ar.read(name);target=output/Path(name).name;target.write_bytes(b);report['original_modules'][target.name]=dict(member=name,sha256=H(b))
 env={**os.environ,'PATH':str(fc.parent)+os.pathsep+os.environ.get('PATH',''),'OMP_NUM_THREADS':'1','OMP_DYNAMIC':'false'}
 def run(argv,label,stdin=None):
  flush();start=time.monotonic()
  try:p=subprocess.run(list(map(str,argv)),cwd=output,env=env,capture_output=True,timeout=60,input=stdin);out,err=p.stdout,p.stderr;event=dict(returncode=p.returncode)
  except subprocess.TimeoutExpired as e:out,err=e.stdout or b'',e.stderr or b'';event=dict(returncode=None,censored_timeout_seconds=60)
  (output/(label+'.stdout')).write_bytes(out);(output/(label+'.stderr')).write_bytes(err);event.update(kind=label,command=list(map(str,argv)),seconds=time.monotonic()-start,stdout_sha256=H(out),stderr_sha256=H(err));report['events'].append(event)
  if event['returncode']!=0:report['status']='FAILED_OR_CENSORED_'+label
  flush();assert event['returncode']==0,event
 obj=output/'scalar81.o';report['actual_compiles']+=1;run([fc,*flags,'-J'+str(output),'-I'+str(output),'-c',R/SP,'-o',obj],'compile_scalar81');objects.append(obj)
 for mode,fixture,stdin in [('cold',cold,data),('warm',paths[-1],warmdata)]:
  obj=output/(mode+'.o');report['actual_compiles']+=1;run([fc,*flags,'-J'+str(output),'-I'+str(output),'-c',R/fixture,'-o',obj],'compile_'+mode)
  exe=output/(mode+'_scalar81.exe');report['actual_links']+=1;run([fc,*flags,*objects,obj,'-o',exe],'link_'+mode);report.setdefault('executable_sha256',{})[mode]=H(exe.read_bytes())
  report['actual_scalar_processes']+=1;run([exe],mode+'_scalar',stdin)
 assert (output/'warm_scalar.stdout').read_bytes()==ar.read(prefix+'model.stdout')
 report['warm71_original_stdout_exact']=True;assert scope()==actor
 report['status']='COLD_SCALAR81_EXECUTED_INDEPENDENT_READ_PENDING';flush()
 print(json.dumps({k:report[k] for k in ['status','actual_source','actual_compiles','actual_links','actual_scalar_processes','actual_water_model_processes','warm71_original_stdout_exact']}))

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--preflight-only',action='store_true');a=p.parse_args();main(a.output.resolve(),a.optimization,a.preflight_only)
