"""One exact local E52 raw copy; unchanged primitive bytes reference actual Git."""
import argparse,hashlib,io,json,os,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy52.source import check,git
H=lambda b:hashlib.sha256(b).hexdigest()
DATA='950e7aed95ec8a1785d2c0389c7ca62e9da5f03e'
EXTERNAL='integration/nomacro-energy51/RAW/ENERGY51_COMPONENT_LOCAL_RAW_V1.zip'
EXTERNAL_SHA='f46915730bd2a057e8318bb2b71a1cd009ddcb6ea1353daf1193f9e850fb7617'
PATH='integration/nomacro-energy52/RAW/ENERGY52_OWNED_LOCAL_RAW_V1.zip'
REF='refs/heads/codex/nomacro-energy52-owned-data'

def retain(audit,builds,output):
 scope=check();actor=scope['actual_source'];assert not output.exists();output.mkdir()
 pins=[(DATA,EXTERNAL,EXTERNAL_SHA),('7d15093707601d83708bb5d9d6fbcb7973863e58','integration/nomacro-energy51/RAW/ENERGY51_OWNED_LOCAL_RAW_V1.zip','dc73cbeb0e73d719ad4c6ff5c3b0ab6b9e47bdf3b9b9ecd85251dd7287398e7a'),('b020eeae86c54185ccd01031b129c2ef24bba1ea','integration/nomacro-energy52/RAW/ENERGY52_COMPONENT_LOCAL_RAW_V1.zip','a28c4696b2a3cea04da6850b6364a2195fd91311dbb7a00943c37b6a8d566291')]
 external={};archives={}
 for data,path,sha in pins:
  eb=git('cat-file','blob',data+':'+path);assert H(eb)==sha;ez=zipfile.ZipFile(io.BytesIO(eb));assert ez.testzip()is None;archives[data]=ez
  for name in ez.namelist():
   body=ez.read(name)
   if name.startswith('payload/'):
    h=H(body);assert name=='payload/'+h
    external.setdefault(h,dict(commit=data,archive=path,archive_sha256=sha,member=name))
 inventory={};payload={};actors={actor,*archives}
 def add(name,b):
  sha=H(b);pin=dict(bytes=len(b),sha256=sha)
  if sha in external:
   assert archives[external[sha]['commit']].read(external[sha]['member'])==b
   pin['external']=external[sha]
  else:pin['member']='payload/'+sha;payload.setdefault(sha,b)
  inventory[name]=pin
 roots=[('audit',audit),*[(f'build{i+1}',p)for i,p in enumerate(builds)]]
 for label,root in roots:
  for p in sorted(root.rglob('*')):
   if p.is_file():add(label+'/'+p.relative_to(root).as_posix(),p.read_bytes())
  if label!='audit':actors.add(json.loads((root/'build/BUILD.json').read_bytes())['actual_source'])
 for path in git('ls-tree','-r','--name-only','HEAD','tests/nomacro_energy52','integration/nomacro-energy52','src/process/mod_terminal_explicit_soil52.f90','app/soil_energy52').decode().splitlines():add('actual-source/'+path,git('cat-file','blob','HEAD:'+path))
 for a in sorted(actors):add('actual-actors/'+a+'.commit',git('cat-file','commit',a))
 mf=dict(schema='E52_TRANSITION_OWNER_LOCAL_RAW_V1',actual_storage_checkout=actor,source_scope=scope,accepted_external_data=[dict(commit=d,path=p,sha256=h)for d,p,h in pins],all_external_actual_members_crc_sha_read=True,original_paths=inventory,actual_source_actors=sorted(actors),new_component_O2_retained_primitives_O0_explicit=True,whole_transition_owner_qualified=False,actual_original_water_coupling_qualified=False,native_four_contexts_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',old_original_periods_reexecuted=0,excluded_pair_actual_selections=0)
 buf=io.BytesIO()
 with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for sha,b in sorted(payload.items()):z.writestr('payload/'+sha,b)
  z.writestr('MANIFEST.json',json.dumps(mf,indent=2)+'\n')
 body=buf.getvalue();archive=output/'ENERGY52_OWNED_LOCAL_RAW_V1.zip';archive.write_bytes(body)
 def verify(b):
  assert b==body
  with zipfile.ZipFile(io.BytesIO(b))as z:
   assert z.testzip()is None and json.loads(z.read('MANIFEST.json'))==mf
   for name,pin in inventory.items():
    p=z.read(pin['member'])if 'member'in pin else archives[pin['external']['commit']].read(pin['external']['member'])
    assert len(p)==pin['bytes']and H(p)==pin['sha256']
 verify(body)
 for label,root in roots:
  for p in root.rglob('*'):
   if p.is_file():assert H(p.read_bytes())==inventory[label+'/'+p.relative_to(root).as_posix()]['sha256']
 assert git('rev-parse','HEAD').decode().strip()==actor
 env={**os.environ,'GIT_INDEX_FILE':str(output/'git-index')}
 def command(*a,input=None):return subprocess.check_output(['git',*a],cwd=ROOT,env=env,input=input)
 command('read-tree','--empty');oid=command('hash-object','-w','--stdin',input=body).decode().strip();command('update-index','--add','--cacheinfo','100644,'+oid+','+PATH);tree=command('write-tree').decode().strip();parents=[]
 for a in sorted(actors):parents+=['-p',a]
 data=command('commit-tree',tree,*parents,input=b'Retain genuine E52 local O0 O2 component raw and exact original primitive custody\n').decode().strip();verify(git('cat-file','blob',data+':'+PATH));command('update-ref',REF,data)
 result=dict(status='ALL_CURRENT_ACTUAL_GIT_CRC_PAYLOAD_EXTERNAL_SHA_AND_ORIGINAL_PATH_BYTES_READ_BACK',data_commit=data,ref=REF,path=PATH,bytes=len(body),sha256=H(body),original_paths=len(inventory),distinct_new_bodies=len(payload),actual_storage_checkout=actor,local_changed_O0_O2_owner_independent_pass=True,original_external_bodies=len({p['sha256']for p in inventory.values()if 'external'in p}),all_original_products_preserved_once=True,whole_transition_owner_qualified=False,actual_original_water_coupling_qualified=False,native_four_contexts_qualified=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 (output/'CUSTODY.json').write_text(json.dumps(result,indent=2)+'\n');print(result);return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--audit',type=pathlib.Path,required=True);p.add_argument('--build',type=pathlib.Path,action='append',required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();retain(a.audit,a.build,a.output)
