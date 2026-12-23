"""Reuse actual closed E24 admission and complete period evidence at its identity."""
import hashlib,io,json,zipfile
from tests.nomacro_energy25.source import git,blob,BASE
H=lambda b:hashlib.sha256(b).hexdigest()
def verify():
 prefix='integration/nomacro-energy24/';receipt=json.loads(blob(BASE,prefix+'CANONICAL_ADMISSION_RECEIPT.json'));status=json.loads(blob(BASE,prefix+'STATUS.json'));custody=json.loads(blob(BASE,prefix+'CI_CUSTODY.json'))
 assert receipt['canonical_admitted'] and receipt['actual_source_C_genuine_S_and_M_pass'] and status['qualified'] and status['canonical_admitted']
 assert receipt['C']=='22e1493b4fe8129833b102c9bf95a52efdcdbbf6' and receipt['S']=='e92069f2b7ee76adcb6b77b1d1961b709341ea95' and receipt['M']=='79fd267fd176c2886996a931fee88bec7f4af9cf'
 for name in ('C','S','M'):assert git('rev-parse',receipt[name]+'^{tree}').decode().strip()==receipt['tree']
 for name in ('S','M'):assert git('show','-s','--format=%P',receipt[name]).decode().split()==[receipt['P'],receipt['C']]
 changes=git('diff','--name-only',receipt['M'],BASE).decode().splitlines();assert set(changes)=={prefix+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
 raw=blob('11b518d640a645bab8b7168b0cd195c750f7bca5',prefix+'AUDIT/ENERGY24_ADMISSION_RAW_V1.zip');assert H(raw)==receipt['admission_raw_sha256']=='75207235876fb276e7757325ceda7211982c76779bb534a802c791f0372ef30d';z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
 for name,p in mf['files'].items():b=z.read(name);assert H(b)==p['sha256'] and len(b)==p['bytes']
 for actor in ('C','S','M'):
  r=json.loads(z.read('audit/'+actor+'_SOURCE.json'));assert r['actual_head']==receipt[actor] and r['actual_tree']==receipt['tree'] and r['compiler_executions']==r['model_executions']==0
 for role,actor in [('PR','S'),('canonical','M')]:
  record=custody['source_HTTPs'][role if role=='PR' else 'CANONICAL'];body=z.read('audit/'+str(record['artifact_id'])+'.zip');assert H(body)==record['sha256'];h=zipfile.ZipFile(io.BytesIO(body));r=json.loads(h.read(record['member']));assert r==json.loads(z.read('audit/'+actor+'_SOURCE.json'))
 period=json.loads(z.read('audit/PERIOD_INVENTORY_V1.json'))
 assert receipt['whole_period_endpoint_inventory_and_physical_interfaces_pass'] and float(receipt['maximum_absolute_period_residual_J_cm2'])<1e-9
 return dict(status='ACTUAL_CLOSED_E24_C_S_M_AND_UNCHANGED_FULL_PERIOD_EVIDENCE_REUSED',code_receipt=receipt,period_inventory=period,admission_raw_sha256=H(raw),original_scientific_source=receipt['original_scientific_source'],original_compiled_evidence_relabelled=False,closed_owner_replayed=False,compiler_executions=0,model_executions=0)
