"""Affected actual-port reread and immutable admitted107 proof inheritance."""
import copy,hashlib,io,json,zipfile
from tests.nomacro_science71.git_bytes import RetainedArchive,H,git
from tests.nomacro_science108.inspect import binding,public,rollback,witness,same
from tests.nomacro_science108.fresh_native import images,SOURCE

def previous107(pin):
 meta=RetainedArchive(pin);code=RetainedArchive(meta.manifest['code_admission_custody']);ca=code.manifest['actual_admission'];ma=meta.manifest['actual_metadata_actors']
 assert ca['PR']==2084 and ca['M']==ma['P']=='a47a49b9faa357cf30ccec036e0d9e5be49d0d09' and ma['M']=='cdd3307cab27536a05a8faa9441eed9aec1c1cb8' and ma['PR']==2085 and ca['canonical_admitted']
 assert ca['hard_guard_observed_tool_chunk']=='294450' and ma['hard_guard_observed_tool_chunk']=='ee5cf6' and ca['PR_selected_terminal_success']==11 and ca['canonical_selected_terminal_success']==4
 reports=[]
 def commit(raw,sha,tree):assert hashlib.sha1(b'commit '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==sha and raw.splitlines()[0]==('tree '+tree).encode()
 for actor in ['C','S','M']:
  r=json.loads(code.read(actor+'107.json'));assert r['actual_head']==r['scope']['actual_head']==ca[actor] and r['actual_tree']==ca['actual_tree'];commit(code.read(actor+'_RAW_COMMIT107.bin'),ca[actor],ca['actual_tree']);assert json.loads(code.read(actor+'_CONTROLS107.json'))['count']==66
  r.pop('actual_head');r['scope'].pop('actual_head');reports.append(r)
  s=json.loads(meta.read('METADATA_'+actor+'_SCOPE107_V1.json'));assert s['actual_metadata_head']==ma[actor] and s['code_M']==ca['M'] and not s['sealed_code_or_science_owner_executed'];assert json.loads(meta.read('METADATA_'+actor+'_CONTROLS107_V1.json'))['count']==10;commit(meta.read('METADATA_'+actor+'_RAW_COMMIT107.bin'),ma[actor],ma['actual_tree'])
 assert reports[0]==reports[1]==reports[2] and ca['original_PR_HTTP_equals_genuine_S'] and ca['original_canonical_HTTP_equals_actual_M']
 science=reports[0]['current_selected107'];past=reports[0]['actual_retained_canonical106'];assert science['total_actual_energy_prefixes']==72 and science['total_actual_control_refusals']==252 and science['native_original_members_read']==3274 and past['original106_prefix_books']==6140 and past['original106_zero_rain_NOT_APPLICABLE']==4
 # The new current source contract checks every prior tree entry literally.
 # Inherit admitted immutable books rather than rerunning completed old readers/models.
 return dict(status='ACTUAL107_CODE_METADATA_SIGNATURES_AND_IMMUTABLE_LITERAL_DEPENDENCY_INHERITANCE',code_admission={k:ca[k] for k in ['PR','P','C','S','M','actual_tree','hard_guard_observed_tool_chunk','PR_selected_terminal_success','canonical_selected_terminal_success']},metadata_admission=ma,source_controls_per_actor=66,metadata_controls_per_actor=10,original107_prefixes=72,original107_control_refusals=252,original106_prefix_books=6140,original106_active_controls=68,original106_zero_rain_NOT_APPLICABLE=4,immutable_prior_qualified_report=reports[0],old_closed_owners_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0)

def selected(pins):
 a=RetainedArchive(pins['native108']);local=RetainedArchive(pins['local108']);expected=copy.deepcopy(a.manifest['qualification']);assert a.manifest['local108']==pins['local108'];contexts={};members=0
 def context(name,reader,build,prefix,shape,gap,case_reader):
  b=binding(reader,build,case_reader);p=public(reader,prefix);d=rollback(reader,shape);w=witness(reader,gap,shape);r=dict(binding=b,public=p,rollback=d,witness=w)
  # Also independently demand complete own native and raw soil cold suffix equality.
  images(reader,prefix,json.loads(reader(prefix+'/CURRENT108.json'))['routes']['selected']['binding']);contexts[name]=r;assert same(r,expected['contexts'][name]);return r
 for opt in ['O0','O2']:
  context('local-'+opt,local.read,'local-'+opt+'/build','audit/public-'+opt+'-v1','audit/rollback-'+opt+'-v1','audit/witness-'+opt+'-v1',lambda n:local.read('qualified-inputs/case/'+n))
 cut=json.loads(a.read('audit/ORIGINAL_NATIVE108_HTTP_CUSTODY_V1.json'));assert cut['actual_source']==SOURCE and cut['original_run_conclusion']=='success'
 role=json.loads(a.read('audit/ORIGINAL9A_INPUT_ROLE_CUSTODY108_V1.json'));assert role==expected['actual_controlled_input_role'] and not role['new_values_invented_in108'] and not role['field_measurement_or_historical_equivalence_claimed']
 for ar in cut['artifacts']:
  raw=a.read('original-http/'+str(ar['id'])+'.zip');assert H(raw)==ar['sha256'] and len(raw)==ar['bytes'];z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None;index=json.loads(a.read('original-http/'+str(ar['id'])+'-MEMBERS.json'))
  for n,pin in index.items():raw=z.read(n);assert len(raw)==pin['bytes'] and H(raw)==pin['sha256'];members+=1
  host='Windows' if 'windows' in ar['name'] else 'Ubuntu';q=json.loads(z.read('NATIVE108.json'));assert q['actual_source']==SOURCE and q['actual_public_model_child_processes']==16 and q['actual_thermal_shape_driver_processes']==24
  for n,sha in role['all_actual_controlled_input_hashes_exact'].items():assert H(z.read('inputs/case/'+n))==sha
  assert H(z.read('inputs/energy24.dat'))==role['forcing_sha256']
  for opt in ['O0','O2']:
   r=context(host+'-'+opt,z.read,opt+'/build',opt+'/public',opt+'/rollback',opt+'/witness',lambda n:z.read('inputs/case/'+n));assert same(r,json.loads(z.read(opt+'/FRESH_NATIVE108.json'))) and same(r,q['contexts'][opt])
 assert members==4494 and len(contexts)==6
 expected.update(current_binding_rechecked_at=git('rev-parse','HEAD').decode().strip(),current_affected_actual_raw_books_recomputed=True,old_closed_owners_executed=False,unchanged_completed_models_reexecuted=0)
 return expected
