"""Affected current E26 calendars, exact literal preservation and own cold energy."""
import argparse,ast,copy,io,json,os,pathlib,subprocess,sys,traceback,zipfile
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git
from app.soil_energy26 import original_project as literal
from app.soil_energy112 import original_project as selected
from app.soil_energy24.render_original import transform
from app.soil_energy08.protocol import frames
from tests.nomacro_energy26.reference import local_reader,native_state,read_events
from tests.nomacro_science111.ledger import audit as prefix_audit

def associate(model,bundle,producer_case,case,forcing):
 binding,_=model.identity(bundle,producer_case,forcing);model.preflight(case,forcing);before=binding['inputs'];after=dict(model.inputs.inventory(case));assert set(before)==set(after) and {n for n in before if before[n]!=after[n]}=={'swap.swp','283.met'}
 meta=json.loads((bundle/'BUILD.json').read_bytes());project=model.inputs.load(case,time_step_policy=meta['parent_BUILD']['identity']['time_step_policy'],original_output=True);result=copy.deepcopy(binding);result.update(case=project.case,inputs=after)
 result['case_association']=dict(actual_binary_producer=meta['actual_source'],original_producer_binding=binding,new_runtime_inputs=after,role='Exact original distinct manufactured delayed-harvest carrier; same physical binary and explicit model/phase; no compile or original-producer/period relabelling',same_model_and_phase=True,old_primary_period_not_relabelled=True)
 return result,project

def associated_runner(model):
 text=(R/'app/soil_energy26/original_project.py').read_text();n=next(n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef) and n.name=='run');source=('\n'.join(text.splitlines()[n.lineno-1:n.end_lineno])+'\n').encode()
 body,inverse=transform(source,[('def run(bundle,case,forcing,output,days,','def run(bundle,producer_case,case,forcing,output,days,',1),('binding,project=identity(bundle,case,forcing)','binding,project=associate(bundle,producer_case,case,forcing)',1)],'Literal original E26 transaction loop with explicit original delayed-calendar association; selected112 private artifact validation retained')
 namespace=model.functions() if model is selected else dict(model.__dict__);namespace.update(associate=lambda b,p,c,f:associate(model,b,p,c,f));exec(body,namespace);return namespace['run'],body,inverse

def cold_exact(base,start,days):
 hot=base/'full';cold=base/('cold' if start==2 else 'cold-bare');hot_frames=list(frames(hot/'original/energy08-trace.txt'));cut=hot_frames[0][0]+start;assert [f for f in hot_frames if f[0]>=cut-1e-8]==list(frames(cold/'original/energy08-trace.txt'))
 dormant=0
 for name,block in [('energy24-surface.txt',4),('energy24-original-input.txt',4),('energy24-inventory.txt',1)]:
  def rows(path):
   text=path.read_text().splitlines();assert len(text)%block==0;return [text[i:i+block] for i in range(0,len(text),block)]
  a=[r for r in rows(hot/'original'/name) if float(r[0].split()[1])>=cut-1e-8];b=rows(cold/'original'/name)
  if name=='energy24-surface.txt':a=[[r[0].rsplit(' ',1)[0],*r[1:]] for r in a];b=[[r[0].rsplit(' ',1)[0],*r[1:]] for r in b]
  if name=='energy24-original-input.txt':
   for left,right in zip(a,b):
    h,j=left[0].split(),right[0].split()
    if h!=j:
     assert start!=2 and h[6:]==j[6:]==['0','F'] and h[5]=='3' and j[5]=='0';h[5]=j[5];assert h==j and left[1:]==right[1:];left[0]=right[0];dormant+=1
  assert a==b,name
 for day in range(start+1,days+1):
  with zipfile.ZipFile(hot/f'accepted-column-1-day-{day}.zip') as a,zipfile.ZipFile(cold/f'accepted-column-1-day-{day}.zip') as b:assert all(a.read(n)==b.read(n) for n in literal.host.CHECKPOINT_FILES)
 return dict(complete_native_and_physical_suffix_exact=True,original_dormant_SW_INTER_hot3_cold0_labels=dormant,raw_selector_labels_preserved=True)

