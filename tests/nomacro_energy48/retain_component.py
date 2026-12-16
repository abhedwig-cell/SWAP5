"""Preserve original local component files once, with byte-exact failure roles."""
import argparse,hashlib,io,json,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy48.source import check,git
from tests.nomacro_energy13.retain_raw import put_files
H=lambda b:hashlib.sha256(b).hexdigest();ENC=lambda x:(json.dumps(x,indent=2)+'\n').encode()
def retain(work,audit):
 scope=check();specs=[('energy48-terminal-module-O0-v1','FIRST_MODULE_COMPILE_CONTACT_COORDINATE_NOT_QUALIFIED'),('energy48-terminal-probe-O0-v1','CALLER_COMPILE_REFUSAL_NO_EXECUTION'),('energy48-terminal-probe-O0-v2','ENCODER_INTERFACE_LINK_REFUSAL_NO_EXECUTION'),('energy48-terminal-probe-O0-v3','FIRST_NEW_BASELINE_REFUSAL_NO_REPORTED_MATRIX_CASES'),('energy48-terminal-probe-O0-v4','OBSERVED_CONTACT_COORDINATE_NUMERIC_REFUSAL'),('energy48-terminal-module-O0-v2','NEW_HEAT_COORDINATE_MODULE_COMPILE'),('energy48-terminal-probe-O0-v5','NEW_LOCAL_O0_COMPONENT_MATRIX_PASS_BOUNDED'),('energy48-terminal-phase-interface-contract-v1','ORIGINAL_NEW_SCALAR_TRIALS_AND_INDEPENDENT_READS')];roots={};paths={};bodies={};members={}
 for name,role in specs:
  path=work/name;assert path.is_dir() and path.resolve().is_relative_to(work.resolve());roots[name]=dict(original_root=str(path),role=role)
  for p in path.rglob('*'):
   if not p.is_file():continue
   assert not p.is_symlink() and '__pycache__' not in p.parts
   if p.name.startswith('E47_COMPLETED_SOURCE_'):continue # Operational registry output, not scientific raw.
   key=name+'/'+p.relative_to(path).as_posix();b=p.read_bytes();sha=H(b);bodies.setdefault(sha,b);assert bodies[sha]==b;paths[key]=dict(bytes=len(b),sha256=sha,member='payload/'+sha,original_role=role)
 members.update({'payload/'+sha:b for sha,b in bodies.items()});members['ORIGINAL_PATHS.json']=ENC(paths);members['ORIGINAL_ROOTS.json']=ENC(roots)
 sources={}
 for name,_ in specs[:7]:
  folder=work/name/'build';build=json.loads((folder/'BUILD.json').read_bytes());actor=build['actual_source'];units=build.get('sources',{})
  if 'source' in build:units={build['source']:build['source_sha256']}
  for unit,pin in units.items():
   b=git('cat-file','blob',actor+':'+unit)
   if H(b)!=pin:b=b.replace(b'\n',b'\r\n')
   assert H(b)==pin;key='compiler-source/'+actor+'/'+unit;members[key]=b;sources[key]=dict(actual_compilation_actor=actor,source_path=unit,actual_compiler_input_sha256=pin)
  members['actual-commit/'+actor+'.commit']=git('cat-file','commit',actor)
 for p in list((ROOT/'tests/nomacro_energy48').glob('*'))+list((ROOT/'integration/nomacro-energy48').glob('*')):
  if p.is_file():members['method-and-contract/'+p.relative_to(ROOT).as_posix()]=p.read_bytes()
 report=json.loads((work/'energy48-terminal-phase-interface-contract-v1/INDEPENDENT_O0_V1.json').read_bytes());assert report['actual_soil_parents']==205 and report['actual_phase_parents']==229 and report['positive_cases']==2 and report['negative_cases']==7
 manifest=dict(schema='SWAP5_ENERGY48_ORIGINAL_LOCAL_COMPONENT_RAW_V1',actual_storage_source=scope['actual_source'],scientific_execution_source='cdc67c6ee0b7b0896d6f9638c8baf97fe8459ec1',actual_independent_reader='45f3358db6e2fb589822fd229e1ae72c19e34cc2',original_paths=len(paths),original_bytes=sum(p['bytes'] for p in paths.values()),distinct_raw_bodies=len(bodies),compiler_sources=sources,failure_and_negative_roles_unchanged=True,local_O0_component_only=True,native4_or_whole_owner_not_qualified=True,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',files={n:dict(bytes=len(b),sha256=H(b)) for n,b in members.items()});members['MANIFEST.json']=ENC(manifest);buf=io.BytesIO()
 with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for n,b in sorted(members.items()):z.writestr(n,b)
 body=buf.getvalue();assert len(body)<95*1024**2;path='integration/nomacro-energy48/RAW/ENERGY48_COMPONENT_LOCAL_RAW_V1.zip';ref='refs/heads/codex/nomacro-energy48-component-data';first=put_files(scope['actual_source'],{path:body},ref,'Preserve original local terminal component failures controls parents compiler products and independent proof')
 tree=git('rev-parse',first+'^{tree}').decode().strip();data=git('commit-tree',tree,'-p',scope['actual_source'],'-p','62718362e6fd900409e687f48a200bb5c4abf674','-m','Keep actual local terminal raw and accepted Energy47 science ancestry').decode().strip();git('update-ref',ref,data,first);actual=git('cat-file','blob',data+':'+path);assert actual==body
 with zipfile.ZipFile(io.BytesIO(actual)) as z:
  assert z.testzip() is None
  for n,pin in manifest['files'].items():b=z.read(n);assert len(b)==pin['bytes'] and H(b)==pin['sha256']
  for key,pin in paths.items():
   b=z.read(pin['member']);assert len(b)==pin['bytes'] and H(b)==pin['sha256'];name,rel=key.split('/',1);assert (work/name/rel).read_bytes()==b
 result=dict(data_commit=data,path=path,sha256=H(body),bytes=len(body),original_paths=len(paths),original_bytes=manifest['original_bytes'],distinct_raw_bodies=len(bodies),actual_storage_source=scope['actual_source'],all_actual_Git_CRC_member_hashes_and_original_path_recoveries_verified=True,scope='Original local O0 component only; no native4/shared-origin owner/actual-water transition admission',compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0);(audit/'COMPONENT_RAW_CUSTODY_RESULT.json').write_bytes(ENC(result));print(result);return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--work',type=pathlib.Path,required=True);p.add_argument('--audit',type=pathlib.Path,required=True);a=p.parse_args();retain(a.work,a.audit)
