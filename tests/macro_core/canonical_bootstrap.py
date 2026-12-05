"""Fresh unchanged canonical production bootstrap/dispatch owner driver."""
import argparse,importlib.util,json,re,subprocess
from pathlib import Path
from run import ROOT,FC,command,sha

def main():
 p=argparse.ArgumentParser();p.add_argument('--opt',choices=('O0','O2'),required=True)
 for key in ('build-dir','result-dir'):p.add_argument('--'+key,type=Path,required=True)
 a=p.parse_args();build=a.build_dir.resolve();out=a.result_dir.resolve()
 for path in (build,out):assert ROOT not in path.parents;path.mkdir(parents=True,exist_ok=False)
 shell=ROOT/'tests/fapp/run_ppa_wu01_production_application_bootstrap.sh'
 body=shell.read_text();common=re.search(r'^COMMON=\((.*?)\)',body,re.M|re.S).group(1).split();assert all(not x.startswith('$')for x in common)
 flags=[*common,'-'+a.opt,'-I'+str(build),'-J'+str(build)]
 spec=importlib.util.spec_from_file_location('deps',ROOT/'tests/support/augment_bartholomeus_backend_sources.py');dep=importlib.util.module_from_spec(spec);spec.loader.exec_module(dep);dep.USE_RE=re.compile(dep.USE_RE.pattern.replace(r'use\s*',r'use\b\s*'),dep.USE_RE.flags)
 probe='tests/fapp/test_ppa_wu01_production_application_bootstrap.f90';stub='tests/fsi/fsi04_real_headcalc_stubs.f90'
 ordered,_=dep.strict_closure(ROOT,[probe],[stub,probe]);ordered=ordered[:-1]+[ROOT/'src/legacy/b1_10_port/headcalc.f90',ordered[-1]]
 r=dict(scope='Unchanged genuine canonical production-bootstrap owner driver: standalone, Rutter, groundwater/worker dispatch and public refusals. Original fourcell stub and original compiler flags including OpenMP. Not the optional macro application and not full canonical admission.',optimization=a.opt,source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),compiler_sha256=sha(FC),owner_recipe_sha256=sha(shell),flags=flags,objects=[],complete=False)
 def persist():(out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
 for i,source in enumerate(ordered):
  snapshot=build/source.name;snapshot.write_bytes(source.read_bytes());obj=build/(str(i).zfill(3)+'-'+source.stem+'.o')
  limit=60 if any(x in source.name for x in ('mod_fmr_serialized_reference_backend','mod_fmr_production_application_bootstrap'))else 20
  c=command([FC,*flags,'-c',snapshot,'-o',obj],build,limit);row=dict(source=source.relative_to(ROOT).as_posix(),source_sha256=sha(snapshot),compiled_snapshot=str(snapshot),compile=c);r['objects'].append(row);persist();assert c['returncode']==0,c
  row.update(object=str(obj),object_sha256=sha(obj))
 exe=build/'bootstrap.exe';rsp=build/'link.rsp';rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"'for x in [*flags,*[x['object']for x in r['objects']],'-o',exe]))
 r['link']=command([FC,'@'+str(rsp)],build,20);persist();assert r['link']['returncode']==0
 r.update(executable=str(exe),executable_sha256=sha(exe),build_complete=True);persist();(build/'build.json').write_text(json.dumps(r,indent=2)+'\n')
 try:c=command([exe],out,20)
 except subprocess.TimeoutExpired as e:r.update(outcome='CENSORED_WALL_20',censor=dict(limit_seconds=20,stdout=str(e.stdout),stderr=str(e.stderr)));persist();return
 r['run']=c;persist();assert c['returncode']==0,c
 assert 'PPA-WU01 PRODUCTION APPLICATION BOOTSTRAP GATE PASS'in c['stdout']
 r.update(complete=True,stable_lines=[x for x in c['stdout'].splitlines()if x.startswith('PPA_WU01_')],canonical_admitted=False,full_macro_goal_achieved=False);persist();print(a.opt,'EXISTING_CANONICAL_BOOTSTRAP_OWNER_DRIVER_PASS',c['seconds'])

if __name__=='__main__':main()
