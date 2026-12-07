"""Actual current source/evidence owner; exact predecessor plus separately qualified physics."""
from pathlib import Path
import argparse,hashlib,io,json,os,re,subprocess,sys,zipfile
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(Path(__file__).parent))
import read_http
BASE='903b5720defd8a175d4a96cfbb84fadd855c8eb8'
DATA='a77f85171066d75ca53c90da80a26b83e829ffc1'
SOURCE_SEAL='99807623c7c5b06a154f682c64ac4628f818938b'
P='integration/nomacro-energy08/'
SELF='tests/nomacro_energy08/verify.py';FCI='.github/workflows/fci-canonical.yml'
HOOK='''if [[ -f tests/nomacro_energy08/verify_current.py ]]; then
            mkdir -p "$RUNNER_TEMP/modular-feedback"
            python3 -B tests/nomacro_energy08/verify_current.py --output "$RUNNER_TEMP/modular-feedback/nomacro-energy08-current.json"
          el'''
ARTIFACT='            ${{ runner.temp }}/modular-feedback/nomacro-energy08-current.json\n'
FSI_WORKFLOW='.github/workflows/fci58p-fsi35-postimage-reconciliation.yml'
OLD_FSI_CHECKOUT='''            /*
            !/integration/**/*.zip
            !/integration/**/*.zip.part*
'''
NEW_FSI_CHECKOUT='''            /src/
            /tests/fci/
            /tests/fsi/
            /tests/support/
            /tests/nomacro_energy08/
            /integration/nomacro-energy08/*.json
            /integration/f-ci/nomacro-complete01/*.json
            /integration/f-ci/nomacro-complete01/*D12*.txt
            /integration/f-ci/nomacro-complete01/CANONICAL_LEGACY_FSI35_ORIGINAL_STUB_INTERFACE_V1.f90
            /integration/audits/FCI93_NON_M1_COMPILE_DEPENDENCIES_20261011.json
            /integration/m1/M1_C3_FINAL_WHOLE_HUPSEL_TYPED_ADAPTER_QUALIFICATION.json
'''
PUBLICATION='tests/nomacro_drainage/frost_publication_scope.py'
FSI35='tests/fci/verify_fsi35_macro_gated_successor.py'
FSI35_HOOK=''' if (ROOT/'tests/nomacro_energy08/fsi35_preservation.py').exists():
  import runpy
  return runpy.run_path(str(ROOT/'tests/nomacro_energy08/fsi35_preservation.py'))['verified_successor'](prior)
'''
VAPOR_GATE=''' if selected.get('SWHEA')!=1:raise ValueError('Energy08 original bridge requires active numerical soil heat')
 from hydraulic_vapor import selection as vapor_selection
 if vapor_selection(case,selected,True) is not None:raise ValueError('Energy08 sensible liquid/dry-gas domain excludes active vapor and latent energy')
'''
PUBLICATION_HOOK='''    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy08/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy08/verify.py'
        spec=importlib.util.spec_from_file_location('energy08_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
'''
PREFIXES=('app/soil_energy08/','tests/nomacro_energy08/','reference/soil-energy08/','integration/nomacro-energy08/','tests/nomacro_science07/','integration/nomacro-science07/')
EXACT={'src/process/mod_soil_energy08.f90','.github/workflows/nomacro-energy08.yml'}
METADATA={P+n for n in ['STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']}
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def blob(ref,path):return git('cat-file','blob',ref+':'+path)
def tree(ref):return {name:header for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for header,name in [row.split(b'\t',1)]}
def preservation():
 assert not git('status','--porcelain=v1','--untracked-files=all');assert not git('for-each-ref','--format=%(refname)','refs/replace')
 git('merge-base','--is-ancestor',BASE,'HEAD');added=[]
 for row in git('diff','--name-status',BASE,'HEAD').decode().splitlines():
  status,name=row.split('\t')
  if name==FCI:
   body=blob('HEAD',name).decode();assert status=='M' and body.count(HOOK)==body.count(ARTIFACT)==1
   assert body.replace(HOOK,'',1).replace(ARTIFACT,'',1)==blob(BASE,name).decode()
  elif name==PUBLICATION:
   body=blob('HEAD',name).decode();assert status=='M' and body.count(PUBLICATION_HOOK)==1
   assert body.replace(PUBLICATION_HOOK,'',1)==blob(BASE,name).decode()
  elif name==FSI35:
   body=blob('HEAD',name).decode();assert status=='M' and body.count(FSI35_HOOK)==1
   assert body.replace(FSI35_HOOK,'',1)==blob(BASE,name).decode()
  elif name==FSI_WORKFLOW:
   body=blob('HEAD',name).decode();assert status=='M' and body.count(NEW_FSI_CHECKOUT)==1
   assert body.replace(NEW_FSI_CHECKOUT,OLD_FSI_CHECKOUT,1)==blob(BASE,name).decode()
  elif status=='M' and (name.startswith(('tests/nomacro_energy08/',P)) or name in ('app/soil_energy08/original_project.py','app/soil_energy08/README.md')):added.append(name)
  else:assert status=='A' and (name in EXACT or name.startswith(PREFIXES)),row;added.append(name)
 return added

