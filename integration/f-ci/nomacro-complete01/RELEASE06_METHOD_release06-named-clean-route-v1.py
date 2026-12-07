from pathlib import Path
from decimal import Decimal,localcontext
import hashlib,json,subprocess,sys,time
E=Path(__file__).parent;W=E.parent;P=W/'release06-canonical-package-v1/package';C=Path('C:/Users/Veldh012/OneDrive - Wageningen University & Research/Documents/ChatGPT/SWAP5-finaliseren/tools/storage/cleanup.py');T='01a1e8b4-228b-75f1-8ac4-b07ca1e15713';S='5b28544af10acfa9f23a49ccc7fb0140bef78821'
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def assess(name,days,cut):
 full=E/f'release06-{name}-full-v1';resume=E/f'release06-{name}-resume-v1';a=[json.loads(v) for v in (full/'daily.jsonl').read_text().splitlines()];b=[json.loads(v) for v in (resume/'daily.jsonl').read_text().splitlines()];physical=lambda r:{k:v for k,v in r.items() if k not in ('column','revision')}
 assert len(a)==days and len(b)==days-cut and [physical(v) for v in a[cut:]]==[physical(v) for v in b]
 with localcontext() as ctx:
  ctx.prec=100;total=Decimal(0);daily=prefix=Decimal(0)
  for row in map(lambda v:json.loads(v,parse_float=Decimal),(full/'daily.jsonl').read_text().splitlines()):
   residual=sum(row['stock_start_cm'])-sum(row['stock_end_cm'])+sum(row['external_flux_cm'][:7])-sum(row['external_flux_cm'][7:]);assert row['committed'] and abs(residual)<=Decimal('1e-10');total+=residual;daily=max(daily,abs(residual));prefix=max(prefix,abs(total))
 return dict(project=name,canonical=S,days=days,restart_day=cut,exact_complete_physical_suffix=True,daily_water_max_cm=str(daily),cumulative_prefix_max_cm=str(prefix),stronger_prefix_bound_claimed=False,full_result_sha256=H(full/'RESULT.json'),restart_result_sha256=H(resume/'RESULT.json'),full_native_terminal_comparison='PENDING_SEPARATE_EVIDENCE',scientific_equivalence='NOT_QUALIFIED')
q=dict(status='RUNNING_CLEAN_CANONICAL_NAMED_APPLICATION_ROUTE',canonical=S,applications=[assess('grass',1827,365)],events=[],general_release_qualified=False)
save=lambda:(E/'RELEASE06_CLEAN_NAMED_ROUTE_V1.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');save()
try:
 for name,model,days,cut in [('hupsel','HYBRID_HUPSEL_WATER',1096,365),('saltfarm','HYBRID_SALTFARM_WATER',1461,109)]:
  raw=subprocess.check_output([sys.executable,'-B',C,'allocate','--task',T,'--kind','build','--name',f'release06-clean-{name}-O2-v1','--variant','O2','--source-ref',S,'--recipe','Documented exact canonical package build/full run/cold restart O2; release06-named-clean-route-v1.py']);root=Path(json.loads(raw)['path']);bundle=root/'bundle';base=[sys.executable,'-B',P/'tools/solute/run_water.py','--no-macro-release','--model',model,'--reference-work',W/'release06-clean-provider-O2-v1/provider']
  for label,args in [('build',['--build-only','--kernel-opt','O2','--output',bundle]),('full',['--build-bundle',bundle,'--days',days,'--checkpoint-at',cut,'--timeout-seconds',120,'--output',E/f'release06-{name}-full-v1']),('resume',['--build-bundle',bundle,'--days',days,'--restart',E/f'release06-{name}-full-v1'/f'accepted-column-1-day-{cut}.zip','--restart-day',cut,'--checkpoint-at',days,'--timeout-seconds',120,'--output',E/f'release06-{name}-resume-v1'])]:
   tick=time.perf_counter()
   with (root/(label+'.stdout')).open('xb') as out,(root/(label+'.stderr')).open('xb') as err:r=subprocess.run(list(map(str,base+args)),cwd=P,stdout=out,stderr=err,timeout=300)
   q['events'].append(dict(project=name,role=label,returncode=r.returncode,seconds=time.perf_counter()-tick));save();r.check_returncode()
  q['applications'].append(assess(name,days,cut));save()
 q['status']='THREE_CLEAN_CANONICAL_FULL_APPLICATIONS_AND_EXACT_PHYSICAL_COLD_SUFFIXES_PASS_FURTHER_RELEASE_GATES_PENDING'
except Exception as error:q.update(status='FAILED_CLEAN_CANONICAL_ROUTE_ORIGINAL_RESULTS_RETAINED',error=repr(error));raise
finally:save()
print(q['status'],flush=True)
