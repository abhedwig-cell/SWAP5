"""Two-step current-profile hot trajectory and own cold continuation."""
import argparse,json,struct
from pathlib import Path
from run import command,sha

def main():
 p=argparse.ArgumentParser();p.add_argument('--retry',type=Path,required=True);p.add_argument('--result-dir',type=Path,required=True);a=p.parse_args()
 d=json.loads(a.retry.read_text());assert d['complete'] and d['macro_hydraulic_profile']['parameter_id']in(509201,509301,509401,509501,509601)
 assert sha(d['executable'])==d['executable_sha256']
 out=a.result_dir.resolve();out.mkdir(parents=True,exist_ok=False)
 start=d['isolated_continuation_origin']['clock_days'];end=(start+.002)+.002
 argv=list(next(iter(d['runs'].values()))['argv']);assert len(argv)in(28,29,30,31)and argv[19]=='matrix-retry'
 if len(argv)>=29:assert argv[28]=='perched-jacobian'
 if len(argv)>=30:assert argv[29]=='origin-aware-rain-clock'
 if len(argv)==31:assert argv[30]=='core-residual-budget'
 argv[4]=str(out/'hot.bin');argv[19]='bootstrap';argv[25]=format(end,'.17g')
 result=dict(scope='Same transferred original physical origin; two ordinaryDTMAXouter intervals in existing production bootstrap and own declared-current-profile native restart for the second interval. Not an original-initial full prefix.',parameter_id=d['macro_hydraulic_profile']['parameter_id'],origin_aware_rain_clock=d.get('origin_aware_rain_clock',False),perched_jacobian_enabled=d.get('perched_jacobian_enabled',False),optimization=d['optimization'],retry_receipt_sha256=sha(a.retry),start_days=start,end_days=end,endpoint_construction='Two exact successive DTMAX additions, not one rounded4e-3addition followed by an invalid sub-dtminULPtail.',runs={},complete=False)
 def persist():(out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
 c=command(argv,out,20);result['runs']['hot']=c;persist();assert c['returncode']==0,(c['returncode'],c['stdout'][-1000:],c['stderr'][-1000:])
 first=out/'hot.bin-first-accepted.bin';first_bytes=first.read_bytes();clock=struct.unpack_from('<d',first_bytes,88)[0]
 assert struct.unpack_from('<q',first_bytes,24)[0]==d['macro_hydraulic_profile']['parameter_id'] and clock==start+.002
 cold=list(argv);cold[4]=str(out/'cold.bin');cold[5]=str(first);cold[26]=format(clock,'.17g');cold[27]=d['macro_hydraulic_profile']['name'].rsplit('-',1)[0]+'-native'
 c=command(cold,out,20);result['runs']['cold']=c;persist();assert c['returncode']==0,(c['returncode'],c['stdout'][-1000:],c['stderr'][-1000:])
 assert (out/'cold.bin-restored-initial.bin').read_bytes()==first_bytes
 assert (out/'hot.bin').read_bytes()==(out/'cold.bin').read_bytes()
 result.update(complete=True,own_current_identity_native_exact=True,files={f.name:dict(bytes=f.stat().st_size,sha256=sha(f))for f in out.glob('*.bin')});persist()
 print(json.dumps({k:v for k,v in result.items()if k not in ('runs','files')}))
if __name__=='__main__':main()
