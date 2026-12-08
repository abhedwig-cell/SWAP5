"""Retain wet application/refusal raw once; source/compiler identities stay real."""
import argparse,hashlib,importlib.util,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def retain(work):
 parent='a71c5b310f08c3e66dd62c5350146cb8ebf5086f';prefix='integration/nomacro-energy22/';audit=work/'energy22-wet-canopy-contract-v1';members={};external={};repro={}
 data='d2ec304d472c2ff7ca1b18a2c4959e8af7fbc048';path='integration/nomacro-energy09/RAW/ENERGY09_RAW_V1.zip';raw=git('cat-file','blob',data+':'+path);assert H(raw)=='23a926e066b7d73f50fbe20bf8c8067364ce85aefcaa61cabe56d4b6ac1e9f90';original=zipfile.ZipFile(io.BytesIO(raw));assert original.testzip() is None
 for dirname,label in [('energy22-native-O2-v1','local/O2/v1'),('energy22-native-O2-v2','local/O2/v2'),('energy22-wet-canopy-contract-v1','audit')]:
  root=work/dirname
  for p in root.rglob('*'):
   if not p.is_file() or p.name.startswith('download-'):continue
   assert '__pycache__' not in p.parts
   relative=p.relative_to(root);name=label+'/'+relative.as_posix();b=p.read_bytes();parts=relative.parts
   if 'provider' in parts:
    position=parts.index('provider');member='local/O2/process/provider/'+'/'.join(parts[position+1:]);assert original.read(member)==b
    external[name]=dict(data=data,path=path,member=member,bytes=len(b),sha256=H(b));continue
   if 'parent' in parts and p.suffix.lower() in ('.o','.mod','.exe','.dll','.so','.a'):
    repro[name]=dict(bytes=len(b),sha256=H(b),recipe='Retained PARENT_COMMAND.json, parent/BUILD.json, original v1 source d67a867dd763089b9f2cd762f23a4f943ffb70ab; provider individually pinned',role='Parent compiler product only; zero parent model executions');continue
   members[name]=b
 app=json.loads(members['local/O2/v2/native/RESULT.json']);rb=json.loads(members['local/O2/v2/rollback/RESULT.json']);assert app['actual_build_source']=='f6ce62d60bb37d234d597680d8745d212d7eb933' and app['observations']['full']['frames']==1251 and app['observations']['full']['actual_wet_frames']==417 and app['exact_surface_leaf_root_cold_suffix'];assert rb['actual_reader_source']=='14004d6659b53afc0d6cc6436a015986412e3418' and rb['managed_refusals']==10 and rb['positive_contexts']==6
 roles=dict(v1='Actual original coherent provider recovered and parent/new E22 executable built at d67a867. Initial actual un-emerged SWINTER0 domain refusal2201; zero accepted frames. Failure remains negative, not a balance PASS.',v2='Production f6ce62d6 permits only actual zero-canopy/no-interception dormant original SWINTER0 bare entry. New original Braden trajectory:1251 full frames/417 positive wet; cold730, native day3 exact. Daily manufactured May2 tiny rainfall yields zero actual intercepted water: below-small positive project interception is NOT claimed. Tiny positive interception is separately tested by original numerical routing and full B1 fixture, not invented as a field value.',rollback='Actual reader14004d66 on unchanged actual production f6ce62d6; six positive B1 contexts including explicit upstream tiny intercepted water, ten managed refusals/two late leaf refusals, complete scoped thermal/input restoration and exact retries. No universal private water/crop rollback claim.',setup='Rollback reader813352 contained a Python quoting SyntaxError before compiler/model work. Corrected reader14004d66; earlier bytes retained in Git, no failed physical trial relabelled.')
 members['SCIENTIFIC_ROLES.json']=(json.dumps(roles,indent=2)+'\n').encode();members['EXTERNAL_REUSED_BYTES.json']=(json.dumps(external,indent=2)+'\n').encode();members['REPRODUCIBLE_PARENT_PRODUCTS.json']=(json.dumps(repro,indent=2)+'\n').encode()
 for folder,label in [('tests/nomacro_energy22','method'),('app/soil_energy22','model')]:
  for p in (ROOT/folder).iterdir():
   if p.is_file():members[label+'/'+p.name]=p.read_bytes()
 source=git('rev-parse','HEAD').decode().strip();mf=dict(schema='SWAP5_ENERGY22_LOCAL_SCIENTIFIC_CUSTODY01',retention_source=source,actual_primary_source=app['actual_build_source'],actual_rollback_reader=rb['actual_reader_source'],original_roles=roles,files={n:dict(bytes=len(b),sha256=H(b)) for n,b in sorted(members.items())},whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0);members['MANIFEST.json']=(json.dumps(mf,indent=2)+'\n').encode();out=io.BytesIO()
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for n,b in sorted(members.items()):z.writestr(n,b)
 body=out.getvalue();assert len(body)<90*1024**2
 spec=importlib.util.spec_from_file_location('writer22local',ROOT/'tests/nomacro_energy13/retain_raw.py');w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
 stage=w.put_files(parent,{prefix+'RAW/ENERGY22_LOCAL_CHECKPOINT01.zip':body},'refs/heads/codex/nomacro-energy22-local-staging','Preserve actual original wet Braden energy and scoped thermal rollback with original failure roles')
 commit=git('commit-tree',git('rev-parse',stage+'^{tree}').decode().strip(),'-p',parent,'-p',source,'-m','Preserve exact local E22 original wet application and negative/setup roles').decode().strip();actual=git('cat-file','blob',commit+':'+prefix+'RAW/ENERGY22_LOCAL_CHECKPOINT01.zip');assert actual==body
 with zipfile.ZipFile(io.BytesIO(actual)) as z:
  assert z.testzip() is None
  for n,pin in mf['files'].items():assert len(z.read(n))==pin['bytes'] and H(z.read(n))==pin['sha256']
 git('update-ref','refs/heads/codex/nomacro-energy22-data01',commit,parent);result=dict(data_commit=commit,bytes=len(body),sha256=H(body),members=len(members),external_provider_members=len(external),parent_reproducible_products=len(repro));(audit/'LOCAL_CHECKPOINT01_RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);a=p.parse_args();retain(a.work.resolve())
