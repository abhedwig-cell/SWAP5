"""Current whole-source inverse and admitted predecessor custody, zero execution."""
import argparse,hashlib,importlib.util,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];BASE='c9684dfaa887d0761c069984b64a8f15b97749d9';DATA='b202993fcd9616ef7c5c6b7646428acfd490ddf3';H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def blob(ref,path):return git('cat-file','blob',ref+':'+path)
def checked_zip(path,sha):
 body=blob(DATA,path);assert H(body)==sha
 z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
 mf=json.loads(z.read('MANIFEST.json'))
 for n,pin in mf['files'].items():
  b=z.read(n);assert len(b)==pin['bytes'] and H(b)==pin['sha256']
 return z
def predecessor():
 prefix='integration/nomacro-energy19/'
 status=json.loads(blob(BASE,prefix+'STATUS.json'));assert status['canonical_admitted'] and status['qualified'] and not status['whole_SWAP_energy_qualified']
 receipt=json.loads(blob(BASE,prefix+'CANONICAL_ADMISSION_RECEIPT.json'));assert receipt['M']=='ebe0c6063a919ef58c648f21b55bc135037486d4'
 audit=checked_zip(prefix+'AUDIT/ENERGY19_ADMISSION_RAW_V1.zip','ea41dfcfa1e109d9333f4ef85be34fc8304e1e2d936882785ad7f463dc8a9dfc')
 for actor in ('C','S','M'):
  q=json.loads(audit.read('audit/'+actor+'_SOURCE.json'));assert q['actual_head']==receipt[actor] and q['actual_tree']==receipt['tree']
  assert git('rev-parse',receipt[actor]+'^{tree}').decode().strip()==receipt['tree']
 for label in ('PR','CANONICAL'):
  q=json.loads(audit.read('audit/'+label+'_SOURCE_HTTP_CUSTODY.json'));b=audit.read('audit/'+str(q['artifact_id'])+'.zip');assert H(b)==q['sha256']
  with zipfile.ZipFile(io.BytesIO(b)) as z:
   b=z.read(q['member']);assert H(b)==q['member_sha256'];q2=json.loads(b);assert q2['actual_head']==q['actual_head']
 checked_zip(prefix+'RAW/ENERGY19_RAW_V1.zip','7adfd4b26bbb9e71bca317de3d6880874c3f1b49bc8fac26a312e009de50f587')
 checked_zip(prefix+'RAW/ENERGY19_LOCAL_CHECKPOINT01.zip','c19174b2664c472c491234a508f3aa0a79ec2ef2673b2fd8d06bb5c616c6aae8')
 meta=checked_zip(prefix+'AUDIT/ENERGY19_METADATA_SCOPE_V1.zip','6f9526c9c5a2262b4f86c9e498ede68986c00f00d09c9b110a7cb6e0eece11f4')
 mf=json.loads(meta.read('MANIFEST.json'));assert mf['actors']['M']==BASE
 four={prefix+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
 assert set(git('diff','--name-only',receipt['M'],BASE).decode().splitlines())==four
 assert all(git('rev-parse',v+'^{tree}').decode().strip()==mf['tree'] for v in mf['actors'].values())
 final=blob(DATA,prefix+'AUDIT/ENERGY19_FINAL_RESOURCE_RECEIPT_V1.json');assert H(final)=='67d414dca2181852b36e988a6cebb50e056da0efb11e37dee0c44faa81f39f23'
 resource=json.loads(final);assert resource['active_migration_task_not_finished'] and resource['code']==receipt['M'] and resource['metadata']==BASE
 assert all(r['status']=='completed' and r['conclusion']=='cancelled' for q in resource['actual_terminal_metadata_roles'].values() for r in q['workflow_runs'])
 return dict(data=DATA,code=receipt['M'],metadata=BASE,admission_sha256='ea41dfcfa1e109d9333f4ef85be34fc8304e1e2d936882785ad7f463dc8a9dfc',retained_original_actors_and_roles=True,old_owners_replayed=False)
def check():
 assert not git('status','--porcelain=v1','--untracked-files=all')
 head=git('rev-parse','HEAD').decode().strip();git('merge-base','--is-ancestor',BASE,head)
 old=set(git('ls-tree','-r','--name-only',BASE).decode().splitlines());new=set(git('ls-tree','-r','--name-only',head).decode().splitlines());assert not old-new
 changed=set(git('diff','--name-only',BASE,head).decode().splitlines());pm='src/process/mod_bare_surface_energy15.f90';assert changed&old=={pm}
 assert all(n.startswith(('tests/nomacro_energy20/','integration/nomacro-energy20/')) or n in {pm,'src/process/mod_soil_canopy_energy20.f90','.github/workflows/nomacro-energy20.yml'} for n in changed)
 spec=importlib.util.spec_from_file_location('pm_inverse',ROOT/'tests/nomacro_energy20/render_skin.py');p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p);body,record=p.render();assert blob(head,pm)==body
 predecessor_identity=predecessor()
 return dict(status='ACTUAL_CURRENT_SOIL_SKIN_LEAF_SOURCE_INVERSE_AND_ADMITTED_PREDECESSOR_CUSTODY_PASS',actual_head=head,actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),baseline=BASE,changed_existing_source=[pm],source_inverse=record,predecessor=predecessor_identity,compiler_executions=0,model_executions=0,whole_crop_energy_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0,excluded_pair_negative_selections=0)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();q=check();a.output.write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');print(json.dumps({k:v for k,v in q.items() if k not in ('source_inverse',)}))
