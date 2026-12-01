import argparse,hashlib,json,os,re,shutil,subprocess,sys,time
from decimal import Decimal as D
from pathlib import Path
SHA=lambda b:hashlib.sha256(b).hexdigest()
def main():
 ap=argparse.ArgumentParser()
 for n in ['source','work','evidence']:ap.add_argument('--'+n,type=Path,required=True)
 ap.add_argument('--attempt',default='v2')
 a=ap.parse_args();source=a.source.resolve();root=a.work.resolve();ev=a.evidence.resolve();ev.mkdir(parents=True,exist_ok=True);data=dict(events=[],results=[])
 def save():(ev/'execution.json').write_text(json.dumps(data,indent=2,default=str)+'\n')
 for factor in [2,4]:
  oldlabel=f'saltfarm-dt0.01-grid{factor}';label=oldlabel+'-mapped-'+a.attempt;inp=root/(label+'-input');build=root/(label+'-build');full=root/(label+'-full');shutil.copytree(root/(oldlabel+'-input'),inp)
  ini=inp/'swap.ini';raw=ini.read_bytes();text=raw.decode('cp1252');matches=list(re.finditer(r'(?m)^\s*(\w+)\s*=',text));segments=[]
  for i,m in enumerate(matches):
   body=text[m.end():matches[i+1].start() if i+1<len(matches) else len(text)];words=body.split();name=m[1]
   if name=='NUMNOD':assert words==['195'];words=[str(195*factor)]
   elif name in ['H','TSOIL','CML']:assert len(words)==195;words=[v for v in words for _ in range(factor)]
   else:assert len(words)==1
   segments.append(name+' = '+'\n '.join(' '.join(words[j:j+8]) for j in range(0,len(words),8))+'\n')
  new=''.join(segments).encode('cp1252');ini.write_bytes(new)
  rec=dict(label=label,project='saltfarm',dtmax='0.01',grid_factor=factor,derived_initial_field='PIECEWISE_CONSTANT_PARENT_CELL_SUBDIVISION',original_ini_sha256=SHA(raw),derived_ini_sha256=SHA(new),inputs={p.relative_to(inp).as_posix():SHA(p.read_bytes()) for p in inp.rglob('*') if p.is_file()},full=str(full),status='SELECTED');data['results'].append(rec);save()
  base=[sys.executable,'-B',str(source/'tools/solute/run_water.py'),'--model','HYBRID_NOMACRO_WATER','--experimental-project',str(inp),'--experimental-time-step-policy','configured-dtmax-physical-growth-v2','--reference-work',str(root/'refine-provider'),'--kernel-opt','O2']
  for step,args in [('build',['--build-only','--output',str(build)]),('full',['--build-bundle',str(build),'--days','400','--timeout-seconds','180','--output',str(full)])]:
   start=time.monotonic();c=subprocess.run(base+args,cwd=source,capture_output=True,timeout=210,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'})
   for suffix,value in [('stdout',c.stdout),('stderr',c.stderr)]:(ev/(label+'-'+step+'.'+suffix)).write_bytes(value)
   data['events'].append(dict(command=base+args,returncode=c.returncode,seconds=time.monotonic()-start));save()
   if c.returncode:rec['status']='FAILED_OR_CENSORED';save();break
  else:
   first=lambda p:json.loads((p/'daily.jsonl').read_text().splitlines()[0],parse_float=D)
   original=first(root/'saltfarm-dt0.01-grid1-full');current=first(full)
   water=abs(sum(current['stock_start_cm'])-sum(original['stock_start_cm']));salt=abs(current['solute_start_mg_cm2']-original['solute_start_mg_cm2'])
   rec.update(status='EXECUTED',initial_water_difference_cm=water,initial_solute_difference_mg_cm2=salt,initial_inventory_preserved=water<=D('1e-10') and salt<=D('1e-10'));save()
if __name__=='__main__':main()