def read(out,build,cache):
 execution=json.loads((out/'EXECUTION112.json').read_bytes());assert execution['status']=='CURRENT_PUBLIC112_EIGHT_AFFECTED_MODEL_ROUTES_EXECUTED_INDEPENDENT_QUALIFICATION_PENDING' and len(execution['runs'])==8
 report=dict(status='BEFORE_CURRENT_PUBLIC112_INDEPENDENT_ENERGY_AND_NATIVE_READ',actual_reader_source=git('rev-parse','HEAD').decode().strip(),actual_execution_source=execution['actual_source'],contexts={},whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',strict_private_B1_rollback_not_inferred_from_periods=True,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
 local,source,inverse=local_reader();(out/'LOCAL_READER112.py').write_bytes(source);(out/'LOCAL_READER_INVERSE112.json').write_text(json.dumps(inverse,indent=2)+'\n')
 try:
  for calendar,days,post in [('application',4,3),('later-harvest',5,4)]:
   for route,starts in [('literal',[0]),('selected',[0,2,post])]:
    base=out/calendar/route
    for start in starts:
     kind='full' if not start else 'cold' if start==2 else 'cold-bare';directory=base/kind/'original';origin=None if not start else base/'full'/f'accepted-column-1-day-{start}.zip';final=base/kind/f'accepted-column-1-day-{days}.zip';kwargs={} if not start else dict(initial_temperature=native_state(origin)[1])
     if kind=='cold-bare':assert native_state(origin)[0]==0;kwargs['allow_bare_only']=True
     q=local(directory,**kwargs);p=prefix_audit(directory,origin,final);events=read_events(directory);key=calendar+'/'+route+'/'+kind;report['contexts'][key]=dict(local=q,complete_period_and_prefix=p,events=events)
     if start:report['contexts'][key]['cold_preservation']=cold_exact(base,start,days)
     (out/'CURRENT112.json').write_text(json.dumps(report,indent=2)+'\n')
   a=out/calendar/'literal/full';b=out/calendar/'selected/full';physical={}
   for name in ['energy08-trace.txt','energy24-surface.txt','energy24-original-input.txt','energy24-inventory.txt','energy26-export.txt']:
    raw=(a/'original'/name).read_bytes();assert (b/'original'/name).read_bytes()==raw,('Selected/literal physical trace differs',calendar,name);physical[name]=H(raw)
   native={}
   for day in range(1,days+1):
    with zipfile.ZipFile(a/f'accepted-column-1-day-{day}.zip') as x,zipfile.ZipFile(b/f'accepted-column-1-day-{day}.zip') as y:
     for name in literal.host.CHECKPOINT_FILES:raw=x.read(name);assert y.read(name)==raw;native[str(day)+'/'+name]=H(raw)
   expected=[2] if calendar=='application' else [1,2];assert [e['kind'] for e in report['contexts'][calendar+'/selected/full']['events']]==expected
   report['contexts'][calendar+'/selected/full']['literal_physical_trace_sha256']=physical;report['contexts'][calendar+'/selected/full']['literal_complete_native_sha256']=native
  assert len(report['contexts'])==8;report.update(status='CURRENT_PUBLIC112_EIGHT_FULL_COLD_NATIVE_COMPLETE_DECLARED_ENERGY_AND_LITERAL_PRESERVATION_PASS',actual_selected_thermal_prefixes=sum(v['complete_period_and_prefix']['prefix111']['thermal_prefixes'] for k,v in report['contexts'].items() if '/selected/' in k),actual_selected_export_prefixes=sum(v['complete_period_and_prefix']['prefix111']['completed_event_prefixes'] for k,v in report['contexts'].items() if '/selected/' in k));(out/'CURRENT112.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='contexts'}));return report
 except BaseException as e:
  report.update(status='CURRENT_PUBLIC112_ORIGINAL_INDEPENDENT_READ_FAILURE_PRESERVED_NOT_QUALIFIED',exception=type(e).__name__,reason=str(e));(out/'CURRENT112.json').write_text(json.dumps(report,indent=2)+'\n');p=out/'ORIGINAL_READ_EXCEPTION112.txt'
  if not p.exists():p.write_text(traceback.format_exc())
  raise

def run(out,build,cache):
 assert out.is_dir() and not any(out.iterdir());actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');report=dict(status='BEFORE_CURRENT_PUBLIC112_AFFECTED_MODEL_ROUTES',actual_source=actor,runs={},model_child_processes=0,compiler_executions=0,events=[],whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def save():(out/'EXECUTION112.json').write_text(json.dumps(report,indent=2)+'\n')
 previous=subprocess.Popen
 def observed(*args,**kwargs):
  argv=list(map(str,args[0] if args else kwargs['args']));name=pathlib.Path(argv[0]).stem.lower()
  if name in ['gfortran','gcc','ar']:raise AssertionError('Compiler invoked during model-only stage')
  if name in ['energy26-donor','day_kernel']:report['model_child_processes']+=1;report['events'].append(dict(argv=argv,cwd=str(kwargs.get('cwd',os.getcwd())),status='BEFORE_MODEL_CHILD'));save()
  return previous(*args,**kwargs)
 save();subprocess.Popen=observed
 try:
  for calendar,days,post in [('application',4,3),('later-harvest',5,4)]:
   for route,model,starts in [('literal',literal,[0]),('selected',selected,[0,2,post])]:
    target=out/calendar/route;target.mkdir(parents=True);bundle=build/route;case=cache/calendar/'case';forcing=cache/calendar/'energy26.dat'
    for start in starts:
     kind='full' if not start else 'cold' if start==2 else 'cold-bare';kwargs={} if not start else dict(restart=target/'full'/f'accepted-column-1-day-{start}.zip',restart_day=start)
     if calendar=='application':q=model.run(bundle,case,forcing,target/kind,days,**kwargs)
     else:
      fn,body,inverse=associated_runner(model);(target/'ASSOCIATED_RUNTIME_METHOD.py').write_bytes(body);(target/'ASSOCIATED_RUNTIME_INVERSE.json').write_text(json.dumps(inverse,indent=2)+'\n');q=fn(bundle,cache/'application/case',case,forcing,target/kind,days,**kwargs)
     key=calendar+'/'+route+'/'+kind;report['runs'][key]=dict(result=q,BUILD_sha256=H((bundle/'BUILD.json').read_bytes()),actual_build_source=json.loads((bundle/'BUILD.json').read_bytes())['actual_source'],status='ACTUAL_CURRENT_ROUTE_EXECUTED_INDEPENDENT_QUALIFICATION_PENDING');save();print('Executed '+key,flush=True)
  assert len(report['runs'])==8 and report['model_child_processes']==16;report['status']='CURRENT_PUBLIC112_EIGHT_AFFECTED_MODEL_ROUTES_EXECUTED_INDEPENDENT_QUALIFICATION_PENDING';save()
 except BaseException as e:report.update(status='CURRENT_PUBLIC112_ORIGINAL_MODEL_FAILURE_PRESERVED_NOT_QUALIFIED',exception=type(e).__name__,reason=str(e));save();(out/'ORIGINAL_MODEL_EXCEPTION112.txt').write_text(traceback.format_exc());raise
 finally:subprocess.Popen=previous
 return read(out,build,cache)

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--build',type=pathlib.Path,required=True);p.add_argument('--cache',type=pathlib.Path,required=True);p.add_argument('--read-only',action='store_true');a=p.parse_args();(read if a.read_only else run)(a.output.resolve(),a.build.resolve(),a.cache.resolve())
