"""Independent read of original HTTP artifacts; never infer science from job status."""
from pathlib import Path
import argparse,hashlib,io,json,subprocess,sys,zipfile
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(Path(__file__).parent))
from audit import audit
from app.soil_energy08.protocol import frames
H=lambda b:hashlib.sha256(b).hexdigest()
SOURCE_CACHE={}
def load_sources(ref,names):
 missing=[n for n in names if (ref,n) not in SOURCE_CACHE]
 if not missing:return
 process=subprocess.run(['git','cat-file','--batch'],input=''.join(ref+':'+n+'\n' for n in missing).encode(),capture_output=True,cwd=ROOT,check=True)
 stream=io.BytesIO(process.stdout)
 for name in missing:
  header=stream.readline().split();assert len(header)==3 and header[1]==b'blob'
  body=stream.read(int(header[2]));assert len(body)==int(header[2]) and stream.read(1)==b'\n'
  SOURCE_CACHE[ref,name]=body
 assert not stream.read()
def native(body):
 with zipfile.ZipFile(io.BytesIO(body)) as z:return {k:z.read(k) for k in ['result.end','macro.bin']}

def check(path,work):
 work.mkdir(exist_ok=False);metadata=json.loads(path.with_suffix('.json').read_text());raw=path.read_bytes();assert H(raw)==metadata['digest']
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  assert z.testzip() is None
  core=json.loads(z.read('core/RESULT.json'));application=json.loads(z.read('application/RESULT.json'));internal=json.loads(z.read('internal/RESULT.json'))
  assert len(core['cases'])==12 and len(core['refusals'])==12 and application['status']==internal['status']=='PASS'
  assert internal['same_process_direct_retry_exact'] and not internal['whole_SWAP_inner_rollback_qualified']
  build=json.loads(z.read('energy/BUILD.json'));source=build['actual_source'];assert application['source']==source and source in metadata['name']
  load_sources(source,set(build['sources'])|set(build['runtime_sources']))
  for field in ['sources','runtime_sources']:
   for name,pin in build[field].items():
    b=SOURCE_CACHE[source,name]
    assert pin in [H(b),H(b.replace(b'\n',b'\r\n'))],('Compiled/runtime source mismatch',name)
  for name,pin in [('energy/'+('energy08-donor.exe' if 'windows-' in metadata['name'] else 'energy08-donor'),build['donor_sha256']),('energy/'+('day_kernel.exe' if 'windows-' in metadata['name'] else 'day_kernel'),build['kernel_sha256'])]:assert H(z.read(name))==pin
  results={}
  for mode in ['full','cold']:
   trace=work/(mode+'.txt');trace.write_bytes(z.read('application/'+mode+'/original/energy08-trace.txt'));results[mode]=audit(trace)
  full=list(frames(work/'full.txt'));cold=list(frames(work/'cold.txt'))
  assert [x for x in full if x[0]>=full[0][0]+3-1e-8]==cold
  full_native=native(z.read('application/full/accepted-column-1-day-6.zip'));cold_native=native(z.read('application/cold/accepted-column-1-day-6.zip'));assert full_native==cold_native
  trials=[native(z.read('application/transaction/trial-'+str(i)+'/accepted-column-1-day-4.zip')) for i in [1,2]]
  accepted=native(z.read('application/transaction/accepted-column-1-day-4.zip'))
  assert trials[0]==trials[1]==accepted==native(z.read('application/full/accepted-column-1-day-4.zip'))
  assert z.read('application/transaction/trial-1/original/energy08-trace.txt')==z.read('application/transaction/trial-2/original/energy08-trace.txt')
  assert not any(n.startswith('application/forcing-control/trial-') for n in z.namelist())
  assert not any(n.startswith('application/corrupt-control/trial-') for n in z.namelist())
  return dict(status='PASS',artifact=metadata,actual_source=source,optimization=build['optimization'],independent_energy=results,core_scenarios=len(core['cases']),core_refusals=len(core['refusals']),real_post_solve_refusal_direct_retry_exact=True,all_cold_thermal_frames_exact=True,full_native_hot_cold_and_discard_direct_retry_exact=True,all_current_compiled_and_runtime_source_hashes_verified=True,whole_SWAP_energy_qualified=False)

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--archives',type=Path,required=True);p.add_argument('--work',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.work.mkdir(exist_ok=False);reports=[]
 for path in sorted(a.archives.glob('*.zip')):
  q=check(path,a.work/path.stem);reports.append(q);print(path.stem,'INDEPENDENT PASS',flush=True)
 assert len(reports)==4 and len({('windows' if 'windows-' in q['artifact']['name'] else 'ubuntu',q['optimization']) for q in reports})==4
 a.output.write_text(json.dumps(dict(status='PASS',actual_reader_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),contexts=reports),indent=2)+'\n',encoding='utf8')
