"""Read actual Git archive bytes, original budgets, native laws and cold outputs.

Temporary materialization contains only retained observations and input bytes;
no compiler, native executable, full model period or frozen owner is executed.
"""
from pathlib import Path
from contextlib import ExitStack
from decimal import Decimal,localcontext
import argparse,hashlib,io,json,subprocess,sys,zipfile
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'tests/nomacro_scheduled_subsurface')]
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from coefficient55_checkpoint_science import observe
from original_output_files import compare
from coefficient55_observe_original import observe as original_observe
from coefficient55_native_observe import observe as component_observe
H=lambda raw:hashlib.sha256(raw).hexdigest()
PINS={1: {'stem': 'COEFFICIENT55_ORIGINAL_INITIALIZATION_DERIVED_INPUTS_AND_FRONTEND_GAP_RAW_V1', 'manifest_sha256': '6494d8216d273e80294af0d5a321ad5929e438d1ebe5e9474d41c38d189989cd', 'archive_sha256': '0557c94024ac865193691d84b2377b6f3b715623297a428ccae4e3e7e7e6e996'}, 2: {'stem': 'COEFFICIENT55_REAL_COMPILED_INPUT_WITNESSES_EXACT_DERIVATIVE_AND_FIRST_FAILURES_RAW_V2', 'manifest_sha256': 'dc4445fad6c74f723d827d459687ca2204a9d6de70dc29b2e3230af95dc35fad', 'archive_sha256': 'dfc55fa808b2f543a8a382dc95b03d4311ec5eee2595c8b7ef333a0fbf8dded2'}, 3: {'stem': 'COEFFICIENT55_FIRST_REAL_FULL35_MODELS_INDEPENDENT_WATER_NATIVE_COLD_AND_FAILURES_RAW_V3', 'manifest_sha256': '8f2db6c6bcb517c4406d0a2cb9774145db41349f24fd6075520026c4136c69ae', 'archive_sha256': '7358a2402784fbd990ada1c359683cd950fc454e586e7037416558ecaa373462'}, 4: {'stem': 'COEFFICIENT55_WIDER_DEFAULT_CONTEXTS_SOURCE_CONTROLS_ORIGINAL_OXYGEN_REFUSALS_AND_STRICT_PREFIX_FAILURES_RAW_V4', 'manifest_sha256': 'f7d07fb68e70855a7a8b997078a90ad9c17ef178af55c78f8c5bd6e11477ffc8', 'archive_sha256': '8d13feef9b25bb776690c129c73db63398219f044aac1aef2ac5be063401d5ab'}, 5: {'stem': 'COEFFICIENT55_FOUR_O2_FULL35_DEFAULT_SUCCESSES_AND_FAILED_STRICTER_TARGET_REPAIR_RAW_V5', 'manifest_sha256': '0eefdcadd67a59613841511cb5d3fca2924f68feda8e56674f6900137bd89f4b', 'archive_sha256': 'ac71c531de584210954f6ab0cb2b653cd8cc7080ea7b17b56dcdda620367bf2d'}, 6: {'stem': 'COEFFICIENT55_NUMERICAL_O0_RETRY_FULL35_SUCCESS_CONSTANT_CLOCK_REFUSAL_AND_OBSERVER_FAILURE_RAW_V6', 'manifest_sha256': '72387f1fb35b24e558ec84efe65e1e20f0817d1b15854bc47a51b6d650756f0d', 'archive_sha256': '389ace5871a257cea5b1fa8e603e6343041d50bdd7e81ce345287cf616339270'}, 7: {'stem': 'COEFFICIENT55_FINAL_WINDOWS_REPAIRS_NATIVE_PUBLIC_AND_INDEPENDENT_LAWS_RAW_V7', 'manifest_sha256': '68ccdf1be930e20bad4b0f5113111c2f92ef6460274995561b188659d3164eb2', 'archive_sha256': '81398502689374b91911230801677d3cded83c41ce0da650cff98f7e739f1116'}}

def rows(raw):return [json.loads(v,parse_float=Decimal) for v in raw.splitlines()]

def budgets(raw):
 values=rows(raw);assert len(values)==35;total=maximum=daily=Decimal(0)
 with localcontext() as context:
  context.prec=80
  for row in values:
   residual=sum(row['stock_start_cm'])-sum(row['stock_end_cm'])+sum(row['external_flux_cm'][:7])-sum(row['external_flux_cm'][7:])
   total+=residual;maximum=max(maximum,abs(total));daily=max(daily,abs(residual))
   assert abs(residual)<=Decimal('1e-10') and abs(total)<=Decimal('1e-10') and abs(row['kernel_residual_cm'])<=Decimal('1e-10')
 return dict(primary_days=35,maximum_daily_cm=str(daily),maximum_every_prefix_cm=str(maximum)),values

