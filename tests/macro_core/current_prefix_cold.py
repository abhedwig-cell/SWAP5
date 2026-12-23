"""Own day1cold continuation of the current original-initial K(h)prefix."""
import argparse,json,struct,zlib
from pathlib import Path
from run import command,sha

def main():
 p=argparse.ArgumentParser();p.add_argument('--prefix',type=Path,required=True);p.add_argument('--result-dir',type=Path,required=True);a=p.parse_args()
 d=json.loads(a.prefix.read_text());assert d['complete'] and d['macro_hydraulic_profile']['name']in('matrix-origin-initial','manual-gradient-initial','surface-connected-initial','wet-wall-initial','continuous-head-initial')
 assert sha(d['executable'])==d['executable_sha256']
 origin=a.prefix.parent/'day-boundary-checkpoint.bin';b=origin.read_bytes();assert zlib.crc32(b[:-4])==struct.unpack('<I',b[-4:])[0]
 assert struct.unpack_from('<q',b,24)[0]==d['macro_hydraulic_profile']['parameter_id'] and struct.unpack_from('<d',b,88)[0]==1
 argv=list(d['runs']['forcing-window-day']['argv']);assert len(argv)in(28,29,30,31,32) and argv[27]==d['macro_hydraulic_profile']['name']
 if len(argv)>=29:assert argv[28]=='perched-jacobian'
 if len(argv)>=30:assert argv[29]=='origin-aware-rain-clock'
 if len(argv)>=31:assert argv[30]=='core-residual-budget'
 if len(argv)==32:assert argv[31]in('canopy-endpoint-control','harvest-endpoints')
 out=a.result_dir.resolve();out.mkdir(parents=True,exist_ok=False)
 argv[3]='forcing-window-day-cold';argv[4]=str(out/'cold.bin');argv[5]=str(origin);argv[27]=d['macro_hydraulic_profile']['name'].rsplit('-',1)[0]+'-native'
 result=dict(scope='Actual own declared-current-profile day1native cold continuation versus original-initial hot trajectory1to1.002.',parameter_id=d['macro_hydraulic_profile']['parameter_id'],optimization=d['optimization'],prefix_receipt_sha256=sha(a.prefix),origin_sha256=sha(origin),complete=False)
 c=command(argv,out,20);result['run']=c;(out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
 assert c['returncode']==0,(c['returncode'],c['stdout'][-1000:],c['stderr'][-1000:])
 assert (out/'cold.bin-restored-initial.bin').read_bytes()==b
 assert (out/'cold.bin').read_bytes()==(a.prefix.parent/'forcing-window-day-final.bin').read_bytes()
 result.update(complete=True,files={f.name:dict(bytes=f.stat().st_size,sha256=sha(f))for f in out.glob('*.bin')})
 (out/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(d['optimization'],'CURRENT_INITIAL_PREFIX_OWN_DAY1_COLD_PASS',c['seconds'])
if __name__=='__main__':main()
