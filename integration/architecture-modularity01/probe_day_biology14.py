"""One declared smaller caller interval diagnostic from an actual rejected day origin."""
import argparse,hashlib,json,os,subprocess,time,traceback
from pathlib import Path
R=Path(__file__).resolve().parents[2];H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--bundle',type=Path,required=True);p.add_argument('--origin',type=Path,required=True);p.add_argument('--day',type=int,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir();meta=json.loads((a.bundle/'APPLICATION.json').read_bytes());build=meta['build'];compiler=build['compile'][0]['command']['argv'][0];j=dict(status='RUNNING',binding=meta['binding'],events=[],scope='Diagnostic only: ordinary actual refused full day and a single declared caller dt=.001 instead of .002. Same kernels, parameters, tolerances/retry policies,20s. No default-policy or seasonal PASS implied.')
 def save():(a.output/'PROBE14.json').write_text(json.dumps(j,indent=2)+'\n')
 def run(label,argv):
  tick=time.monotonic();q=subprocess.Popen(list(map(str,argv)),cwd=a.output,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env={**os.environ,'PATH':str(Path(compiler).parent)+os.pathsep+os.environ.get('PATH','')})
  try:so,se=q.communicate(timeout=max(0,20-(time.monotonic()-tick)));censored=False
  except subprocess.TimeoutExpired:q.kill();so,se=q.communicate();censored=True
  row=dict(label=label,argv=list(map(str,argv)),returncode=q.returncode,censored=censored,seconds=time.monotonic()-tick,limit_seconds=20,deadline_includes_process_creation=True);j['events'].append(row);(a.output/(label+'.stdout')).write_bytes(so);(a.output/(label+'.stderr')).write_bytes(se);save();return row
 save()
 try:
  source='app/hybrid_water/macro_biology14.f90';body=(R/source).read_text();assert body.count('dt=material%values(3)')==1;generated=a.output/'smaller_caller14.f90';generated.write_text(body.replace('dt=material%values(3)','dt=.001d0'));j['original_main_sha256']=H(R/source);j['generated_main_sha256']=H(generated)
  objects=[]
  for row in build['compile']:
   assert H(R/row['source'])==row['source_sha256']and H(row['object'])==row['object_sha256']
   if row['source']!=source:objects.append(Path(row['object']))
  flags=[x for x in build['flags']if not x.startswith(('-I','-J'))]+['-I'+str(a.output),'-J'+str(a.output)]+['-I'+str(p)for p in dict.fromkeys(Path(x['object']).parent for x in reversed(build['compile']))]
  v=run('compile',[compiler,*flags,'-c',generated,'-o',a.output/'main.o']);assert v['returncode']==0 and not v['censored'];objects.append(a.output/'main.o');exe=a.output/'smaller_caller14.exe';rsp=a.output/'link.rsp';rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"'for x in[*flags,*objects,'-o',exe]));v=run('link',[compiler,'@'+str(rsp)]);assert v['returncode']==0 and not v['censored']
  soil=a.origin/'native.bin';crop=a.origin/'native.bin-crop.bin';j['origin_soil_sha256']=H(soil);j['origin_crop_sha256']=H(crop)
  def native(label,exe):return run(label,[exe,a.bundle/'input/native-input',soil,a.output/(label+'.bin'),meta['project']['material_id'],a.day+1,crop,''])
  ordinary=native('ordinary',a.bundle/'native-build'/Path(build['executable']).name);smaller=native('smaller',exe);j.update(status='ACTUAL_DIAGNOSTIC_OUTCOMES_RETAINED',ordinary=ordinary,smaller=smaller)
  for label in ('ordinary','smaller'):
   retained=a.output/(label+'.bin-retained.bin')
   if retained.exists():assert retained.read_bytes()==soil.read_bytes()and(a.output/(label+'.bin-crop-retained.bin')).read_bytes()==crop.read_bytes()
 except Exception as e:j.update(status='ACTUAL_FAILURE_RETAINED',error=repr(e),traceback=traceback.format_exc());raise
 finally:save()
 print(j['status'])
if __name__=='__main__':main()
