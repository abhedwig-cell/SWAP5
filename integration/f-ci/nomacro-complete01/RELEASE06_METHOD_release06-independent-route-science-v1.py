from pathlib import Path
from decimal import Decimal,localcontext
import hashlib,json,sys
E=Path(__file__).parent;R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');sys.path.insert(0,str(R/'tests/nomacro_drainage'))
from frost_boundary_convergence import require_convergence
cases=[]
for name in ['grass','hupsel','saltfarm','generic-hupsel']:
 root=E/f'release06-{name}-full-v1';raw=(root/'daily.jsonl').read_bytes();rows=[json.loads(v,parse_float=Decimal) for v in raw.splitlines()]
 with localcontext() as ctx:
  ctx.prec=100;w=wp=wt=s=sp=st=Decimal(0);count=0
  for row in rows:
   residual=sum(row['stock_start_cm'])-sum(row['stock_end_cm'])+sum(row['external_flux_cm'][:7])-sum(row['external_flux_cm'][7:]);assert row['committed'] and abs(residual)<=Decimal('1e-10');wt+=residual;w=max(w,abs(residual));wp=max(wp,abs(wt))
   if 'solute_ledger_mg_cm2' in row:
    ledger=row['solute_ledger_mg_cm2'];residual=row['solute_end_mg_cm2']-row['solute_start_mg_cm2']-sum(ledger[2:5])+sum(ledger[5:8]);assert abs(residual)<=Decimal('1e-10');st+=residual;s=max(s,abs(residual));sp=max(sp,abs(st));count+=1
  cases.append(dict(application=name,days=len(rows),actual_daily_rows_sha256=hashlib.sha256(raw).hexdigest(),independent_daily_water_max_cm=str(w),independent_water_prefix_max_cm=str(wp),constituent_days=count,independent_daily_solute_max_mg_cm2=str(s),independent_solute_prefix_max_mg_cm2=str(sp),stronger_absolute_prefix_bound_claimed=False,original_convergence_diagnostics=require_convergence(root)))
q=dict(status='INDEPENDENT_DAILY_WATER_AND_SOLUTE_BALANCES_PASS_ORIGINAL_CONVERGENCE_DIAGNOSTICS_READ',cases=cases,full_discrete_convergence_authority='FURTHER_RELEASE_RECONCILIATION_REQUIRED',compiler_executions=0,model_executions=0,whole_scientific_equivalence='NOT_QUALIFIED',general_release_ready=False)
(E/'RELEASE06_INDEPENDENT_ROUTE_SCIENCE_V1.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');print(json.dumps({k:v for k,v in q.items() if k!='cases'}));print([(r['application'],r['days']) for r in cases])
