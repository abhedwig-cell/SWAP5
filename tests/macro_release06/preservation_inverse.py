"""Mechanical original nonmacro-body preservation, not a model PASS."""
import argparse,hashlib,json,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];BASE='37be797668720cf2c3acd8baf2c0a4fe3bddbd76';env=dict(os.environ)
if env.get('GITHUB_ACTIONS')=='true':env.pop('GIT_NO_LAZY_FETCH',None)
else:env['GIT_NO_LAZY_FETCH']='1'
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT,env=env)
def blob(ref,path):return git('cat-file','blob',ref+':'+path)
def entries(ref):
 result={}
 for item in git('ls-tree','-r','-z',ref,'src','app','tools/solute/run_water.py').split(b'\0'):
  if item:
   header,path=item.split(b'\t');result[path.decode()]=header.decode()
 return result
p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();head=git('rev-parse','HEAD').decode().strip();old=entries(BASE);current=entries(head)
runtime='src/runtime/mod_fmr_serialized_multiswap_runtime.f90';launcher='tools/solute/run_water.py'
added={'app/hybrid_water/fortran_build.py','app/hybrid_water/macro_project.py','app/hybrid_water/native_inventory.py','app/hybrid_water/project_window.f90','src/adapter/mod_fmr_project_sources.f90'}
assert current.keys()-old.keys()==added and not old.keys()-current.keys()
changed={path for path in old if old[path]!=current[path]};assert changed=={runtime,launcher}
chunks=[b'  use mod_fmr_water_flux_trace_contract, only: fmr_water_flux_substep_trace_t\n',b'    ! Ephemeral accepted-only physical output; never continuation state.\n    type(fmr_water_flux_substep_trace_t),allocatable :: accepted_water_flux_substeps(:)\n',b'    if(parameters%macropore_active.and.observation%accepted_water_flux_trace_available)then\n      call move_alloc(observation%accepted_water_flux_substeps,output%accepted_water_flux_substeps)\n    endif\n']
body=blob(head,runtime)
for chunk in chunks:assert body.count(chunk)==1;body=body.replace(chunk,b'',1)
assert body==blob(BASE,runtime)
dispatch=b"if __name__ == '__main__' and '--macro-v5-water' in sys.argv:\n    from macro_project import main as macro_project_main\n    raise SystemExit(macro_project_main(sys.argv[1:]))\n"
body=blob(head,launcher);assert body.count(dispatch)==1 and body.replace(dispatch,b'',1)==blob(BASE,launcher)
observed=[];present=[path for path in current if(ROOT/path).is_file()]
queries=[current[path].split()[-1]for path in present]
batch=subprocess.check_output(['git','cat-file','--batch'],input=('\n'.join(queries)+'\n').encode(),cwd=ROOT,env=env)
cursor=0
for path,oid in zip(present,queries):
 end=batch.index(b'\n',cursor);header=batch[cursor:end].decode().split();assert header[:2]==[oid,'blob']
 size=int(header[2]);tracked=batch[end+1:end+1+size];cursor=end+2+size;assert batch[cursor-1:cursor]==b'\n'
 assert hashlib.sha1(b'blob '+str(size).encode()+b'\0'+tracked).hexdigest()==oid
 working=(ROOT/path).read_bytes();assert working==tracked or working.replace(b'\r\n',b'\n')==tracked,path
 observed.append(path)
assert cursor==len(batch)
r=dict(scope='Exact original-body inverse and unchanged dependency proof; not execution of historical owners at a forged HEAD, and not full model PASS.',baseline=BASE,actual_head=head,existing_source_paths=len(old),unchanged_existing_paths=len(old)-2,changed_existing_paths=sorted(changed),new_paths=sorted(added),runtime_exact_three_chunk_inverse=True,normal_launcher_exact_three_line_inverse=True,nonmacro_new_trace_branch_inactive='parameters%macropore_active is false; allocatable output defaults unallocated, proven by actual O0/O2macro-off control.',all_other_SRC_app_sources_identical=True,materialized_source_paths_checked=len(observed),fresh_full_named_nonmacro_periods_selected=False,selection_reason='No changed physical/numerical expression in the nonmacro path; actual changed-interface macro-off bootstrap versus direct kernel and inactive-field check selected. Existing full named release evidence is inherited only with its original receipt identities.',canonical_admitted=False)
a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
