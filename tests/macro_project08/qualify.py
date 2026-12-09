"""One fixed source-to-public-project hot/cold qualification; no case search."""
import argparse,copy,hashlib,io,json,os,struct,subprocess,sys,zipfile,zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'app/hybrid_water'))
from macro_project08 import load_project,binding,verify_bundle,run_project
H=lambda b:hashlib.sha256(b).hexdigest()
DATA='23f92caa195d2a036d990985b228c20650a84842'


def original():
 env=dict(os.environ)
 if env.get('GITHUB_ACTIONS')=='true':
  env.pop('GIT_NO_LAZY_FETCH',None)
  q=subprocess.run(['git','cat-file','-e',DATA+'^{commit}'],cwd=ROOT,env={**env,'GIT_NO_LAZY_FETCH':'1'},capture_output=True)
  if q.returncode:subprocess.run(['git','fetch','--filter=blob:none','--depth=1','origin',DATA],cwd=ROOT,env=env,check=True,capture_output=True,timeout=60)
 else:env['GIT_NO_LAZY_FETCH']='1'
 body=subprocess.check_output(['git','cat-file','blob',DATA+':integration/macro-general07/RAW_001.zip'],cwd=ROOT,env=env);assert H(body)=='ce8bf590e7ef7df4b764b7c244aff081567a04f8658006b692bcf3ff12674f4c'
 z=zipfile.ZipFile(io.BytesIO(body));m=json.loads(z.read('manifest.json'));paths={r['path']:r for r in m['files']}
 def read(name):
  row=paths[name];b=z.read(row['member']);assert H(b)==row['sha256'];return b
 return read


def fixture(out,read):
 out.mkdir();material=read('evidence/material001-O0/manufactured50702.json');d=json.loads(material);n=d['dimensions']['nodes'];assert(n,d['dimensions']['domains'])==(5,2)
 documents={'material':material,'initial':dict(schema='macro-v5-initial/1',mode='material-hydrostatic-equilibrium',pond_cm=0.0,canopy_cm=0.0),'boundary':dict(schema='macro-v5-boundary/1',bottom_mode=2,swkimpl=0,swkmean=1,swsophy=0,matrix_drainage_levels=1,root_extraction='disabled'),'forcing':dict(schema='macro-v5-forcing/1',intervals=[])}
 for i,rain in enumerate((10.0,0.0)):
  documents['forcing']['intervals'].append(dict(t0_day=i*.001,t1_day=(i+1)*.001,top_flux_cm_day=-rain*(1-d['static_macropore_cm'][0]/d['dz_cm'][0]),bottom_flux_cm_day=0.0,net_rain_cm_day=rain,root_extraction_cm_day=[0.0]*n,subsurface_irrigation_cm_day=[0.0]*n,matrix_drainage_cm_day=[0.0]*n))
 project=dict(schema='macro-v5-project/1',provenance=dict(role='manufactured-verification',reference='Literal original general07 five-cell/two-domain material and fixed two intervals; not field data'),inputs={},tile_id=607071,numerical_profile='original-macro-core')
 for name,value in documents.items():
  body=value if isinstance(value,bytes)else(json.dumps(value,indent=2)+'\n').encode();(out/(name+'.json')).write_bytes(body);project['inputs'][name]=dict(path=name+'.json',sha256=H(body))
 (out/'project.json').write_text(json.dumps(project,indent=2)+'\n');return out/'project.json'


