"""Map original Windows or Ubuntu raw mean7 contexts without source rebinding."""
from pathlib import Path
import json,hashlib
from mean7_table60_archive_science import positive
H=lambda b:hashlib.sha256(b).hexdigest()
WIN0='dd1c4971557ceefe3cc04337802a04e49e23632b'
WIN='ac3a2fab49adf41e63fb9f609e4163edf0000748'
LINUX='3527f555a1d97fd322fd46afc4a9238533102aa0'


def observe(cohort,initial,host,opt,work):
 assert host in ('Windows','Ubuntu') and opt in ('O0','O2');windows=host=='Windows'
 prefix='original-Windows-'+opt+'-evidence' if windows else ''
 matrix=prefix+'/qualification-v1' if windows else 'qualification'
 raw=cohort.get(matrix+'/RESULT.json');q=json.loads(raw)
 assert q['status']=='TWO_MEAN7_CURRENT_NATIVE_INPUT_FOOTER_REFUSALS_FULL_COLD_AND_PUBLIC_CONTEXTS_PASS_NOT_ADMITTED'
 assert q['actual_observer']==(WIN if windows else LINUX) and q['optimization']==opt
 assert (q['claimed_primary_days'],q['compiled_native_refusals'],q['old_primary_periods_reexecuted'])==(8,54,0)
 assert q['retained_primary_days']==(4 if windows and opt=='O0' else 0)
 work.mkdir();contexts=[]
 for i,item in enumerate(q['contexts']):
  assert item['name']==['ordinary','log81'][i]
  pilot=windows and opt=='O0' and i==0
  if pilot:
   profile=prefix+'/ordinary-v3';build='original-Windows-builds/m60w0c0v3/bundle'
   witness=prefix+'/ordinary-native-witness-v2';original=prefix+'/ordinary-native-witness-v1';native=prefix+'/ordinary-native-controls-v1';public=prefix+'/ordinary-public-v1'
  else:
   profile=matrix+'/c'+str(i)+'-profile';witness=matrix+'/c'+str(i)+'-witness';original=None;native=matrix+'/c'+str(i)+'-native';public=matrix+'/c'+str(i)+'-public'
   build=('original-Windows-builds/'+('m60w0restv1' if opt=='O0' else 'm60w2v1') if windows else 'builds')+'/c'+str(i)+'/bundle'
  input_prefix=('original-mean7-table60-inputs-v3/' if windows else 'inputs/')+item['name']
  value=positive(cohort,profile,build,initial,input_prefix,work/('c'+str(i)),suffix='.exe' if windows else '',witness=witness,witness_original=original,native=native,public=public)
  assert value['actual_model_producer']==item['actual_model_source']==(WIN0 if pilot else WIN if windows else LINUX)
  assert value['actual_BUILD_sha256']==item['actual_BUILD_sha256'] and value['profile_result_sha256']==item['actual_profile_sha256']
  for kind,path in [('witness',witness),('native',native),('public',public)]:assert H(cohort.get(path+'/RESULT.json'))==item[kind+'_result_sha256']
  contexts.append(dict(name=item['name'],**value));print('INDEPENDENT_MEAN7_CONTEXT_PASS',host,opt,item['name'],flush=True)
 return dict(status='TWO_MEAN7_ORIGINAL_ARCHIVED_CONTEXTS_INDEPENDENT_INPUT_NATIVE_WATER_COLD_PUBLIC_PASS',host=host,optimization=opt,actual_matrix_observer=q['actual_observer'],actual_matrix_sha256=H(raw),contexts=contexts,primary_days=8,exact_cold_windows=2,compiled_native_refusals=54,genuine_controls=4,public_early_refusals=54,public_endpoints=16,public_one_day_trials_separate=8,compiler_executions=0,model_executions=0,canonical_admission=False)
