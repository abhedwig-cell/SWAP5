"""Independent exact baseline read; does not compile or run any model."""
import argparse,json
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science81.build_coupled81 import scope,NEW

def main(directory,output):
 actor=scope();b=json.loads((directory/'BUILD.json').read_bytes())
 assert b['status']=='AFFECTED_ROUTE_EXECUTED_INDEPENDENT_READ_PENDING'
 assert (b['actual_compiles'],b['actual_links'],b['actual_model_processes'])==(0,1,1 if b['route']=='warm74' else 4)
 assert H((directory/'preservation81.exe').read_bytes())==b['executable_sha256']
 assert {p:H(v) for p,v in blobs(actor,b['source_sha256']).items()}==b['source_sha256']=={p:H(v) for p,v in blobs(b['actual_source'],b['source_sha256']).items()}
 archives={}
 for j,(p,row) in enumerate(b['objects'].items()):
  key=tuple(row['pin'][k] for k in ['data','path','sha256'])
  if key not in archives:archives[key]=RetainedArchive(row['pin'])
  original=archives[key].read(row['member']);assert H(original)==row['sha256'] and original==(directory/('object'+str(j)+'.o')).read_bytes()
 baseline=RetainedArchive(b['retained_baseline']);prefix=b['baseline_prefix'];rows=[]
 for event in b['events']:
  assert event['returncode']==0
  for stream in ['stdout','stderr']:
   raw=(directory/(event['kind']+'.'+stream)).read_bytes();assert H(raw)==event[stream+'_sha256']
   if stream=='stderr':assert not raw
   if event['kind']!='link':
    original=baseline.read(prefix+event['kind']+'.'+stream);assert raw==original,(event['kind'],stream)
    rows.append(dict(member=prefix+event['kind']+'.'+stream,sha256=H(raw),bytes=len(raw)))
 expected=[name[len(prefix):] for name in baseline.manifest['files'] if name.startswith(prefix) and (name.endswith('-before.bin') or name.endswith('-accepted.bin'))]
 assert len(expected)==(2 if b['route']=='warm74' else 16)
 for name in expected:
  raw=(directory/name).read_bytes();assert raw==baseline.read(prefix+name),name
  rows.append(dict(member=prefix+name,sha256=H(raw),bytes=len(raw)))
 result=dict(status='AFFECTED_ROUTE_ALL_ORIGINAL_OUTPUT_AND_FULL_NATIVE_IMAGES_EXACT',actual_reader=actor,actual_producer=b['actual_source'],route=b['route'],optimization=b['optimization'],retained_baseline=b['retained_baseline'],original_actual_source=b['original_actual_source'],source_sha256=b['source_sha256'],original_stdout_pairs=1 if b['route']=='warm74' else 4,full_native_image_pairs=len(expected),rows=rows,all_six_current_shared_objects_in_link=True,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,universal_private_rollback_qualified=False,excluded_pair_actual_selections=0)
 output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ['rows','source_sha256','retained_baseline']}))

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.directory.resolve(),a.output.resolve())
