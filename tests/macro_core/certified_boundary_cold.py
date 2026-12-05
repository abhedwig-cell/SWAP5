"""One actual certified own boundary vs the same hot postboundary endpoint."""
import argparse,json,struct
from pathlib import Path
from run import command,sha

def main():
 p=argparse.ArgumentParser()
 for k in ('prefix','checkpoint','result-dir'):p.add_argument('--'+k,type=Path,required=True)
 p.add_argument('--trajectory',type=Path);p.add_argument('--first-day',action='store_true')
 a=p.parse_args();prefix=json.loads(a.prefix.read_text())
 assert a.first_day or a.trajectory
 trajectory=a.prefix if a.first_day else a.trajectory
 d=json.loads(trajectory.read_text());assert d['complete']and prefix['complete']
 argv=list(d['runs']['forcing-window-day']['argv']if a.first_day else d['run']['argv']);assert len(argv)in(32,34)and argv[31]=='harvest-endpoints'
 assert sha(argv[0])==prefix['executable_sha256']
 hot=Path(argv[4]);assert sha(hot)==d['files'][hot.name]['sha256']
 b=a.checkpoint.read_bytes();start=struct.unpack_from('<d',b,88)[0];end=struct.unpack_from('<d',hot.read_bytes(),88)[0]
 assert 1<=start<481 and 0<end-start<=.00200000000002
 parameter_id=prefix['macro_hydraulic_profile']['parameter_id'];assert parameter_id in(509601,509701,509801)
 assert struct.unpack_from('<q',b,24)[0]==parameter_id
 if parameter_id in(509701,509801):
  assert len(argv)==34
  argv[33]='wall-native' if parameter_id==509801 else 'phase-native'
 out=a.result_dir.resolve();out.mkdir(parents=True,exist_ok=False)
 argv[3]='forcing-window-day-cold-next2';argv[4]=str(out/'cold.bin');argv[5]=str(a.checkpoint);argv[26]=format(start,'.17g')
 argv[21]='next-day';argv[22]=str(out/'unused-day2.bin');argv[25]=format(end,'.17g');argv[27]='continuous-head-native'
 r=dict(scope='Actual own certified integer boundary cold continuation vs accepted hot postboundary endpoint, no endpoint event replay.',optimization=prefix['optimization'],parameter_id=parameter_id,trajectory_sha256=sha(trajectory),origin_sha256=sha(a.checkpoint),complete=False)
 c=command(argv,out,20);r['run']=c;(out/'result.json').write_text(json.dumps(r,indent=2)+'\n');assert c['returncode']==0,c
 assert(out/'cold.bin-restored-initial.bin').read_bytes()==b and(out/'cold.bin').read_bytes()==hot.read_bytes()
 r.update(complete=True,files={f.name:dict(bytes=f.stat().st_size,sha256=sha(f))for f in out.glob('*.bin')});(out/'result.json').write_text(json.dumps(r,indent=2)+'\n');print(prefix['optimization'],'CERTIFIED_OWN_BOUNDARY_COLD_EXACT',start,end)
if __name__=='__main__':main()
