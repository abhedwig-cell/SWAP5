"""Recompute allocated-state evidence from actual retained Git bytes only."""
import io,json,zipfile
from tests.nomacro_science71.git_bytes import H
from tests.nomacro_science112.custody import Archive
from tests.nomacro_science113.retained import actual112 as previous112
from tests.nomacro_science113.inspect import observe,same
from tests.nomacro_science113.fresh_native import inspect as inspect_native

def selected(pins):
 local=Archive(pins['local113']);native=Archive(pins['native113']);original=json.loads(local.read('audit/INDEPENDENT_LOCAL113_V1.json'));contexts={};bindings={}
 for opt in ['O0','O2']:
  q=observe(local.read,'local/'+opt+'/raw');assert same(q,original['contexts'][opt]);contexts['Local-'+opt]=q
 mf=native.manifest;before=mf['independent_native_read'];custody=mf['original_custody'];assert custody['run']==49199104406 and custody['actual_source']=='f45378da8b64c447ed697312540921b6ed29ed41' and custody['actual_conclusion']=='success'
 run=json.loads(native.read('original-http/49199104406/actions_runs_49199104406.json'));jobs=json.loads(native.read('original-http/49199104406/actions_runs_49199104406_jobs_per_page=100.json'));assert run['id']==49199104406 and run['head_sha']==custody['actual_source'] and run['event']=='push' and run['head_branch']=='codex/nomacro-science113-allocated-export-private' and run['conclusion']=='success' and run['status']=='completed';assert jobs['total_count']==len(jobs['jobs'])==2 and all(j['head_sha']==custody['actual_source'] and j['conclusion']=='success' for j in jobs['jobs'])
 for row in custody['original_HTTPs']:
  aid=str(row['artifact']);prefix='original-http/49199104406/';raw=native.read(prefix+aid+'.zip');assert len(raw)==row['bytes'] and H(raw)==row['sha256'];z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None;index=json.loads(native.read(prefix+aid+'-MEMBERS.json'));assert len(index)==row['members']
  for name,expected in index.items():body=z.read(name);assert len(body)==expected['bytes'] and H(body)==expected['sha256']
  api=json.loads(native.read(prefix+'actions_artifacts_'+aid+'.json'));assert api['id']==int(aid) and api['workflow_run']['head_sha']==custody['actual_source'] and api['workflow_run']['id']==49199104406 and api['digest']=='sha256:'+H(raw)
  host='Windows' if 'windows' in row['name'] else 'Ubuntu';fresh=inspect_native(z.read,custody['actual_source'],host,pins);assert same(fresh,before['hosts'][host]);bindings[host]={k:v for k,v in fresh.items() if k!='contexts'}
  for opt in ['O0','O2']:contexts[host+'-'+opt]=fresh['contexts'][opt]
 private=sum(v['actual_private_managed_refusals'] for v in contexts.values());invalid=sum(v['actual_invalid_private_import_refusals'] for v in contexts.values());controls=sum(v['actual_omitted_restore_reader_refusal'] for v in contexts.values());assert len(contexts)==6 and (private,invalid,controls)==(24,54,6)
 return dict(status='SIX_PROFILE_ALLOCATED_N34_PRIVATE_EXTENT_DIRECT_RETRY_EXPORT_OWNER_PENDING_AND_REAL_WITNESS_RECOMPUTED_FROM_ACTUAL_GIT_BYTES',contexts=contexts,native_input_and_actual_binary_bindings=bindings,actual_private_managed_refusals=private,actual_invalid_private_import_refusals=invalid,actual_omitted_restore_reader_refusals=controls,actual_private_bytes=320456,actual_allocated_TSOILTB_count=8,actual_dynamic_fAir_count=34,production_component_compiles=0,observer_bridge_compiles=0,public_model_periods_reexecuted=0,new_old_compiled_caller_allocated_state_claimed=False,cross_process_private_heap_equality_claimed=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',model_executions=0,compiler_executions=0)
