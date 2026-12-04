"""Current independent CDE56 science from actual immutable Git archive bytes."""
from pathlib import Path
from contextlib import ExitStack
import argparse,hashlib,json,math,subprocess,sys
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from coefficient55_archive_science import materialize
from coefficient56_checkpoint_science import observe as native_laws
from coefficient56_windows_science import observe_archive as windows
from coefficient56_portable_science import observe as portable
from coefficient56_native_observe import observe as components
from coefficient56_source_inheritance import audit
from coefficient56_parent_admission import parent_admission
H=lambda b:hashlib.sha256(b).hexdigest()
STEMS={
 1:'COEFFICIENT56_ORIGINAL_CDE_SHORT_FEEDBACK_AND_STOCK_FAILURE_RAW_V1',
 2:'COEFFICIENT56_CORRECTED_SHORT_REAL_PROCESS_AND_NATIVE_GAP_RAW_V2',
 3:'COEFFICIENT56_UBUNTU_ORIGINAL_SOURCE_HTTP_AND_INDEPENDENT_CUSTODY_RAW_V3',
 4:'COEFFICIENT56_WINDOWS_FULL35_NATIVE_CONSTITUTIVE_PUBLIC_FAILURES_AND_PRESERVATION_RAW_V4',
}


def small_original_process(archive,opt):
 prefix='coefficient56-real-sorption-'+opt+'-v1';q=json.loads(archive.get(prefix+'/RESULT.json'))
 assert q['status']=='REAL_ORIGINAL_CDE_SORPTION_PROCESS_OLD_DEFECT_CORRECTED_STOCK_AND_TWO_GENUINE_FAILURE_CONTROLS_PASS' and len(q['contexts'])==4 and q['model_days']==0
 for item in q['commands']+q['contexts']:
  out=archive.get(prefix+'/'+item['stdout']);err=archive.get(prefix+'/'+item['stderr']);assert H(out)==item['stdout_sha256'] and H(err)==item['stderr_sha256']
  if 'expected_refusal' not in item:assert item['returncode']==0;continue
  if item['expected_refusal'] is not None:
   assert item['returncode']!=0 and item['expected_refusal'].encode() in out+err and b'CDE56_REAL_ORIGINAL_PROCESS_COMPLETED' not in out;continue
  assert item['returncode']==0 and b'CDE56_REAL_ORIGINAL_PROCESS_COMPLETED' in out
  before=[];after=[]
  for line in out.decode().splitlines():
   fields=line.split()
   if fields and fields[0] in ('CDE56_INVERSE_BEFORE','CDE56_INVERSE_AFTER'):
    row=[int(fields[1]),*map(float,fields[2:])];assert len(row)==7 and all(map(math.isfinite,row));(before if fields[0].endswith('BEFORE') else after).append(row)
  assert before==item['actual_before'] and after==item['actual_after'] and len(after)==113
  # These controlled original inputs are separately retained in both variants.
  text=archive.get(prefix+'/'+item['role']+'/swap.swp').decode('cp1252')
  import re
  def scalar(key):
   v=re.findall(r'(?mi)^\s*'+key+r'\s*=\s*([^!\r\n]+)',text);assert len(v)==1;return float(v[0].strip())
  cref,kf,exponent=map(scalar,['CREF','KF','FREXP'])
  error=math.fsum(abs(theta*cml+density*kf*cref*(cml/cref)**exponent-cmsy)*dz for i,theta,cml,cmsy,dz,density,stock in after)
  assert error==item['integrated_absolute_forward_stock_residual_mg_cm2']
  assert (error>1e-10)==(item['role']=='original-relative-stop')
 assert [r[3] for r in q['contexts'][0]['actual_after']]==[r[3] for r in q['contexts'][1]['actual_after']]
 assert q['contexts'][0]['actual_conserved_stock_mg_cm2']==q['contexts'][1]['actual_conserved_stock_mg_cm2']
 return dict(status='REAL_ORIGINAL_CDE_FORWARD_LAW_OLD_DEFECT_CORRECTED_INVERSE_IDENTICAL_CMSY_AND_TWO_FAILURE_CONTROLS_INDEPENDENTLY_PASS',optimization=opt,actual_controller=q['actual_controller_source'],old_error=q['contexts'][0]['integrated_absolute_forward_stock_residual_mg_cm2'],corrected_error=q['contexts'][1]['integrated_absolute_forward_stock_residual_mg_cm2'],genuine_compiled_failure_controls=2,model_days=0)


