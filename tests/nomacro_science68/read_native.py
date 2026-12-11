"""Independent original fixture/source/executable/stdout read; never compile or solve."""
import argparse,hashlib,json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science68.build_native import MARKS
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def main(o0,o2,output):
 reader=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');reports={};pins={};producer='26cfe256f370128b0ae8e7b4af26d3f7a045b2e5'
 assert git('show','HEAD:tests/nomacro_science68/build_native.py')==git('show',producer+':tests/nomacro_science68/build_native.py')
 q=json.loads(git('show',producer+':integration/f-ci/nomacro-complete01/CANONICAL_LEGACY_FSI35_SOURCE_CONTRACT_V1.json'))
 expected_flags=['-std=f2008','-ffree-line-length-none','-Wall','-Wextra','-fcheck=all','-fbacktrace','-ffpe-trap=invalid,zero,overflow','-fopenmp']
 for opt,folder in [('O0',o0),('O2',o2)]:
  r=json.loads((folder/'BUILD68.json').read_bytes());assert r['status']=='ACTUAL_ORIGINAL_FSI35_NATIVE_ORACLES_EXECUTED_INDEPENDENT_READ_PENDING' and r['actual_source']==producer and r['actual_component_processes']==3
  assert r['flags']==expected_flags+['-'+opt] and r['original_native_closure_files']==28 and r['current_source_files_including_soilwater']==29
  assert r['original_native_oracles_unchanged'] and not r['physics_changed'] and r['excluded_pair_actual_selections']==0
  assert len([e for e in r['events'] if e['kind'].startswith('compile_')])==32 and len([e for e in r['events'] if e['kind'].startswith('link_')])==3
  assert all(e['returncode']==0 for e in r['events'])
  for path,pin in r['source_pins'].items():
   b=git('show',producer+':'+path);assert len(b)==pin['bytes'] and H(b)==pin['sha256'] and b==git('show','HEAD:'+path)
  assert set(r['source_pins'])==set(q['actual_transitive_closure'])|{'src/legacy/b1_10_port/soilwater.f90'}
  for index,row in enumerate(r['original_inputs']):
   original=git('show',row['ref']+':'+row['path']);b=(folder/row['actual_file']).read_bytes();assert b==original and len(b)==row['original_bytes'] and H(b)==row['original_sha256'];assert row['ref']==q['original_immutable_inputs'][index]['ref'] and row['path']==q['original_immutable_inputs'][index]['path']
  for name,marks in MARKS.items():
   row=r['native_outputs'][name];b=(folder/(name+'.txt')).read_bytes();exe=(folder/(name+'-test.exe')).read_bytes();assert len(b)==row['bytes'] and H(b)==row['sha256'] and H(exe)==row['executable_sha256'] and row['original_marks']==marks and all(mark.encode() in b for mark in marks)
   events=[(index,e) for index,e in enumerate(r['events']) if e['kind']=='actual_original_'+name];assert len(events)==1;index,e=events[0];assert e['command']==[str(folder/(name+'-test.exe'))] and (folder/f'{index}.stdout').read_bytes()==b
  reports[opt]=r;pins[opt]=r['source_pins']
 assert pins['O0']==pins['O2']
 images={}
 for name in MARKS:
  a=(o0/(name+'.txt')).read_bytes();b=(o2/(name+'.txt')).read_bytes();assert a==b,('Original FSI35 O0/O2 stdout mismatch',name);images[name]=dict(bytes=len(a),sha256=H(a),original_marks=MARKS[name])
 assert reader==git('rev-parse','HEAD').decode().strip()
 r=dict(status='ORIGINAL_FSI35_CHECKED_O0_O2_UNCHANGED_NATIVE_ORACLES_INDEPENDENTLY_READ',actual_producer=producer,actual_reader=reader,original_native_closure_files=28,current_source_files_including_soilwater=29,actual_component_processes=6,outputs=images,source_pins=pins['O0'],O0_O2_full_stdout_exact=True,all_original_native_assertions_unchanged=True,actual_original67_failure_not_promoted=True,physics_changed=False,original_periods_reexecuted=0,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k not in ['source_pins','outputs']}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--o0',type=Path,required=True);p.add_argument('--o2',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.o0.resolve(),a.o2.resolve(),a.output)
