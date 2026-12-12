"""Independent actual120-day CDE57 observations; no model/compiler execution."""
from pathlib import Path
from decimal import Decimal,localcontext
import hashlib,io,json,math,zipfile
from coefficient55_archive_science import rows,materialize
from coefficient57_cde_checkpoint_science import observe
from coefficient57_archive_science import native,constitutive
from experimental_project import load
from original_output_files import compare
H=lambda b:hashlib.sha256(b).hexdigest()
SOURCE='d63b6355e4a21b8355dd734d2e775a9a03083d43'
POLICY='original-external-affine-cde-nearest-stock-polish57-v4'
WINDOWS=((63,67),(102,106),(110,118))


def positive(archive,target,suffix,expected_source=SOURCE):
 raw=archive.get('profile/RESULT.json');q=json.loads(raw);assert q['status']=='BOUNDED_EXTERNAL_PROCESS57_MODEL_BALANCE_EXACT_OWN_COLD_USER_OUTPUT_PASS_NOT_ADMITTED' and q['days']==120 and q['actual_source']==expected_source
 assert [(v['start'],v['end']) for v in q['own_cold']]==list(WINDOWS)
 build_raw=archive.get('build/BUILD.json');meta=json.loads(build_raw);assert H(build_raw)==q['actual_BUILD_sha256']
 policy=meta['identity']['coefficient57_stagnation_polish'];assert policy['policy']==POLICY and policy['iteration_limit']==256 and policy['nonlinear_column_mass_target_mg_cm2']==1e-12 and policy['acceptance_limit_mg_cm2']==1e-10 and policy['nearest_neighbours_per_direction']==4 and not policy['conserved_CMSY_modified']
 for role,name in [('donor','day_donor'+suffix),('kernel','day_kernel'+suffix)]:assert H(archive.get('build/'+name))==meta['executable_sha256'][role]
 for name,digest in meta['identity']['donor_generated'].items():assert H(archive.get('build/'+name))==digest
 target.mkdir();build=target/'build';build.mkdir();(build/'BUILD.json').write_bytes(build_raw);inputs=target/'inputs';inputs.mkdir()
 assert q['input_inventory']==meta['inputs']
 for name,digest in meta['inputs'].items():
  value=archive.get('inputs/'+name);assert H(value)==digest;path=inputs/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(value)
 project=load(inputs,original_output=True,soil_table_policy=POLICY,water_polish_policy='strict-water-always-polish-v1');assert project.solute and not project.age and not project.macro
 full=target/'profile';materialize(archive,'profile',full);daily=rows((full/'trajectory/daily.jsonl').read_bytes());assert len(daily)==120
 water_daily=water_prefix=total=mass_daily=mass_prefix=Decimal(0);flows=[Decimal(0)]*6
 with localcontext() as context:
  context.prec=80
  for index,row in enumerate(daily,1):
   assert row['day']==index and row['committed'];residual=sum(row['stock_start_cm'])-sum(row['stock_end_cm'])+sum(row['external_flux_cm'][:7])-sum(row['external_flux_cm'][7:]);total+=residual;water_daily=max(water_daily,abs(residual));water_prefix=max(water_prefix,abs(total));assert max(abs(residual),abs(total),abs(row['kernel_residual_cm']))<=Decimal('1e-10')
   ledger=row['solute_ledger_mg_cm2'];first=row['solute_start_mg_cm2'];last=row['solute_end_mg_cm2'];residual=last-first-sum(ledger[2:5])+sum(ledger[5:8]);mass_daily=max(mass_daily,abs(residual));assert abs(residual)<=Decimal('1e-10') and abs(last-ledger[0])<=Decimal('1e-10')
   flows=[x+y for x,y in zip(flows,ledger[2:8])];residual=last-daily[0]['solute_start_mg_cm2']-sum(flows[:3])+sum(flows[3:]);mass_prefix=max(mass_prefix,abs(residual));assert abs(residual)<=Decimal('1e-10')
 laws=observe(full,build,inputs);assert laws['status'].endswith('_PASS')
 cold=[]
 for start,end in WINDOWS:
  root=full/('own-cold-'+str(start));actual=rows((root/'daily.jsonl').read_bytes());canonical=lambda r:{k:v for k,v in r.items() if k!='revision'};assert list(map(canonical,actual))==list(map(canonical,daily[start:end]))
  with zipfile.ZipFile(full/'trajectory'/f'accepted-column-1-day-{end}.zip') as warm,zipfile.ZipFile(root/f'accepted-column-1-day-{end}.zip') as resumed:
   for z in (warm,resumed):
    value=json.loads(z.read('checkpoint.json'));assert value['binding']==meta['binding'] and all(H(z.read(name))==digest for name,digest in value['files'].items())
   for name in ('result.end','macro.bin'):assert warm.read(name)==resumed.read(name)
  output=compare(full/'trajectory/original',root/'original',meta['identity']['original_output'],start,end,meta['project']['start_date']);assert output;cold.append(dict(start=start,end=end,all_physical_fields_exact_except_revision=True,complete_native_bytes_exact=True,original_user_output=output))
 diagnostics={}
 for name in archive.names:
  if name.startswith('profile/') and Path(name).suffix.lower() in ('.wrn','.war','.log','.err','.stdout'):
   value=archive.get(name);assert b'No convergence was reached' not in value;diagnostics[name]=H(value)
 markers=[]
 for line in archive.get('profile/trajectory/original/donor.stdout').decode().splitlines():
  if not line.startswith('COEFFICIENT57_NEAREST_STOCK '):continue
  v=line.split();node=int(v[1]);old,new,error,limit=map(float,v[2:]);assert 1<=node<=project.nodes and new>=0 and all(map(math.isfinite,(old,new,error,limit))) and error<=limit==1e-12/project.nodes
  low=high=old;neighbours=[]
  for _ in range(4):low=math.nextafter(low,0.);high=math.nextafter(high,math.inf);neighbours.extend((low,high))
  assert new in neighbours;markers.append(dict(node=node,original_CML=old,accepted_CML=new,actual_residual_mg_cm2=error,unchanged_cell_target_mg_cm2=limit))
 checkpoint=full/'trajectory/accepted-column-1-day-115.zip';controls=native(archive,'native',project,checkpoint);state=constitutive(archive,'constitutive',H(build_raw),checkpoint)
 public_raw=archive.get('public/RESULT.json');public=json.loads(public_raw);assert public['status']=='PUBLIC_NEAREST57_120DAY_DISCARD_EXACT_REPLAY_ACCEPT_DISK_RECOVERY_AND_COMPLETE_NATIVE_IDENTITY_PASS' and public['actual_BUILD_sha256']==H(build_raw) and public['actual_full120_result_sha256']==H(raw)
 assert public['actual_public_window']==[115,118] and public['support_C_compiler_executions']==len(public['support_C_compiler_commands'])==2 and public['physical_Fortran_compiler_executions']==0 and (public['public_endpoints'],public['one_day_physical_trials'],public['accepted_public_days'])==(10,5,3)
 for cmd in public['support_C_compiler_commands']:assert Path(cmd['command'][0]).stem.lower() in ('gcc','cc','clang') and cmd['returncode']==0
 endpoint=archive.get('public/recovered/'+public['actual_public_checkpoint'].replace('\\','/').rsplit('/',1)[1])
 with zipfile.ZipFile(io.BytesIO(endpoint)) as z,zipfile.ZipFile(full/'trajectory/accepted-column-1-day-118.zip') as warm:
  for name in ('result.end','macro.bin'):assert z.read(name)==warm.read(name)
 return dict(status='INDEPENDENT_ORIGINAL_NEAREST57_120_WATER_CDE_NATIVE_COLD_AND_PUBLIC_PASS',actual_model_producer=expected_source,actual_BUILD_sha256=H(build_raw),actual_profile_result_sha256=H(raw),maximum_daily_water_cm=str(water_daily),maximum_every_prefix_water_cm=str(water_prefix),maximum_daily_CDE_mg_cm2=str(mass_daily),maximum_every_prefix_CDE_mg_cm2=str(mass_prefix),native_laws=laws,cold=cold,native_input_controls=controls,native_state_controls=state,public_report_sha256=H(public_raw),public_endpoint118_complete_native_exact=True,public_support_C_compilations=2,public_physical_Fortran_compilations=0,actual_neighbour_acceptance_markers=markers,convergence_diagnostics=diagnostics,full_internal_substep_rollback_claimed=False,heat_energy_PDE_equivalence_claimed=False,compiler_executions=0,model_executions=0,canonical_admission=False)


