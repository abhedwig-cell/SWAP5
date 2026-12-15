"""Paired actual native diagnostic postimage; only two LE observer expressions differ."""
import argparse,hashlib,importlib.util,json,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
TARGET='src/process/mod_b2_shared_surface_energy.f90'
BASELINE='afb575430aa'
def main(out,opt):
 spec=importlib.util.spec_from_file_location('deps',ROOT/'tests/support/augment_bartholomeus_backend_sources.py')
 deps=importlib.util.module_from_spec(spec);spec.loader.exec_module(deps)
 closure,_=deps.strict_closure(ROOT,['tests/b2-native/dew_surface_driver.f90'])
 contents={p.relative_to(ROOT).as_posix():p.read_bytes() for p in closure}
 old=subprocess.check_output(['git','show',BASELINE+':'+TARGET],cwd=ROOT)
 normalize=lambda x:x.decode().replace('\r\n','\n')
 before=normalize(old);after=normalize(contents[TARGET])
 oldterm='(vapor_h(x(4))-hc)*ec';newterm='(vapor_h(x(2))-hc)*ec'
 assert before.count(oldterm)==2 and after.count(newterm)==2 and oldterm not in after,'Unexpected LE observer expressions'
 old=after.replace(newterm,oldterm).encode()
 out.mkdir(parents=True,exist_ok=True);results={}
 for mode in ['old_donor_inclusive_LE','local_phase_LE']:
  source=dict(contents)
  if mode.startswith('old'):source[TARGET]=old
  hashes={n:hashlib.sha256(b).hexdigest() for n,b in source.items()}
  identity=hashlib.sha256(json.dumps(hashes,sort_keys=True).encode()).hexdigest()
  image=out/mode/identity[:12];image.mkdir(parents=True,exist_ok=True)
  files=[]
  for n,b in source.items():
   dest=image/'s'/n;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b)
   assert hashlib.sha256(dest.read_bytes()).hexdigest()==hashes[n];files.append(str(dest))
  exe=image/'native.exe'
  command=['gfortran','-'+opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off','-fcheck=all',
   '-ffpe-trap=invalid,zero,overflow',*files,'-o',str(exe)]
  build=subprocess.run(command,cwd=image,capture_output=True,text=True)
  if build.returncode:raise RuntimeError(build.stderr)
  result=subprocess.run([str(exe)],cwd=image,capture_output=True,text=True)
  receipt=dict(mode=mode,opt=opt,source_sha256=hashes,source_image_sha256=identity,command=command,
   binary_sha256=hashlib.sha256(exe.read_bytes()).hexdigest(),returncode=result.returncode,stdout=result.stdout,stderr=result.stderr)
  (image/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
  assert result.returncode==0,result.stdout+result.stderr
  results[mode]=receipt
 def lines(mode,label):return [x for x in results[mode]['stdout'].splitlines() if x.startswith(label)]
 a,b=list(results)
 assert lines(a,'LE_CONTROL_PHYSICAL')==lines(b,'LE_CONTROL_PHYSICAL'),'Physical native IEEE64 word changed'
 paired=[]
 for oldline,newline in zip(lines(a,'LE_CONTROL_DIAGNOSTIC'),lines(b,'LE_CONTROL_DIAGNOSTIC'),strict=True):
  x=oldline.split();y=newline.split();assert x[1]==y[1]
  ov=list(map(float,x[2:]));nv=list(map(float,y[2:]));assert ov[:4]==nv[:4]
  seconds,D,Td,Tn=ov[:4];expected=(-D/seconds)*1819*(Td-Tn)
  delta=[n-o for n,o in zip(nv[4:],ov[4:])]
  assert abs(delta[0]-expected)<1e-10 and abs(delta[2]-expected)<1e-10
  assert delta[1]==0 and delta[3]==0,'Other component LE changed'
  paired.append(dict(case=int(x[1]),expected_delta_w_m2=expected,total_delta=delta[0],dry_delta=delta[2]))
 assert len(paired)==6
 report=dict(status='PASS',qualification='FOCUSED_NATIVE_DIAGNOSTIC_CONTROL_NOT_REGIONAL_QUALIFICATION',opt=opt,
  baseline_git=BASELINE,physical_word_exact=True,paired=paired,runs=results)
 (out/'receipt.json').write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps({k:v for k,v in report.items() if k!='runs'},indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--opt',choices=['O0','O2'],required=True)
 a=p.parse_args();main(a.output.resolve(),a.opt)
