"""Independent original58 enabled-month, active-growth and coherent refusal custody."""
from pathlib import Path
from datetime import date
import csv,hashlib,io,json,math,re,struct,zipfile
from coefficient58_archive_science import positive,budgets,rows,materialize
from coefficient58_age_checkpoint_science import observe as age_observe
from initial_profile_age_ledger import read as age_ledger
from coefficient55_checkpoint_science import native_records
from original_output_files import compare
H=lambda b:hashlib.sha256(b).hexdigest()
class Members:
 def __init__(self,roots):self.files={virtual+'/'+name[len(prefix)+1:]:(source,name) for virtual,(source,prefix) in roots.items() for name in source.names if name.startswith(prefix+'/')};self.names=self.files
 def get(self,name):source,path=self.files[name];return source.get(path)
def monthly(a,target):
 roots=dict(profile=(a['controls'],'work/evidence/c58-monthly-enabled-O0-v1'),build=(a['controls'],'work/c58month0v1/bundle'),inputs=(a['controls'],'work/evidence/coefficient58-monthly-enabled-input-v1/closed-reactive-cde-monthly-enabled'));v=Members(roots);result=positive(v,'profile','build','inputs',target,executable_suffix='.exe',expected_days=4)
 oldprefix='original-closed-reactive-cde-monthly-O0-first-v1';old=rows(a['remaining'].get(oldprefix+'/trajectory/daily.jsonl'));new=rows(v.get('profile/trajectory/daily.jsonl'));assert new==old[:4]
 q=json.loads(v.get('profile/RESULT.json'));assert H(a['remaining'].get(oldprefix+'/RESULT.json'))==q['original_disabled_profile_sha256']
 original=a['initial'].get('original-inputs-v2/closed-reactive-cde-monthly/swap.swp');changed,n=re.subn(rb'(?mi)^([ \t]*SWCSV[ \t]*=[ \t]*)0([ \t]*!)',rb'\g<1>1\2',original);assert n==1 and changed==v.get('inputs/swap.swp')
 before=json.loads(a['remaining'].get('original-O0-builds-1-through4/c3/bundle/BUILD.json'));after=json.loads(v.get('build/BUILD.json'));assert before['identity']['donor_objects']==after['identity']['donor_objects'] and before['identity']['donor_modules']==after['identity']['donor_modules']
 changes={name for name,value in after['identity']['donor_generated'].items() if before['identity']['donor_generated'].get(name)!=value};assert changes=={'hybrid_external_coefficient_inputs55.f90','swap_csv_output.f90'}
 assert sum(v['continuation_records'] for c in result['exact_cold_windows'] for v in c['actual_original_user_output'].values())==1
 return dict(status='ORIGINAL58_ENABLED_MONTHLY_FOURDAY_EXACT_PHYSICAL_PREFIX_NATIVE_CONSTITUTIVE_AND_ACTUAL_CSV_COLD_PASS',result=result,only_SWCSV0_to1=True,old_physical_days_reexecuted=0,new_primary_days=4,unmodified_donor_objects=len(after['identity']['donor_objects']),unmodified_modules=len(after['identity']['donor_modules']),changed_generated_sources=sorted(changes),canonical_admission=False)
