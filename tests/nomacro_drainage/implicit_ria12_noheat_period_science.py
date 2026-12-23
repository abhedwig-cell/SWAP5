"""Existing NoHeat full-period water criterion, separate from inherited daily tests."""
from decimal import Decimal,localcontext
import json
from implicit_ria12_noheat_science import observe as daily_observe

def observe(profile,compiled,inputs,*,precision=False,expected_mean=1):
    rows,result=daily_observe(profile,compiled,inputs,expected_mean=expected_mean)
    q=json.loads((profile/'RESULT.json').read_bytes());meta=json.loads((compiled/'BUILD.json').read_bytes())
    if precision:
        from ria12_water_polish import POLICY,TIME_POLICY
        assert q['water_polish_policy']==meta['identity']['water_polish_policy']==POLICY
        assert q['time_step_policy']==meta['identity']['time_step_policy']==TIME_POLICY
        source=(compiled/'headcalc.f90').read_bytes().replace(b'\r\n',b'\n')
        assert source.count(b'if (abs(budget_total+budget_step)>1d-12) flnonconv=.true.')==1
        assert source.count(b'if (abs(budget_total+budget_step)>1d-10*(t1900-budget_start+dt)) flnonconv=.true.')==1
    with localcontext() as context:
        context.prec=80
        flow=[sum(row['external_flux_cm'][i] for row in rows) for i in range(16)]
        total=sum(rows[0]['stock_start_cm'])-sum(rows[-1]['stock_end_cm'])+sum(flow[:7])-sum(flow[7:])
        accumulated=Decimal(0);largest=Decimal(0)
        for row in rows:
            accumulated+=sum(row['stock_start_cm'])-sum(row['stock_end_cm'])+sum(row['external_flux_cm'][:7])-sum(row['external_flux_cm'][7:])
            largest=max(largest,abs(accumulated))
        assert accumulated==total
        assert abs(total)<=Decimal('1e-10'),'Existing NoHeat full-period water limit exceeded: '+str(total)
    result['budgets'].update(full_period_water_residual_cm=str(total),every_water_prefix_measured_max_cm=str(largest),existing_NoHeat_period_water_limit_cm='1e-10',original_criterion_authority='docs/science/NOMACRO_RIA_WATER_POLISH_20261124.md',extra_prefix_water_limit_invented=False)
    result['explicit_precision_policy']=precision
    return rows,result
