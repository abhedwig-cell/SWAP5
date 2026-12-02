"""Independent exact-binary64 audit of already retained AQ29 failed-day trace.
Reads actual archived bytes; does not execute or qualify any model period.
"""
from pathlib import Path
from decimal import Decimal,localcontext
import argparse,hashlib,json,math,struct,zipfile
E=Path(__file__).parent
parser=argparse.ArgumentParser();parser.add_argument('--archive',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);options=parser.parse_args()
p=options.archive
b=p.read_bytes();sha=hashlib.sha256(b).hexdigest()
assert sha=='186a5ff829406265b557181319e16e4693c750231fb6fbdd635a29df7345ee39'
name='observations/original-cold-gdb-observation/actual-persisted-v3-mark-and-choice.jsonl'
with zipfile.ZipFile(p) as z:
 assert z.testzip() is None
 raw=z.read(name)
records=[json.loads(line) for line in raw.splitlines()]
def number(q):
 raw=bytes.fromhex(q['raw_little_endian_hex'])
 value=struct.unpack('<d' if len(raw)==8 else '<i',raw)[0]
 assert value==q['value'] and math.isfinite(value)
 return value
marks=[];choices=[]
with localcontext() as ctx:
 ctx.prec=80
 for q in records:
  assert not q['original_physical_or_numerical_state_written_by_observer']
  assert not q['original_function_called_by_observer']
  for group in ['before','after']:
   for field in q[group].values():number(field)
  if q['kind']=='actual-persisted-v3-mark':
   args={k:number(v) for k,v in q['original_arguments'].items()}
   stock=args['stock'];limit=args['limit'];ulp=math.ulp(stock)
   criterion=bool(args['rejected'] and limit<0.5*ulp)
   assert bool(number(q['after']['mass_limited']))==criterion
   dt=number(q['before']['dt']);tc=number(q['before']['tcum'])
   total=number(q['before']['budget_total']);step=number(q['before']['budget_step'])
   exact=Decimal.from_float(total)+Decimal.from_float(step)
   rounded=Decimal.from_float(total+step)
   marks.append(dict(stock_ulp=ulp,limit=limit,limit_below_half_stock_ulp=limit<ulp/2,
     mass_limited=criterion,dt=dt,tcum=tc,exact_sum=str(exact),
     addition_roundoff=str(rounded-exact),absolute_exact_sum_over_limit=str(abs(exact)/Decimal.from_float(limit)),
     budget_residual_exceeds_limit=abs(exact)>Decimal.from_float(limit)))
  elif q['kind']=='actual-persisted-v3-retry-choice':choices.append(q)
  else:raise AssertionError(q['kind'])
assert len(records)==4207 and len(choices)==111 and len(marks)==4096
out=dict(status='EXACT_RETAINED_FAILED_DAY_TRACE_AUDITED_NO_NEW_MODEL_EXECUTION',
 original_observer_source='c8cdaec9280a04f4eb5d467ca83849f8a5fd8583',
 original_binary_producer='efe54107a920d83d94690126c2853491b07d0a43',
 original_archive_sha256=sha,trace_member=name,trace_sha256=hashlib.sha256(raw).hexdigest(),
 recorded_marks=len(marks),recorded_retry_choices=len(choices),
 mass_limited_marks=sum(v['mass_limited'] for v in marks),
 residual_exceeds_limit_marks=sum(v['budget_residual_exceeds_limit'] for v in marks),
 minimum_recorded_limit=min(v['limit'] for v in marks),
 maximum_recorded_limit=max(v['limit'] for v in marks),
 first_mark=marks[0],last_mark=marks[-1],
 full_28_terms_captured=False,root_cause_proven=False,
 missing_discriminator='Actual 28 exported binary64 terms at rejected original trial; compare exact sum and formation rounding with hydraulic budget without changing state or limits.',
 retained_failure_and_censor_roles_unchanged=True,compiler_executions=0,model_executions=0,
 qualified_prefix_days_repeated=0,full_portable_pass=False)
p=options.output;assert not p.exists()
p.write_text(json.dumps(out,indent=2)+'\n',encoding='utf8',newline='\n')
print(out['status'],len(marks),len(choices),out['residual_exceeds_limit_marks'])
