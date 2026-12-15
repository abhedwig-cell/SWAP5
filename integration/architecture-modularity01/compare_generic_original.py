"""Compare actual generic original-interface runs with the retained original physical route."""
import argparse
from decimal import Decimal
import hashlib
import json
from pathlib import Path

H = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
FIELDS = ('stock_start_cm','stock_end_cm','external_flux_cm','pressure_head_cm',
          'groundwater_cm','drainage_outward_cm','bottom_outward_cm','active_tillage_memory')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--baseline',type=Path,required=True)
    p.add_argument('--candidate',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--cold',type=Path)
    a=p.parse_args()
    def rows(path):
        return [json.loads(x,parse_float=Decimal) for x in path.read_text().splitlines()]
    old,new=rows(a.baseline),rows(a.candidate)
    assert len(old)==len(new)==35
    maximum=Decimal(0)
    for previous,current in zip(old,new,strict=True):
        assert previous['day']==current['day'] and current['committed']
        for field in FIELDS:
            assert previous[field]==current[field], (current['day'],field)
        flux=current['external_flux_cm']
        residual=sum(current['stock_end_cm'])-sum(current['stock_start_cm'])-sum(flux[:7])+sum(flux[7:])
        assert abs(residual)<=Decimal('1e-10'), (current['day'],residual)
        maximum=max(maximum,abs(residual))
    record=dict(status='ALL_35_DAYS_PHYSICAL_FIELDS_EXACT',baseline=str(a.baseline),candidate=str(a.candidate),
        baseline_sha256=H(a.baseline),candidate_sha256=H(a.candidate),days=35,
        exact_physical_field_groups=list(FIELDS),independent_decimal_daily_max_cm=str(maximum),
        numerical_policy_or_complete_historical_model_equivalence_claim=False,
        second_authentic_field_claim=False)
    if a.cold:
        restored=rows(a.cold)
        assert len(restored)==33
        for direct,cold in zip(new[2:],restored,strict=True):
            assert direct==dict(cold,revision=cold['revision']+2)
        record.update(own_cold_all_physical_and_numerical_receipts_exact=True,
                      cold_sha256=H(a.cold),cold_rows=33)
    a.output.write_text(json.dumps(record,indent=2)+'\n')
    print(record['status'])


if __name__=='__main__':
    main()
