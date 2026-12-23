"""One actual refused origin, unchanged production operators and deadline."""
import argparse,hashlib,json,math,os,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'app/hybrid_water'))
from native_inventory import read_native
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--build-name',default='policy-probe004');p.add_argument('--label',default='004');a=p.parse_args();root=a.root;ev=root/'macro-release06-evidence'
out=ev/('source-policy-probe'+a.label);out.mkdir();origin=ev/'O2-continuation002/day-0283/native.bin-retained.bin'
material=(root/'macro-release06-O2/build003/input/native-input/material.bin').read_bytes();initial=read_native(origin.read_bytes(),material)
result=dict(role='ACTUAL_REFUSED_CONTEXT_WITH_EXISTING_FULL_APPLICATION_NUMERICAL_POLICY_NOT_FULL_PERIOD',initial=initial,runs={},complete=False)
for opt in ['O2','O0']:
 build=json.loads((root/f'macro-release06-{opt}/{a.build_name}/BUILD.json').read_text());d=out/opt;d.mkdir();argv=[build['executable'],str(root/f'macro-release06-{opt}/build003/input/native-input'),str(origin),str(d/'native.bin'),str(initial['material_id']),'282.42700000000002'];start=time.monotonic()
 q=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env={**os.environ,'PATH':'C:/msys64/ucrt64/bin'+os.pathsep+os.environ.get('PATH','')})
 try:stdout,stderr=q.communicate(timeout=max(0,20-(time.monotonic()-start)));censored=False
 except subprocess.TimeoutExpired:q.kill();stdout,stderr=q.communicate();censored=True
 (d/'stdout').write_bytes(stdout);(d/'stderr').write_bytes(stderr);r=dict(argv=argv,returncode=q.returncode,censored=censored,seconds=time.monotonic()-start,limit_seconds=20,source_head=build['source_head'],executable_sha256=build['executable_sha256']);result['runs'][opt]=r
 if q.returncode==0 and not censored:
  final=read_native((d/'native.bin').read_bytes(),material);r['final']=final
  line=next(x for x in stdout.decode().splitlines()if x.strip().startswith('PROJECT_INVENTORY'));v=list(map(float,line.split()[1:]));assert len(v)==13
  ins,outs=v[-3:-1];res=math.fsum([final['stock_cm'],-initial['stock_cm'],-ins,outs]);r.update(independent_water_residual_cm=res,total_in_cm=ins,total_out_cm=outs)
  assert abs(res)<=1e-9 and final['clock']==282.42700000000002
 (out/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(opt,json.dumps(r))
assert all(x['returncode']==0 and not x['censored']for x in result['runs'].values())
result['full_native_O0_O2_exact']=(out/'O0/native.bin').read_bytes()==(out/'O2/native.bin').read_bytes();assert result['full_native_O0_O2_exact'];result['complete']=True;(out/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n')
