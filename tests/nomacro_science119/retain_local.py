"""Preserve actual coupled local outputs and compiler products once in Git."""
import argparse,io,json,subprocess,zipfile
from decimal import Decimal as D
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H,RetainedArchive
from tests.nomacro_science119.inspect import observe
R=Path(__file__).resolve().parents[2]
def retain(work,output):
 assert not git('status','--porcelain');actor=git('rev-parse','HEAD').decode().strip();files={};bodies={};physical={};reports={}
 def add(n,b,p=None):
  assert n not in files;sha=H(b);files[n]=dict(member='bodies/'+sha,bytes=len(b),sha256=sha);bodies.setdefault(sha,b)
  if p:physical[n]=p
 for opt in ['O0','O2']:
  root=work/('science119-coupled-'+opt+'-v1');report=json.loads((root/'EXECUTION119.json').read_bytes());fresh=observe((root/'coupled119.stdout').read_bytes());assert fresh==report['observations']
  assert report['positive_controls']==10 and report['refusal_controls']==14 and report['late_refusals_after_actual_soil']==9
  assert report['actual_new_unit_compiles']==report['actual_caller_compiles']==report['actual_links']==1 and report['unchanged_physics_compiles']==report['model_periods']==0
  reports[opt]=dict(actual_source=report['actual_source'],compiler=report['compiler'],source_hashes=report['sources'],observations=fresh)
  for p in sorted(root.rglob('*')):
   if p.is_file():add('products/'+opt+'/'+p.relative_to(root).as_posix(),p.read_bytes(),p)
 prepared=work/'science119-retained-soil-tissue-inputs-v1/PREPARED119.json';add('reused-input/PREPARED119.json',prepared.read_bytes(),prepared)
 for prefix in ['src/process/mod_soil_tissue_energy119.f90','tests/nomacro_science119','integration/nomacro-science119']:
  for p in git('ls-tree','-r','--name-only',actor,prefix).decode().splitlines():
   if '/RAW/' not in p:add('actual-source/'+p,git('show',actor+':'+p))
 residuals=[abs(D(v)) for q in reports.values() for r in q['observations'] if r['produced'] for v in [*r['cell_residuals'],r['skin_residual'],r['leaf_residual'],r['complete_external_residual']]]
 mf=dict(schema='SCIENCE119_LOCAL_ACTUAL_COUPLED_SOIL_SKIN_TISSUE_AND_FULL_EXTERNAL_ENERGY_V1',actual_retention_source=actor,files=files,reports=reports,profiles=2,positive_controls=20,refusal_controls=28,late_refusals_after_actual_soil=18,exact_input_and_tissue_no_mutation_controls=48,full_direct_retry_controls=48,maximum_absolute_local_or_full_residual_J_cm2=str(max(residuals)),fixed_energy_gate_J_cm2='1e-9',unchanged_physics_compiles=0,original_periods_reexecuted=0,whole_SWAP_energy_qualified=False,joint_native_publication_qualified=False,canonical_admitted=False,root_task_active=True)
 buf=io.BytesIO()
 with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  z.writestr('MANIFEST.json',json.dumps(mf,indent=2)+'\n')
  for sha,b in sorted(bodies.items()):z.writestr('bodies/'+sha,b)
 raw=buf.getvalue();name='SCIENCE119_LOCAL_ACTUAL_COUPLED_SOIL_SKIN_TISSUE_AND_FULL_EXTERNAL_ENERGY_RAW_V1.zip';path='integration/nomacro-science119/RAW/'+name;ref='refs/heads/codex/nomacro-science119-local-data-v1';assert not git('for-each-ref','--format=%(refname)',ref)
 def g(*a,body=None):return subprocess.check_output(['git',*a],cwd=R,input=body)
 oid=g('hash-object','-w','--stdin',body=raw).decode().strip();tree=g('mktree',body=f'100644 blob {oid}\t{name}\n'.encode()).decode().strip()
 for n in ['RAW','nomacro-science119','integration']:tree=g('mktree',body=f'040000 tree {tree}\t{n}\n'.encode()).decode().strip()
 args=['commit-tree',tree,'-p',actor];prepared=json.loads(prepared.read_bytes())
 for parent in sorted({v['pin']['data'] for v in prepared['materialized'].values()}):args+=['-p',parent]
 data=g(*args,body=b'Retain actual local119 one-solve soil skin tissue full external balance and exact late refusal bytes\n').decode().strip();g('update-ref',ref,data,'0'*40)
 pin=dict(data=data,ref=ref,path=path,blob=oid,bytes=len(raw),sha256=H(raw),logical_files=len(files),maximum_absolute_local_or_full_residual_J_cm2=str(max(residuals)),whole_SWAP_energy_qualified=False)
 ar=RetainedArchive(pin)
 for n,row in files.items():
  b=ar.read(n);assert H(b)==row['sha256'];assert n not in physical or physical[n].read_bytes()==b
 pin['all_actual_Git_and_original_member_bytes_read_back']=True;output.write_text(json.dumps(pin,indent=2)+'\n');g('push','origin',ref+':'+ref);print(json.dumps(pin));return pin
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();retain(a.work,a.output)
