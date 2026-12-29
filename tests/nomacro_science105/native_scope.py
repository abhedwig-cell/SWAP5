"""Actual current source and unchanged physical/default release dependency guard."""
import json,os,subprocess
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from app.soil_energy105 import private_source,bridge_source
from tests.nomacro_science105.driver_source import render as driver
BASE='3a0420f465d29ef5642459925303239aa8b5434c';SELECT='tests/nomacro_science105/SELECT_NATIVE105.json';R=Path(__file__).resolve().parents[2]

def tree(ref):return {p.decode():v.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}

def scope():
 actor=git('rev-parse','HEAD').decode().strip();s=json.loads((R/SELECT).read_bytes());assert s['baseline']==BASE and not git('status','--porcelain') and not git('for-each-ref','--format=%(refname)','refs/replace')
 needed=[BASE,s['local_qualified_source'],s['qualified_parent'],s['local105']['data'],'630405e46cb25e3f336b53375c2ab93ffaf43a81']
 if os.environ.get('GITHUB_ACTIONS')=='true':
  absent=[v for v in needed if subprocess.run(['git','cat-file','-e',v+'^{commit}'],cwd=R,capture_output=True,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'}).returncode]
  if absent:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',*absent],cwd=R,check=True)
 assert git('show','-s','--format=%P',actor).decode().split()==[s['qualified_parent']]
 assert git('diff','--name-only',s['qualified_parent'],actor).decode().splitlines()==[SELECT]
 before,now=tree(BASE),tree(actor);changed={p for p in set(before)|set(now) if before.get(p)!=now.get(p)}
 assert changed==set(s['source_sha256'])|{SELECT}
 assert all(p.startswith(('app/soil_energy105/','tests/nomacro_science105/','integration/nomacro-science105/')) or p in ['app/soil_energy08/original_project.py','.github/workflows/nomacro-science105.yml'] for p in changed)
 for p,body in blobs(actor,sorted(s['source_sha256'])).items():assert H(body)==s['source_sha256'][p]
 for p in ['src','reference','app/hybrid_water']:assert git('rev-parse',actor+':'+p)==git('rev-parse',BASE+':'+p)
 a=RetainedArchive(s['local105']);q=a.manifest['local_qualification'];assert q['status']=='SCIENCE105_TWO_LOCAL_WARM_PRIVATE_B1_RESTORE_LITERAL_PRESERVATION_FULL_DECLARED_ENERGY_AND_COLD_PASS' and q['actual_thermal_driver_processes']==16 and q['actual_public_model_child_processes']==8
 generated,private_inverse=private_source.render();bridge,bridge_inverse=bridge_source.render();probe,driver_inverse=driver();representations=[]
 for opt in ['O0','O2']:
  c=q['contexts'][opt]['callback'];p=q['contexts'][opt]['public'];assert c['actual_thermal_driver_processes']==8 and p['qualification']['actual_model_child_processes']==4
  assert a.read('local-'+opt+'/callback/observed/temperature.f90')==generated and a.read('local-'+opt+'/callback/fixed/selected_private_temperature.f90')==bridge and a.read('local-'+opt+'/callback/caller/driver.f90')==probe
  for label in ['water-imbalance','cold-post-solve']:
   context=c['contexts'][label];assert context['corrected_private_changed_bytes_after_refusal']==0 and context['corrected_private_direct_retry_exact'] and context['original_private_payload_changed_bytes']>0 and context['snapshot_import_corruption_controls']==2
  meta=json.loads(a.read('local-'+opt+'/public/build/energy/BUILD.json'));expected={**meta['sources'],**meta['runtime_sources']}
  # Native orchestration/input helpers are added after local qualification;
  # the selected public implementation and compiled physical dependencies match.
  for path,body in blobs(actor,sorted(expected)).items():
   lf=body.replace(b'\r\n',b'\n');forms={'Git body':body,'LF':lf,'CRLF expansion':lf.replace(b'\n',b'\r\n')};matched=[name for name,value in forms.items() if H(value)==expected[path]];assert matched,('Changed local selected public dependency',path)
   assert (R/path).read_bytes().replace(b'\r\n',b'\n')==lf;representations.append(dict(optimization=opt,path=path,actual_Git_sha256=H(body),local_compile_body_sha256=expected[path],verified_decode_recipe=matched[0]))
 assert s['whole_SWAP_energy_qualified'] is False and s['excluded_pair_actual_selections']==0
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 return actor,dict(status='NATIVE105_CURRENT_SOURCE_LOCAL_PRIVATE_TRANSACTION_AND_PHYSICAL_PRESERVATION_PASS',representations=representations,all_admitted_src_reference_default_water_and_closed_owners_literal=True,new_explicit_energy_builder_delta_bound=True,old_closed_owners_executed=False,model_executions=0,compiler_executions=0)
