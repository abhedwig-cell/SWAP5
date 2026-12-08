"""Current composed wet-crop owner; closed owners retain literal identities."""
import argparse,hashlib,importlib.util,io,json,re,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));H=lambda b:hashlib.sha256(b).hexdigest()
BASE='8bbe16b51e120527b56809f884e9ebe76083215b'
SCIENCE='15243a18e8e653907068ecd36c6ac343b697fb23'
DATA='b154ec055d51863fed87be504a56875e7f4f5e82'
DOCUMENTED='c9dded43fd40be8345764ad54813530483661f12'
SEAL='42131b2f855dfa03207a7972b98619cc99675efc'
PREFIX='integration/nomacro-energy22/';SELF='tests/nomacro_energy22/verify.py'
FCI='.github/workflows/fci-canonical.yml';PUBLICATION='tests/nomacro_drainage/frost_publication_scope.py'
HOOK='''if [[ -f tests/nomacro_energy22/verify.py ]]; then
            mkdir -p "$RUNNER_TEMP/modular-feedback"
            python3 -B tests/nomacro_energy22/verify.py --output "$RUNNER_TEMP/modular-feedback/nomacro-energy22.json"
          el'''
ARTIFACT='            ${{ runner.temp }}/modular-feedback/nomacro-energy22.json\n'
PUBLICATION_HOOK='''    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy22/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy22/verify.py'
        spec=importlib.util.spec_from_file_location('energy22_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
'''
METADATA={PREFIX+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
SHARED={'src/process/mod_dry_canopy_energy19.f90','src/process/mod_soil_canopy_energy20.f90'}
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def blob(ref,path):return git('cat-file','blob',ref+':'+path)
def tree(ref):return {name:header for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for header,name in [row.split(b'\t',1)]}
def load(name):
 spec=importlib.util.spec_from_file_location('energy22_owner_'+name,Path(__file__).with_name(name+'.py'));m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def preservation():
 assert not git('status','--porcelain=v1','--untracked-files=all') and not git('for-each-ref','--format=%(refname)','refs/replace');git('merge-base','--is-ancestor',BASE,'HEAD');old,current=tree(BASE),tree('HEAD')
 docs=json.loads(blob('HEAD',PREFIX+'DOC_SOURCE_INVERSES_V1.json'));assert docs['baseline']==BASE and len(docs['files'])==3;assert blob('HEAD',PREFIX+'DOC_SOURCE_INVERSES_V1.json')==blob(DOCUMENTED,PREFIX+'DOC_SOURCE_INVERSES_V1.json')
 from app.soil_energy22.render_leaf import render as leaf
 from app.soil_energy22.render_coupled import render as coupled
 for name,render in zip(sorted(SHARED),[leaf,coupled]):
  body,inverse=render();assert inverse['complete_inverse'] and blob('HEAD',name)==body==blob(SCIENCE,name)
 for raw,header in old.items():
  name=raw.decode()
  if name in SHARED:continue
  if name==FCI:
   text=blob('HEAD',name).decode();assert text.count(HOOK)==text.count(ARTIFACT)==1;assert text.replace(HOOK,'',1).replace(ARTIFACT,'',1)==blob(BASE,name).decode()
  elif name==PUBLICATION:
   text=blob('HEAD',name).decode();assert text.count(PUBLICATION_HOOK)==1 and text.replace(PUBLICATION_HOOK,'',1)==blob(BASE,name).decode()
  elif name in docs['files']:
   pin=docs['files'][name];before=blob(BASE,name);after=blob('HEAD',name);assert H(before)==pin['original_sha256'] and H(after)==pin['target_sha256'] and after==blob(DOCUMENTED,name);restored=after.decode().splitlines(keepends=True)
   for edit in reversed(pin['edits']):
    i,j=edit['new_start'],edit['new_end'];assert ''.join(restored[i:j])==edit['new'];restored[i:j]=edit['old'].splitlines(keepends=True)
   assert ''.join(restored).encode()==before
  else:assert current.get(raw)==header,('Undeclared actual predecessor change',name)
 for raw in set(current)-set(old):
  name=raw.decode();assert name=='.github/workflows/nomacro-energy22.yml' or name.startswith(('app/soil_energy22/','tests/nomacro_energy22/',PREFIX)),name
 for raw in tree(SCIENCE):
  name=raw.decode()
  if name.startswith(('app/soil_energy22/','tests/nomacro_energy22/')) or name=='.github/workflows/nomacro-energy22.yml':assert blob('HEAD',name)==blob(SCIENCE,name),name
 return True
def publication_dependencies_unchanged():preservation();return True
def checked_archive(data,path,pin=None):
 raw=blob(data,path)
 if pin:assert H(raw)==pin
 z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'));assert set(z.namelist())==set(mf['files'])|{'MANIFEST.json'}
 for n,p in mf['files'].items():assert len(z.read(n))==p['bytes'] and H(z.read(n))==p['sha256']
 return raw,z,mf
def verify(output):
 preservation();assert SEAL!='0'*40;git('merge-base','--is-ancestor',SEAL,'HEAD');sealed,current=tree(SEAL),tree('HEAD');ex={p.encode() for p in METADATA};assert set(sealed)-ex==set(current)-ex
 for raw,row in current.items():
  name=raw.decode()
  if name in METADATA:continue
  if name==SELF:
   normalize=lambda b:re.sub(br"(?m)^SEAL='[0-9a-f]{40}'$",b"SEAL='ACTUAL_ANCHOR'",b);assert normalize(blob('HEAD',name))==normalize(blob(SEAL,name))
  else:assert row==sealed[raw],('Sealed source changed',name)
 predecessor=load('predecessor').verify();custody=json.loads(blob(DATA,PREFIX+'RAW_CUSTODY.json'));raw,z,mf=checked_archive(DATA,PREFIX+'RAW/ENERGY22_RAW_V1.zip',custody['sha256']);assert mf['original_scientific_source']==SCIENCE and mf['original_scientific_run']==48043233104
 assert z.read('method/read_http.py').replace(b'\r\n',b'\n')==blob('HEAD','tests/nomacro_energy22/read_http.py')
 run=json.loads(z.read('audit/SCI_RUN_FINAL.json'));assert run['id']==48043233104 and run['head_sha']==SCIENCE and run['status']=='completed' and run['conclusion']=='success'
 jobs=json.loads(z.read('audit/SCI_JOBS_FINAL.json'))['jobs'];assert len(jobs)==4 and all(j['status']=='completed' and j['conclusion']=='success' for j in jobs)
 artifacts=json.loads(z.read('audit/SCI_HTTP_METADATA_FINAL.json'))['artifacts'];assert len(artifacts)==4;seen=set();reports=[];output.parent.mkdir(parents=True,exist_ok=True)
 for a in artifacts:
  assert a['workflow_run']['id']==run['id'] and a['workflow_run']['head_sha']==SCIENCE;body=z.read('audit/'+str(a['id'])+'.zip');pin=a['digest'].removeprefix('sha256:');assert H(body)==pin
  inspection=output.parent/(output.stem+'-read-'+str(a['id']));q=load('read_http').read(body,a['id'],pin,inspection);assert q==json.loads(z.read('audit/READ_HTTP_'+str(a['id'])+'.json'));assert q['managed_refusals']==10 and q['actual_late_leaf_refusals']==2 and q['actual_wet_coupled_refusals']==24 and q['complete_native_endpoint_bytes_exact'] and q['observations']['full']['actual_wet_frames']>0;seen.add((q['host'],q['optimization']));reports.append(q)
 assert seen=={(host,opt) for host in ('Windows','Ubuntu') for opt in ('O0','O2')}
 local=mf['local_checkpoint'];_,localz,localmf=checked_archive(local['data'],local['path'],local['sha256']);roles=json.loads(localz.read('SCIENTIFIC_ROLES.json'));assert set(roles)=={'v1','v2','rollback','setup'}
 r=json.loads(localz.read('local/O2/v2/rollback/RESULT.json'));assert r['managed_refusals']==10 and r['late_leaf_refusals']==2 and r['production_source_recompiles']==r['original_legacy_compiles']==0
 for path in ('RAW/ENERGY22_ORIGINAL_PARTITION_V1.zip','RAW/ENERGY22_COMPONENT_CHECKPOINT01.zip','RAW/ENERGY22_COUPLED_CHECKPOINT01.zip'):checked_archive(DATA,PREFIX+path)
 result=dict(status='ACTUAL_CURRENT_INSTANTANEOUS_WET_BRADEN_CROP_COMPLETE_ENERGY_POST_B1_ROLLBACK_FOUR_HOST_PASS',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),baseline=BASE,original_scientific_source=SCIENCE,original_scientific_run=48043233104,raw_data=DATA,raw_sha256=H(raw),reports=reports,actual_predecessor_custody=predecessor,qualified_for_declared_original_instantaneous_Braden_model=True,original_Gash_application_qualified=False,original_default_release_and_B1_source_unchanged=True,old_scientific_owners_literal=True,actual_original_root_and_interception_owners=True,complete_external_ledger_independent_of_closing_residuals=True,complete_native_cold_exact_within_each_host=True,no_cross_host_binary_ABI_claim=True,compiler_executions=0,model_executions=0,whole_crop_application_energy_qualified=False,whole_snow_energy_qualified=False,whole_SWAP_energy_qualified=False,universal_private_water_crop_rollback_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0,excluded_pair_negative_selections=0)
 output.write_text(json.dumps(result,indent=2)+'\n');print(result['status']);return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();verify(a.output.resolve())
