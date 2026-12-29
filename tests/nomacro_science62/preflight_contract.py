"""Refuse the initial mass-only frozen-profile proposal at real saturation.

This checks feasibility of a prospective new model, not an old physical owner.
It never invents original pressure from a saturated water amount.
"""
import argparse,hashlib,json
from pathlib import Path
def inspect(audit,output):
 data=json.loads(audit.read_bytes());assert data['status']=='ACTUAL_WATER_TO_FROZEN_PHASE_INTERFACE_AUDIT_ONLY';rows=[]
 for context in data['contexts']:
  steps=[]
  for row in context['audit']['first_two_actual_intervals']:
   q=row['actual_request'];saturated=[i+1 for i,(w,s)in enumerate(zip(q['water0'],q['porosity']))if w==s]
   assert saturated and set(saturated).issubset(range(22,35));assert not context['audit']['missing_active_dry_gas_donors']
   steps.append(dict(step=row['step'],saturated_nodes=saturated,mass_only_inverse_available=False,original_hydraulic_pressure_in_request=False))
  rows.append(dict(original_HTTP_member=context['original_HTTP_member'],actual_request_member_sha256=context['actual_request_member_sha256'],steps=steps))
 result=dict(status='ORIGINAL_PROSPECTIVE_MASS_ONLY_FROZEN_PROFILE_REFUSED_AT_ACTUAL_SATURATION',proposal_contract_version=1,actual_audit_source=data['actual_reader_source'],actual_audit_sha256=hashlib.sha256(audit.read_bytes()).hexdigest(),actual_reader_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),contexts=rows,reason='Every selected request contains actual saturated cells: initial nodes22..34 and later remaining nodes23..34. Existing58 strictly requires0<Se<1. Water amount alone does not determine saturated/positive original hydraulic pressure. Do not silently clamp theta_s, dry the profile, invent measured pressure or relabel RFCP as ice.',source_or_physics_changed=False,original_E52_failure=False,original_B1_heat_defect_established=False,producer_implemented=False,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 output.write_text(json.dumps(result,indent=2));print(result['status']);return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--audit',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();inspect(a.audit,a.output)
