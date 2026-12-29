"""Current selection guard; preserve every admitted predecessor byte literally."""
import json,os,subprocess
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
R=Path(__file__).resolve().parents[2];BASE='bdff1dcb05c07c869a5801c271e8ae3a2645151e';LOCAL='205dd5729d7881bc875dbfc807fcbb4e867ce818';SELECT='tests/nomacro_science104/SELECT_NATIVE104.json'
def tree(ref):return {p.decode():v.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}
def scope():
 actor=git('rev-parse','HEAD').decode().strip();s=json.loads((R/SELECT).read_bytes());assert s['baseline']==BASE and s['local_qualified_source']==LOCAL and not git('status','--porcelain') and not git('for-each-ref','--format=%(refname)','refs/replace')
 needed=[BASE,LOCAL,s['qualified_parent'],s['local104']['data'],'3855c56fd53bc804511a314b3e849be69b36f145']
 if os.environ.get('GITHUB_ACTIONS')=='true':
  absent=[v for v in needed if subprocess.run(['git','cat-file','-e',v+'^{commit}'],cwd=R,capture_output=True,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'}).returncode]
  if absent:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',*absent],cwd=R,check=True)
 assert git('show','-s','--format=%P',actor).decode().split()==[s['qualified_parent']]
 assert git('diff','--name-only',s['qualified_parent'],actor).decode().splitlines()==[SELECT]
 before,now=tree(BASE),tree(actor);changed={p for p in set(before)|set(now) if before.get(p)!=now.get(p)}
 assert changed==set(s['source_sha256'])|{SELECT}
 assert all(p.startswith(('tests/nomacro_science104/','integration/nomacro-science104/')) or p=='.github/workflows/nomacro-science104.yml' for p in changed)
 for p,body in blobs(actor,sorted(s['source_sha256'])).items():assert H(body)==s['source_sha256'][p]
 for p in ['app','src','reference']:assert git('rev-parse',actor+':'+p)==git('rev-parse',BASE+':'+p)
 a=RetainedArchive(s['local104']);q=a.manifest['local_qualification'];assert q['status']=='SCIENCE104_TWO_LOCAL_CURRENT_PUBLIC_FIXED_ORIGIN_ENERGY_AND_NATIVE_COLD_PASS' and q['model_children']==8 and q['logical_model_calls']==4
 representations=[]
 for opt in ['O0','O2']:
  context=q['contexts'][opt];assert context['controls']==7 and context['actual_model_child_processes']==4 and context['logical_model_calls']==2 and context['compiler_executions']==0 and context['raw_physical_cold_suffix_exact']
  meta=json.loads(a.read('local-'+opt+'/build/energy/BUILD.json'));expected={**meta['sources'],**meta['runtime_sources']}
  assert meta['water_acceptance']['policy']=='energy-cell-stock-v1'
  for path,body in blobs(actor,sorted(expected)).items():
   lf=body.replace(b'\r\n',b'\n');candidates={'Git body':body,'LF':lf,'CRLF expansion':lf.replace(b'\n',b'\r\n')};matched=[name for name,value in candidates.items() if H(value)==expected[path]];assert matched,('Changed local compiled physical dependency',path)
   assert (R/path).read_bytes().replace(b'\r\n',b'\n')==lf
   representations.append(dict(optimization=opt,path=path,actual_Git_sha256=H(body),local_compile_body_sha256=expected[path],verified_decode_recipe=matched[0]))
 assert s['whole_SWAP_energy_qualified'] is False and s['excluded_pair_actual_selections']==0
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 return actor,s,dict(status='NATIVE104_WHOLE_CURRENT_SOURCE_AND_ORIGINAL_LOCAL_COMPOSITION_PASS',representations=representations,all_admitted_app_src_reference_and_closed_owners_literal=True,old_closed_owners_executed=False,model_executions=0,compiler_executions=0)
