"""Current original Gash consumer owner; all admitted physical bytes stay literal."""
import argparse,hashlib,importlib.util,io,json,re,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));H=lambda b:hashlib.sha256(b).hexdigest()
BASE='b1d0b88d921d1a1d0b29a251817505635f8bfa55'
SCIENCE='cec9c66d859771f24ac7ba6f6a5c07952bad676e'
DATA='0000000000000000000000000000000000000000'
DOCUMENTED='0000000000000000000000000000000000000000'
SEAL='0000000000000000000000000000000000000000'
PREFIX='integration/nomacro-energy23/';SELF='tests/nomacro_energy23/verify.py';FCI='.github/workflows/fci-canonical.yml';PUBLICATION='tests/nomacro_drainage/frost_publication_scope.py'
HOOK='''if [[ -f tests/nomacro_energy23/verify.py ]]; then
            mkdir -p "$RUNNER_TEMP/modular-feedback"
            python3 -B tests/nomacro_energy23/verify.py --output "$RUNNER_TEMP/modular-feedback/nomacro-energy23.json"
          el'''
ARTIFACT='            ${{ runner.temp }}/modular-feedback/nomacro-energy23.json\n'
PUBLICATION_HOOK='''    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy23/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy23/verify.py'
        spec=importlib.util.spec_from_file_location('energy23_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
'''
METADATA={PREFIX+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def blob(ref,path):return git('cat-file','blob',ref+':'+path)
def tree(ref):return {name:header for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for header,name in [row.split(b'\t',1)]}
def load(name):
 s=importlib.util.spec_from_file_location('energy23_owner_'+name,Path(__file__).with_name(name+'.py'));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def preservation():
 assert not git('status','--porcelain=v1','--untracked-files=all') and not git('for-each-ref','--format=%(refname)','refs/replace');git('merge-base','--is-ancestor',BASE,'HEAD');old,current=tree(BASE),tree('HEAD');docs=json.loads(blob('HEAD',PREFIX+'DOC_SOURCE_INVERSES_V1.json'));assert docs['baseline']==BASE and len(docs['files'])==3;assert blob('HEAD',PREFIX+'DOC_SOURCE_INVERSES_V1.json')==blob(DOCUMENTED,PREFIX+'DOC_SOURCE_INVERSES_V1.json')
 for raw,header in old.items():
  name=raw.decode()
  if name==FCI:
   text=blob('HEAD',name).decode();assert text.count(HOOK)==text.count(ARTIFACT)==1 and text.replace(HOOK,'',1).replace(ARTIFACT,'',1)==blob(BASE,name).decode()
  elif name==PUBLICATION:
   text=blob('HEAD',name).decode();assert text.count(PUBLICATION_HOOK)==1 and text.replace(PUBLICATION_HOOK,'',1)==blob(BASE,name).decode()
  elif name in docs['files']:
   pin=docs['files'][name];before=blob(BASE,name);after=blob('HEAD',name);assert H(before)==pin['original_sha256'] and H(after)==pin['target_sha256'] and after==blob(DOCUMENTED,name);restored=after.decode().splitlines(keepends=True)
   for edit in reversed(pin['edits']):
    i,j=edit['new_start'],edit['new_end'];assert ''.join(restored[i:j])==edit['new'];restored[i:j]=edit['old'].splitlines(keepends=True)
   assert ''.join(restored).encode()==before
  else:assert current.get(raw)==header,('Undeclared actual predecessor change',name)
 for raw in set(current)-set(old):
  name=raw.decode();assert name=='.github/workflows/nomacro-energy23.yml' or name.startswith(('tests/nomacro_energy23/',PREFIX)),name
 for raw in tree(SCIENCE):
  name=raw.decode()
  if name.startswith('tests/nomacro_energy23/') or name=='.github/workflows/nomacro-energy23.yml':assert blob('HEAD',name)==blob(SCIENCE,name),name
 return True
def publication_dependencies_unchanged():preservation();return True
def verify(output):
 preservation();assert SEAL!='0'*40;git('merge-base','--is-ancestor',SEAL,'HEAD');sealed,current=tree(SEAL),tree('HEAD');ex={p.encode() for p in METADATA};assert set(sealed)-ex==set(current)-ex
 for raw,row in current.items():
  name=raw.decode()
  if name in METADATA:continue
  if name==SELF:
   normalize=lambda b:re.sub(br"(?m)^SEAL='[0-9a-f]{40}'$",b"SEAL='ACTUAL_ANCHOR'",b);assert normalize(blob('HEAD',name))==normalize(blob(SEAL,name))
  else:assert row==sealed[raw],('Sealed source changed',name)
 predecessor=load('predecessor').verify();raw=blob(DATA,PREFIX+'RAW/ENERGY23_RAW_V1.zip');custody=json.loads(blob(DATA,PREFIX+'RAW_CUSTODY.json'));assert H(raw)==custody['sha256'];output.parent.mkdir(parents=True,exist_ok=True);reports=[];seen=set()
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'));assert set(z.namelist())==set(mf['files'])|{'MANIFEST.json'}
  for n,pin in mf['files'].items():assert len(z.read(n))==pin['bytes'] and H(z.read(n))==pin['sha256']
  assert z.read('method/read_http.py').replace(b'\r\n',b'\n')==blob('HEAD','tests/nomacro_energy23/read_http.py')
  run=json.loads(z.read('audit/SCI_RUN_FINAL.json'));assert run['id']==48051544725 and run['head_sha']==SCIENCE and run['status']=='completed' and run['conclusion']=='success'
  jobs=json.loads(z.read('audit/SCI_JOBS_FINAL.json'))['jobs'];assert len(jobs)==4 and all(j['status']=='completed' and j['conclusion']=='success' for j in jobs)
  artifacts=json.loads(z.read('audit/SCI_HTTP_METADATA_FINAL.json'))['artifacts'];assert len(artifacts)==4
  for a in artifacts:
   assert a['workflow_run']['id']==run['id'] and a['workflow_run']['head_sha']==SCIENCE;body=z.read('audit/'+str(a['id'])+'.zip');pin=a['digest'].removeprefix('sha256:');assert H(body)==pin;q=load('read_http').read(body,a['id'],pin,output.parent/(output.stem+'-read-'+str(a['id'])));assert q==json.loads(z.read('audit/READ_HTTP_'+str(a['id'])+'.json'));assert q['actual_physical_binary_producer']=='15243a18e8e653907068ecd36c6ac343b697fb23' and q['compiler_executions']==q['model_executions']==0 and q['foreign_case_associations_refused_in_both_directions'];seen.add((q['host'],q['optimization']));reports.append(q)
  assert seen=={(host,opt) for host in ('Windows','Ubuntu') for opt in ('O0','O2')}
 local=blob(DATA,PREFIX+'RAW/ENERGY23_LOCAL_GASH_CHECKPOINT01.zip');assert H(local)=='bf18e5da077fa7f30c2bb3b31a1ddda0a7657102b60ee05d3bb9a07540dd692c'
 with zipfile.ZipFile(io.BytesIO(local)) as z:
  assert z.testzip() is None;lm=json.loads(z.read('MANIFEST.json'))
  for n,pin in lm['files'].items():assert len(z.read(n))==pin['bytes'] and H(z.read(n))==pin['sha256']
  q=json.loads(z.read('local/O2/native/GASH_RESULT.json'));assert q['actual_build_source']=='22011557b80e6be949aa9bacf3d723301f6433ae' and q['actual_original_Gash_table_retained'] and not q['native_four_context_Gash_qualification']
 result=dict(status='ACTUAL_CURRENT_ORIGINAL_GASH_PROFILE_RETAINED_BINARIES_COMPLETE_ENERGY_AND_COLD_FOUR_HOST_PASS',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),baseline=BASE,original_scientific_consumer=SCIENCE,original_scientific_run=48051544725,original_physical_binary_producer='15243a18e8e653907068ecd36c6ac343b697fb23',raw_data=DATA,raw_sha256=H(raw),reports=reports,actual_predecessor_custody=predecessor,qualified_for_declared_original_Gash_profile=True,all_production_SRC_app_default_and_old_owners_literal=True,actual_original_Gash_table_and_interception_owners=True,complete_external_energy_independent_of_closing_residuals=True,complete_native_cold_exact_within_each_context=True,no_cross_host_binary_ABI_claim=True,compiler_executions=0,model_executions=0,old_Braden_model_periods_repeated=0,whole_crop_application_energy_qualified=False,whole_snow_energy_qualified=False,whole_SWAP_energy_qualified=False,universal_private_water_crop_rollback_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_Gash_admitted=False,excluded_pair_actual_selections=0,excluded_pair_negative_selections=0);output.write_text(json.dumps(result,indent=2)+'\n');print(result['status']);return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();verify(a.output.resolve())
