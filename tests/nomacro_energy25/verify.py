"""Current composed E25 owner; unchanged physical source, genuine old evidence."""
import argparse,hashlib,io,json,re,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy25.source import check,tree,blob,git,BASE
from tests.nomacro_energy25.predecessor import verify as predecessor
from tests.nomacro_energy25.read_http import read,SCI
H=lambda b:hashlib.sha256(b).hexdigest()
DATA='d57e2893ff4f129b218080e9812f56b96ba0eb1b'
RAW='integration/nomacro-energy25/RAW/ENERGY25_RAW_V1.zip'
SHA='91d38ec1d182cb1b0000cb97112f612e5c6436db1bb37a8077cc1bc35305ea95'
SEAL='5b665db51e9cb7a4e450a47546110e6fcc24b465'
METADATA={'integration/nomacro-energy25/'+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
def publication_dependencies_unchanged():check();return True
def verify(output):
 scope=check();assert SEAL!='0'*40;git('merge-base','--is-ancestor',SEAL,'HEAD');sealed,current=tree(SEAL),tree('HEAD');ex={p.encode() for p in METADATA};assert set(sealed)-ex==set(current)-ex
 for raw,row in current.items():
  name=raw.decode()
  if name in METADATA:continue
  if name=='tests/nomacro_energy25/verify.py':
   normalize=lambda b:re.sub(br"(?m)^SEAL='[0-9a-f]{40}'$",b"SEAL='ACTUAL_ANCHOR'",b);assert normalize(blob('HEAD',name))==normalize(blob(SEAL,name))
  else:assert row==sealed[raw],('Sealed source changed',name)
 prior=predecessor();body=blob(DATA,RAW);assert H(body)==SHA;z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
 for name,p in mf['files'].items():b=z.read(name);assert len(b)==p['bytes'] and H(b)==p['sha256']
 for name in ('ledger.py','ownership.py','render_driver.py','helper.py','elf.py','coff.py'):assert z.read('method/'+name).replace(b'\r\n',b'\n')==blob('HEAD','tests/nomacro_energy25/'+name)
 original_reader=z.read('method/read_http.py').replace(b'\r\n',b'\n');old=b'Path(q[-1]).name';new=b"q[-1].replace('\\\\','/').rsplit('/',1)[-1]";assert original_reader.count(old)==1 and original_reader.replace(old,new,1)==blob('HEAD','tests/nomacro_energy25/read_http.py')
 api=json.loads(z.read('audit/SCI_NATIVE_API.json'));assert api['source']==SCI and api['run']==48086522684 and len(api['jobs'])==len(api['artifacts'])==4 and all(j['status']=='completed' and j['conclusion']=='success' for j in api['jobs']);output.parent.mkdir(parents=True,exist_ok=True);reports=[]
 for a in api['artifacts']:
  aid=a['id'];native=z.read('audit/'+str(aid)+'.zip');assert len(native)==a['size_in_bytes'];r=read(native,str(aid),a['digest'].split(':')[1],output.parent/('energy25-inspect-'+str(aid)));old=json.loads(z.read('inspection/'+str(aid)+'/RESULT.json'))
  # Original reports retain their actual Windows JSON bytes. New reader JSON
  # may use LF on Ubuntu. Check BOTH actual byte hashes and complete decoded
  # content before comparing the numerical observations. Never relabel a raw
  # byte digest as a cross-host content digest.
  actual=json.loads(json.dumps(r));expected=json.loads(json.dumps(old))
  for bottom,contexts in r['contexts'].items():
   for label,context in contexts.items():
    raw_old=z.read('inspection/'+str(aid)+'/bottom'+bottom+'-'+label+'/independent/RESULT.json');raw_new=(output.parent/('energy25-inspect-'+str(aid))/('bottom'+bottom+'-'+label)/'independent/RESULT.json').read_bytes()
    assert H(raw_old)==old['contexts'][bottom][label]['fresh_ledger_sha256'] and H(raw_new)==context['fresh_ledger_sha256']
    decoded=json.loads(raw_new);assert decoded==json.loads(raw_old)
    actual['contexts'][bottom][label].pop('fresh_ledger_sha256');expected['contexts'][bottom][label].pop('fresh_ledger_sha256')
    context.pop('fresh_ledger_sha256');context['independent_ledger_canonical_JSON_sha256']=H(json.dumps(decoded,sort_keys=True,separators=(',',':')).encode());context['both_reader_byte_serializations_and_complete_decoded_ledger_verified']=True
  # Readers record their real current source; original reports retain356301dc.
  assert {k:v for k,v in actual.items() if k!='actual_reader_source'}=={k:v for k,v in expected.items() if k!='actual_reader_source'}
  reports.append({k:v for k,v in r.items() if k!='inventory'})
 result=dict(status='ACTUAL_CURRENT_B1_SCRATCH_OWNERSHIP_PHYSICAL_ROLLBACK_AND_COMPLETE_WARM_ENERGY_PASS',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),baseline=BASE,scope=scope,closed_E24=prior,original_science_source=SCI,original_science_run=48086522684,raw_data=DATA,raw_sha256=SHA,independent_native_reports=reports,bounded_private_scratch_overwrite_ownership_qualified=True,strict_all_private_workspace_bytes_restored=False,all_production_physics_and_original_B1_literal=True,production_correction_justified=False,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,universal_private_water_crop_rollback_qualified=False,excluded_pair_actual_selections=0)
 output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ('scope','closed_E24','independent_native_reports')}));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();verify(a.output.resolve())