def materialize(archive,prefix,target):
 target.mkdir(parents=True)
 for name in archive.names:
  if not name.startswith(prefix+'/'):continue
  rel=name[len(prefix)+1:];path=Path(rel)
  wanted=rel=='RESULT.json' or path.name=='daily.jsonl' or (path.name.startswith('accepted-column-1-day-') and path.suffix=='.zip' and '-origin/' not in rel) or ('/original/' in '/'+rel and (path.suffix=='.csv' or path.name.endswith('_output.bin') or path.name=='swap.wrn'))
  if wanted:
   dest=target/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(archive.get(name))

def positive(archives,version,profile,build_version,build,input_version,input_prefix,target,*,executable_suffix='.exe'):
 a=archives[version];q=json.loads(a.get(profile+'/RESULT.json'));assert q['status'].startswith('NEW35_DAY_EXTERNAL_COEFFICIENT55_STRICT_BUDGETS_THREE_EXACT_NATIVE_AND_USER_OUTPUT_COLD_WINDOWS_PASS')
 b=archives[build_version];raw=b.get(build+'/BUILD.json');meta=json.loads(raw);assert H(raw)==q['actual_BUILD_sha256']
 assert executable_suffix in ('.exe','')
 for role,name in [('donor','day_donor'+executable_suffix),('kernel','day_kernel'+executable_suffix)]:assert H(b.get(build+'/'+name))==meta['executable_sha256'][role]
 for name,digest in meta['identity']['donor_generated'].items():assert H(b.get(build+'/'+name))==digest
 target.mkdir();compiled=target/'build';compiled.mkdir();(compiled/'BUILD.json').write_bytes(raw);inputs=target/'inputs';inputs.mkdir()
 for name,digest in meta['inputs'].items():
  value=archives[input_version].get(input_prefix+'/'+name);assert H(value)==digest;dest=inputs/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(value)
 full=target/'profile';materialize(a,profile,full);water,primary=budgets((full/'trajectory/daily.jsonl').read_bytes());science=observe(full,compiled,inputs)
 cold=[]
 for start,end in [(2,4),(7,9),(30,34)]:
  directory=full/('own-cold-'+str(start));actual=rows((directory/'daily.jsonl').read_bytes());expected=primary[start:end];assert len(actual)==len(expected)==end-start
  canonical=lambda r:{k:v for k,v in r.items() if k!='revision'}
  assert list(map(canonical,actual))==list(map(canonical,expected))
  warm=full/'trajectory'/f'accepted-column-1-day-{end}.zip';resumed=directory/f'accepted-column-1-day-{end}.zip'
  with zipfile.ZipFile(warm) as wz,zipfile.ZipFile(resumed) as cz:
   for z in [wz,cz]:
    receipt=json.loads(z.read('checkpoint.json'));assert receipt['binding']==meta['binding']
    for name,digest in receipt['files'].items():assert H(z.read(name))==digest
   for name in ['result.end','macro.bin']:assert wz.read(name)==cz.read(name),name
  output=compare(full/'trajectory/original',directory/'original',meta['identity']['original_output'],start,end,meta['project']['start_date']);assert output
  cold.append(dict(start=start,end=end,all_physical_receipt_fields_exact_except_revision=True,complete_native_bytes_exact=True,actual_original_user_output=output))
 for warning in full.rglob('swap.wrn'):
  text=warning.read_text(encoding='cp1252');assert 'No convergence was reached of Richards equation' not in text
 return dict(profile_archive_version=version,profile_member=profile+'/RESULT.json',profile_result_sha256=H(a.get(profile+'/RESULT.json')),actual_BUILD_sha256=H(raw),actual_binary_producer=q['actual_binary_producer'],actual_current_reader=q['actual_current_reader'],water=water,independent_native_laws=science,exact_cold_windows=cold)

