"""Whole current native selection with unchanged admitted application and genuine local root evidence."""
import json,os,subprocess
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
R=Path(__file__).resolve().parents[2];BASE='be4eb8dd0beb8acf436974ef876ff854835d732d';QUALIFIED='ab28ab16aee61e66a5850ef34584b706cb491db5';SELECT='tests/nomacro_science103/SELECT_NATIVE103.json'
def tree(ref):return {p.decode():v.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}
def scope():
 actor=git('rev-parse','HEAD').decode().strip();s=json.loads((R/SELECT).read_bytes());assert s['baseline']==BASE and s['local_qualified_source']==QUALIFIED and not git('status','--porcelain') and not git('for-each-ref','--format=%(refname)','refs/replace')
 needed=[BASE,QUALIFIED,s['qualified_parent'],s['local103']['data'],s['first_local103']['data'],s['local102']['data']]
 if os.environ.get('GITHUB_ACTIONS')=='true':
  absent=[v for v in needed if subprocess.run(['git','cat-file','-e',v+'^{commit}'],cwd=R,capture_output=True,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'}).returncode]
  if absent:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',*absent],cwd=R,check=True)
 assert git('show','-s','--format=%P',actor).decode().split()==[s['qualified_parent']] and git('diff','--name-only',s['qualified_parent'],actor).decode().splitlines()==[SELECT]
 before,now,qualified=tree(BASE),tree(actor),tree(QUALIFIED);changed={p for p in set(before)|set(now) if before.get(p)!=now.get(p)};assert changed==set(s['source_sha256'])|{SELECT}
 assert all(p.startswith(('tests/nomacro_science103/','integration/nomacro-science103/')) or p=='.github/workflows/nomacro-science103.yml' for p in changed)
 for p,body in blobs(actor,sorted(s['source_sha256'])).items():assert H(body)==s['source_sha256'][p]
 for p,entry in qualified.items():
  if p.startswith('tests/nomacro_science103/'):assert now[p]==entry,('Changed qualified local root scientific dependency',p)
 for p in ['app','src','reference']:assert git('rev-parse',actor+':'+p)==git('rev-parse',BASE+':'+p)
 local=RetainedArchive(s['local103']);first=RetainedArchive(s['first_local103']);q=local.manifest['local_qualification'];assert q['status']=='SCIENCE103_LOCAL_O0_O2_ACTIVE_ROOT_SOIL_SENSIBLE_ENERGY_NATIVE_COLD_AND_OUTER_TRANSACTIONS_PASS' and q['cross_opt_exact_frame_pairs']==370 and q['cross_opt_unequal_frame_pairs']==0 and q['original_initialization_failure_actual_children']==2 and q['original_initialization_accepted_steps']==0 and q['original_prepare_refusals']==2 and q['original_cold_revision_wrapper_failure_preserved']
 representations=[]
 for opt,a,prefix in [('O0',first,'build-O0-qualified-root'),('O2',local,'local-O2/build')]:
  context=q['contexts'][opt];assert context['controls']['count']==6 and context['actual_model_child_processes']==8 and context['logical_public_model_calls']==4 and context['independent']['actual_positive_LAI_and_root_uptake'] and context['followup']['outer_transaction_discard_direct_retry_and_durable_accept_exact']
  meta=json.loads(a.read(prefix+'/energy/BUILD.json'));expected={**meta['sources'],**meta['runtime_sources']}
  for path,body in blobs(actor,sorted(expected)).items():
   lf=body.replace(b'\r\n',b'\n');candidates={'Git body':body,'LF':lf,'CRLF expansion':lf.replace(b'\n',b'\r\n')};matched=[name for name,value in candidates.items() if H(value)==expected[path]];assert matched,('Changed local compiled root physical dependency',path);actual=(R/path).read_bytes();assert actual.replace(b'\r\n',b'\n')==lf;representations.append(dict(optimization=opt,path=path,actual_Git_sha256=H(body),local_compile_body_sha256=expected[path],verified_decode_recipe=matched[0],current_native_worktree_sha256=H(actual)))
 assert type(s['whole_SWAP_energy_qualified']) is bool and s['whole_SWAP_energy_qualified'] is False and s['excluded_pair_actual_selections']==0
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');return actor,s,dict(status='NATIVE103_WHOLE_CURRENT_SOURCE_AND_GENUINE_LOCAL_ROOT_DEPENDENCIES_PASS',representations=representations,all_admitted_app_src_reference_and_closed_owners_literal=True,old_closed_source_or_science_owners_executed=False,compiler_executions=0,model_executions=0)
