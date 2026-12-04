"""One actual refused rain interval, read-only instrumented coherent builds."""
import argparse,json,struct,subprocess
from pathlib import Path
from run import command,sha

def main():
 p=argparse.ArgumentParser()
 for k in ('failed','build','result-dir'):p.add_argument('--'+k,type=Path,required=True)
 p.add_argument('--frozen-perched-bottom',action='store_true',help='Eight read-only frozen operator probes; no hydraulic step or admission claim')
 a=p.parse_args();d=json.loads(a.failed.read_text());build=json.loads(a.build.read_text());assert d['outcome']=='MODEL_REFUSAL'and build['build_complete']
 origin=a.failed.parent/'day-final.bin-refusal-origin.bin';raw=origin.read_bytes();start=struct.unpack_from('<d',raw,88)[0]
 line=next(l for l in d['run']['stdout'].splitlines()if l.strip().startswith('ANDELST_BOOTSTRAP_FAILURE '));v=line.split();assert float(v[2])==start
 end=start+float(v[3]);out=a.result_dir.resolve();out.mkdir(parents=True,exist_ok=False)
 argv=list(d['run']['argv']);assert len(argv)==32 and argv[31]=='harvest-endpoints'
 assert sha(build['executable'])==build['executable_sha256']
 argv[0]=build['executable'];argv[3]='forcing-window-day-cold-next2';argv[4]=str(out/'diagnostic.bin');argv[5]=str(origin);argv[25]=format(end,'.17g');argv[26]=format(start,'.17g')
 if a.frozen_perched_bottom:argv[19]='perched-bottom-contract'
 r=dict(scope='Single original actual first refusal interval from exact accepted native owner; IO-only diagnostics, unchanged physics/budgets, hard20s native cap. Refusal is not qualification.',optimization=build['optimization'],failed_receipt_sha256=sha(a.failed),build_receipt_sha256=sha(a.build),origin_sha256=sha(origin),start=start,end=end,complete=False)
 r['source_window_step_proposal']=build.get('source_window_step_proposal',False)
 if a.frozen_perched_bottom:r['scope']='Eight frozen constitutive-consistent probes across actual perched bottom geometry; finite gap reproduction only, no hydraulic timestep or physical correction qualification.'
 try:r['run']=command(argv,out,20);r['outcome']='COMPLETED'if r['run']['returncode']==0 else'MODEL_REFUSAL'
 except subprocess.TimeoutExpired as e:
  r['run']=dict(argv=argv,returncode=None,censored=True);r['outcome']='CENSORED_WALL_20'
  for stream,content in [('stdout',e.stdout),('stderr',e.stderr)]:
   (out/(stream+'.bin')).write_bytes(content if isinstance(content,bytes)else(content or '').encode())
 r['complete']=r['outcome']=='COMPLETED';r['files']={f.name:dict(bytes=f.stat().st_size,sha256=sha(f))for f in out.glob('*.bin')}
 assert origin.read_bytes()==raw
 if a.frozen_perched_bottom and r['complete']:
  assert(out/'diagnostic.bin-before.bin').read_bytes()==(out/'diagnostic.bin-after.bin').read_bytes()==raw
  assert'PERCHED_BOTTOM_GAP_REPRODUCED'in r['run']['stdout']and'ANDELST_BOOTSTRAP_MASS'not in r['run']['stdout']
  r['physical_correction_qualified']=False
 (out/'result.json').write_text(json.dumps(r,indent=2)+'\n');print(build['optimization'],r['outcome'],r['run'].get('seconds'))
if __name__=='__main__':main()
