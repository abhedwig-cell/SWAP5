"""Compact immutable closure of already fully verified actual raw Git bytes."""
import argparse,hashlib,io,json,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy13.retain_raw import put_files
from tests.nomacro_energy47.retain_raw import filepin,SCI,READER,PREFIX
H=lambda b:hashlib.sha256(b).hexdigest();ENC=lambda x:(json.dumps(x,indent=2)+'\n').encode()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def tree(ref):return {n.decode():h.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for h,n in [row.split(b'\t',1)]}
def seal(audit,packroot,output):
 assert not git('status','--porcelain=v1','--untracked-files=all');actor=git('rev-parse','HEAD').decode().strip();output.mkdir(exist_ok=False);result=json.loads((audit/'RAW_CUSTODY_RESULT.json').read_bytes());data=result['data_commit'];assert data=='124228af6f8b474684e6f7516023242eae2e3d9d' and result['all_actual_Git_zip_parts_CRC_member_hashes_and_original_recoveries_verified'];entries=tree(data);parts={};members={'RAW_CUSTODY_RESULT.json':(audit/'RAW_CUSTODY_RESULT.json').read_bytes()};raw_index={}
 for kind in ['CURRENT','HISTORY']:
  name=PREFIX+'ENERGY47_'+kind+'_RAW_V1.zip.parts.json';body=git('cat-file','blob',data+':'+name);index=json.loads(body);assert index==result['indexes'][kind];members['raw-index/'+kind+'.json']=body;raw_index[kind]=dict(path=name,git_entry=entries[name],bytes=len(body),sha256=H(body),zip_bytes=index['bytes'],zip_sha256=index['sha256'])
  for p in index['parts']:parts[p['path']]=dict(git_entry=entries[p['path']],bytes=p['bytes'],sha256=p['sha256'])
 current=packroot/'capsules/ACTUAL_GIT_CURRENT.zip';history=packroot/'capsules/ACTUAL_GIT_HISTORY.zip';assert filepin(current)=={k:result['indexes']['CURRENT'][k] for k in ['bytes','sha256']} and filepin(history)=={k:result['indexes']['HISTORY'][k] for k in ['bytes','sha256']}
 with zipfile.ZipFile(current) as z,zipfile.ZipFile(history) as hz:
  members['CURRENT_MANIFEST.json']=z.read('MANIFEST.json');members['HISTORY_MANIFEST.json']=hz.read('MANIFEST.json');members['ORIGINAL_FILE_INVENTORY.json']=hz.read('ORIGINAL_FILE_INVENTORY.json');members['ORIGINAL_ROOTS.json']=hz.read('ORIGINAL_ROOTS.json');members['main/API.json']=z.read('main/API.json');api=json.loads(members['main/API.json']);assert api['source']==SCI and len(api['artifacts'])==4
  for a in api['artifacts']:
   aid=str(a['id']);name='read-main/'+aid+'/RESULT.json';members[name]=z.read(name);r=json.loads(members[name]);assert r['actual_reader_source']==READER and r['original_scientific_source']==SCI and r['original_HTTP_sha256']==a['digest'][7:];members['read-main/'+aid+'/ORIGINAL_HTTP_MEMBER_INVENTORY.json']=z.read('read-main/'+aid+'/ORIGINAL_HTTP_MEMBER_INVENTORY.json')
 actual_sources=tree(SCI);physical=[p for p in actual_sources if p.startswith('app/soil_energy47/')] + ['src/process/mod_bare_atmosphere_soil45.f90','src/process/mod_bare_surface_energy15.f90','src/process/mod_soil_energy08.f90','src/process/mod_linear_mixture_sensible_storage.f90','src/solver/mod_reference_linear_solver.f90','src/process/mod_atmosphere_phase_soil39.f90','app/soil_energy08/packet.f90','app/soil_energy08/protocol.py','tests/nomacro_energy46/reference.py','tests/nomacro_energy45/reference.py','tests/nomacro_energy39/reference.py','reference/soil-energy08/oracle.py']
 physical += ['tests/nomacro_energy47/'+n for n in ['prepare.py','emit.py','application.py','build.py','build_owner.py','build_codec.py','owner_probe.f90','owner_probe_io.inc','codec_probe.f90','policy.f90','CONTRACT_PROSPECTIVE_V1.json','OWNERSHIP_CONTRACT_V1.md','NATIVE_CODEC_CONTRACT_V1.md','read_application.py','read_owner.py','read_codec.py']]
 dependencies={p:dict(scientific_source=SCI,git_entry=actual_sources[p]) for p in physical}
 dependencies['tests/nomacro_energy47/qualify.py']=dict(scientific_source=READER,git_entry=tree(READER)['tests/nomacro_energy47/qualify.py'])
 members['SCIENTIFIC_DEPENDENCIES.json']=ENC(dependencies);members['RAW_PART_GIT_IDENTITIES.json']=ENC(parts)
 closure=dict(schema='SWAP5_ENERGY47_COMPACT_VERIFIED_RAW_IDENTITY_CLOSURE_V1',raw_data_commit=data,raw_data_tree=git('rev-parse',data+'^{tree}').decode().strip(),scientific_source=SCI,original_HTTP_reader=READER,actual_raw_storage_source=result['actual_storage_source'],actual_seal_source=actor,raw_indexes=raw_index,raw_parts=len(parts),all_raw_bytes_parts_CRC_member_and_original_path_hashes_previously_verified=True,reuse_scope='Immutable actual Git part identities and original bound source/compiler/native/readback proofs; source-only gates do not claim fresh raw rehash or fresh science.',whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0);members['CLOSURE.json']=ENC(closure)
 manifest=dict(schema='SWAP5_ENERGY47_COMPACT_PROOF_MEMBERS_V1',files={n:dict(bytes=len(b),sha256=H(b)) for n,b in members.items()});members['MANIFEST.json']=ENC(manifest);buf=io.BytesIO()
 with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for n,b in sorted(members.items()):z.writestr(n,b)
 body=buf.getvalue();path='integration/nomacro-energy47/AUDIT/ENERGY47_SCIENCE_CLOSURE_V1.zip';receipt=dict(path=path,bytes=len(body),sha256=H(body),raw_data_commit=data,scientific_source=SCI,reader=READER,actual_seal_source=actor,raw_parts=len(parts));commit=put_files(data,{path:body,'integration/nomacro-energy47/AUDIT/ENERGY47_SCIENCE_CLOSURE_V1.json':ENC(receipt)},'refs/heads/codex/nomacro-energy47-source-evidence-data','Seal exact verified Energy47 raw part Git identities and independently read original science proof')
 actual=git('cat-file','blob',commit+':'+path);assert actual==body
 with zipfile.ZipFile(io.BytesIO(actual)) as z:
  assert z.testzip() is None
  for n,q in manifest['files'].items():b=z.read(n);assert len(b)==q['bytes'] and H(b)==q['sha256']
 answer=dict(data_commit=commit,**receipt,actual_Git_compact_members_verified=True,compiler_executions=0,model_executions=0);(output/'RESULT.json').write_bytes(ENC(answer));print(json.dumps(answer));return answer
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['audit','packroot','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 a=p.parse_args();seal(a.audit,a.packroot,a.output)
