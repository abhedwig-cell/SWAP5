"""Preserve actual first35 and native/public/failure roles once, without re-execution."""
from pathlib import Path
import hashlib,json,subprocess,zipfile
R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');E=Path(__file__).parent
W=E.parent;H=lambda b:hashlib.sha256(b).hexdigest();files={}
def add_tree(prefix,root):
 assert root.is_dir()
 for p in root.rglob('*'):
  if p.is_file():
   assert not p.is_symlink();files[prefix+'/'+p.relative_to(root).as_posix()]=p
for role in ['aquifer-exchange29-v1','aquifer-exchange29-native-v1','aquifer-exchange29-transactions-v1']:
 add_tree(role,E/role)
add_tree('inputs',W/'aquifer-exchange29-inputs-v1')
for opt in ['O0','O2']:
 root=W/('aquifer-exchange29-'+opt+'-v1')
 for name in ['soil-transfer','soil-transfer-v2','soil-transfer-v3','box-release-v3']:
  if (root/name).is_dir():add_tree('actual-compiled/'+opt+'/'+name,root/name)
 oracle=E/('aquifer-exchange29-original-input-oracle-'+opt+'-v1');add_tree('independent-TTUTIL/'+opt,oracle)
 record=json.loads((oracle/'RESULT.json').read_bytes());exe=Path(record['executable']);assert H(exe.read_bytes())==record['executable_sha256']
 files['independent-TTUTIL/'+opt+'/'+exe.name]=exe
for p in E.glob('AQUIFER_EXCHANGE29_*V*.json'):
 if p.is_file():files['observations/'+p.name]=p
members={};stem='AQUIFER_EXCHANGE29_WINDOWS_FIRST35_NATIVE_PUBLIC_AND_FAILURES_RAW_V1';target=E/(stem+'.zip')
with zipfile.ZipFile(target,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for name,p in sorted(files.items()):
  raw=p.read_bytes();z.writestr(name,raw);members[name]=dict(bytes=len(raw),sha256=H(raw))
 raw=Path(__file__).read_bytes();z.writestr('preservation-controller.py',raw);members['preservation-controller.py']=dict(bytes=len(raw),sha256=H(raw))
 for opt in ['O0','O2']:
  q=json.loads((E/('aquifer-exchange29-original-input-oracle-'+opt+'-v1/RESULT.json')).read_bytes());raw=subprocess.check_output(['git','show',q['actual_source']+':tests/nomacro_drainage/aquifer_exchange29_input_reference.f90'],cwd=R)
  assert H(raw)==q['actual_driver_raw_sha256'];name='independent-TTUTIL/'+opt+'/actual-compiled-driver.f90';z.writestr(name,raw);members[name]=dict(bytes=len(raw),sha256=H(raw))
with zipfile.ZipFile(target) as z:
 assert z.testzip() is None and len(z.namelist())==len(members)
 for name,item in members.items():
  raw=z.read(name);assert len(raw)==item['bytes'] and H(raw)==item['sha256']
raw=target.read_bytes();q=dict(status='ACTUAL_WINDOWS_FOUR_FIRST35_FULL_NATIVE_PUBLIC_AND_ORIGINAL_FAILURE_ROLES_PRESERVED_NOT_FULL_PERIOD_OR_CANONICAL_ADMISSION',actual_packaging_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip(),archive=target.name,bytes=len(raw),sha256=H(raw),members=members,actual_primary_producer='93f00eaa511e819108345bfac97a010deff94db7',actual_native_oracle_observer='a6d9cd95dd',full_source_identifiers_in_original_RESULT_records=True,actual_primary_days=140,actual_nonzero_soil_aquifer_exchange_days=70,actual_native_own_positives=8,actual_compiled_native_refusals=260,actual_public_transactions=4,actual_complete_public_native_endpoints=16,unchanged_model_periods_reexecuted=0,all_original_preflight_CASE_and_float_expectation_refusals_retained=True,no_input_or_native_or_producer_identities_rebound=True,canonical_admission=False)
(E/(stem+'.json')).write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');print(q['status'],len(raw),H(raw),len(members),flush=True)
