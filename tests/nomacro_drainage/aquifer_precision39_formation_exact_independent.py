"""Independent exact product/sum diagnosis of original retained AQ29 arrays."""
from pathlib import Path
from decimal import Decimal,localcontext
import argparse,json,struct,hashlib,zipfile,math
E=Path(__file__).parent
parser=argparse.ArgumentParser();parser.add_argument('--archive',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);options=parser.parse_args()
p=options.archive
b=p.read_bytes();assert hashlib.sha256(b).hexdigest()=='735f5a93948a561e00460f1fd6525bb1cb92548909c45ba487fe416a35aba2da'
D=Decimal.from_float

def scalar(v):
 b=bytes.fromhex(v['raw_little_endian_hex']);x=struct.unpack('<d' if len(b)==8 else '<i',b)[0];assert x==v['value'];return x

def vector(v):
 b=bytes.fromhex(v['raw_little_endian_hex']);x=struct.unpack('<'+str(len(b)//8)+'d',b);assert list(x)==v['values'] and all(map(math.isfinite,x));return x

with zipfile.ZipFile(p) as z:
 assert z.testzip() is None
 raw=z.read('observations/original-cold-gdb-terms-observation/actual-persisted-v3-exported28terms.jsonl')
 records=[json.loads(line) for line in raw.splitlines()]
assert len(records)==128
out=[]
with localcontext() as c:
 c.prec=100
 first=records[0]['formation_inputs'];initial=sum((D(t)*D(d) for t,d in zip(vector(first['thetm1']),vector(first['dz']))),Decimal(0))
 for i,q in enumerate(records):
  f=q['formation_inputs'];n=scalar(f['numnod']);assert n==34
  theta,old,dz=(vector(f[k]) for k in ['theta','thetm1','dz']);assert len(theta)==len(old)==len(dz)==n
  terms=struct.unpack('<28d',bytes.fromhex(q['terms_raw_little_endian_hex']));assert list(terms)==q['terms']
  exact_stock=sum((D(t)*D(d) for t,d in zip(theta,dz)),Decimal(0))
  exported_stock=-D(terms[22]);initial_export=D(terms[16]);exact_formed=sum(map(D,terms),Decimal(0))
  adjusted=exact_formed+(initial-initial_export)-(exact_stock-exported_stock)
  fields={k:scalar(v) for k,v in f['instantaneous'].items()};dt=scalar(q['state']['dt'])
  rates=sum((D(fields[k]) for k in ['nraidt','nird','runon','qssdisum','qbot']),Decimal(0))-sum((D(fields[k]) for k in ['qrosum','epd','reva','qdrtot']),Decimal(0))
  external=D(dt)*rates-D(fields['runots'])
  delta=sum(((D(t)-D(o))*D(d) for t,o,d in zip(theta,old,dz)),Decimal(0))
  exact_step=delta+D(fields['pond'])-D(fields['pondm1'])-external
  reported_step=D(scalar(q['budget']['budget_step']))
  limit=D(1e-10*(scalar(q['state']['t1900'])-scalar(q['budget']['budget_start'])+dt))
  out.append(dict(index=i,exact_initial_stock=str(initial),exported_initial_stock_error=str(initial_export-initial),exported_current_stock_error=str(exported_stock-exact_stock),original_exported28_sum=str(exact_formed),only_stock_products_and_sums_recomputed=str(adjusted),exact_incremental_step_from_original_binary64_inputs=str(exact_step),original_incremental_step=str(reported_step),incremental_formation_rounding=str(reported_step-exact_step),original_limit=str(limit),original_export_sum_exceeds=abs(exact_formed)>limit,stock_recomputed_sum_exceeds=abs(adjusted)>limit,exact_incremental_step_exceeds=abs(exact_step)>limit))
q=dict(status='ORIGINAL_RETAINED34_NODE_STOCK_AND_FLUX_FORMATION_EXACTLY_DIAGNOSED_NO_MODEL_PASS',original_archive_sha256=hashlib.sha256(b).hexdigest(),original_trace_sha256=hashlib.sha256(raw).hexdigest(),count=128,original_export_sum_exceeds=sum(v['original_export_sum_exceeds'] for v in out),stock_recomputed_sum_exceeds=sum(v['stock_recomputed_sum_exceeds'] for v in out),exact_incremental_step_exceeds=sum(v['exact_incremental_step_exceeds'] for v in out),records=out,physics_or_thresholds_changed=False,model_executions=0,root_cause_for_full_day_proven=False)
p=options.output;assert not p.exists();p.write_text(json.dumps(q,indent=2)+'\n',encoding='utf8',newline='\n')
print(q['status'],q['original_export_sum_exceeds'],q['stock_recomputed_sum_exceeds'],q['exact_incremental_step_exceeds']);print(json.dumps(out[-1],indent=2))
