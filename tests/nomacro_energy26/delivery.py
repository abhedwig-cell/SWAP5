"""Actual retained original operators through event witnesses, no B1 period."""
import argparse,hashlib,json,os,re,shutil,struct,subprocess,sys
from decimal import Decimal as D,localcontext
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));H=lambda b:hashlib.sha256(b).hexdigest();BASE='ea434fb4c107e5c4c4556e8847ca5a7feaa212d2'
from app.soil_energy26.render_state import render
def run(output,provider):
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 changes=subprocess.check_output(['git','diff','--name-status',BASE,'HEAD'],cwd=ROOT).decode().splitlines();assert changes and all(q.startswith('A\t') and (q.split('\t')[1].startswith(('app/soil_energy26/','tests/nomacro_energy26/','integration/nomacro-energy26/')) or q.split('\t')[1]=='.github/workflows/nomacro-energy26.yml') for q in changes)
 output.mkdir(exist_ok=False);compiler=Path(shutil.which('gfortran'));pin=H(compiler.read_bytes());assert pin in ('d818d364c3f0a422fc195f80539554d4ea38fdcd719046771233dbac294bc371','863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6','3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e');body,inverse=render();assert (ROOT/'app/soil_energy26/canopy_state.f90').read_bytes().replace(b'\r\n',b'\n')==body
 old_pins={'MOD_cropdevelopment.o':'73e1086c58098fc279ab4bbb39e581933c6ef1bc5a6a8252928812e49f84c65a','integral.o':'afd10a03c60efc3e4537da2d33b2f57e340ef15748018d928078c6477d441718'}
 if pin!='d818d364c3f0a422fc195f80539554d4ea38fdcd719046771233dbac294bc371':
  from tests.nomacro_energy26.retained import native
  z,receipt=native('O2',pin);old_pins={n:H(z.read('native/provider/build/swap-obj/'+n)) for n in old_pins}
 for name,p in old_pins.items():assert H((provider/'swap-obj'/name).read_bytes())==p
 env=dict(os.environ,TMPDIR=str(output),TMP=str(output),TEMP=str(output));commands=[]
 def command(cmd,label,flags=None,cwd=output):
  commands.append(cmd);q=subprocess.run(cmd,cwd=cwd,env=env if flags is None else dict(env,**flags),capture_output=True,timeout=60);(cwd/(label+'.stdout')).write_bytes(q.stdout);(cwd/(label+'.stderr')).write_bytes(q.stderr);return q
 flags=['-O2','-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];includes=['-I',str(output),'-I',str(provider/'swap-obj'),'-J',str(output)]
 for name in ('app/soil_energy26/canopy_state.f90','app/soil_energy26/integral_witness.f90','tests/nomacro_energy26/delivery_driver.f90'):
  q=command([str(compiler),*flags,*includes,'-c',str(ROOT/name)],'compile-'+Path(name).stem);assert q.returncode==0,(name,q.stderr)
 objects=sorted((provider/'swap-obj').glob('*.o'));symbols=subprocess.check_output(['nm','-A','--defined-only',*map(str,objects)]).decode();mains={line.rsplit(':',1)[0] for line in symbols.splitlines() if re.search(r'\s[Tt]\s+main$',line)};assert len(mains)==1;objects=[p for p in objects if str(p) not in mains];binary=output/'delivery.exe'
 cmd=[str(compiler),'-Wl,--wrap=__mod_integral_MOD_integral','-Wl,--wrap=__mod_cropdevelopment_MOD_reset_crop','-Wl,--wrap=__mod_cropdevelopment_MOD_cropdevelopment',str(output/'canopy_state.o'),str(output/'integral_witness.o'),str(output/'delivery_driver.o'),*map(str,objects),str(provider/'ttutil-obj/libttutil.a'),'-o',str(binary)];q=command(cmd,'link');assert q.returncode==0,q.stderr
 forcing=output/'energy26.dat';forcing.write_text('ENERGY26_FINITE_RUTTER_LIQUID_EXPORT_SIMPLE_CROP_V1\n0\n15 12 10 8 7 9\n15 8\n0 80\n18\nLIQUID_EXPORT\n',encoding='ascii');environment=dict(SWAP5_ENERGY26='1',SWAP5_ENERGY24='1',SWAP5_ENERGY08_CONFIG=str(forcing));reports={}
 for mode in ('capacity','harvest','combined-harvest','zero','guards','native','pending-native','unowned-reset'):
  directory=output/mode;directory.mkdir();q=command([str(binary),mode],'run',environment,directory);negative=mode in ('pending-native','unowned-reset');journal=(directory/'energy26-export.txt').read_text().splitlines() if (directory/'energy26-export.txt').exists() else []
  if negative:
   message=b'Energy26 native water and accepted heat ownership disagree' if mode=='pending-native' else b'Positive canopy-water reset has no Energy26 loss-event witness'
   assert q.returncode!=0 and message in q.stderr and not (directory/'FINAL_OWNER.bin').exists() and not (directory/'FINAL_TEMPERATURE.bin').exists()
   assert not any(r.startswith('EXPORT26 ') for r in journal)
   if mode=='pending-native':assert len([r for r in journal if r.startswith('STAGED26 ')])==1
   reports[mode]=dict(role='EXPECTED_FAIL_CLOSED_NO_ACCEPTED_EVENT_OR_NATIVE_OUTPUT',original_returncode=q.returncode,matched_original_guard=message.decode(),full_application_rollback_not_claimed=True);continue
  assert q.returncode==0,(mode,q.stdout,q.stderr);rows=q.stdout.decode().splitlines();assert rows[-1]=='ACTUAL_ORIGINAL_DELIVERY26_PASS '+mode
  after=next(r for r in rows if r.startswith('ACTUAL_ORIGINAL_AFTER_EVENT26 '));values=list(map(float,after.split()[1:]));assert len(values)==5 and values[1]==0
  before=(directory/'BEFORE_OWNER.bin').read_bytes();final=(directory/'FINAL_OWNER.bin').read_bytes();assert len(before)==len(final)==204 and struct.unpack_from('=d',final,0)[0]==18. and struct.unpack_from('=d',final,24)[0]==values[0] and (directory/'FINAL_TEMPERATURE.bin').read_bytes()==struct.pack('=d',18.)
  export=[r for r in journal if r.startswith('EXPORT26 ')];staged=[r for r in journal if r.startswith('STAGED26 ')];native=[r for r in journal if r.startswith('NATIVE26 ')]
  assert len(export)==(0 if mode=='zero' else 1) and len(staged)==(1 if 'harvest' in mode else 0) and len(native)==(2 if mode=='native' else 1)
  report=dict(actual_original_operator_delivery=True,accepted_event_frames=len(export),pending_harvest_stages=len(staged),native_callback_records=len(native),original_accounting_values=values,complete_heat_owner_snapshot_bytes=204)
  if mode=='zero':assert before==final;report['zero_event_owner_noop']=True
  if mode=='guards':assert 'ATOMIC_NATIVE_CONFIGURATION_GUARDS26 8' in rows;report['additional_atomic_and_native_guard_refusals']=8
  if export:
   h=export[0].split();assert len(h)==11 and int(h[2])==1;kind=int(h[1]);time,s0,seen,s1,loss,temp,heat,reported=map(float,h[3:]);assert time==2 and s0==.005 and temp==18 and s1==values[0]
   assert (kind==2)==('harvest' in mode)
   if mode=='combined-harvest':assert seen==.0035 and s1==0 and loss==.005
   with localcontext() as ctx:
    ctx.prec=100;ex=D.from_float;cl=ex(4.18);a,b,l,t,qh=map(ex,[s0,s1,loss,temp,heat]);mass=a-b-l;expected=cl*l*t;residual=cl*(b*t-a*t)+qh
    assert abs(mass)<=min(D('1e-10'),128*ex(2**-52)*(abs(a)+abs(b)+abs(l))) and abs(qh-expected)<=128*ex(2**-52)*max(D(1),abs(expected)) and abs(residual)<=D('1e-9')
    assert abs(ex(reported)-residual)<=128*ex(2**-52)*max(D(1),abs(residual))
    report.update(precision_digits=100,fresh_event_mass_residual_cm=str(mass),fresh_external_liquid_energy_J_cm2=str(expected),fresh_event_energy_residual_J_cm2=str(residual),reported_residual_used_as_closing_term=False)
  reports[mode]=report
 result=dict(status='ACTUAL_ORIGINAL_OPERATOR_IMMEDIATE_AND_DELAYED_EVENT_DELIVERY_LOCAL_PASS',actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),compiler_sha256=pin,optimization='O2',generated_state_inverse=inverse,original_operator_object_sha256=old_pins,new_state_units_compiled=1,new_delivery_units_compiled=1,new_neutral_callers_compiled=1,original_legacy_compiles=0,actual_original_operators_called=['interception2','interception3','integral4','reset_crop'],seeded_admitted_heat_state_temperature=18.,actual_B1_steps_executed=0,original_project_periods_executed=0,accepted_event_controls=5,zero_event_control=1,expected_fail_closed_controls=2,additional_atomic_and_native_guard_refusals=8,observations=reports,full_original_application_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0)
 (output/'COMMANDS.json').write_text(json.dumps(commands,indent=2)+'\n');(output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ('observations','generated_state_inverse')}));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--provider-build',type=Path,required=True);a=p.parse_args();run(a.output.resolve(),a.provider_build.resolve())
