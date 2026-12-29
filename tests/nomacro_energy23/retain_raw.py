"""Preserve original Gash HTTPs with actual consumer/physical producer identities."""
import argparse,hashlib,importlib.util,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def retain(work):
 audit=work/'energy23-gash-contract-v1';source=git('rev-parse','HEAD').decode().strip();parent='03e1781f576d0dffade142900be0ed78949450da';prefix='integration/nomacro-energy23/';local=git('cat-file','blob',parent+':'+prefix+'RAW/ENERGY23_LOCAL_GASH_CHECKPOINT01.zip');assert H(local)=='bf18e5da077fa7f30c2bb3b31a1ddda0a7657102b60ee05d3bb9a07540dd692c'
 with zipfile.ZipFile(io.BytesIO(local)) as z:
  assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
  for n,pin in mf['files'].items():assert len(z.read(n))==pin['bytes'] and H(z.read(n))==pin['sha256']
 run=json.loads((audit/'SCI_RUN_FINAL.json').read_bytes());jobs=json.loads((audit/'SCI_JOBS_FINAL.json').read_bytes())['jobs'];artifacts=json.loads((audit/'SCI_HTTP_METADATA_FINAL.json').read_bytes())['artifacts'];assert run['id']==48051544725 and run['head_sha']=='cec9c66d859771f24ac7ba6f6a5c07952bad676e' and run['status']=='completed' and run['conclusion']=='success';assert len(jobs)==len(artifacts)==4 and all(j['status']=='completed' and j['conclusion']=='success' for j in jobs)
 members={}
 for p in audit.iterdir():
  if p.is_file() and not p.name.startswith('download-'):members['audit/'+p.name]=p.read_bytes()
 for p in (ROOT/'tests/nomacro_energy23').iterdir():
  if p.is_file():members['method/'+p.name]=p.read_bytes()
 seen=set()
 for a in artifacts:
  assert a['workflow_run']['id']==run['id'] and a['workflow_run']['head_sha']==run['head_sha'];aid=a['id'];assert H(members['audit/'+str(aid)+'.zip'])==a['digest'].removeprefix('sha256:');q=json.loads(members['audit/READ_HTTP_'+str(aid)+'.json']);assert q['status']=='INDEPENDENT_ORIGINAL_RETAINED_BINARY_GASH_ENERGY_AND_NATIVE_COLD_HTTP_PASS' and q['actual_scientific_consumer']==run['head_sha'] and q['actual_physical_binary_producer']=='15243a18e8e653907068ecd36c6ac343b697fb23' and q['compiler_executions']==q['model_executions']==0 and q['foreign_case_associations_refused_in_both_directions'];seen.add((q['host'],q['optimization']))
 assert seen=={(host,opt) for host in ('Windows','Ubuntu') for opt in ('O0','O2')}
 # Local preflights executed no models. Keep their source/association/input
 # records, and map copied compiler products to their actual retained producer.
 external={};original=git('cat-file','blob','d0087e6374da26da8e8372b8481ccb569fb1a0e0:integration/nomacro-energy22/RAW/ENERGY22_LOCAL_CHECKPOINT01.zip');oz=zipfile.ZipFile(io.BytesIO(original));assert oz.testzip() is None
 for label in ('binding-local-v1','binding-local-v2'):
  root=audit/label
  for p in root.rglob('*'):
   if not p.is_file():continue
   relative=p.relative_to(root);name='local-binding/'+label+'/'+relative.as_posix();body=p.read_bytes()
   if p.suffix.lower() in ('.exe','.dll'):
    member='local/O2/v2/native/energy/'+p.name;assert oz.read(member)==body;external[name]=dict(data='d0087e6374da26da8e8372b8481ccb569fb1a0e0',path='integration/nomacro-energy22/RAW/ENERGY22_LOCAL_CHECKPOINT01.zip',member=member,bytes=len(body),sha256=H(body))
   else:members[name]=body
 members['LOCAL_REUSED_COMPILER_BYTES.json']=(json.dumps(external,indent=2)+'\n').encode()
 mf=dict(schema='SWAP5_ENERGY23_ORIGINAL_GASH_NATIVE_RAW_V1',retention_source=source,original_scientific_consumer=run['head_sha'],original_scientific_run=run['id'],original_physical_binary_producer='15243a18e8e653907068ecd36c6ac343b697fb23',local_Gash_checkpoint=dict(data=parent,path=prefix+'RAW/ENERGY23_LOCAL_GASH_CHECKPOINT01.zip',sha256=H(local)),files={n:dict(bytes=len(b),sha256=H(b)) for n,b in sorted(members.items())},production_source_compiles=0,original_legacy_compiles=0,old_Braden_model_periods_repeated=0,whole_crop_energy_qualified=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0);members['MANIFEST.json']=(json.dumps(mf,indent=2)+'\n').encode();out=io.BytesIO()
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for n,b in sorted(members.items()):z.writestr(n,b)
 body=out.getvalue();assert len(body)<90*1024**2;custody=dict(sha256=H(body),bytes=len(body),members=len(members),original_scientific_consumer=run['head_sha'],original_scientific_run=run['id'],original_physical_binary_producer=mf['original_physical_binary_producer'],local_Gash_checkpoint=mf['local_Gash_checkpoint'],whole_SWAP_energy_qualified=False)
 spec=importlib.util.spec_from_file_location('energy23_writer',ROOT/'tests/nomacro_energy13/retain_raw.py');w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w);stage=w.put_files(parent,{prefix+'RAW/ENERGY23_RAW_V1.zip':body,prefix+'RAW_CUSTODY.json':(json.dumps(custody,indent=2)+'\n').encode()},'refs/heads/codex/nomacro-energy23-raw-staging','Preserve original Gash energy HTTPs with real unchanged E22 binary identities');commit=git('commit-tree',git('rev-parse',stage+'^{tree}').decode().strip(),'-p',parent,'-p',source,'-m','Preserve actual Gash native scientific consumer and distinct old physical producers').decode().strip();actual=git('cat-file','blob',commit+':'+prefix+'RAW/ENERGY23_RAW_V1.zip');assert actual==body
 with zipfile.ZipFile(io.BytesIO(actual)) as z:
  assert z.testzip() is None
  for n,pin in mf['files'].items():assert len(z.read(n))==pin['bytes'] and H(z.read(n))==pin['sha256']
 git('update-ref','refs/heads/codex/nomacro-energy23-data01',commit,parent);result=dict(data_commit=commit,**custody);(audit/'RAW_RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);a=p.parse_args();retain(a.work.resolve())
