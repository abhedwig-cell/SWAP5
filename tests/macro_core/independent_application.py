"""Predeclared second application through the existing production bootstrap."""
import argparse,importlib.util,json,re,subprocess
from pathlib import Path
from run import ROOT,FC,command,sha
from representative_core import fixture

def main():
 p=argparse.ArgumentParser()
 for k in ('cache','build-dir','result-dir'):p.add_argument('--'+k,type=Path,required=True)
 p.add_argument('--matrix-phase',action='store_true',help='Explicit corrected local matrix phase v4, separate application material identity')
 p.add_argument('--hydraulic-wall',action='store_true',help='Explicit hydraulic-potential wall v5, separate application material identity')
 a=p.parse_args();prior=json.loads(a.cache.read_text());assert prior['complete']and sha(FC)==prior['compiler_sha256']
 if a.hydraulic_wall:assert a.matrix_phase
 build=a.build_dir.resolve();out=a.result_dir.resolve()
 for d in (build,out):assert ROOT not in d.parents and d!=ROOT;d.mkdir(parents=True,exist_ok=False)
 includes=[Path(x[2:])for x in prior['flags']if x.startswith('-I')]
 flags=[x for x in prior['flags']if not x.startswith(('-I','-J'))]+['-I'+str(build),*['-I'+str(x)for x in includes],'-J'+str(build)]
 spec=importlib.util.spec_from_file_location('deps',ROOT/'tests/support/augment_bartholomeus_backend_sources.py');dep=importlib.util.module_from_spec(spec);spec.loader.exec_module(dep);dep.USE_RE=re.compile(dep.USE_RE.pattern.replace(r'use\s*',r'use\b\s*'),dep.USE_RE.flags)
 probe='tests/macro_core/priority04_core_case.f90';stub='tests/macro_core/science03_fmr_material_stubs.f90'
 ordered,_=dep.strict_closure(ROOT,['src/runtime/mod_fmr_production_application_bootstrap.f90','src/runtime/mod_fmr_macropore_core_profile.f90',probe],[stub,probe]);ordered=ordered[:-1]+[ROOT/'src/legacy/b1_10_port/headcalc.f90',ordered[-1]]
 cache={x['source']:x for x in prior['objects']if 'object'in x};changed=set()
 r=dict(scope='Predeclared independent rain/drainage/dry application; same production bootstrap/kernel, no new model runtime or field-equality claim.',compiler_sha256=sha(FC),source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),flags=flags,objects=[],runs={},complete=False,predeclaration_sha256=sha(ROOT/'integration/macro-core-priority04/INDEPENDENT_APPLICATION_CONTRACT.md'))
 r['consistent_matrix_phase']=a.matrix_phase
 r['hydraulic_potential_wall']=a.hydraulic_wall
 def persist():(out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
 for i,source in enumerate(ordered):
  label=source.relative_to(ROOT).as_posix();body=source.read_text();old=cache.get(label,{})
  if label==stub:
   body=body.replace('[-0.5d0, -1.5d0]','[-2.5d0, -7.5d0]').replace('[1.0d0, 1.0d0]','[5.0d0, 5.0d0]').replace('[0.5d0,1.0d0,1.0d0]','[2.5d0,5.0d0,5.0d0]')
  if label==probe:
   body=fixture(wet_wall=True)
   assert body.count('p%bottom_mode=7')==1
   body=body.replace('p%bottom_mode=7','p%bottom_mode=2',1)
   body=body.replace('wet_wall_darcy=.true.)','wet_wall_darcy=.true.,continuous_saturated_head_difference=.true.)')
   if a.matrix_phase:
    marker='continuous_saturated_head_difference=.true.)';assert body.count(marker)==1
    body=body.replace(marker,'continuous_saturated_head_difference=.true.,consistent_matrix_phase=.true.)')
    body=body.replace('60900','61000')
   if a.hydraulic_wall:
    marker='consistent_matrix_phase=.true.)';assert body.count(marker)==1
    body=body.replace(marker,'consistent_matrix_phase=.true.,hydraulic_potential_wall=.true.)').replace('61000','61100')
   assert body.count('  implicit none')==1
   body=body.replace('  implicit none','  use mod_fmr_production_application_bootstrap\n  use mod_fmr_serialized_multiswap_runtime,only:fmr_serialized_column_result_t\n  implicit none',1)
   marker="  call require(ok,'macropore policy configured independently')";assert body.count(marker)==1
   body=body.replace(marker,marker+'\n  call independent_application()\n  stop',1)
   body=body.replace('contains\n','contains\n'+(ROOT/'tests/macro_core/independent_application.inc').read_text()+'\n',1)
   (out/'independent_application.f90').write_text(body)
  snapshot=build/source.name;snapshot.write_text(body);imports={m.lower()for m in dep.USE_RE.findall(body)}
  if old:assert sha(old['object'])==old['object_sha256']
  if old.get('source_sha256')==sha(snapshot)and not imports&changed:r['objects'].append(dict(old,recompiled=False));continue
  obj=build/(str(i).zfill(3)+'-'+source.stem+'.o');limit=60 if any(x in label for x in ('serialized_reference_backend','production_application_bootstrap'))else 20
  c=command([FC,*flags,'-c',snapshot,'-o',obj],build,limit);row=dict(source=label,source_sha256=sha(snapshot),compiled_snapshot=str(snapshot),compile=c);r['objects'].append(row);persist();assert c['returncode']==0,c
  row.update(object=str(obj),object_sha256=sha(obj),modules={})
  for name in (m.lower()for m in dep.MODULE_RE.findall(body)):
   before=next((x/(name+'.mod')for x in includes if(x/(name+'.mod')).exists()),None);after=build/(name+'.mod');row['modules'][name]=dict(before=sha(before)if before else None,after=sha(after))
   if before is None or sha(before)!=sha(after):changed.add(name)
 exe=build/'independent.exe';rsp=build/'link.rsp';rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"'for x in [*flags,*[x['object']for x in r['objects']],'-o',exe]));r['link']=command([FC,'@'+str(rsp)],build,20);persist();assert r['link']['returncode']==0
 r.update(executable=str(exe),executable_sha256=sha(exe),build_complete=True);persist();(build/'build.json').write_text(json.dumps(r,indent=2)+'\n')
 for action in ('hot','cold'):
  try:c=command([exe,'drainage',action,out/action,out/'hot-checkpoint.bin'],out,20)
  except subprocess.TimeoutExpired as e:r['censor']=dict(route=action,limit_seconds=20,stdout=str(e.stdout),stderr=str(e.stderr));persist();return
  r['runs'][action]=c;persist();assert c['returncode']==0,(action,c['stdout'][-2000:],c['stderr'][-2000:])
 assert(out/'cold-initial.bin').read_bytes()==(out/'hot-checkpoint.bin').read_bytes()
 assert(out/'cold-final.bin').read_bytes()==(out/'hot-final.bin').read_bytes()
 r.update(complete=True,files={p.name:dict(bytes=p.stat().st_size,sha256=sha(p))for p in out.glob('*.bin')},canonical_admitted=False,full_macro_goal_achieved=False);persist();print('INDEPENDENT_PRODUCTION_APPLICATION_HOT_COLD_PASS',max(x['seconds']for x in r['runs'].values()))
if __name__=='__main__':main()
