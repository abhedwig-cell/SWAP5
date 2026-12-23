"""Independent immutable case/executable/source/native/ledger readback; no models."""
import hashlib,io,json,math,struct,zipfile,zlib
from pathlib import Path,PurePosixPath
from macro_project08 import load_project,validate_history
from macro_inventory_general07 import read_inventory
H=lambda b:hashlib.sha256(b).hexdigest()
basename=lambda name:PurePosixPath(name.replace('\\','/')).name


def inspect(read,root,host,opt,original,source_check):
 root.mkdir(parents=True,exist_ok=False)
 record=lambda name:json.loads(read(name))
 q=record('project-evidence/RESULT.json');assert q['complete']and q['optimization']==opt
 meta=record('project-build/bundle/APPLICATION.json');b=meta['build'];assert b['build_complete']and b['optimization']==opt
 plain=lambda flags:[f for f in flags if not f.startswith(('-I','-J'))]
 expected=['-'+opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off']+(['-g','-fcheck=all','-ffpe-trap=invalid,zero,overflow']if opt=='O0'else[])
 assert plain(b['flags'])==expected
 assert H(read('project-build/bundle/native-build/'+basename(b['executable'])))==b['executable_sha256']
 source_hashes=dict(meta['host_sources'])
 for row in b['compile']:
  source_hashes[row['source']]=row['source_sha256'];c=row['command'];assert c['returncode']==0 and not c['censored']and c['seconds']<=c['limit_seconds'];assert c['limit_seconds']==(60 if Path(row['source']).stem in('mod_fmr_serialized_reference_backend','mod_fmr_production_application_bootstrap')else 20)
 assert b['link']['returncode']==0 and not b['link']['censored']and b['link']['seconds']<=b['link']['limit_seconds']==20
 source=root/'source';source.mkdir()
 for name,digest in meta['source_files'].items():
  rel=PurePosixPath(name);assert not rel.is_absolute()and '..'not in rel.parts
  body=read('project-build/bundle/source/'+name);assert H(body)==digest;target=source/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(body)
 data=load_project(source/'project.json');assert data['material_receipt']==meta['material']
 for name,body in(('material.bin',data['material']),('project.bin',data['controls'])):assert read('project-build/bundle/'+name)==body and H(body)==meta['packets'][name]
 assert(len(data['typed'].dz_cm),data['typed'].domains)==(5,2)
 if host=='Windows':
  old=lambda name:original('evidence/handoff004-'+opt+'/'+name)
  public_prefix='public001'if opt=='O0'else'public002';default_old=lambda name:original('evidence/'+public_prefix+'-'+opt+'/hot/'+name)
 else:
  z=zipfile.ZipFile(io.BytesIO(original('evidence/ubuntu-'+opt+'/artifact.zip')))
  old=lambda name:z.read('macro-general07-evidence/handoff004-'+opt+'/'+name)
  default_old=lambda name:z.read('macro-general07-evidence/public001-'+opt+'/hot/'+name)
 states={}
 for name,prior in [('hot/interval-0001/native-initial.bin','hot-initial.bin'),('hot/interval-0001/native-final.bin','hot-checkpoint.bin'),('hot/interval-0002/native-initial.bin','hot-checkpoint.bin'),('hot/interval-0002/native-final.bin','hot-final.bin'),('cold/interval-0002/native-final.bin','cold-final.bin')]:
  body=read('project-evidence/'+name);assert body==old(prior);states[name]=read_inventory(body,data['typed'])
 assert read('project-evidence/hot/accepted-history.json')==read('project-evidence/cold/accepted-history.json')
 assert read('project-evidence/hot/intervals.csv')==read('project-evidence/cold/intervals.csv')
 histories=[]
 for mode in('hot','cold'):
  run=record('project-evidence/'+mode+'/RESULT.json');assert run['accepted_interval']==2 and run['status']=='REQUESTED_INTERVALS_COMPLETED'
  for c in run['routes']:
   assert c['returncode']==0 and not c['censored']and c['seconds']<=c['limit_seconds']==20
   lines=[l for l in c['stdout'].splitlines()if l.split()and l.split()[0]=='PROJECT_INTERVAL'];assert len(lines)==1;v=list(map(float,lines[0].split()[1:]));assert len(v)==19 and all(math.isfinite(x)for x in v)
   a=v[8:18];assert 0<=v[18]<=1e-10
   assert abs(a[0]-math.fsum(a[2:3]+a[4:7]))<=1e-9 and abs(a[1]-a[3]-a[7]+math.fsum(a[8:10]))<=1e-9 and abs(a[2]+a[3])<=1e-9
   assert abs(math.fsum([*v[4:6],-v[2],-v[3],-v[6],v[7]]))<=1e-9
  history=record('project-evidence/'+mode+'/accepted-history.json');final=read('project-evidence/'+mode+'/interval-0002/native-final.bin');validate_history(history,data,final)
  for row in history['rows']:
   assert row['t0_day']==data['intervals'][row['interval']-1]['t0_day']and row['t1_day']==data['intervals'][row['interval']-1]['t1_day']
   assert abs(math.fsum([sum(row['stocks_end_cm']),-sum(row['stocks_start_cm']),-row['in_cm'],row['out_cm']]))<=1e-9
  with zipfile.ZipFile(io.BytesIO(read('project-evidence/'+mode+'/latest-accepted.zip')))as checkpoint:
   assert set(checkpoint.namelist())=={'native.bin','record.json'}and checkpoint.read('native.bin')==final and json.loads(checkpoint.read('record.json'))==history
  histories.append(history)
 assert histories[0]==histories[1]
 negatives=q['all_source_packet_and_restart_negatives'];assert len(negatives)==16 and all(r['refused']for r in negatives)
 for row in negatives:
  label=row['label']
  if label.startswith('native-'):
   body=read('project-evidence/'+label+'/project.bin');assert zlib.crc32(body[:-4])==struct.unpack('<I',body[-4:])[0]and row['seconds']<=row['limit_seconds']==20 and row['returncode']!=0
   assert b'PROJECT_REFUSED'in read('project-evidence/'+label+'/stdout')
  elif label in('initial-selector','boundary-selector','active-root-model','nonzero-inactive-root','missing-cell-forcing','clock-gap','clock-overlap','wrong-vector-shape','negative-rain'):
   folder=root/label;folder.mkdir();manifest=record('project-evidence/negative-'+label+'/project.json');(folder/'project.json').write_bytes(read('project-evidence/negative-'+label+'/project.json'))
   for r in manifest['inputs'].values():(folder/r['path']).write_bytes(read('project-evidence/negative-'+label+'/'+r['path']))
   try:load_project(folder/'project.json')
   except ValueError:pass
   else:raise AssertionError('Malformed retained source accepted '+label)
  elif label=='CRC-correct-packet-and-forged-binding':
   body=read('project-evidence/negative-forged-binding/project.bin');claim=record('project-evidence/negative-forged-binding/APPLICATION.json');assert zlib.crc32(body[:-4])==struct.unpack('<I',body[-4:])[0]and H(body)==claim['packets']['project.bin']and body!=data['controls']
  else:
   with zipfile.ZipFile(io.BytesIO(read('project-evidence/'+label+'.zip')))as checkpoint:
    raw=checkpoint.read('native.bin');r=json.loads(checkpoint.read('record.json'))
   if label=='wrong-source-binding':assert r['binding']!=meta['binding']
   else:
    try:validate_history(r,data,raw)
    except ValueError:pass
    else:raise AssertionError('Malformed retained history accepted '+label)
 default=record('default-evidence/RESULT.json');assert default['complete']and default['original_default_native_and_history_prefix_exact']
 assert read('default-evidence/run/day-0001/native.bin')==default_old('day-0001/native.bin')
 assert read('default-evidence/run/daily.csv').splitlines()==default_old('daily.csv').splitlines()[:2]
 default_meta=record('default-build/APPLICATION.json');db=default_meta['build'];assert db['build_complete']and db['compiler_sha256']==b['compiler_sha256']
 assert plain(db['flags'])==expected
 assert H(read('default-build/native-build/'+basename(db['executable'])))==db['executable_sha256']
 for row in db['compile']:
  source_hashes[row['source']]=row['source_sha256'];c=row['command'];assert c['returncode']==0 and not c['censored']and c['seconds']<=c['limit_seconds'];assert c['limit_seconds']==(60 if Path(row['source']).stem in('mod_fmr_serialized_reference_backend','mod_fmr_production_application_bootstrap')else 20)
 source_hashes.update(default_meta['host_sources'])
 for name,digest in default_meta['project']['native_input_files'].items():assert H(read('default-build/input/native-input/'+name))==digest
 dr=record('default-evidence/run/RESULT.json');assert dr['accepted_day']==1 and all(c['returncode']==0 and not c['censored']and c['seconds']<=c['limit_seconds']==20 for c in dr['day_routes'])
 source_proof=source_check(source_hashes)
 return dict(host=host,optimization=opt,project_producer=q['source_commit'],default_producer=default['source_commit'],source_proof=source_proof,complete=True,actual_original_native_and_default_prefix_exact=True,own_cold_complete_native_and_cumulative_history_exact=True,negative_source_packet_and_history_roles=len(negatives),states=states,native_calls=0,compiler_calls=0,field_qualified=False,automatic_legacy_project_converter=False)
