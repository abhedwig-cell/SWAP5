"""Whole dependency/source selection and literal scientific reuse, not old owners."""
import json,os,subprocess
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
R=Path(__file__).resolve().parents[2];BASE='5473e9a653f0f7c8e488c60721cc74c32f1d71a8';SELECT='tests/nomacro_science102/SELECT_NATIVE102.json'

def tree(ref):return {p.decode():v.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}

def scope():
 actor=git('rev-parse','HEAD').decode().strip();s=json.loads((R/SELECT).read_bytes());assert s['baseline']==BASE and not git('status','--porcelain') and not git('for-each-ref','--format=%(refname)','refs/replace')
 needed=[BASE,s['qualified_parent'],s['local102']['data'],s['original95']['data']]
 if 'first_native' in s:needed.append(s['first_native']['data'])
 if os.environ.get('GITHUB_ACTIONS')=='true':
  absent=[x for x in needed if subprocess.run(['git','cat-file','-e',x+'^{commit}'],cwd=R,capture_output=True,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'}).returncode]
  if absent:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',*absent],cwd=R,check=True)
 assert git('show','-s','--format=%P',actor).decode().split()==[s['qualified_parent']] and git('diff','--name-only',s['qualified_parent'],actor).decode().splitlines()==[SELECT]
 current,before=tree(actor),tree(BASE);changed={p for p in set(current)|set(before) if current.get(p)!=before.get(p)};assert changed==set(s['source_sha256'])|{SELECT}
 allowed={'app/soil_energy08/original_project.py','app/soil_energy08/water_acceptance.py','app/soil_energy08/README.md','.github/workflows/nomacro-science102.yml'}
 assert all(p in allowed or p.startswith(('tests/nomacro_science102/','integration/nomacro-science102/')) for p in s['source_sha256'])
 for path,body in blobs(actor,sorted(s['source_sha256'])).items():assert H(body)==s['source_sha256'][path]
 a=RetainedArchive(s['local102']);q=a.manifest['local_qualification'];assert q['status'].endswith('_PASS') and not q['native_four_qualified'] and not q['whole_SWAP_energy_qualified']
 representations=[]
 for opt in ['O0','O2']:
  local=q['contexts'][opt];assert local['controls']['count']==11 and local['logical_public_model_calls']==5 and local['actual_model_child_processes']==10 and local['probe']['full_declared_image_words']==15250
  m=json.loads(a.read('local-'+opt+'/build/energy/BUILD.json'));expected={**m['sources'],**m['runtime_sources']};bodies=blobs(actor,sorted(expected))
  for path,expected_sha in expected.items():
   body=bodies[path];lf=body.replace(b'\r\n',b'\n');candidates={'Git body':body,'LF':lf,'CRLF expansion':lf.replace(b'\n',b'\r\n')};matched=[name for name,b in candidates.items() if H(b)==expected_sha];assert matched,('Changed local qualified dependency beyond line-ending representation',path)
   actual=(R/path).read_bytes();assert actual.replace(b'\r\n',b'\n')==lf
   representations.append(dict(optimization=opt,path=path,actual_Git_sha256=H(body),local_compile_body_sha256=expected_sha,verified_local_decode_recipe=matched[0],current_native_worktree_sha256=H(actual),only_line_ending_representation_difference=H(actual)!=expected_sha))
 assert not s['whole_SWAP_energy_qualified'] and s['excluded_pair_actual_selections']==0
 assert git('rev-parse','HEAD').decode().strip()==actor and not git('status','--porcelain')
 return actor,s,dict(status='NATIVE102_WHOLE_SOURCE_AND_LOCAL_PHYSICAL_DEPENDENCIES_PASS',representations=representations,local_declared_model='LOCAL_DISPLACEMENT',original_counterflow_application_proof_not_projected=True,closed_source_or_science_owners_executed=False,compiler_executions=0,model_executions=0)
