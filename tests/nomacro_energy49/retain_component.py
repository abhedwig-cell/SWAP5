"""Preserve first gas-fixture refusal and actual internal-transfer proof once."""
import argparse,hashlib,io,json,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy49.source import check,git
from tests.nomacro_energy13.retain_raw import put_files
H=lambda b:hashlib.sha256(b).hexdigest();ENC=lambda x:(json.dumps(x,indent=2)+'\n').encode();PREDECESSOR='97795f061b6b7b310ea0727a49289d8d17d6f4a4'
def retain(work,audit):
 scope=check();specs=[('energy49-internal-receiver-module-O0-v1','FIRST_NEW_MODULE_COMPILE'),('energy49-internal-receiver-probe-O0-v1','ACTUAL_FIRST_BASELINE_GAS_LEDGER_REFUSAL_ZERO_REPORTED_CASES'),('energy49-internal-receiver-probe-O0-v2','CORRECTED_NEW_FIXTURE_CURRENT_COMPONENT_CALLER'),('energy49-internal-liquid-original-water-contract-v1','ORIGINAL_LOCAL_COMPONENT_INPUT_OUTPUT_ALL_PARENTS_AND_INDEPENDENT_READ')];paths={};bodies={};members={};roots={}
 for name,role in specs:
  folder=work/name;assert folder.is_dir()and folder.resolve().is_relative_to(work.resolve());roots[name]=dict(original_root=str(folder),role=role)
  for p in folder.rglob('*'):
   if not p.is_file():continue
   assert not p.is_symlink()and'__pycache__'not in p.parts;b=p.read_bytes();sha=H(b);bodies.setdefault(sha,b);assert bodies[sha]==b;paths[name+'/'+p.relative_to(folder).as_posix()]=dict(bytes=len(b),sha256=sha,member='payload/'+sha,original_role=role)
 for name,_ in specs[:-1]:
  bm=json.loads((work/name/'build/BUILD.json').read_bytes());actor=bm['actual_source'];units=bm.get('sources',{})
  if'source'in bm:units={bm['source']:bm['source_sha256']}
  for unit,pin in units.items():
   b=git('cat-file','blob',actor+':'+unit)
   if H(b)!=pin:b=b.replace(b'\n',b'\r\n')
   assert H(b)==pin;members['compiler-source/'+actor+'/'+unit]=b
  members['actual-commit/'+actor+'.commit']=git('cat-file','commit',actor)
 members.update({'payload/'+sha:b for sha,b in bodies.items()});members['ORIGINAL_PATHS.json']=ENC(paths);members['ORIGINAL_ROOTS.json']=ENC(roots)
 for folder in ['tests/nomacro_energy49','integration/nomacro-energy49']:
  for p in(ROOT/folder).glob('*'):
   if p.is_file():members['method-and-contract/'+p.relative_to(ROOT).as_posix()]=p.read_bytes()
 proof=json.loads((audit/'INDEPENDENT_O0_V1.json').read_bytes());assert proof['positive_cases']==2 and proof['negative_cases']==8 and proof['actual_soil_parents']==221 and proof['actual_phase_parents']==286;mf=dict(schema='SWAP5_ENERGY49_ORIGINAL_LOCAL_INTERNAL_RECEIVER_COMPONENT_RAW_V1',actual_storage_source=scope['actual_source'],original_module_source='735912db4342ca02e8410dd1e2e1f9399cf6932a',original_actual_execution=proof['original_actual_execution_source'],original_independent_reader=proof['actual_reader_source'],original_paths=len(paths),original_bytes=sum(p['bytes']for p in paths.values()),distinct_raw_bodies=len(bodies),first_actual_gas_fixture_refusal_not_relabelled=True,all_unavailable_and_incomplete_phase_only_roles_preserved=True,local_O0_component_only=True,actual_original_water_runtime_and_native4_not_qualified=True,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',files={n:dict(bytes=len(b),sha256=H(b))for n,b in members.items()});members['MANIFEST.json']=ENC(mf);buf=io.BytesIO()
 with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED,compresslevel=9)as z:
  for n,b in sorted(members.items()):z.writestr(n,b)
 body=buf.getvalue();assert len(body)<95*1024**2;path='integration/nomacro-energy49/RAW/ENERGY49_COMPONENT_LOCAL_RAW_V1.zip';ref='refs/heads/codex/nomacro-energy49-component-data';first=put_files(scope['actual_source'],{path:body},ref,'Preserve actual internal liquid gas energy parents and genuine original fixture refusal');tree=git('rev-parse',first+'^{tree}').decode().strip();data=git('commit-tree',tree,'-p',scope['actual_source'],'-p',PREDECESSOR,'-m','Pin complete original internal-receiver and accepted exterior-predecessor evidence ancestry').decode().strip();git('update-ref',ref,data,first);actual=git('cat-file','blob',data+':'+path);assert actual==body
 with zipfile.ZipFile(io.BytesIO(actual))as z:
  assert z.testzip()is None
  for n,pin in mf['files'].items():b=z.read(n);assert len(b)==pin['bytes']and H(b)==pin['sha256']
  for key,pin in paths.items():b=z.read(pin['member']);assert len(b)==pin['bytes']and H(b)==pin['sha256'];name,rel=key.split('/',1);assert(work/name/rel).read_bytes()==b
 result=dict(data_commit=data,path=path,sha256=H(actual),bytes=len(actual),actual_storage_source=scope['actual_source'],original_paths=len(paths),original_bytes=mf['original_bytes'],distinct_raw_bodies=len(bodies),all_actual_Git_CRC_member_hashes_and_original_path_recoveries_verified=True,scope='Original local O0 internal-receiver component only; no original-water runtime, whole owner or native4 promotion',compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0);(audit/'COMPONENT_RAW_CUSTODY_RESULT.json').write_bytes(ENC(result));print(result);return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--work',type=pathlib.Path,required=True);p.add_argument('--audit',type=pathlib.Path,required=True);a=p.parse_args();retain(a.work,a.audit)
