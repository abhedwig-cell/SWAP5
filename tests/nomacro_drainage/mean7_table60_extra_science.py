"""Read exact frontend/source observations and retain original pre-READY roles."""
import hashlib,json
H=lambda b:hashlib.sha256(b).hexdigest()


def frontend(a,prefix,source):
 raw=a.get(prefix+'/RESULT.json');q=json.loads(raw);assert q['actual_source']==source and q['compiler_executions']==q['model_executions']==q['excluded_tillage9_model_selections']==0 and not q['blocked_calls']
 assert len(q['refusals'])==48 and len(q['valid_alternatives'])==4 and len(q['positive_inputs'])==2
 for item in q['refusals']:
  assert item['error']
  if item['name'].endswith('-missing-file'):assert item['actual_table_sha256'] is None and not any(n.startswith(prefix+'/'+item['name']+'/Kavg_') for n in a.names)
  else:assert item['actual_table_sha256']
  for name,pin in item['actual_input_inventory'].items():assert H(a.get(prefix+'/'+item['name']+'/'+name))==pin
 for item in q['valid_alternatives']:
  assert item['new_input_binding']!=item['parent_input_binding'] and item['actual_original_input_tolerance_unchanged']
 return dict(report_sha256=H(raw),frontend_refusals=48,valid_alternative_inputs=4,genuine_input_controls=2,compiler_executions=0,model_executions=0)


def source_interfaces(a,path,source):
 raw=a.get(path);q=json.loads(raw);assert q['actual_source']==source and q['status']=='THREE_MEAN7_SOURCE_ONLY_INTERFACES_PASS_NOT_RUNTIME_QUALIFIED'
 assert q['compiler_executions']==q['model_executions']==0 and not q['blocked_calls'] and len(q['contexts'])==3
 for row in q['contexts']:assert row['emission']['actual_head']==source and row['emission']['compiler_executions']==row['emission']['model_executions']==0
 return dict(report_sha256=H(raw),source_only_contexts=3,compiler_executions=0,model_executions=0)


def initial(a):
 result={}
 for v,marker in [(1,b'no input date within simulation period'),(2,b'incomplete meteofile')]:
  prefix='original-zero-day-failed-pilot-v'+str(v);raw=a.get(prefix+'/RESULT.json');q=json.loads(raw);out=a.get(prefix+'/trajectory/original/donor.stdout');error=a.get(prefix+'/trajectory/original/swap.err')
  assert q['status']=='FAILED_BOUNDED_MEAN7_FEEDBACK_NOT_QUALIFIED' and len(q['commands'])==1 and q['commands'][0]['returncode']==0
  assert marker in error and b'HYBRID_READY' not in out and b'HYBRID_DAY_RETURN' not in out
  result[str(v)]=dict(original_report_sha256=H(raw),original_stdout_sha256=H(out),original_swap_error_sha256=H(error),role='ORIGINAL_NATIVE_INPUT_REFUSAL_BEFORE_READY',physical_model_days=0,not_reclassified_as_runtime_or_science_pass=True)
 result['frontend']=frontend(a,'original-mean7-table60-input-refusals-v3','dd1c4971557ceefe3cc04337802a04e49e23632b')
 result['source_interfaces']=source_interfaces(a,'original-records/SWKMEAN60_SOURCE_ONLY_INTERFACES_V4.json','dd1c4971557ceefe3cc04337802a04e49e23632b')
 return result
