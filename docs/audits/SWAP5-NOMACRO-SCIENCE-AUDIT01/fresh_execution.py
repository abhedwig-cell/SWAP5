"""Audit execution harness; public model interfaces, independent observations."""
import argparse, hashlib, json, os, re, shutil, subprocess, sys, time
from pathlib import Path
SHA=lambda b:hashlib.sha256(b).hexdigest()
PROJECTS=[('grass','2.grassgrowth','HYBRID_GRASSGROWTH_WATER',1827,365,'configured-dtmax-daily-v1'),
 ('hupsel','1.hupselbrook','HYBRID_HUPSEL_WATER',1096,365,'configured-dtmax-daily-v1'),
 ('saltfarm','4.salinitystress-04dS','HYBRID_SALTFARM_WATER',1461,109,'configured-dtmax-physical-growth-v2')]
def main():
 p=argparse.ArgumentParser();p.add_argument('--source',type=Path,required=True);p.add_argument('--work',type=Path,required=True);p.add_argument('--evidence',type=Path,required=True);p.add_argument('--stage',choices=['rc3','refine'],required=True);a=p.parse_args()
 source=a.source.resolve();work=a.work.resolve();ev=a.evidence.resolve();ev.mkdir(parents=True,exist_ok=True)
 events=[];results=[]
 def save():
  (ev/'execution.json').write_text(json.dumps(dict(stage=a.stage,events=events,results=results),indent=2)+'\n')
 def run(label,args,cap=180):
  cmd=[sys.executable,'-B',str(source/'tools/solute/run_water.py'),*map(str,args)]
  start=time.monotonic();err=None
  try:
   child=subprocess.run(cmd,cwd=source,capture_output=True,timeout=cap,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'})
   rc=child.returncode;stdout=child.stdout;stderr=child.stderr
  except subprocess.TimeoutExpired as e:
   rc=None;err='AUDITOR_TIMEOUT_CENSORED';stdout=e.stdout or b'';stderr=e.stderr or b''
  (ev/(label+'.stdout')).write_bytes(stdout);(ev/(label+'.stderr')).write_bytes(stderr)
  events.append(dict(label=label,command=cmd,cwd=str(source),returncode=rc,error=err,seconds=time.monotonic()-start,stdout_sha256=SHA(stdout),stderr_sha256=SHA(stderr)));save()
  return rc==0
 provider=work/(a.stage+'-provider')
 if not run('prepare',['--no-macro-release','--prepare-sources','--reference-work',provider],240):return
 if a.stage=='rc3':
  for name,case,model,days,cut,policy in PROJECTS:
   build=work/(name+'-build');full=work/(name+'-full');resume=work/(name+'-resume')
   if not run(name+'-build',['--no-macro-release','--model',model,'--reference-work',provider,'--build-only','--kernel-opt','O2','--output',build]):continue
   args=['--no-macro-release','--model',model,'--reference-work',provider,'--build-bundle',build,'--days',days]
   if not run(name+'-full',[*args,'--checkpoint-at',cut,'--output',full]):continue
   run(name+'-resume',[*args,'--restart',full/f'accepted-column-1-day-{cut}.zip','--restart-day',cut,'--output',resume])
   results.append(dict(project=name,full=str(full),resume=str(resume),days=days));save()
 else:
  for name,case,model,days,cut,policy in PROJECTS:
   for dt,grid in [('0.04',1),('0.02',1),('0.01',1),('0.01',2),('0.01',4)]:
    label=f'{name}-dt{dt}-grid{grid}';inp=work/(label+'-input');build=work/(label+'-build');full=work/(label+'-full')
    shutil.copytree(provider/'distribution/SWAP_4.3.1/cases'/case,inp)
    swp=inp/'swap.swp';text=swp.read_text(encoding='cp1252')
    text,n=re.subn(r'(?mi)^(\s*DTMAX\s*=\s*)[^\s!]+',lambda m:m[1]+dt,text);assert n==1
    pattern=r'(?mi)^(\s*ISUBLAY\s+ISOILLAY\s+HSUBLAY\s+NCOMP[^\n]*\n)((?:[ \t]*\d+[^\n]*\n)+)'
    def refine(m):
     lines=[]
     for row in m[2].splitlines():
      fields=row.split();assert len(fields)==4
      fields[3]=str(int(fields[3])*grid);lines.append('  '+'  '.join(fields))
     return m[1]+'\n'.join(lines)+'\n'
    text,n=re.subn(pattern,refine,text);assert n==1
    swp.write_bytes(text.encode('cp1252'))
    hashes={q.relative_to(inp).as_posix():SHA(q.read_bytes()) for q in inp.rglob('*') if q.is_file()}
    results.append(dict(project=name,label=label,dtmax=dt,grid_factor=grid,inputs=hashes,full=str(full),status='SELECTED'));save()
    args=['--model','HYBRID_NOMACRO_WATER','--experimental-project',inp,'--experimental-time-step-policy',policy,'--reference-work',provider,'--kernel-opt','O2']
    if not run(label+'-build',[*args,'--build-only','--output',build]):results[-1]['status']='BUILD_REFUSED';save();continue
    ok=run(label+'-full',[*args,'--build-bundle',build,'--days',400,'--timeout-seconds',180,'--output',full],210)
    results[-1]['status']='EXECUTED' if ok else 'FAILED_OR_CENSORED';save()
 save()
if __name__=='__main__':main()
