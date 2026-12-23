"""Rebuild the exact standard core closure; native qualification stays separate."""
import argparse,importlib.util,json,re,subprocess
from pathlib import Path
from run import ROOT,FC,command,sha

def main():
 p=argparse.ArgumentParser()
 for key in ('cache','build-dir','result-dir'):p.add_argument('--'+key,type=Path,required=True)
 a=p.parse_args();prior=json.loads(a.cache.read_text());assert prior['complete'] and prior['compiler_sha256']==sha(FC)
 build=a.build_dir.resolve();out=a.result_dir.resolve();build.mkdir(parents=True,exist_ok=False);out.mkdir(parents=True,exist_ok=False)
 includes=[Path(x[2:])for x in prior['flags']if x.startswith('-I')]
 flags=[x for x in prior['flags']if not x.startswith(('-I','-J'))]+['-I'+str(build),*['-I'+str(x)for x in includes],'-J'+str(build)]
 spec=importlib.util.spec_from_file_location('deps',ROOT/'tests/support/augment_bartholomeus_backend_sources.py');dep=importlib.util.module_from_spec(spec);spec.loader.exec_module(dep)
 dep.USE_RE=re.compile(dep.USE_RE.pattern.replace(r'use\s*',r'use\b\s*'),dep.USE_RE.flags)
 changed=set();r=dict(scope='Compiler/source/object/module-coherent standard core build only; no native scientific qualification.',compiler_sha256=sha(FC),cache_sha256=sha(a.cache),flags=flags,objects=[],complete=False,scientific_pass=False)
 def persist():(out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
 for i,old in enumerate(prior['objects']):
  label=old['source'].replace('tests/macro_complete01/','tests/macro_core/');source=ROOT/label;body=source.read_text();assert sha(old['object'])==old['object_sha256']
  imports={m.lower()for m in dep.USE_RE.findall(body)};modules=[m.lower()for m in dep.MODULE_RE.findall(body)]
  if sha(source)==old['source_sha256'] and not imports&changed:r['objects'].append(dict(old,recompiled=False));continue
  snapshot=build/source.name;snapshot.write_bytes(source.read_bytes());obj=build/(str(i).zfill(3)+'-'+source.stem+'.o')
  limit=60 if 'serialized_reference_backend' in label else 20
  try:c=command([FC,*flags,'-c',snapshot,'-o',obj],build,limit)
  except subprocess.TimeoutExpired as e:r['compile_censor']=dict(source=label,limit_seconds=limit,stdout=str(e.stdout),stderr=str(e.stderr));persist();return
  row=dict(source=label,source_sha256=sha(snapshot),compiled_snapshot=str(snapshot),compile=c,recompiled=True);r['objects'].append(row);persist();assert c['returncode']==0,c
  row.update(object=str(obj),object_sha256=sha(obj),modules={})
  for name in modules:
   before=next((x/(name+'.mod')for x in includes if(x/(name+'.mod')).exists()),None);after=build/(name+'.mod')
   row['modules'][name]=dict(before=sha(before)if before else None,after=sha(after))
   if before is None or sha(before)!=sha(after):changed.add(name)
 exe=build/'core.exe';rsp=build/'link.rsp';rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"'for x in [*flags,*[x['object']for x in r['objects']],'-o',exe]))
 r['link']=command([FC,'@'+str(rsp)],build,20);persist();assert r['link']['returncode']==0
 r.update(complete=True,build_complete=True,executable=str(exe),executable_sha256=sha(exe),changed_public_modules=sorted(changed));persist()
 (build/'build.json').write_text(json.dumps(r,indent=2)+'\n');print('STANDARD_CORE_BUILD_ONLY_COMPLETE',len(r['objects']),len(changed))
if __name__=='__main__':main()
