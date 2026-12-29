"""Separate primary-mass V2 runtime; retain every original V1 source byte."""
import hashlib,json,pathlib,re,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2];V1='cb935e627c454385df1ac956d428767007826646';T=ROOT/'tests/nomacro_energy50'
b=subprocess.check_output(['git','cat-file','blob',V1+':app/soil_energy50/runtime.f90'],cwd=ROOT);s=b.decode();changes=[]
def change(a,c):
 global s
 assert a in s,a;changes.append(dict(old=a,new=c,count=s.count(a)));s=s.replace(a,c)
def word(m):
 w=m[0]
 if w=='mod_persistent_phase_energy50':return'mod_primary_phase_energy50_v2'
 if w=='mod_phase_storage_owner50':return'mod_phase_storage50_v2_owner'
 if 'phase_storage50'in w:return w.replace('phase_storage50','phase_storage50_v2')
 if w=='trial_storage50':return'trial_storage50_v2'
 if w.startswith('O50_'):return w.replace('O50_','O50V2_',1)
 if w.startswith('C50_'):return w.replace('C50_','C50V2_',1)
 if w in {n+'50'for n in ['attempt','seed','snow','route','finish','native','precheck_native','pending_native_probe','step','contact','top_donor','solve','skin','configure','context_request','day_path','snapshot','file_bytes','observe_phase','save_phase','save_initial']}:return w+'_v2'
 return w
s=re.sub(r'\b[A-Za-z_]\w*\b',word,s)
change('SWAP5_ENERGY50_','SWAP5_ENERGY50_V2_')
change('ENERGY50_ACTUAL_WATER_PERSISTENT_PHASE_V1','ENERGY50_ACTUAL_WATER_PERSISTENT_PHASE_PRIMARY_MASS_V2')
change('energy50-','energy50v2-')
for tag in ['STEP50','ATMOS50','PORTS50','ORIGIN50','DAY50','PHASE_PARENT50','PHASE_CONTEXT50','PHASE_FORCING50']:change("'"+tag+"'","'"+tag+"V2'")
old="   if(abs(10d0*ssnow-candidate%phase%water%ice-candidate%phase%water%liquid)>1d-12.or. &\n    abs(10d0*slw-candidate%phase%water%liquid)>1d-12)error stop 'E50 native original phase join'"
change(old,"   if(abs(10*real(ssnow,real128)-candidate%phase_mass_kg_m2)>1.e-12_real128.or. &\n    abs(10*real(slw,real128)-real(candidate%phase%water%liquid,real128))>1.e-12_real128)error stop 'E50V2 native original primary phase join'")
change('   ssnow=(working%phase%water%ice+working%phase%water%liquid)/10d0;slw=working%phase%water%liquid/10d0','   ssnow=real(working%phase_mass_kg_m2/10,real64);slw=working%phase%water%liquid/10d0')
old="  if(abs(10d0*ssnow-working%phase%water%ice-working%phase%water%liquid)>1d-12.or. &\n   abs(10d0*slw-working%phase%water%liquid)>1d-12)error stop 'E50 original phase day join'"
change(old,"  if(abs(10*real(ssnow,real128)-working%phase_mass_kg_m2)>1.e-12_real128.or. &\n   abs(10*real(slw,real128)-real(working%phase%water%liquid,real128))>1.e-12_real128)error stop 'E50V2 original primary phase day join'")
anchor='  call write_energy08_request(trace,r);call write_energy08_result(trace,result);flush(trace)'
change(anchor,"  write(trace,'(a,4(1x,es46.35e4))')'PRIMARY50V2',working%phase_mass_kg_m2,prospective%candidate%phase_mass_kg_m2, &\n   real(working%phase%water%liquid,real128),real(prospective%candidate%phase%water%liquid,real128)\n"+anchor)
start=s.index(' subroutine precheck_native50_v2(');end=s.index(' end subroutine',start)+len(' end subroutine')
old=s[start:end];new=old.replace('  use variables,only:theta','  use variables,only:theta\n  use mod_snow,only:ssnow,slw')
anchor='  call encode_phase_storage50_v2(context,accepted,words,status)';assert anchor in new
new=new.replace(anchor,"  if(abs(10*real(ssnow,real128)-accepted%phase_mass_kg_m2)>1.e-12_real128.or. &\n   abs(10*real(slw,real128)-real(accepted%phase%water%liquid,real128))>1.e-12_real128)error stop 'E50V2 native primary stock join'\n"+anchor)
change(old,new)
(ROOT/'app/soil_energy50/runtime_v2.f90').write_text(s)
(T/'PRIMARY_RUNTIME_V2_DERIVATION_V1.json').write_text(json.dumps(dict(schema='SWAP5_ENERGY50_PRIMARY_MASS_V2_RUNTIME_DERIVATION_V1',literal_V1=V1,original_path='app/soil_energy50/runtime.f90',original_sha256=hashlib.sha256(b).hexdigest(),result_path='app/soil_energy50/runtime_v2.f90',result_sha256=hashlib.sha256(s.encode()).hexdigest(),source_before_derivation=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),changes_after_whole_identifier_namespace=changes,primary_mass_native_SNOW_join_real128=True,actual_PEVA_and_hydraulic_inputs_unchanged=True,compiler_calls=0,model_calls=0,whole_SWAP_energy_qualified=False),indent=2)+chr(10));print('primary mass runtime V2 derived; zero model calls')