def growth(a,target):
 target.mkdir();b=a['remaining'];build='original-O0-builds-1-through4/c1/bundle';buildraw=b.get(build+'/BUILD.json');meta=json.loads(buildraw);compiled=target/'build';compiled.mkdir();(compiled/'BUILD.json').write_bytes(buildraw);inputs=target/'inputs';inputs.mkdir()
 for name,digest in meta['inputs'].items():
  raw=a['initial'].get('original-inputs-v2/closed-age-subdaily4/'+name);assert H(raw)==digest;path=inputs/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
 for role,name in [('donor','day_donor.exe'),('kernel','day_kernel.exe')]:assert H(b.get(build+'/'+name))==meta['executable_sha256'][role]
 for name,digest in meta['identity']['donor_generated'].items():assert H(b.get(build+'/'+name))==digest
 prefixes=['original-closed-age-subdaily4-O0-first-v1','original-growth-through35-failed-active-growth-claim','original-growth36-through45-pass'];roots=[];reports=[];journals=[];laws=[]
 for i,prefix in enumerate(prefixes):
  root=target/('part'+str(i));materialize(b,prefix,root);raw=b.get(prefix+'/RESULT.json');q=json.loads(raw);assert q['actual_source']=='25d7e04b445b51d55cef83d3f208307432c5941d' and q['actual_BUILD_sha256']==H(buildraw);reports.append(q);roots.append(root);journals.append(b.get(prefix+'/trajectory/daily.jsonl'));laws.append(age_observe(root,compiled,inputs))
 assert reports[0]['days']==8 and reports[1]['status']=='FAILED_TARGETED_CALENDAR58_GROWTH_NOT_QUALIFIED' and reports[1]['new_primary_days']==27 and reports[2]['status']=='TARGETED_CALENDAR58_ORIGINAL_BUNDLE_ACTIVE_WOFOST_GROWTH_HEAT_UPTAKE_CONSTITUENT_AND_EXACT_COLD_PASS_NOT_ADMITTED' and reports[2]['new_primary_days']==10
 assert H(b.get(prefixes[0]+'/trajectory/accepted-column-1-day-8.zip'))==reports[1]['actual_original_checkpoint_sha256'] and H(b.get(prefixes[1]+'/trajectory/accepted-column-1-day-35.zip'))==reports[2]['actual_original_checkpoint_sha256']
 raw=b''.join(v.rstrip(b'\n')+b'\n' for v in journals);water,joined=budgets(raw,expected_days=45);assert [v['day'] for v in joined]==list(range(1,46));plain=[json.loads(line) for line in raw.splitlines()];stdout=b.get(prefixes[0]+'/trajectory/original/donor.stdout');initial=next(tuple(map(float,line.split()[1:])) for line in stdout.decode().splitlines() if line.startswith('HYBRID_AGE_CUMULATIVE '));age=age_ledger(plain,initial)
 cold=[];full=roots[2]
 for start,end in [(39,43),(41,45)]:
  directory=full/('own-cold-'+str(start));actual=rows((directory/'daily.jsonl').read_bytes());expected=joined[start:end];canonical=lambda r:{k:v for k,v in r.items() if k!='revision'};assert list(map(canonical,actual))==list(map(canonical,expected))
  with zipfile.ZipFile(full/'trajectory'/f'accepted-column-1-day-{end}.zip') as warm,zipfile.ZipFile(directory/f'accepted-column-1-day-{end}.zip') as resumed:
   for z in (warm,resumed):
    receipt=json.loads(z.read('checkpoint.json'));assert receipt['binding']==meta['binding'];assert all(H(z.read(n))==d for n,d in receipt['files'].items())
   assert all(warm.read(n)==resumed.read(n) for n in ('result.end','macro.bin'))
  output=compare(full/'trajectory/original',directory/'original',meta['identity']['original_output'],start,end,meta['project']['start_date']);assert output;cold.append(dict(start=start,end=end,actual_original_user_output=output,complete_native_bytes_exact=True))
 output=(full/'trajectory/original/result_output.csv').read_bytes();crop=list(csv.DictReader([s for s in output.decode().splitlines() if s.strip() and not s.startswith('*')]));g=[r for r in crop if float(r['WDM'])>700.];assert g and max(float(r['TACT']) for r in crop)>0;first=(date.fromisoformat(g[0].get('DATE',g[0].get('DATETIME'))[:10])-date(1980,3,1)).days+1;assert first==41
 temperature=[]
 for day in (36,45):
  with zipfile.ZipFile(full/'trajectory'/f'accepted-column-1-day-{day}.zip') as z:records=native_records(z.read('result.end'))
  assert struct.unpack('<i',records[10])[0]==1;temperature.append(struct.unpack('<113d',records[11]))
 assert temperature[0]!=temperature[1] and all(math.isfinite(v) for row in temperature for v in row)
 publicprefix='original-growth39-through41-public';pubraw=a['support'].get(publicprefix+'/RESULT.json');public=json.loads(pubraw);assert public['status']=='PUBLIC_CALENDAR58_DISCARD_EXACT_REPLAY_ACCEPT_DISK_RECOVERY_AND_COMPLETE_NATIVE_IDENTITY_PASS' and public['actual_BUILD_sha256']==H(buildraw) and public['actual_original_profile_result_sha256']==H(b.get(prefixes[2]+'/RESULT.json')) and public['actual_public_window']==[39,41] and public['physical_Fortran_compiler_executions']==0 and public['support_C_compiler_executions']==2
 endpoint=a['support'].get(publicprefix+'/recovered/'+public['actual_public_checkpoint'].replace('\\','/').rsplit('/',1)[1])
 with zipfile.ZipFile(io.BytesIO(endpoint)) as accepted,zipfile.ZipFile(full/'trajectory/accepted-column-1-day-41.zip') as reference:assert all(accepted.read(n)==reference.read(n) for n in ('result.end','macro.bin'))
 for prefix in prefixes:
  for name in b.names:
   if name.startswith(prefix+'/') and Path(name).suffix in ('.stdout','.wrn','.war','.log','.err'):assert b'No convergence was reached' not in b.get(name)
 return dict(status='ORIGINAL58_UNREPLAYED45_DAY_GROWTH_WATER_AGE_NATIVE_LAWS_EVENT_COLD_AND_PUBLIC_GIT_SCIENCE_PASS',water=water,AGE=age,native_laws=laws,original_failed_growth_role=reports[1]['status'],original_journal_sha256=[H(v) for v in journals],additional_primary_days=37,total_primary_days=45,cold=cold,first_observed_biomass_change_day=first,maximum_biomass_kg_ha=max(float(r['WDM']) for r in crop),maximum_transpiration_cm=max(float(r['TACT']) for r in crop),maximum_wet_reduction_cm=max(float(r['TREDWET']) for r in crop),maximum_dry_reduction_cm=max(float(r['TREDDRY']) for r in crop),maximum_salinity_reduction_cm=max(float(r['TREDSOL']) for r in crop),native_temperature_changed=True,original_simulated_output_sha256=H(output),public_report_sha256=H(pubraw),public_endpoints=8,public_physical_trials=4,heat_energy_PDE_equivalence_claimed=False,all_stress_claimed=False,canonical_admission=False)