def qualify(build,out,opt,reuse=None):
 build.mkdir(parents=True,exist_ok=False);out.mkdir(parents=True,exist_ok=False);read=original();project=fixture(out/'source-project',read);r=dict(source_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),optimization=opt,scope='One fixed normalized source project into the unchanged production kernel; no field or arbitrary SWP converter claim',commands=[],complete=False)
 def persist():(out/'RESULT.json').write_text(json.dumps(r,indent=2)+'\n')
 def run(label,argv):
  q=subprocess.run([sys.executable,'-B',*map(str,argv)],cwd=ROOT,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'},capture_output=True);(out/(label+'.stdout')).write_bytes(q.stdout);(out/(label+'.stderr')).write_bytes(q.stderr);r['commands'].append(dict(label=label,argv=list(map(str,argv)),returncode=q.returncode));persist();assert q.returncode==0,(label,q.stderr.decode(errors='replace')[-2500:])
 launcher=ROOT/'tools/solute/run_water.py';bundle=build/'bundle'
 run('build',[launcher,'--macro-v5-project','--build-only','--input',project,'--output',bundle,'--kernel-opt',opt,*(['--reuse-record',reuse]if reuse else[])])
 run('hot',[launcher,'--macro-v5-project','--build-bundle',bundle,'--output',out/'hot','--intervals',2])
 run('cold',[launcher,'--macro-v5-project','--build-bundle',bundle,'--output',out/'cold','--intervals',2,'--restart',out/'hot/accepted-interval-1.zip'])
 assert(out/'hot/intervals.csv').read_bytes()==(out/'cold/intervals.csv').read_bytes()
 assert(out/'hot/accepted-history.json').read_bytes()==(out/'cold/accepted-history.json').read_bytes()
 if os.name=='nt':old=lambda name:read('evidence/handoff004-'+opt+'/'+name)
 else:
  z=zipfile.ZipFile(io.BytesIO(read('evidence/ubuntu-'+opt+'/artifact.zip')));old=lambda name:z.read('macro-general07-evidence/handoff004-'+opt+'/'+name)
 for name,prior in [('hot/interval-0001/native-initial.bin','hot-initial.bin'),('hot/interval-0001/native-final.bin','hot-checkpoint.bin'),('hot/interval-0002/native-initial.bin','hot-checkpoint.bin'),('hot/interval-0002/native-final.bin','hot-final.bin'),('cold/interval-0002/native-final.bin','cold-final.bin')]:assert(out/name).read_bytes()==old(prior),(name,prior)
 negatives=[]
 def refuse(label,call):
  try:call()
  except(ValueError,KeyError,TypeError)as e:negatives.append(dict(label=label,refused=True,error=str(e)));return
  raise AssertionError('Malformed source accepted: '+label)
 source_hashes={p.name:H(p.read_bytes())for p in project.parent.iterdir()}
 base=load_project(project)
 # Source negatives retain exact changed documents and manifest, with proper hashes.
 for label,kind,change in [('initial-selector','initial',lambda d:d.update(mode='arbitrary-head')),('boundary-selector','boundary',lambda d:d.update(bottom_mode=3)),('active-root-model','boundary',lambda d:d.update(root_extraction='prescribed')),('nonzero-inactive-root','forcing',lambda d:d['intervals'][0]['root_extraction_cm_day'].__setitem__(0,.001)),('missing-cell-forcing','forcing',lambda d:d['intervals'][0].pop('root_extraction_cm_day')),('clock-gap','forcing',lambda d:d['intervals'][1].update(t0_day=.0011)),('clock-overlap','forcing',lambda d:d['intervals'][1].update(t0_day=.0009)),('wrong-vector-shape','forcing',lambda d:d['intervals'][0].update(matrix_drainage_cm_day=[])),('negative-rain','forcing',lambda d:d['intervals'][0].update(net_rain_cm_day=-1.0))]:
  folder=out/('negative-'+label);folder.mkdir();manifest=copy.deepcopy(base['document'])
  for name,body in base['sources'].items():
   if name=='project.json':continue
   if name==manifest['inputs'][kind]['path']:
    d=json.loads(body);change(d);body=(json.dumps(d,indent=2)+'\n').encode();manifest['inputs'][kind]['sha256']=H(body)
   (folder/name).write_bytes(body)
  (folder/'project.json').write_text(json.dumps(manifest,indent=2)+'\n');refuse(label,lambda:load_project(folder/'project.json'))
 # Correct transport CRC and forged claimed digest still fail source regeneration.
 p=bundle/'project.bin';original_packet=p.read_bytes();application=bundle/'APPLICATION.json';original_meta=application.read_bytes();forged=bytearray(original_packet);struct.pack_into('<d',forged,8*11+2*8,123.0);struct.pack_into('<I',forged,len(forged)-4,zlib.crc32(forged[:-4]));p.write_bytes(forged);meta=json.loads(original_meta);meta['packets']['project.bin']=H(forged);meta['binding']=binding(meta);application.write_text(json.dumps(meta,indent=2)+'\n');saved=out/'negative-forged-binding';saved.mkdir();(saved/'project.bin').write_bytes(p.read_bytes());(saved/'APPLICATION.json').write_bytes(application.read_bytes());refuse('CRC-correct-packet-and-forged-binding',lambda:verify_bundle(bundle));p.write_bytes(original_packet);application.write_bytes(original_meta)
 # Malformed complete restart never creates output or invokes the native process.
 with zipfile.ZipFile(out/'hot/accepted-interval-1.zip')as z:native=z.read('native.bin');record=json.loads(z.read('record.json'))
 for label,change in [('wrong-source-binding',lambda d:d.update(binding='0'*64)),('wrong-history-clock',lambda d:d['rows'][0].update(t1_day=.002)),('wrong-cumulative-water',lambda d:d.update(total_in_cm=d['total_in_cm']+1.0)),('wrong-displayed-cumulative',lambda d:d['rows'][0].update(cumulative_residual_cm=1.0))]:
  bad=copy.deepcopy(record);change(bad);path=out/(label+'.zip')
  with zipfile.ZipFile(path,'x')as z:z.writestr('native.bin',native);z.writestr('record.json',json.dumps(bad))
  target=out/(label+'-output');refuse(label,lambda:run_project(bundle,target,2,path));assert not target.exists()
 # Native decoder negatives are pre-bootstrap refusals on CRC-correct packets.
 meta,data,exe=verify_bundle(bundle)
 for label,word,value in [('native-dimension',2,6),('native-overflow-count',3,2**63-1)]:
  folder=out/label;folder.mkdir();(folder/'material.bin').write_bytes(data['material']);packet=bytearray(data['controls']);struct.pack_into('<q',packet,word*8,value);struct.pack_into('<I',packet,len(packet)-4,zlib.crc32(packet[:-4]));(folder/'project.bin').write_bytes(packet);prefix=folder/'native';argv=[str(exe),str(folder),str(meta['material']['material_id']),'1',str(prefix),'-']
  import time
  start=time.monotonic();q=subprocess.run(argv,capture_output=True,timeout=20,env={**os.environ,'PATH':str(Path(meta['build']['compiler']).parent)+os.pathsep+os.environ.get('PATH','')});seconds=time.monotonic()-start;(folder/'stdout').write_bytes(q.stdout);(folder/'stderr').write_bytes(q.stderr);assert q.returncode!=0 and b'PROJECT_REFUSED'in q.stdout and seconds<=20 and not list(folder.glob('native-*.bin'))and(folder/'project.bin').read_bytes()==packet;negatives.append(dict(label=label,refused=True,seconds=seconds,limit_seconds=20,returncode=q.returncode,argv=argv))
 assert source_hashes=={p.name:H(p.read_bytes())for p in project.parent.iterdir()}
 verify_bundle(bundle)
 for name in('hot','cold'):
  result=json.loads((out/name/'RESULT.json').read_text());assert result['status']=='REQUESTED_INTERVALS_COMPLETED'and result['accepted_interval']==2 and all(c['returncode']==0 and not c['censored']and c['seconds']<=c['limit_seconds']==20 for c in result['routes'])
 r.update(complete=True,public_source_to_production_native_exact_to_original=True,own_cold_complete_native_and_cumulative_history_exact=True,all_source_packet_and_restart_negatives=negatives,original_source_files_unchanged=True,original_general07_data=DATA,field_qualified=False,automatic_legacy_project_converter=False);persist();print(json.dumps(r))


if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--build',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=('O0','O2'),required=True);p.add_argument('--reuse-record',type=Path);a=p.parse_args();qualify(a.build,a.output,a.opt,a.reuse_record)
