"""One original trajectory from an accepted own checkpoint; hard20s native cap."""
import argparse,json,struct,subprocess,zlib
from pathlib import Path
from run import command,sha

def main():
 p=argparse.ArgumentParser();p.add_argument('--control',type=Path,required=True);p.add_argument('--end',type=float,required=True);p.add_argument('--result-dir',type=Path,required=True);a=p.parse_args()
 d=json.loads(a.control.read_text());assert d['complete'] and d['selected_trajectory_end_days']==2.002 and 2.002<a.end<232
 assert sha(d['executable'])==d['executable_sha256']
 for row in d['objects']:assert sha(row['object'])==row['object_sha256']
 ref=Path(d['next_day_cold_reference']['path']);old=json.loads((ref/'result.json').read_text())
 endpoint=a.control.parent/'forcing-window-day-cold-next2-final.bin'
 assert sha(endpoint)==old['files']['forcing-window-day-cold-next-final.bin']['sha256']
 argv=list(d['runs']['forcing-window-day-cold-next2']['argv']);assert len(argv)==26 and float(argv[25])==2.002
 out=a.result_dir.resolve();out.mkdir(parents=True,exist_ok=False)
 argv[4]=str(out/'trajectory-final.bin');argv[25]=format(a.end,'.17g')
 r=dict(scope='One original preharvest water trajectory from owned day2checkpoint with actual prescribed calendar; native20s cap, no step/budget/physics changes.',
   control_receipt_sha256=sha(a.control),optimization=d['optimization'],requested_start_days=2,requested_end_days=a.end,argv=argv,complete=False)
 def persist():(out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
 persist()
 try:
  c=command(argv,out,20);stdout=c['stdout'].encode();stderr=c['stderr'].encode();r['run']=c
  r['outcome']='COMPLETED' if c['returncode']==0 else 'MODEL_REFUSAL'
 except subprocess.TimeoutExpired as e:
  stdout=e.stdout or b'';stderr=e.stderr or b''
  if isinstance(stdout,str):stdout=stdout.encode()
  if isinstance(stderr,str):stderr=stderr.encode()
  r['run']=dict(returncode=None,censored=True,limit_seconds=20);r['outcome']='CENSORED_WALL_20'
 (out/'stdout.bin').write_bytes(stdout);(out/'stderr.bin').write_bytes(stderr)
 text=stdout.decode(errors='replace');rows=[l.split() for l in text.splitlines() if l.strip().startswith('ANDELST_BOOTSTRAP_PERIOD ')]
 r['observed_completed_outer_intervals']=len(rows)
 if rows:r['last_observed_period']=list(map(float,rows[-1][1:]));r['maximum_observed_prefix_mass_residual_cm']=max(abs(float(x[6])) for x in rows)
 r['native']={}
 for f in out.glob('*.bin'):
  if f.name in ('stdout.bin','stderr.bin'):continue
  b=f.read_bytes();assert zlib.crc32(b[:-4])==struct.unpack('<I',b[-4:])[0]
  r['native'][f.name]=dict(sha256=sha(f),bytes=len(b),revision=struct.unpack_from('<q',b,10*8)[0],clock_days=struct.unpack_from('<d',b,11*8)[0])
 r['stdout_sha256']=sha(out/'stdout.bin');r['stderr_sha256']=sha(out/'stderr.bin')
 r['complete']=r['outcome']=='COMPLETED'
 if r['complete']:assert r['native']['trajectory-final.bin']['clock_days']==a.end
 persist();print(json.dumps({k:v for k,v in r.items() if k not in ('argv','run')}))
if __name__=='__main__':main()
