"""One preselected original calendar day in the current K(h)profile."""
import argparse,json,struct,subprocess
from pathlib import Path
from run import command,sha

def main():
 p=argparse.ArgumentParser();p.add_argument('--prefix',type=Path,required=True);p.add_argument('--origin',type=Path,required=True);p.add_argument('--day',type=int,required=True);p.add_argument('--result-dir',type=Path,required=True);a=p.parse_args()
 d=json.loads(a.prefix.read_text());assert d['complete'] and d['macro_hydraulic_profile']['name']in('matrix-origin-initial','manual-gradient-initial','surface-connected-initial','wet-wall-initial','continuous-head-initial')
 assert 2<=a.day<231 and sha(d['executable'])==d['executable_sha256']
 b=a.origin.read_bytes();assert struct.unpack_from('<q',b,24)[0]==d['macro_hydraulic_profile']['parameter_id'] and struct.unpack_from('<d',b,88)[0]==a.day
 out=a.result_dir.resolve();out.mkdir(parents=True,exist_ok=False)
 argv=list(d['runs']['forcing-window-day']['argv']);assert len(argv)in(28,29,30,31)
 if len(argv)>=29:assert argv[28]=='perched-jacobian'
 if len(argv)>=30:assert argv[29]=='origin-aware-rain-clock'
 if len(argv)==31:assert argv[30]=='core-residual-budget'
 argv[3]='forcing-window-day-cold-next2';argv[4]=str(out/'day-final.bin');argv[5]=str(a.origin)
 argv[21]='next-day';argv[22]=str(out/'unused-day2.bin');argv[25]=format(a.day+1+.002,'.17g');argv[26]=str(a.day);argv[27]=d['macro_hydraulic_profile']['name'].rsplit('-',1)[0]+'-native'
 r=dict(scope='One current-profile original preharvest water/calendar day and one postboundaryDTMAX, same20sroute cap and immutable numerical/physical inputs.',parameter_id=d['macro_hydraulic_profile']['parameter_id'],optimization=d['optimization'],origin_sha256=sha(a.origin),prefix_receipt_sha256=sha(a.prefix),start_day=a.day,requested_end_days=a.day+1+.002,complete=False)
 try:c=command(argv,out,20);r['run']=c;r['outcome']='COMPLETED'if c['returncode']==0 else'MODEL_REFUSAL'
 except subprocess.TimeoutExpired as e:
  r['run']=dict(argv=argv,returncode=None,censored=True,limit_seconds=20);r['outcome']='CENSORED_WALL_20'
  for stream,content in [('stdout',e.stdout),('stderr',e.stderr)]:
   data=content if isinstance(content,bytes)else(content or '').encode();(out/(stream+'.bin')).write_bytes(data);r[stream+'_sha256']=sha(out/(stream+'.bin'))
 r['complete']=r['outcome']=='COMPLETED';r['files']={f.name:dict(bytes=f.stat().st_size,sha256=sha(f))for f in out.glob('*.bin')}
 (out/'result.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items()if k not in ('run','files')}))
if __name__=='__main__':main()