def main():
 p=argparse.ArgumentParser();p.add_argument('--proof',required=True);p.add_argument('--work',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 assert PINS and a.work.is_dir() and not list(a.work.iterdir());source=GitArchiveSource(R,a.proof)
 q=dict(status='RUNNING_ACTUAL_GIT_COEFFICIENT55_ARCHIVE_SCIENCE',actual_proof=a.proof,actual_reader_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip(),compiler_executions=0,model_executions=0,source_or_BUILD_rebound=False,archives={},positive_contexts=[],negative_contexts=[],canonical_admission=False)
 save=lambda:a.output.write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');save()
 with ExitStack() as stack:
  archives={}
  for number,pin in sorted(PINS.items()):
   archive=Archive(source,pin['stem'],stack);assert archive.record['sha256']==pin['archive_sha256'] and archive.manifest_sha256==pin['manifest_sha256']
   for name in archive.names:archive.get(name)
   archives[number]=archive;q['archives'][number]=dict(**pin,members=len(archive.names),all_member_SHA_checked=True,complete_ZIP_CRC_checked=True);save()
  base='coefficient55-original-init-v1/O0-derived_external_coefficients'
  original=a.work/'original-initializations';original.mkdir();prefix='coefficient55-original-init-v1';initial=json.loads(archives[1].get(prefix+'/RESULT.json'));(original/'RESULT.json').write_bytes(archives[1].get(prefix+'/RESULT.json'))
  for item in initial['contexts']:
   folder=item['driver_optimization']+'-'+item['role'];directory=original/folder;directory.mkdir()
   for name in [*item['input_inventory'],'original.stdout']:
    dest=directory/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(archives[1].get(prefix+'/'+folder+'/'+name))
  frontend=a.work/'current-original-input-reader';frontend.mkdir();q['original_initialization_and_affine_laws']=original_observe(original,frontend);save()
  components=[]
  for opt in ['O0','O2']:
   prefix='coefficient55-native-component-'+opt+'-v4';directory=a.work/prefix;directory.mkdir();raw=archives[2].get(prefix+'/RESULT.json');report=json.loads(raw);(directory/'RESULT.json').write_bytes(raw)
   names={item[key] for item in report['compiler_and_link_commands']+report['contexts'] for key in ['stdout','stderr']}|{'positive-write/component-native.bin'}
   for name in names:
    dest=directory/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(archives[2].get(prefix+'/'+name))
   components.append(directory)
  q['original_compiled_input_and_exact_derivative']=component_observe(components);save()
  for opt,build in [('O0','work/c55f0v2/bundle'),('O2','work/c55f2v1/bundle')]:
   q['positive_contexts'].append(positive(archives,3,'coefficient55-full35-'+opt+'-v1',3,build,1,base,a.work/('base-'+opt)));save()
  defaults=['groundwater-implicit-numerical-mean2','closed-analytical-implicit-mean6','closed-constant-implicit-mean4','groundwater-explicit-numerical-mean5']
  for opt,version,root in [('O0',4,'coefficient55-wider-O0-full35-v1'),('O2',5,'coefficient55-wider-O2-four-default-full35-v1')]:
   for name in defaults:
    q['positive_contexts'].append(positive(archives,version,root+'/'+name,4,'work/c55wb'+opt[1]+'v1/'+name+'/bundle',4,'work/c55wiv2/inputs/'+name,a.work/(opt+'-'+name)));save()
  for version,profile,build,name in [
   (6,'coefficient55-retry-O0-full35-v2/closed-numerical-explicit-mean3','work/c55p0v2/closed-numerical-explicit-mean3/bundle','closed-numerical-explicit-mean3'),
   (7,'coefficient55-retry-O2-full35-v2','work/c55p2v2/bundle','closed-numerical-explicit-mean3'),
   (7,'coefficient55-affine-O0-full35-v3','work/c55a0v1/bundle','closed-constant-explicit-mean1'),
   (7,'coefficient55-affine-O2-full35-v3','work/c55a2v1/bundle','closed-constant-explicit-mean1')]:
   q['positive_contexts'].append(positive(archives,version,profile,version,build,4,'work/c55wiv2/inputs/'+name,a.work/('repair-'+str(len(q['positive_contexts'])))));save()
  for name in ['closed-constant-explicit-mean1','closed-numerical-explicit-mean3']:
   prefix='coefficient55-wider-O0-full35-v1/'+name;failed=json.loads(archives[4].get(prefix+'/RESULT.json'));assert failed['status']=='FAILED_NEW35_DAY_EXTERNAL_COEFFICIENT55_SCOPE_NOT_QUALIFIED'
   total=Decimal(0);first=None;maximum=Decimal(0)
   with localcontext() as context:
    context.prec=80
    for index,row in enumerate(rows(archives[4].get(prefix+'/trajectory/daily.jsonl')),1):
     residual=sum(row['stock_start_cm'])-sum(row['stock_end_cm'])+sum(row['external_flux_cm'][:7])-sum(row['external_flux_cm'][7:]);assert abs(residual)<=Decimal('1e-10');total+=residual;maximum=max(maximum,abs(total))
     if first is None and abs(total)>Decimal('1e-10'):first=index
   assert first==32;q['negative_contexts'].append(dict(profile=prefix,first_strict_prefix_failure=first,maximum_prefix_cm=str(maximum),counts_as_positive=False));save()
  assert len(q['positive_contexts'])==14
  q.update(status='ACTUAL_GIT_FOURTEEN_WINDOWS_COEFFICIENT55_FULL35_BUDGET_NATIVE_LAWS_COLD_USER_OUTPUT_AND_ORIGINAL_PREFIX_FAILURES_PASS',positive_primary_days=490,exact_native_user_output_cold_windows=42,short_feedback_and_public_trials_not_counted_as_primary=True)
 save();print(q['status'],flush=True)
if __name__=='__main__':main()