def observe_campaign(archive,input_archive,opt,work,host,expected_observer):
 assert host in ('Windows','Linux')
 campaign='work/evidence/c57nearest-controls-'+opt+'-v4-recovery' if host=='Windows' else 'qualification'
 raw=archive.get(campaign+'/RESULT.json');q=json.loads(raw);assert q['status']=='TWO_NEAREST57_REACTIVE_GROUNDWATER120_GROWTH_COLD_NATIVE_CONSTITUENT_AND_PUBLIC_CONTROLS_PASS_NOT_ADMITTED' and q['actual_host']==host and q['optimization']==opt and len(q['contexts'])==2 and q['actual_observer']==expected_observer
 root='C:/Users/Veldh012/SWAP5-work/01a1e8b4-228b-75f1-8ac4-b07ca1e15713-a9ded600/' if host=='Windows' else q['contexts'][0]['actual_profile'].removesuffix('retained-original-artifact/qualification/c0-full120')
 assert root.endswith('/')
 def member(path):
  value=str(path).replace('\\','/');assert value.startswith(root),value
  return ('work/' if host=='Windows' else '')+value[len(root):]
 class View:
  def __init__(self,roots):self.files={virtual+'/'+name[len(prefix)+1:]:(source,name) for virtual,(source,prefix) in roots.items() for name in source.names if name.startswith(prefix+'/')};self.names=self.files
  def get(self,name):
   source,path=self.files[name];return source.get(path)
 work.mkdir();values=[]
 for index,row in enumerate(q['contexts']):
  name=row['name'];roots=dict(profile=(archive,member(row['actual_profile'])),build=(archive,member(row['actual_build'])),inputs=(input_archive,('work/evidence/coefficient57-inputs-v3/' if host=='Windows' else 'retained-original-artifact/inputs/')+name))
  for label in ('native','constitutive','public'):roots[label]=(archive,member(row[label+'_retained_original_path']) if label+'_retained_original_path' in row else campaign+'/c'+str(index)+'-'+label)
  expected=SOURCE if row['existing_primary_retained_without_reexecution'] else expected_observer
  result=positive(View(roots),work/('c'+str(index)),'.exe' if host=='Windows' else '',expected_source=expected);result.update(name=name,actual_original_profile=row['actual_profile'],actual_original_build=row['actual_build'],actual_archive_roots={key:value[1] for key,value in roots.items()});values.append(result);print('INDEPENDENT_EXTENDED57_ARCHIVE_CONTEXT_PASS',host,opt,name,flush=True)
 assert archive.get(campaign+'/RESULT.json')==raw
 return dict(status='TWO_NEAREST57_ORIGINAL120_ARCHIVED_SCIENCE_AND_RETAINED_CONTROL_IDENTITIES_PASS',actual_host=host,optimization=opt,actual_observer=expected_observer,actual_report_sha256=H(raw),contexts=values,primary_days=240,cold_windows=6,compiler_executions=0,model_executions=0,canonical_admission=False)
