"""One temporary observation gate; production checkout/kernel remain untouched."""
import hashlib,json,os,subprocess,time
from pathlib import Path
ROOT=Path.cwd();base=Path(__file__).parent;root=base.parent;ev=root/'macro-release06-evidence';out=root/'macro-release06-temporal283-O2/observer002';out.mkdir();old=json.loads((ev/'temporal283-build001/result.json').read_text());H=lambda b:hashlib.sha256(b).hexdigest();rows=old['compile'];backend=next(r for r in rows if r['source']=='src/runtime/mod_fmr_serialized_reference_backend.f90')
source=(ROOT/backend['source']).read_text();before='      if(self%macropore_policy%anchored_cauchy_step_ceiling) &\n        call diagnose_macro_temporal(full_state,half_state,attempt_dt,value)';after='      if(self%macropore_active) &\n        call diagnose_macro_temporal(full_state,half_state,attempt_dt,value)';assert source.count(before)==1;body=source.replace(before,after);assert body.replace(after,before)==source
overlay=out/'mod_fmr_serialized_reference_backend.f90';overlay.write_text(body);compiler=backend['command']['argv'][0];roots=sorted({Path(r['object']).parent for r in rows});flags=[x for x in old['flags']if not x.startswith(('-I','-J'))]+['-I'+str(out),'-J'+str(out)]+['-I'+str(p)for p in roots];env={**os.environ,'PATH':str(Path(compiler).parent)+os.pathsep+os.environ.get('PATH',''),'PYTHONDONTWRITEBYTECODE':'1'};record=dict(role='TEMPORARY_EXISTING_DIAGNOSTIC_GATE_ONLY_NOT_NEW_PHYSICS',source_base=old['source_head'],exact_gate_inverse=True,production_checkout_modified=False,overlay_sha256=H(overlay.read_bytes()),compile=[],physical_budgets_changed=False)
def cmd(argv,limit):
 start=time.monotonic()
 try:
  q=subprocess.run(list(map(str,argv)),cwd=out,env=env,capture_output=True,timeout=limit);r=dict(argv=list(map(str,argv)),returncode=q.returncode,stdout=q.stdout.decode(errors='replace'),stderr=q.stderr.decode(errors='replace'),seconds=time.monotonic()-start,limit_seconds=limit,censored=False)
 except subprocess.TimeoutExpired as e:r=dict(argv=list(map(str,argv)),returncode=None,stdout=(e.stdout or b'').decode(errors='replace'),stderr=(e.stderr or b'').decode(errors='replace'),seconds=time.monotonic()-start,limit_seconds=limit,censored=True)
 record['compile'].append(r);(ev/'TEMPORAL_OBSERVER_BUILD.json').write_text(json.dumps(record,indent=2)+'\n');assert r['returncode']==0,r
obj=out/'backend-observer.o';cmd([compiler,*flags,'-c',overlay,'-o',obj],60);objects=[]
for row in rows:
 if row is backend:objects.append(obj)
 else:
  p=Path(row['object']);assert H(p.read_bytes())==row['object_sha256'];objects.append(p)
exe=out/'observer.exe';rsp=out/'link.rsp';rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"'for x in[*flags,*objects,'-o',exe]));cmd([compiler,'@'+str(rsp)],20);record.update(executable=str(exe),executable_sha256=H(exe.read_bytes()),old_compiled_caller_and_all_other_objects_literal=True,build_complete=True);(ev/'TEMPORAL_OBSERVER_BUILD.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps({k:v for k,v in record.items()if k!='compile'}))
