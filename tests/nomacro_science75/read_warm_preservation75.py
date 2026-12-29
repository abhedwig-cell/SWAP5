"""Read exact retained warm physical block and full native states; no old owner."""
import argparse,json
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science75.build_cold75 import scope

def block(body):
 lines=body.decode().splitlines();first=lines.index('STEP_BEGIN74 1');last=lines.index('STEP_END74 1')
 return lines[first:last+1]

def main(directory,output):
 actor=scope();b=json.loads((directory/'BUILD.json').read_bytes())
 assert b['status']=='ACTUAL_WARM_OBSERVER_INTERVAL_RETAINED_NATIVE_PRESERVED_INDEPENDENT_READ_PENDING'
 assert (b['actual_compiles'],b['actual_links'],b['actual_model_processes'])==(0,1,1)
 assert len(b['source_sha256'])==len(b['reused_objects'])==45
 assert {p:H(v) for p,v in blobs(actor,b['source_sha256']).items()}==b['source_sha256']
 assert {p:H(v) for p,v in blobs(b['actual_source'],b['source_sha256']).items()}==b['source_sha256']
 assert H((directory/'warm75.exe').read_bytes())==b['executable_sha256']
 archives={}
 for row in b['reused_objects'].values():
  key=tuple(sorted(row['provider'].items()))
  if key not in archives:archives[key]=RetainedArchive(row['provider'])
  assert H(archives[key].read(row['member']))==row['sha256']
 for e in b['events']:
  assert e['returncode']==0
  for channel in ['stdout','stderr']:
   body=(directory/(e['kind']+'.'+channel)).read_bytes();assert H(body)==e[channel+'_sha256']
   if channel=='stderr':assert not body
 ar=RetainedArchive(b['retained_warm_provider']);prefix=b['warm_prefix']
 actual=block((directory/'warm_actual_interval.stdout').read_bytes());original=block(ar.read(prefix+'hot_three_steps.stdout'))
 assert actual==original,'Actual warm physical measurements changed'
 rows=[]
 for name in ['step1-before.bin','step1-accepted.bin']:
  body=(directory/'hot'/name).read_bytes();assert body==ar.read(prefix+'hot/'+name)
  rows.append(dict(name=name,bytes=len(body),sha256=H(body)))
 result=dict(status='CURRENT75_AFFECTED_WARM_OBSERVER_NATIVE_AND_ALL_PHYSICAL_RECORDS_PRESERVATION_PASS',actual_reader=actor,actual_producer=b['actual_source'],optimization=b['optimization'],actual_original_material_and_34_cell_interval_retained=True,actual_original_qualified_source='f53b571332b88d009ec3abbd396d6f2ae1292d32',all_original_physical_lines_literal=True,physical_lines=len(actual),complete_native_images=rows,reader_model_executions=0,reader_compiler_executions=0,closed74_owner_executed=False,old_owner_HEAD_projected=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.directory.resolve(),a.output.resolve())