def publication_dependencies_unchanged():
 preservation()
 # Entire old source, caller, provider, parameter and publication trees are
 # literal. The one new numerical module has a unique name and no old caller.
 assert not git('diff',BASE,'HEAD','--','src','tests/publication','docs/publication','docs/publications','docs/verification','docs/performance/evidence','tools/vq','tools/solute','app/solute_column','app/solute_project')
 return True

def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();added=preservation()
 assert SOURCE_SEAL!='0'*40;git('merge-base','--is-ancestor',SOURCE_SEAL,'HEAD')
 current,sealed=tree('HEAD'),tree(SOURCE_SEAL)
 assert set(current)-{n.encode() for n in METADATA}==set(sealed)-{n.encode() for n in METADATA}
 for raw,row in current.items():
  name=raw.decode()
  if name in METADATA:continue
  if name==SELF:
   normalize=lambda b:re.sub(br"(?m)^SOURCE_SEAL='[0-9a-f]{40}'$",b"SOURCE_SEAL='ACTUAL_ANCHOR'",b)
   assert normalize(blob('HEAD',name))==normalize(blob(SOURCE_SEAL,name))
  else:assert row==sealed[raw],('Sealed source changed',name)
 # Runtime/solver code must not import scientific test/reference implementations.
 for name in added:
  if name.startswith('app/soil_energy08/') or name=='src/process/mod_soil_energy08.f90':
   body=blob('HEAD',name).lower();assert b'tests/' not in body and b'soil-energy08/oracle' not in body
 # The accepted physical application code is literal after removing only the
 # added fail-closed eligibility check. Its original no-vapor case stays exact.
 adapter='app/soil_energy08/original_project.py';body=blob('HEAD',adapter).decode()
 assert body.count(VAPOR_GATE)==1 and body.replace(VAPOR_GATE,'',1)==blob('0061c3a656bbf535550aafb36e84460e6d12c15a',adapter).decode()
 a.output.parent.mkdir(parents=True,exist_ok=True);work=a.output.parent/'energy08-read';work.mkdir(exist_ok=False)
 custody=json.loads(blob(DATA,P+'RAW_CUSTODY.json'));contexts=[];member_count=0
 for name,pin in custody['files'].items():
  body=blob(DATA,P+name);assert H(body)==pin['sha256'] and len(body)==pin['bytes']
  if name.endswith('.zip'):
   with zipfile.ZipFile(io.BytesIO(body)) as z:
    assert z.testzip() is None;member_count+=len(z.namelist())
    if name.endswith('ENERGY08_LOCAL_RAW_V1.zip'):
     m=json.loads(z.read('MANIFEST.json'));assert set(z.namelist())==set(m['files'])|{'MANIFEST.json'}
     for n,pin in m['files'].items():b=z.read(n);assert H(b)==pin['sha256'] and len(b)==pin['bytes']
     assert json.loads(z.read('ORIGINAL_REUSE.json'))['status']=='PASS'
     for opt in ['O0','O2']:
      assert json.loads(z.read('application-'+opt+'-v4/RESULT.json'))['status']=='PASS'
      assert json.loads(z.read('internal-'+opt+'-v2/RESULT.json'))['status']=='PASS'
  if name.startswith('RAW/http-final/'):
   target=work/Path(name).name;target.write_bytes(body)
 for path in sorted(work.glob('*.zip')):contexts.append(read_http.check(path,work/(path.stem+'-read')))
 assert len(contexts)==4
 from frontend import check as frontend_check
 frontend=frontend_check(work/'frontend-refusals')
 # Original science07 remains an immutable source/data chain, not a new HEAD.
 old=blob('fffd066361d6cd2621e82354d119f16c286803f3','integration/nomacro-science07/SCIENCE07_ORIGINAL_LOCAL_RESIDUAL_ENERGY_AND_INTERNAL_REFUSAL_RAW_V1.zip')
 assert H(old)=='0bc7e5819bdbdc1cba68cd11abecc2b85ac9f9c4c30e084ee35a53849aba460d'
 result=dict(status='CURRENT_SOURCE_AND_INDEPENDENT_FOUR_HOST_SOIL_ENERGY_PASS',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),predecessor=BASE,predecessor_files_literal_except_declared_dispatch_insertions=True,predecessor_other_scientific_bodies_literal=True,current_energy_owner_reconciled=True,source_or_HEAD_projected=False,data_commit=DATA,all_raw_archive_members_CRC_checked=member_count,independent_contexts=contexts,model_executions=0,compiler_executions=0,legacy_B1_changed=False,whole_SWAP_energy_qualified=False,whole_historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_tillage_bottom9_model_and_negative_selections=0)
 result['active_vapor_frontend_refusal']=frontend;result['original_application_physical_code_exact_after_one_refusal_guard']=True
 a.output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(result['status'])
if __name__=='__main__':main()
