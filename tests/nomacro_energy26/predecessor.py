"""Reuse actual E25 admission and scratch ownership at its closed identity."""
import hashlib,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];BASE='ea434fb4c107e5c4c4556e8847ca5a7feaa212d2';H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def blob(ref,path):return git('cat-file','blob',ref+':'+path)
def verify():
 prefix='integration/nomacro-energy25/';receipt=json.loads(blob(BASE,prefix+'CANONICAL_ADMISSION_RECEIPT.json'));status=json.loads(blob(BASE,prefix+'STATUS.json'))
 assert receipt['canonical_admitted'] and receipt['actual_C_genuine_S_M_source_and_original_CI_HTTP_pass'] and status['qualified'] and status['canonical_admitted']
 assert receipt['C']=='78cfc29eafdc8b17ddd678ccbcc93b7abfda1a68' and receipt['S']=='a5c8e1ae3363f55b26e9e4faa239995bb81fc66f' and receipt['M']=='4323f93b76998c28ec25a79e97ad93d4024be144'
 for actor in ('C','S','M'):assert git('rev-parse',receipt[actor]+'^{tree}').decode().strip()==receipt['tree']
 for actor in ('S','M'):assert git('show','-s','--format=%P',receipt[actor]).decode().split()==[receipt['P'],receipt['C']]
 changes=git('diff','--name-only',receipt['M'],BASE).decode().splitlines();assert set(changes)=={prefix+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
 raw=blob('df3acdaca29bf4027211df613bab31cad1f86ab0',prefix+'AUDIT/ENERGY25_ADMISSION_RAW_V1.zip');assert H(raw)==receipt['admission_raw_sha256']=='89e0287ad7c41c8807c55d229ef270e7b35ac5558363d57ddd10600392faa868';z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
 for n,p in mf['files'].items():b=z.read(n);assert H(b)==p['sha256'] and len(b)==p['bytes']
 paths={'C':'audit/C2_ACTOR/C_SOURCE.json','S':'audit/S2_ACTOR/S_SOURCE.json','M':'audit/M_ACTOR/M_SOURCE.json'}
 for actor,path in paths.items():
  r=json.loads(z.read(path));assert r['actual_head']==receipt[actor] and r['actual_tree']==receipt['tree'] and r['compiler_executions']==r['model_executions']==0
 for role,actor in [('PR','S'),('canonical','M')]:
  record=receipt['source_HTTPs'][role];body=z.read('audit/'+str(record['artifact_id'])+'.zip');assert H(body)==record['sha256'];h=zipfile.ZipFile(io.BytesIO(body));member=h.read(record['member']);assert H(member)==record['member_sha256'] and json.loads(member)==json.loads(z.read(paths[actor]))
 assert receipt['bounded_private_scratch_overwrite_ownership_qualified'] and not receipt['strict_all_private_workspace_bytes_restored'] and not receipt['production_correction_justified']
 assert receipt['closed_E24_whole_period_and_cold_evidence_reused_at_original_identity'] and receipt['old_C1_FCI_reader_failure_retained']
 return dict(status='ACTUAL_CLOSED_E25_C_S_M_SCRATCH_OWNERSHIP_AND_OLD_FAILURE_ROLES_REUSED',code_receipt=receipt,admission_raw_sha256=H(raw),original_scientific_source=receipt['original_scientific_source'],original_compiled_evidence_relabelled=False,closed_owner_replayed=False,compiler_executions=0,model_executions=0)
