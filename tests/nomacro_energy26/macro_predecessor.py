"""Preserve actual finalized macro C/S/M custody without replaying its owner."""
import io,json,zipfile
from tests.nomacro_energy26.source import blob,git,BASE,H
CODE='876c2682797a145d4683c62c7bee2d4a3f835474'
def verify():
 prefix='integration/macro-release06/';receipt=json.loads(blob(BASE,prefix+'CANONICAL_ADMISSION_RECEIPT.json'));status=json.loads(blob(BASE,prefix+'STATUS.json'))
 assert receipt['actual_canonical_merge']==CODE and receipt['candidate']=='f7c67db25d19b12ea8c34473bfb8706e8cc406c0' and receipt['genuine_synthetic']=='ff34a46ba0b4df247b10a4bfc0cbfa2231846869'
 assert receipt['MACRO_RELEASE_READY'] and status['MACRO_RELEASE_READY'] and receipt['MACRO_HISTORICAL_SCIENTIFIC_EQUIVALENCE']=='NOT_QUALIFIED'
 actors={'C':receipt['candidate'],'S':receipt['genuine_synthetic'],'M':CODE}
 for actor,sha in actors.items():assert git('rev-parse',sha+'^{tree}').decode().strip()==receipt['identical_C_S_M_tree']
 for actor in ('S','M'):assert git('show','-s','--format=%P',actors[actor]).decode().split()==[receipt['canonical_parent'],actors['C']]
 allowed={prefix+n for n in ('STATUS.json','CONTINUATION_STATE.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}|{'docs/status-a/'+n for n in ('CURRENT_STATUS.md','CURRENT_ARCHITECTURE.md','TRACEABILITY.md')}
 assert set(git('diff','--name-only',CODE,BASE).decode().splitlines())==allowed
 custody=receipt['admission_raw'];assert custody['data_commit']=='e07480b67dc8b8bccb0c1467ed6e80ea8c9de5de' and custody['sha256']=='48d24a1200360549a72fd52df065d678cc4626e79a36f19ece347334f2f79faa'
 body=blob(custody['data_commit'],custody['archive']);assert len(body)==custody['bytes'] and H(body)==custody['sha256'];z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None;mf=json.loads(z.read('manifest.json'));files={}
 for p in mf['files']:
  b=z.read(p['member']);assert H(b)==p['sha256'] and len(b)==p['bytes'];files[p['path']]=b
 reports={}
 for actor,sha in actors.items():
  r=json.loads(files['owner-'+actor+'001/source.json']);assert r['actual_head']==sha and r['actual_tree']==receipt['identical_C_S_M_tree'] and r['qualified_candidate'] and r['compiler_compilations']==r['model_calls']==0
  science=r['science'];assert science['complete'] and science['data_commit']==receipt['full_science_data'] and science['compiler_compilations']==science['model_calls']==0
  assert science['all_four_whole_component_and_total_balances_closed'] and science['own_cold_and_complete_output_exact'] and science['original_HTTP_source_and_interfaces_independently_read'] and science['cross_host_not_bitwise_native'];reports[actor]=r
 for actor,api_name in [('S','admission/PR1920-S-ARTIFACTS.json'),('M','admission/PR1920-M-FCI-ARTIFACTS.json')]:
  archive=files['admission/PR1920-'+actor+'-FCI.zip'];api=json.loads(files[api_name]);assert any(a['size_in_bytes']==len(archive) and a['digest']=='sha256:'+H(archive) for a in api['artifacts'])
  h=zipfile.ZipFile(io.BytesIO(archive));actual=json.loads(h.read('modular-feedback/macro-release06.json'));expected=reports[actor]
  assert {k:v for k,v in actual.items() if k!='science'}=={k:v for k,v in expected.items() if k!='science'}
  assert {k:v for k,v in actual['science'].items() if k!='reader_commands'}=={k:v for k,v in expected['science'].items() if k!='reader_commands'}
  # Transport/executable roots differ between original CI and local readers.
  # Keep both actual serialized records; require all actual reader calls0.
  assert all(q['returncode']==0 for report in (actual,expected) for q in report['science']['reader_commands'])
 for opt,post in receipt['canonical_postimage'].items():assert post['actual_head']==CODE and post['optimization']==opt and post['compiler_calls']==post['model_calls']==0 and post['own_cold_full_native_history_exact'] and post['accepted_output_rollback_retry_and_independent_hot_cold']
 return dict(status='ACTUAL_CLOSED_MACRO06_C_S_M_HTTP_AND_BOUNDED_CANONICAL_POSTIMAGE_REUSED',code_receipt=receipt,admission_raw_sha256=H(body),macro_default_nonmacro_numerical_bodies_preserved_by_separate_current_inverse=True,closed_owner_replayed=False,source_heads_projected=False,compiler_executions=0,model_executions=0,macro_historical_scientific_equivalence='NOT_QUALIFIED')
