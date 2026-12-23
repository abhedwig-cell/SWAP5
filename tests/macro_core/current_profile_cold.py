"""One actual own daily native continuation versus its accepted hot endpoint."""
import argparse,json,struct
from pathlib import Path
from run import command,sha

def main():
 p=argparse.ArgumentParser()
 for k in('trajectory','checkpoint','result-dir'):p.add_argument('--'+k,type=Path,required=True)
 a=p.parse_args();d=json.loads(a.trajectory.read_text());assert d['complete'];argv=list(d['run']['argv']);assert len(argv)in(28,29,30,31)
 b=a.checkpoint.read_bytes();start=struct.unpack_from('<d',b,88)[0];end=float(argv[25]);assert 0<end-start<=.002000000000001
 assert struct.unpack_from('<q',b,24)[0]==d['parameter_id'];out=a.result_dir.resolve();out.mkdir(parents=True,exist_ok=False)
 hot=Path(argv[4]);assert sha(hot)==d['files'][hot.name]['sha256'];argv[4]=str(out/'cold.bin');argv[5]=str(a.checkpoint);argv[26]=format(start,'.17g')
 r=dict(scope='One actual own accepted calendar boundary cold continuation versus complete hot endpoint; same whole-owner revision, process history and declared immutable model.',parameter_id=d['parameter_id'],optimization=d['optimization'],trajectory_sha256=sha(a.trajectory),origin_sha256=sha(a.checkpoint),run=command(argv,out,20),complete=False)
 (out/'result.json').write_text(json.dumps(r,indent=2)+'\n');assert r['run']['returncode']==0,r['run']
 assert(out/'cold.bin-restored-initial.bin').read_bytes()==b and(out/'cold.bin').read_bytes()==hot.read_bytes()
 r.update(complete=True,files={f.name:dict(bytes=f.stat().st_size,sha256=sha(f))for f in out.glob('*.bin')});(out/'result.json').write_text(json.dumps(r,indent=2)+'\n');print(d['optimization'],'ACTUAL_OWN_DAILY_COLD_EXACT',start,end)
if __name__=='__main__':main()
