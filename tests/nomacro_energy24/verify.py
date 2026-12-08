"""Current composed finite Rutter owner; original admission identities remain literal."""
import argparse,hashlib,importlib.util,io,json,re,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));H=lambda b:hashlib.sha256(b).hexdigest()
BASE='ddf0016abd58355020553e1738301700d71d5428'
SCIENCE='9a801a7e0fcb687f9c561612b8551f6c002a53a1'
DATA='8539a2462579f317f682fd06612713daddde7133'
DOCUMENTED='5eafe76139e58eddd9b41d45fe6bd9ca10daf420'
SEAL='0000000000000000000000000000000000000000'
PREFIX='integration/nomacro-energy24/';SELF='tests/nomacro_energy24/verify.py';FCI='.github/workflows/fci-canonical.yml';PUBLICATION='tests/nomacro_drainage/frost_publication_scope.py'
HOOK='''if [[ -f tests/nomacro_energy24/verify.py ]]; then
            mkdir -p "$RUNNER_TEMP/modular-feedback"
            python3 -B tests/nomacro_energy24/verify.py --output "$RUNNER_TEMP/modular-feedback/nomacro-energy24.json"
          el'''
ARTIFACT='            ${{ runner.temp }}/modular-feedback/nomacro-energy24.json\n'
PUBLICATION_HOOK='''    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy24/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy24/verify.py'
        spec=importlib.util.spec_from_file_location('energy24_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
'''
METADATA={PREFIX+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
SHARED={'src/process/mod_dry_canopy_energy19.f90','src/process/mod_soil_canopy_energy20.f90','app/soil_energy22/components.py'}
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def blob(ref,path):return git('cat-file','blob',ref+':'+path)
def tree(ref):return {name:header for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for header,name in [row.split(b'\t',1)]}
def load(name):
 spec=importlib.util.spec_from_file_location('energy24_owner_'+name,Path(__file__).with_name(name+'.py'));m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def preservation():
 assert not git('status','--porcelain=v1','--untracked-files=all') and not git('for-each-ref','--format=%(refname)','refs/replace');git('merge-base','--is-ancestor',BASE,'HEAD');old,current=tree(BASE),tree('HEAD');docs=json.loads(blob('HEAD',PREFIX+'DOC_SOURCE_INVERSES_V1.json'));assert docs['baseline']==BASE and len(docs['files'])==3 and blob('HEAD',PREFIX+'DOC_SOURCE_INVERSES_V1.json')==blob(DOCUMENTED,PREFIX+'DOC_SOURCE_INVERSES_V1.json')
 for raw,header in old.items():
  name=raw.decode()
  if name in SHARED:assert blob('HEAD',name)==blob(SCIENCE,name),name
  elif name==FCI:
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
  name=raw.decode();assert name=='.github/workflows/nomacro-energy24.yml' or name.startswith(('app/soil_energy24/','tests/nomacro_energy24/',PREFIX)),name
 for raw in tree(SCIENCE):
  name=raw.decode()
  if name.startswith(('app/soil_energy24/','tests/nomacro_energy24/')) or name=='.github/workflows/nomacro-energy24.yml':assert blob('HEAD',name)==blob(SCIENCE,name),name
 # Inverse records are those exercised by the actual four native producer jobs.
 for name in ('LEAF_SOURCE_INVERSE_V1.json','COUPLED_SOURCE_INVERSE_V1.json'):assert blob('HEAD',PREFIX+name)==blob(SCIENCE,PREFIX+name)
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
 predecessor=load('predecessor').verify();raw=blob(DATA,PREFIX+'RAW/ENERGY24_RAW_V1.zip');custody=json.loads(blob(DATA,PREFIX+'RAW_CUSTODY.json'));assert H(raw)==custody['sha256'];output.parent.mkdir(parents=True,exist_ok=True);reports=[];seen=set()
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'));assert set(z.namelist())==set(mf['files'])|{'MANIFEST.json'}
  for name,pin in mf['files'].items():assert len(z.read(name))==pin['bytes'] and H(z.read(name))==pin['sha256']
  assert z.read('method/read_http.py').replace(b'\r\n',b'\n')==blob('HEAD','tests/nomacro_energy24/read_http.py')
  run=json.loads(z.read('audit/SCI_RUN_FINAL.json'));assert run['id']==48068971693 and run['head_sha']==SCIENCE and run['status']=='completed' and run['conclusion']=='success'
  jobs=json.loads(z.read('audit/SCI_JOBS_FINAL.json'))['jobs'];assert len(jobs)==4 and all(j['status']=='completed' and j['conclusion']=='success' for j in jobs)
  artifacts=json.loads(z.read('audit/SCI_HTTP_METADATA_FINAL.json'))['artifacts'];assert len(artifacts)==4;reader=load('read_http')
  for a in artifacts:
   aid=a['id'];body=z.read('audit/'+str(aid)+'.zip');pin=a['digest'].split(':')[1];assert len(body)==a['size_in_bytes'] and H(body)==pin
   report=reader.read(body,aid,pin,output.parent/('energy24-inspect-'+str(aid)))
   assert report==json.loads(z.read('audit/READ-'+str(aid)+'-v3.json'));seen.add((report['host'],report['optimization']));reports.append({k:v for k,v in report.items() if k!='files'})
 assert seen=={(host,opt) for host in ('Windows','Ubuntu') for opt in ('O0','O2')}
 result=dict(status='ACTUAL_CURRENT_FINITE_RUTTER_COMPLETE_ENERGY_POSITIVE_NATIVE_AND_B1_ROLLBACK_FOUR_HOST_PASS',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),baseline=BASE,original_scientific_source=SCIENCE,original_scientific_run=48068971693,raw_data=DATA,raw_sha256=custody['sha256'],predecessor=predecessor,independent_native_reports=reports,whole_current_predecessor_preserved_except_explicit_checked_components_and_dispatch=True,all_current_physical_bodies_match_actual_native_science=True,old_public_types_wrappers_and_numeric_bodies_preserved=True,old_compiled_dry_and_wet_callers_exact=True,all_actual_macro_compiled_dependencies_literal=True,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,universal_private_water_crop_rollback_qualified=False,excluded_pair_actual_selections=0)
 output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ('predecessor','independent_native_reports')}));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();verify(a.output.resolve())
