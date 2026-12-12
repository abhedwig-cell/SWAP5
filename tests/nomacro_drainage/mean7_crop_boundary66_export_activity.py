"""Separate resolved positive export evidence from an unresolved receipt sign.

The existing absolute water conservation limit is unchanged. An outward receipt
inside that limit cannot establish a positive transport branch. Such cases keep
their actual signed bytes and qualify no positive-export activity.
"""
from decimal import Decimal
BOUND=Decimal('1e-10')

def observe(rows):
 values=[dict(day=r['day'],bottom_outward_cm=str(r['bottom_outward_cm']),drainage_outward_cm=str(r['drainage_outward_cm'])) for r in rows]
 resolved=any(Decimal(v['bottom_outward_cm'])>BOUND or Decimal(v['drainage_outward_cm'])>BOUND for v in values)
 unresolved=[v['day'] for v in values if 0<max(Decimal(v['bottom_outward_cm']),Decimal(v['drainage_outward_cm']))<=BOUND]
 if resolved:assert any(r['solute_ledger_mg_cm2'][5]>0 or r['solute_ledger_mg_cm2'][4]<0 for r in rows),'Resolved positive outward water lacks original chemical export'
 return dict(role='RESOLVED_POSITIVE_WATER_AND_CHEMICAL_EXPORT' if resolved else 'POSITIVE_EXPORT_ACTIVITY_NOT_ESTABLISHED_BY_RECEIPT_ABOVE_ABSOLUTE_WATER_BUDGET',existing_absolute_water_budget_cm=str(BOUND),positive_export_activity_qualified=resolved,unresolved_positive_receipt_days=unresolved,actual_signed_receipts=values,water_or_CDE_conservation_limit_changed=False,original_source_or_native_bytes_changed=False)
