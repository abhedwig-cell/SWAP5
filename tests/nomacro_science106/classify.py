"""Preserve the first read; classify zero-port controls without a fictional PASS."""
import argparse,json,pathlib,sys
from decimal import Decimal as D,localcontext
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import git,H
from tests.nomacro_science106.ledger import render,CONTROLS
from tests.nomacro_science106.activity import original_rain_activity
FIRST='829c4f38c0babb50db6978c47b0e9382e4bc0e19'

def classify(first,output=None):
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');raw=(first/'PREFIX106.json').read_bytes();q=json.loads(raw)
 assert q['status']=='ORIGINAL_PREFIX106_READ_FAILURE_OR_NONDISCRIMINATING_CONTROL_PRESERVED_NOT_QUALIFIED' and q['actual_reader_source']==FIRST and not q['energy_context_failures'] and q['independent_reader_controls']==72 and q['original_regular_HTTP_members_independently_read_and_hashed']==4140
 assert q['model_executions']==q['compiler_executions']==q['excluded_pair_actual_selections']==0
 expected_inactive={(name,'rain-units') for name in q['contexts'] if name.endswith('-cold')};assert len(expected_inactive)==4 and {tuple(v) for v in q['control_non_discriminating_contexts']}==expected_inactive
 body,inverse=render();assert (first/'PREFIX_OBSERVER106.py').read_bytes()==body and q['observer_inverse']==inverse
 activity=original_rain_activity();contexts={};controls={};book_custody={};prefix_count=0;refused=inactive=0
 for name,c in q['contexts'].items():
  assert c['status']=='ALL_FIXED_ORIGIN_ENERGY_PREFIXES_PASS' and c['own_complete_native_cold_exact'] and c['current_runtime_qualified'] is False
  a=activity[name];assert a['frames']==c['prefix_count'] and a['artifact_id']==c['artifact_id'] and a['original_HTTP_sha256']==c['original_HTTP_sha256']
  b=(first/(name+'-BOOK106.json')).read_bytes();book=json.loads(b);p=book['prefix106'];assert {k:v for k,v in book.items() if k!='prefix106'}==c['old_period_endpoint_result_exact'] and len(p['prefixes'])==p['prefix_count']==c['prefix_count']
  assert p['fixed_energy_limit_J_cm2']=='1e-9' and p['limit_scaled_by_frame_count'] is False and p['global_liquid_diagnostic']['fixed_limit_kg_m2']=='1e-12' and p['global_liquid_diagnostic']['qualified'] is True
  with localcontext() as ctx:
   ctx.prec=100;maximum=local=liquid=D(0)
   for row in p['prefixes']:
    actual=D(row['actual_complete_stock_J_cm2'])-D(row['original_complete_stock_J_cm2'])-D(row['accumulated_external_heat_J_cm2']);assert actual==D(row['energy_prefix_residual_J_cm2'])
    maximum=max(maximum,abs(actual));local=max(local,abs(D(row['local_energy_residual_J_cm2'])));liquid=max(liquid,abs(D(row['liquid_prefix_residual_kg_m2'])))
   assert maximum==D(p['maximum_absolute_prefix_residual_J_cm2'])<=D('1e-9') and local==D(p['maximum_absolute_local_residual_J_cm2'])<=D('1e-9') and liquid==D(p['global_liquid_diagnostic']['maximum_absolute_prefix_residual_kg_m2'])<=D('1e-12')
  controls[name]={};assert set(q['controls'][name])==set(CONTROLS)
  for control,r in q['controls'][name].items():
   if r['status']=='INTERPRETATION_REFUSED':
    assert r['exception']=='AssertionError' and not r['model_or_raw_trace_changed'];controls[name][control]=r;refused+=1
    if control=='prefix-drift':assert r['reason'][:2]==['prefix106','prefix-drift'] and D(r['reason'][-1])<=D('1e-9')
   else:
    assert r['status']=='NOT_DISCRIMINATING_IN_THIS_ORIGINAL_CONTEXT' and (name,control) in expected_inactive
    assert a['all_original_gross_rain_volumes_zero'] and not a['energy_rain_units_control_applicable'] and D(a['actual_soil_gross_liquid_supply_cm'])==D(a['actual_intercepted_liquid_supply_cm'])==D(a['actual_gross_liquid_supply_heat_J_cm2'])==0
    controls[name][control]=dict(status='NOT_APPLICABLE_ZERO_ORIGINAL_GROSS_RAIN',original_first_read_role=r['status'],source_proved_zero_port_activity=a,scientific_PASS=False,raw_trace_model_or_gate_changed=False);inactive+=1
  contexts[name]=c;book_custody[name]=dict(member=name+'-BOOK106.json',bytes=len(b),sha256=H(b));prefix_count+=c['prefix_count']
 assert (refused,inactive,prefix_count)==(68,4,6140)
 r=dict(status='ORIGINAL_FOUR_NATIVE_PREFIX106_COMPLETE_ENERGY_AND_SEPARATE_LIQUID_PREFIX_DIAGNOSTIC_QUALIFIED_ACTIVE_CONTROLS_REFUSED_ZERO_RAIN_NA',actual_classifier_source=actor,first_original_reader_source=FIRST,first_report=dict(member='PREFIX106.json',bytes=len(raw),sha256=H(raw),original_status=q['status'],original_result_or_roles_modified=False),contexts=contexts,controls=controls,book_custody=book_custody,rain_activity=activity,total_prefixes=prefix_count,active_interpretation_controls_refused=refused,inapplicable_zero_rain_controls=inactive,zero_rain_controls_scientific_PASS=False,original_regular_HTTP_members_read_and_hashed=4140,whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',original_profile_current_runtime_qualified=False,private_E24_B1_rollback_qualified=False,new_water_production_qualification_claimed=False,model_executions=0,compiler_executions=0,unchanged_native_periods_reexecuted=0,excluded_pair_actual_selections=0,root_task_active=True)
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 if output:output.write_text(json.dumps(r,indent=2)+'\n')
 print(json.dumps({k:v for k,v in r.items() if k not in ['contexts','controls','book_custody','rain_activity']}));return r

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--first',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();classify(a.first,a.output)