def qualify(proof,work,save):
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()
 q=dict(status='RUNNING_CURRENT_CDE56_ACTUAL_GIT_SCIENCE',actual_reader_source=head,actual_immutable_proof=proof,archives={},Windows=[],Linux=[],compiler_executions=0,model_executions=0,original_SOURCE_BUILD_or_native_ids_rebound=False,canonical_admission=False)
 save(q)
 with ExitStack() as stack:
  source=GitArchiveSource(R,proof);archives={}
  for number,stem in STEMS.items():
   archive=Archive(source,stem,stack)
   for name in archive.names:archive.get(name)
   archives[number]=archive;q['archives'][stem]=dict(manifest_sha256=archive.manifest_sha256,archive_sha256=archive.record['sha256'],bytes=archive.record['bytes'],parts=archive.record['parts'],members=len(archive.names));save(q)
  for opt in ['O0','O2']:
   q['Windows'].append(windows(archives[4],archives[1],opt,work/('win'+opt)));save(q)
   q['Linux'].append(portable(source,opt,work/('linux'+opt),api_archive=archives[3]));save(q)
   stem='COEFFICIENT56_UBUNTU_'+opt+'_ORIGINAL_ARTIFACT_V1';raw=(source/(stem+'.json')).read_bytes();record=json.loads(raw);q['archives'][stem]=dict(manifest_sha256=H(raw),archive_sha256=record['sha256'],bytes=record['bytes'],parts=record['parts'],members=len(record['members']));save(q)
  q['original_small_CDE_process_contrasts']=[small_original_process(archives[2],opt) for opt in ['O0','O2']];save(q)
  q['original_Linux_components']=components([Path(p) for result in q['Linux'] for p in result['component_directories_for_dual_optimization_observer']]);save(q)
  # Independent reread of the original B0 failure: never count it as a pass.
  original=work/'original-B0';original.mkdir();profile=original/'profile';materialize(archives[1],'coefficient56-feedback-O0-reactive-v1',profile);build=original/'build';build.mkdir();(build/'BUILD.json').write_bytes(archives[1].get('work/c56fr0v1/bundle/BUILD.json'));inputs=original/'inputs';inputs.mkdir();meta=json.loads((build/'BUILD.json').read_bytes())
  for name,digest in meta['inputs'].items():
   raw=archives[1].get('coefficient56-inputs-v2/closed-constant-implicit-mean4-reactive-cde/'+name);assert H(raw)==digest;path=inputs/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
  failed=native_laws(profile,build,inputs);assert failed['status']=='INDEPENDENT_NATIVE_WATER_OR_CDE_CONSTITUTIVE_INVENTORY_REFUSAL_NOT_QUALIFIED' and failed['maximum_integrated_absolute_constitutive_error_mg_cm2']>1e-10;q['original_B0_stock_failure_not_qualified']=failed
  gap=json.loads(archives[2].get('coefficient56-before-native-stock-guard-v2/RESULT.json'));assert gap['status']=='REAL_COMPILED_FINITE_CML_CMSY_INCONSISTENCY_REACHED_READY_GAP_NOT_QUALIFIED' and len(gap['controls'])==3
  for item in gap['controls']:
   prefix='coefficient56-before-native-stock-guard-v2/'+item['role'];out=archives[2].get(prefix+'/donor.stdout');err=archives[2].get(prefix+'/donor.stderr');assert H(out)==item['stdout_sha256'] and H(err)==item['stderr_sha256'] and item['ready'] and item['returncode']==100 and b'HYBRID_READY' in out and b'HYBRID_DAY_RETURN' not in out
  q['original_pre_guard_readiness_gap_not_qualified']=gap;save(q)
  default=json.loads(archives[4].get('COEFFICIENT56_WHOLE_ACTUAL_WATER55_SOURCE_EMISSIONS_V2.json'));q['actual_current_source_inheritance']=audit(default);q['genuine_parent55_admission']=parent_admission(head);save(q)
  accounting=json.loads(archives[4].get('COEFFICIENT56_PUBLIC_SUPPORT_COMPILER_ACCOUNTING_V1.json'));assert accounting['original_generic_zero_counter_not_inherited_as_all_compiler_absence'] and accounting['actual_new_observed_public_coherent_negative_support_C_compiles']==1;q['public_support_C_compiler_accounting_correction']=accounting
  negative=json.loads(archives[4].get('c56public-consistency-v1/RESULT.json'));assert negative['status']=='PUBLIC_COHERENT_CDE56_CARRIER_CONSTITUTIVE_REFUSAL_BEFORE_READY_NO_DAY_OR_PUBLICATION_PASS' and negative['model_days']==negative['physical_Fortran_compiler_executions']==0 and negative['support_C_compiler_executions']==1
  for name,item in negative['actual_logs'].items():assert H(archives[4].get('c56public-consistency-v1/'+name))==item['sha256']
  q['additional_public_coherent_constitutive_refusal']=negative
  assert len(q['Windows'])==len(q['Linux'])==2
  q.update(status='TWENTYFOUR_DUAL_HOST_CDE56_FULL35_FROM_ACTUAL_GIT_DECIMAL_NATIVE_CONSTITUTIVE_COLD_ORIGINAL_SOURCE_PROVIDER_HTTP_FAILURE_AND_PUBLIC_CUSTODY_PASS',positive_full35_contexts=24,positive_primary_days=840,exact_native_user_output_cold_windows=72,compiled_input_or_malformed_refusals=408,compiled_constitutive_refusals=24,additional_coherent_public_constitutive_refusals=1,genuine_compiled_input_controls=48,genuine_constitutive_controls=48,valid_other_native_dynamic_states=24,public_structural_early_refusals=384,public_native_endpoints=192,original_small_process_compiled_failure_controls=4,numerical_heat_PDE_equivalence_claimed=False,excluded_tillage9_model_periods=0,named_release_readiness='QUALIFIED_TECHNICAL_ONLY_FIXED_RC3',functional_completeness='PARTIAL_DENOMINATOR_UNKNOWN',scientific_equivalence='NOT_QUALIFIED')
 save(q);assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()==head
 return q


if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--proof',required=True);p.add_argument('--work',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();assert a.work.is_dir() and not list(a.work.iterdir());save=lambda q:a.output.write_bytes(json.dumps(q,indent=2).encode()+b'\n');q=qualify(a.proof,a.work,save);print(q['status'],flush=True)
