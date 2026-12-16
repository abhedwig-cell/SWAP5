"""Bounded calls retaining failed and censored observations as evidence."""
import os,subprocess,time
from pathlib import Path
from run import FC

def command(args,cwd,timeout=20):
 start=time.monotonic();argv=[str(x)for x in args]
 env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1');env['PATH']=str(Path(FC).parent)+os.pathsep+env.get('PATH','')
 try:
  p=subprocess.run(argv,cwd=cwd,capture_output=True,timeout=timeout,env=env)
  code,out,err,censored=p.returncode,p.stdout,p.stderr,False
 except subprocess.TimeoutExpired as e:
  code,out,err,censored=None,e.stdout or b'',e.stderr or b'',True
 return dict(argv=argv,returncode=code,seconds=time.monotonic()-start,limit_seconds=timeout,
             stdout=out.decode(errors='replace'),stderr=err.decode(errors='replace'),censored=censored)
