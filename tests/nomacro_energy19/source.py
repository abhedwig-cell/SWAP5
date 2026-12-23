"""Current whole-source inverse and admitted predecessor custody, zero execution."""
import argparse,hashlib,importlib.util,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];BASE='bdd2eb5179b67fb511989d2b2fbab91e099b26d9';DATA='38ba72ce0d6c753a3a641d490970ddff5dd85ba6';H=lambda b:hashlib.sha256(b).hexdigest()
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
 prefix='integration/nomacro-energy18/'
 status=json.loads(blob(BASE,prefix+'STATUS.json'));assert status['canonical_admitted'] and status['qualified'] and not status['whole_SWAP_energy_qualified']
 receipt=json.loads(blob(BASE,prefix+'CANONICAL_ADMISSION_RECEIPT.json'));assert receipt['M']=='6a1791a5b8a9dd5e85924b9275e59699fc9bf18b'
 audit=checked_zip(prefix+'AUDIT/ENERGY18_ADMISSION_RAW_V1.zip','6e19a4cf9165e22dc1f8ec758fd5ef19a7963167e011504021c1a4ec99f03796')
 for actor in ('C','S','M'):
  q=json.loads(audit.read('audit/'+actor+'_SOURCE.json'));assert q['actual_head']==receipt[actor] and q['actual_tree']==receipt['tree']
  assert git('rev-parse',receipt[actor]+'^{tree}').decode().strip()==receipt['tree']
 for label in ('PR','CANONICAL'):
  q=json.loads(audit.read('audit/'+label+'_SOURCE_HTTP_CUSTODY.json'));b=audit.read('audit/'+str(q['artifact_id'])+'.zip');assert H(b)==q['sha256']
  with zipfile.ZipFile(io.BytesIO(b)) as z:
   b=z.read(q['member']);assert H(b)==q['member_sha256'];q2=json.loads(b);assert q2['actual_head']==q['actual_head']
 checked_zip(prefix+'RAW/ENERGY18_RAW_V1.zip','40951fcc8f03a33ec3e2f06c2e2ccf0d6d2b259965b65259b69d47c23e48776b')
 checked_zip(prefix+'RAW/ENERGY18_LOCAL_CHECKPOINT01.zip','d5af31d4e4632162695cc3b343e10b9deedc5f17a14f033c1a79f7c8cab1c851')
 meta=checked_zip(prefix+'AUDIT/ENERGY18_METADATA_SCOPE_V1.zip','42013655cbf68c57125a34c4831e937c6c255558719fc63e693c77e1efdad541')
 mf=json.loads(meta.read('MANIFEST.json'));assert mf['actors']['M']==BASE
 four={prefix+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
 assert set(git('diff','--name-only',receipt['M'],BASE).decode().splitlines())==four
 assert all(git('rev-parse',v+'^{tree}').decode().strip()==mf['tree'] for v in mf['actors'].values())
 return dict(data=DATA,code=receipt['M'],metadata=BASE,admission_sha256='6e19a4cf9165e22dc1f8ec758fd5ef19a7963167e011504021c1a4ec99f03796',retained_original_actors_and_roles=True,old_owners_replayed=False)
def check():
 assert not git('status','--porcelain=v1','--untracked-files=all')
 head=git('rev-parse','HEAD').decode().strip();git('merge-base','--is-ancestor',BASE,head)
 old=set(git('ls-tree','-r','--name-only',BASE).decode().splitlines());new=set(git('ls-tree','-r','--name-only',head).decode().splitlines());assert not old-new
 changed=set(git('diff','--name-only',BASE,head).decode().splitlines());pm='src/process/mod_pmdirect_swetr0_process.f90';assert changed&old=={pm}
 assert all(n.startswith(('tests/nomacro_energy19/','integration/nomacro-energy19/')) or n in {pm,'src/process/mod_dry_canopy_energy19.f90','.github/workflows/nomacro-energy19.yml'} for n in changed)
 spec=importlib.util.spec_from_file_location('pm_inverse',ROOT/'tests/nomacro_energy19/render_pmdirect.py');p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p);body,record=p.render();assert blob(head,pm)==body
 predecessor_identity=predecessor()
 return dict(status='ACTUAL_CURRENT_CANOPY_PARTITION_SOURCE_INVERSE_AND_ADMITTED_PREDECESSOR_CUSTODY_PASS',actual_head=head,actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),baseline=BASE,changed_existing_source=[pm],source_inverse=record,predecessor=predecessor_identity,compiler_executions=0,model_executions=0,whole_crop_energy_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0,excluded_pair_negative_selections=0)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();q=check();a.output.write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');print(json.dumps({k:v for k,v in q.items() if k not in ('source_inverse',)}))
