"""Current composed crop-loss energy owner; genuine old/native identities stay fixed."""
import argparse,hashlib,io,json,re,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy26.source import check,tree,blob,git,BASE
from tests.nomacro_energy26.predecessor import verify as predecessor
from tests.nomacro_energy26.macro_predecessor import verify as macro_predecessor
from tests.nomacro_energy26.reconcile import verify as reconcile
from tests.nomacro_energy26.read_http import read,SCI
H=lambda b:hashlib.sha256(b).hexdigest()
DATA='74021602367e88d10f931eb6d0c9d34cdbd46e4c'
INDEX='integration/nomacro-energy26/RAW/ENERGY26_RAW_V1.zip.parts.json'
SHA='3b60078457cde97c1319a9044d736fe5fbe4b8633dd53338f914d0ae4d3da184'
SEAL='0000000000000000000000000000000000000000'
METADATA={'integration/nomacro-energy26/'+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
def publication_dependencies_unchanged():check();return True

def verify(output):
 scope=check();assert SEAL!='0'*40;git('merge-base','--is-ancestor',SEAL,'HEAD');sealed,current=tree(SEAL),tree('HEAD');ex={p.encode() for p in METADATA};assert set(sealed)-ex==set(current)-ex
 for raw,row in current.items():
  name=raw.decode()
  if name in METADATA:continue
  if name=='tests/nomacro_energy26/verify.py':
   normalize=lambda b:re.sub(br"(?m)^SEAL='[0-9a-f]{40}'$",b"SEAL='ACTUAL_ANCHOR'",b);assert normalize(blob('HEAD',name))==normalize(blob(SEAL,name))
  else:assert row==sealed[raw],('Sealed source changed',name)
 prior=predecessor();macro=macro_predecessor();index=json.loads(blob(DATA,INDEX));assert index['sha256']==SHA;parts=[]
 for p in index['parts']:
  b=blob(DATA,p['path']);assert len(b)==p['bytes'] and H(b)==p['sha256'];parts.append(b)
 body=b''.join(parts);assert len(body)==index['bytes'] and H(body)==SHA;z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
 for name,p in mf['files'].items():b=z.read(name);assert len(b)==p['bytes'] and H(b)==p['sha256']
 reconciliation=reconcile(z)
 for name in ('read_http.py','read_rollback.py','reference.py','finish_application.py','rollback.py','retained.py','portable.py','component.py','application.py','later_harvest.py'):assert z.read('method/'+name).replace(b'\r\n',b'\n')==blob('HEAD','tests/nomacro_energy26/'+name)
 for name in ('canopy_state.f90','integral_witness.f90','export_api.inc','original_project.py','render_runtime.py','render_state.py'):assert z.read('component/'+name).replace(b'\r\n',b'\n')==blob('HEAD','app/soil_energy26/'+name)
 api=json.loads(z.read('audit/SCI_NATIVE_API.json'));assert api['source']==SCI and api['run']==48118294324 and len(api['jobs'])==len(api['artifacts'])==4 and all(j['status']=='completed' and j['conclusion']=='success' for j in api['jobs'])
 output.parent.mkdir(parents=True,exist_ok=True);reports=[]
 for a in api['artifacts']:
  aid=str(a['id']);native=z.read('audit/'+aid+'.zip');assert len(native)==a['size_in_bytes'];r=read(native,aid,a['digest'].split(':')[1],output.parent/('energy26-inspect-'+aid));old=json.loads(z.read('inspection/'+aid+'/RESULT.json'))
  actual=json.loads(json.dumps(r));expected=json.loads(json.dumps(old))
  for bottom,contexts in r['rollback']['contexts'].items():
   for label,context in contexts.items():
    n='bottom'+bottom+'-'+label+'/independent/RESULT.json';raw_old=z.read('inspection/'+aid+'/rollback/'+n);raw_new=(output.parent/('energy26-inspect-'+aid)/'independent-rollback'/n).read_bytes()
    assert H(raw_old)==old['rollback']['contexts'][bottom][label]['fresh_ledger_sha256'] and H(raw_new)==context['fresh_ledger_sha256'];decoded=json.loads(raw_new);assert decoded==json.loads(raw_old)
    actual['rollback']['contexts'][bottom][label].pop('fresh_ledger_sha256');expected['rollback']['contexts'][bottom][label].pop('fresh_ledger_sha256')
    context.pop('fresh_ledger_sha256');context['independent_ledger_canonical_JSON_sha256']=H(json.dumps(decoded,sort_keys=True,separators=(',',':')).encode());context['both_actual_byte_hashes_and_full_decoded_content_verified']=True
  assert {k:v for k,v in actual.items() if k!='actual_reader_source'}=={k:v for k,v in expected.items() if k!='actual_reader_source'}
  reports.append({k:v for k,v in r.items() if k!='inventory'})
 maximum_period=max(abs(float(c['period']['period_energy_residual_J_cm2'])) for r in reports for a in r['applications'].values() for c in a.values());assert maximum_period<=1e-9
 result=dict(status='ACTUAL_CURRENT_COMPLETE_CANOPY_LIQUID_EXPORT_ENERGY_NATIVE_COLD_AND_HEAT_OWNER_ROLLBACK_PASS',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),baseline=BASE,scope=scope,closed_E25=prior,closed_macro06=macro,current_dependency_reconciliation=reconciliation,original_science_source=SCI,original_science_run=48118294324,raw_data=DATA,raw_parts_index=INDEX,raw_sha256=SHA,independent_native_reports=reports,maximum_absolute_period_residual_J_cm2=maximum_period,fixed_energy_gate_J_cm2='1e-9',bounded_capacity_and_observed_harvest_liquid_export_energy_qualified=True,complete_new_semantic_heat_owner_refusal_bytes=204,strict_all_private_B1_workspace_restored=False,all_previously_admitted_source_original_B1_and_defaults_literal=True,original_B1_numerical_correction_justified=False,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,universal_private_water_crop_rollback_qualified=False,excluded_pair_actual_selections=0)
 output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ('scope','closed_E25','closed_macro06','current_dependency_reconciliation','independent_native_reports')}));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();verify(a.output.resolve())
