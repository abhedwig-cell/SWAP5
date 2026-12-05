"""One actual certified own boundary vs the same hot postboundary endpoint."""
import argparse,json,struct
from pathlib import Path
from run import command,sha

def main():
 p=argparse.ArgumentParser()
 for k in ('prefix','trajectory','checkpoint','result-dir'):p.add_argument('--'+k,type=Path,required=True)
 a=p.parse_args();d=json.loads(a.trajectory.read_text());prefix=json.loads(a.prefix.read_text());assert d['complete']and prefix['complete']
 argv=list(d['run']['argv']);assert len(argv)in(32,34)and argv[31]=='harvest-endpoints'
 assert sha(argv[0])==prefix['executable_sha256']
 b=a.checkpoint.read_bytes();start=struct.unpack_from('<d',b,88)[0];end=float(argv[25]);assert 2<=start<481 and 0<end-start<=.00200000000002
 parameter_id=prefix['macro_hydraulic_profile']['parameter_id'];assert parameter_id in(509601,509701)
 assert struct.unpack_from('<q',b,24)[0]==parameter_id
 if parameter_id==509701:assert len(argv)==34 and argv[33]=='phase-native'
 hot=Path(argv[4]);assert sha(hot)==d['files'][hot.name]['sha256']
 out=a.result_dir.resolve();out.mkdir(parents=True,exist_ok=False)
 argv[3]='forcing-window-day-cold-next2';argv[4]=str(out/'cold.bin');argv[5]=str(a.checkpoint);argv[26]=format(start,'.17g')
 r=dict(scope='Actual own certified integer boundary cold continuation vs accepted hot postboundary endpoint, no endpoint event replay.',optimization=prefix['optimization'],parameter_id=parameter_id,trajectory_sha256=sha(a.trajectory),origin_sha256=sha(a.checkpoint),complete=False)
 c=command(argv,out,20);r['run']=c;(out/'result.json').write_text(json.dumps(r,indent=2)+'\n');assert c['returncode']==0,c
 assert(out/'cold.bin-restored-initial.bin').read_bytes()==b and(out/'cold.bin').read_bytes()==hot.read_bytes()
 r.update(complete=True,files={f.name:dict(bytes=f.stat().st_size,sha256=sha(f))for f in out.glob('*.bin')});(out/'result.json').write_text(json.dumps(r,indent=2)+'\n');print(prefix['optimization'],'CERTIFIED_OWN_BOUNDARY_COLD_EXACT',start,end)
if __name__=='__main__':main()
