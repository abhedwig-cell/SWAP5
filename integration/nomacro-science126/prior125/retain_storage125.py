import json,pathlib,subprocess,sys
R=pathlib.Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import git,H
W=pathlib.Path(__file__).parent
frontier=json.loads((W/'FRONTIER_DATA_PIN125.json').read_bytes())
oldpin=json.loads(git('show',frontier['data']+':integration/nomacro-science125/SCIENCE124_FINAL_DATA_PIN.json'))
storage=json.loads((W/'COMPLETED_AUDIT124_POST_DELETE125.json').read_bytes())
assert storage['physical_directory_absent'] and storage['actual_post_delete_Git_file_reads']==492
recovery=dict(schema='SCIENCE125_CURRENT_FRONTIER_AND_SCIENCE124_ACTUAL_ADMISSION_RECOVERY_V1',
 actual_canonical='d56aaaaf513f9dc060477ff4697043370e2e30f0',
 actual_code_admission_PR=2116,actual_metadata_admission_PR=2117,
 bounded_warm_public_route_qualified_and_canonically_admitted=True,
 science124_final=oldpin,current_full_energy_frontier=frontier,completed_audit_cleanup=storage,
 current_physical_dependency='Only this small operational frontier audit and the owned checkout; finished124 inputs/results/HTTP/audit copies are no longer dependencies.',
 no_scientific_evidence_lost=True,whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False,
 original_frozen_material_full_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',
 practical_release_judgment='Prior RELEASE06 route preserved by actual current123 source/dependency review; no new general release/tag promotion.',
 remaining_full_energy_obligations='Current source-only finding confirms absent original independent phase inventory/law/coupling and complete crop material/reaction owners. Synthetic verification does not establish authentic field equivalence. No newly demonstrated B1 default defect justifies a patch.',
 source_only_frontier_not_a_scientific_PASS=True,root_task_active=True,root_task_finished=False,
 excluded_pair_actual_or_negative_model_selections=0)
(W/'ACTUAL_FINAL_RECOVERY125_V1.json').write_text(json.dumps(recovery,indent=2)+'\n')
files={p.name:p.read_bytes() for p in W.iterdir() if p.is_file()}
manifest=dict(schema='SCIENCE125_EXACT_FRONTIER_AND_COMPLETED_AUDIT_STORAGE_RECEIPTS_V1',
 files={n:dict(bytes=len(b),sha256=H(b)) for n,b in files.items()},root_task_active=True,no_new_scientific_qualification=True)
files['MANIFEST.json']=(json.dumps(manifest,indent=2)+'\n').encode()
ref='refs/heads/codex/nomacro-science125-frontier-storage-data-v1';assert not git('for-each-ref','--format=%(refname)',ref)
def g(*a,body=None):return subprocess.check_output(['git',*a],cwd=R,input=body)
blobs={n:g('hash-object','-w','--stdin',body=b).decode().strip() for n,b in files.items()}
tree=g('mktree',body=''.join('100644 blob '+blobs[n]+'\t'+n+'\n' for n in sorted(files)).encode()).decode().strip()
for d in ['nomacro-science125','integration']:tree=g('mktree',body=f'040000 tree {tree}\t{d}\n'.encode()).decode().strip()
data=g('commit-tree',tree,'-p',frontier['data'],'-p',oldpin['data'],body=b'Retain current full energy frontier, actual release124 recovery and exact492 file cleanup custody; root task stays active\n').decode().strip();g('update-ref',ref,data,'0'*40)
for n,b in files.items():assert g('cat-file','blob',data+':integration/nomacro-science125/'+n)==b
pin=dict(data=data,ref=ref,files={n:dict(path='integration/nomacro-science125/'+n,blob=blobs[n],bytes=len(b),sha256=H(b)) for n,b in files.items()},all_actual_Git_bytes_read_back=True)
(W/'STORAGE_RECOVERY_DATA_PIN125.json').write_text(json.dumps(pin,indent=2)+'\n');print(json.dumps(dict(data=data,ref=ref,files=len(files),all_actual_Git_bytes_read_back=True)))
