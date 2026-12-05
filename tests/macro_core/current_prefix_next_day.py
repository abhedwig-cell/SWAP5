"""One actual next original water day from the current own initial prefix."""
import argparse,json,struct,subprocess
from pathlib import Path
from run import command,sha

def main():
 p=argparse.ArgumentParser();p.add_argument('--prefix',type=Path,required=True);p.add_argument('--result-dir',type=Path,required=True);a=p.parse_args()
 d=json.loads(a.prefix.read_text());assert d['complete'] and d['macro_hydraulic_profile']['name']in('matrix-origin-initial','manual-gradient-initial','surface-connected-initial','wet-wall-initial','continuous-head-initial')
 assert sha(d['executable'])==d['executable_sha256']
 for row in d['objects']:assert sha(row['object'])==row['object_sha256']
 out=a.result_dir.resolve();out.mkdir(parents=True,exist_ok=False)
 argv=list(d['runs']['forcing-window-day']['argv']);assert len(argv)in(28,29,30,31)
 if len(argv)>=29:assert argv[28]=='perched-jacobian'
 if len(argv)>=30:assert argv[29]=='origin-aware-rain-clock'
 if len(argv)==31:assert argv[30]=='core-residual-budget'
 argv[3]='forcing-window-day-cold-next';argv[4]=str(out/'next-day.bin');argv[5]=str(a.prefix.parent/'day-boundary-checkpoint.bin')
 argv[21]='next-day';argv[22]=str(out/'day2.bin');argv[27]=d['macro_hydraulic_profile']['name'].rsplit('-',1)[0]+'-native'
 result=dict(scope='Actual declared-current-profile from owned original-initial day1checkpoint to2.002, authentic rain/calendar/ET and own day2cold continuation. No transferred old-profile prefix.',parameter_id=d['macro_hydraulic_profile']['parameter_id'],optimization=d['optimization'],prefix_receipt_sha256=sha(a.prefix),runs={},complete=False)
 def persist():(out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
 def execute(label,args):
  try:c=command(args,out,20)
  except subprocess.TimeoutExpired as e:
   c=dict(returncode=None,censored=True,limit_seconds=20,argv=args)
   for stream,content in [('stdout',e.stdout),('stderr',e.stderr)]:
    b=content if isinstance(content,bytes)else(content or '').encode();(out/(label+'-'+stream+'.bin')).write_bytes(b);c[stream+'_sha256']=sha(out/(label+'-'+stream+'.bin'))
  result['runs'][label]=c;persist();return c.get('returncode')==0
 if not execute('next-day',argv):print(d['optimization'],'CURRENT_NEXT_DAY_REFUSED_OR_CENSORED');return
 assert struct.unpack_from('<d',(out/'day2.bin').read_bytes(),88)[0]==2
 cold=list(argv);cold[3]='forcing-window-day-cold-next2';cold[4]=str(out/'cold2.bin');cold[5]=str(out/'day2.bin')
 if not execute('cold2',cold):print(d['optimization'],'CURRENT_OWN_DAY2_COLD_REFUSED_OR_CENSORED');return
 assert (out/'cold2.bin-restored-initial.bin').read_bytes()==(out/'day2.bin').read_bytes()
 assert (out/'next-day.bin').read_bytes()==(out/'cold2.bin').read_bytes()
 result.update(complete=True,files={f.name:dict(bytes=f.stat().st_size,sha256=sha(f))for f in out.glob('*.bin')});persist()
 print(d['optimization'],'CURRENT_NEXT_ORIGINAL_DAY_AND_OWN_DAY2_COLD_PASS',{k:v['seconds']for k,v in result['runs'].items()})
if __name__=='__main__':main()