def coherent(a):
 out=[]
 for prefix,original_prefix,day,expected in [('original-AGE-clock-coherent-public-refusal','original-growth36-through45-pass',39,b'Unbalanced original age native stock'),('original-GW-CDE-interval-coherent-public-refusal','original-groundwater-reactive-recovery-no-recompile',2,b'Foreign coefficient56 CDE constitutive state')]:
  raw=a['support'].get(prefix+'/RESULT.json');q=json.loads(raw);assert q['status']=='PUBLIC_COHERENT_PROCESS57_NATIVE_REFUSAL_BEFORE_READY_NO_DAY_OR_PUBLICATION_PASS' and q['physical_Fortran_compiler_executions']==q['model_days']==q['published_native_candidates']==0 and q['original_checkpoint_unchanged'] and q['public_day_unchanged'] and q['public_revision_unchanged'] and not q['source_or_BUILD_rebound']
  meta=json.loads(a['remaining'].get('original-O0-builds-1-through4/c'+('1' if day==39 else '4')+'/bundle/BUILD.json'));assert q['actual_BUILD_sha256']==H(a['remaining'].get('original-O0-builds-1-through4/c'+('1' if day==39 else '4')+'/bundle/BUILD.json')) and q['actual_observer']=='42ccc8ca703f001e588fa4b2574b988f3404bf5e' and q['support_C_compiler_executions']==1
  original=a['remaining'].get(original_prefix+'/trajectory/accepted-column-1-day-'+str(day)+'.zip');forged=a['support'].get(prefix+'/coherent-carrier.zip');assert H(original)==q['original_native_sha256'] and H(forged)==q['coherent_carrier_sha256']
  with zipfile.ZipFile(io.BytesIO(original)) as oz,zipfile.ZipFile(io.BytesIO(forged)) as fz:
   files={n:oz.read(n) for n in oz.namelist()};actual={n:fz.read(n) for n in fz.namelist()};member=q['changed_member'];assert files.keys()==actual.keys() and len(files[member])==len(actual[member]);differences=[i for i,(x,y) in enumerate(zip(files[member],actual[member])) if x!=y];assert differences and max(differences)-min(differences)<8
   receipt=json.loads(files['checkpoint.json']);assert receipt['binding']==meta['binding'];receipt['files'][member]=H(actual[member]);assert json.loads(actual['checkpoint.json'])==receipt and all(actual[n]==v for n,v in files.items() if n not in (member,'checkpoint.json'))
  logs=[]
  for name,pin in q['actual_logs'].items():
   value=a['support'].get(prefix+'/'+name);assert H(value)==pin['sha256'] and len(value)==pin['bytes'];assert b'HYBRID_READY' not in value and b'HYBRID_DAY_RETURN' not in value;logs.append(value)
  assert any(expected in value for value in logs) and not any(n.startswith(prefix+'/public/') and (n.endswith(f'accepted-column-1-day-{day+1}.zip') or n.endswith('.pending')) for n in a['support'].names)
  out.append(dict(status='ACTUAL_COHERENT_PUBLIC_NATIVE_LAW_REFUSAL_BEFORE_READY_AND_PUBLICATION_PASS',original_role=q['status'],report_sha256=H(raw),original_checkpoint_sha256=H(original),coherent_carrier_sha256=H(forged),changed_member=member,model_days=0))
 return out
