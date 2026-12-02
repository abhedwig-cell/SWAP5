"""Decode only captured original 28-term binary64 exports; no model execution."""
from decimal import Decimal,localcontext
import json,math,struct

def audit(raw):
 records=[json.loads(line) for line in raw.splitlines()]
 assert 0<len(records)<=128
 results=[]
 with localcontext() as context:
  context.prec=80
  for index,record in enumerate(records):
   assert record['index']==index and record['kind']=='actual-original-28-exported-binary64-terms'
   assert record['inferior_state_written'] is False and record['original_function_called_by_observer'] is False
   bits=bytes.fromhex(record['terms_raw_little_endian_hex']);assert len(bits)==224
   terms=struct.unpack('<28d',bits);assert list(terms)==record['terms'] and all(map(math.isfinite,terms))
   exact=sum((Decimal.from_float(t) for t in terms),Decimal(0))
   ordinary=sum(terms)
   fields={}
   for scope in ['state','budget']:
    fields[scope]={}
    for key,value in record[scope].items():
     b=bytes.fromhex(value['raw_little_endian_hex']);assert len(b)==8
     v=struct.unpack('<d',b)[0];assert v==value['value'] and math.isfinite(v)
     fields[scope][key]=v
   dt=fields['state']['dt'];start=fields['budget']['budget_start'];now=fields['state']['t1900']
   # Reproduce original binary64 criterion spelling; exact sum is a diagnostic.
   limit=1e-10*(now-start+dt);assert limit>0
   results.append(dict(index=index,exact_decimal80_sum=str(exact),
    correctly_rounded_binary64_sum=float(exact),ordinary_python_binary64_sum=ordinary,
    ordinary_sum_error=str(Decimal.from_float(ordinary)-exact),
    original_elapsed_limit_binary64=limit,exact_sum_exceeds_original_limit=abs(exact)>Decimal.from_float(limit),
    stock_terms_raw_hex=[bits[i*8:(i+1)*8].hex() for i in range(16,28)],
    original_budget_total=fields['budget']['budget_total'],original_budget_step=fields['budget']['budget_step']))
 return dict(status='CAPTURED_ORIGINAL_TERMS_EXACT_SUM_AUDITED_NOT_MODEL_PASS',count=len(results),records=results,
  formation_rounding_cause_proven=False,physical_or_mass_limits_changed=False,model_executions=0)
