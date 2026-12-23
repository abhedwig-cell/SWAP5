"""Standalone event state/rollback and fresh calorimetry; no application claim."""
import argparse,hashlib,io,json,os,shutil,struct,subprocess,sys,zipfile
from decimal import Decimal as D,localcontext
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));H=lambda b:hashlib.sha256(b).hexdigest();BASE='ea434fb4c107e5c4c4556e8847ca5a7feaa212d2'
from app.soil_energy26.render_state import render
def run(output,opt,compiled_state=None):
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 changes=subprocess.check_output(['git','diff','--name-status',BASE,'HEAD'],cwd=ROOT).decode().splitlines();assert changes and all(q.startswith('A\t') and (q.split('\t')[1].startswith(('app/soil_energy26/','tests/nomacro_energy26/','integration/nomacro-energy26/')) or q.split('\t')[1]=='.github/workflows/nomacro-energy26.yml') for q in changes)
 output.mkdir(exist_ok=False);compiler=Path(shutil.which('gfortran'));pin=H(compiler.read_bytes());assert pin in ('d818d364c3f0a422fc195f80539554d4ea38fdcd719046771233dbac294bc371','863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6','3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e')
 body,inverse=render();assert (ROOT/'app/soil_energy26/canopy_state.f90').read_bytes().replace(b'\r\n',b'\n')==body;(output/'SOURCE_INVERSE.json').write_text(json.dumps(inverse,indent=2)+'\n');commands=[]
 env=dict(os.environ,TMPDIR=str(output),TMP=str(output),TEMP=str(output))
 def command(cmd,label,cwd=output):
  commands.append(cmd);q=subprocess.run(cmd,cwd=cwd,env=env,capture_output=True,timeout=60);(cwd/(label+'.stdout')).write_bytes(q.stdout);(cwd/(label+'.stderr')).write_bytes(q.stderr);assert q.returncode==0,(label,q.stdout,q.stderr);return q.stdout
 flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all']
 if compiled_state is None:command([str(compiler),*flags,'-J',str(output),'-I',str(output),'-c',str(ROOT/'app/soil_energy26/canopy_state.f90')],'compile-one-event-state')
 else:
  actual=json.loads((compiled_state/'BUILD.json').read_bytes());assert actual['compiler_sha256']==pin and actual['optimization']==opt
  assert actual['sources']['app/soil_energy26/canopy_state.f90']==H((ROOT/'app/soil_energy26/canopy_state.f90').read_bytes())
  for name in ('canopy_state.o','mod_canopy_state24.mod'):(output/name).write_bytes((compiled_state/name).read_bytes())
 command([str(compiler),'-O0','-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-J',str(output),'-I',str(output),'-c',str(ROOT/'tests/nomacro_energy26/event_state_driver.f90')],'compile-one-neutral-caller');binary=output/'event-state.exe';command([str(compiler),*flags,str(output/'canopy_state.o'),str(output/'event_state_driver.o'),'-o',str(binary)],'link')
 if pin=='d818d364c3f0a422fc195f80539554d4ea38fdcd719046771233dbac294bc371':
  raw=subprocess.check_output(['git','cat-file','blob','f012a28b2741d199d83118bfee24c36b2f06b9de:integration/nomacro-energy24/RAW/ENERGY24_LOCAL_CHECKPOINT01.zip'],cwd=ROOT);assert H(raw)=='b2752d1cef09c30833c7d7d6294a07e5eef061f6cf8fcda8047f55defe725668';old=zipfile.ZipFile(io.BytesIO(raw));prefix='local/state/'+opt+'/component/';duplicates=json.loads(old.read('IDENTICAL_INTERNAL_FILES.json'))
  def old_file(name):
   if name in old.namelist():return old.read(name)
   row=duplicates[name];b=old.read(row['retained_member']);assert H(b)==row['sha256'] and len(b)==row['bytes'];return b
 else:
  from tests.nomacro_energy26.retained import native
  old,original_native=native(opt,pin);prefix='state/'
  def old_file(name):return old.read(name)
 old_driver=old_file(prefix+'state_driver.o');(output/'original_state_driver.o').write_bytes(old_driver);old_binary=output/'old-state-client.exe';command([str(compiler),*flags,str(output/'canopy_state.o'),str(output/'original_state_driver.o'),'-o',str(old_binary)],'link-original-compiled-client');old_run=output/'old-client';old_run.mkdir();assert command([str(old_binary)],'run',old_run)==old_file(prefix+'run.stdout');assert (old_run/'state.bin').read_bytes()==struct.pack('=d',18.08)
 cases=('capacity-direct','capacity-refuse','harvest-direct','harvest-refuse','combined-harvest-direct','combined-harvest-refuse','zero','unknown-policy','cold','reconfigure','pending-heat','overflow');reports={}
 for mode in cases:
  directory=output/mode;directory.mkdir();stdout=command([str(binary),mode],'run',directory);rows=stdout.decode().splitlines();assert rows[0]=='OWNER_BYTES26 204' and rows[-1].startswith('EVENT26_COMPONENT_PASS '+mode)
  refusal_rows=[r for r in rows if r.startswith('REFUSE26 ')];assert all(int(r.split()[2]) in (2404,2605) for r in refusal_rows);export=[r for r in rows if r.startswith('EXPORT26 ')];assert len(export)==(0 if mode=='overflow' else 1);snapshot=(directory/'FINAL_OWNER.bin').read_bytes();assert len(snapshot)==204
  report=dict(refusals=len(refusal_rows),canonical_semantic_owner_snapshot_bytes=204,owner_and_caller_results_preserved_on_all_refusals=True,original_B1_private_padding_or_workspace_not_claimed=True)
  if export:
   h=export[0].split();assert len(h)==10;kind=int(h[1]);values=list(map(float,h[2:]));time,s0,seen,s1,loss,temp,heat,reported=values
   with localcontext() as ctx:
    ctx.prec=100;ex=D.from_float;cl=ex(4.18);a,b,l,t,q=map(ex,[s0,s1,loss,temp,heat]);mass=a-b-l;expected=cl*l*t;residual=cl*(b*t-a*t)+q
    assert abs(mass)<=min(D('1e-10'),128*ex(2**-52)*(abs(a)+abs(b)+abs(l))) and abs(q-expected)<=128*ex(2**-52)*max(D(1),abs(expected)) and abs(residual)<=D('1e-9')
    assert abs(ex(reported)-residual)<=128*ex(2**-52)*max(D(1),abs(residual))
    assert struct.unpack_from('=d',snapshot,0)[0]==temp==18. and struct.unpack_from('=d',snapshot,24)[0]==s1 and (directory/'FINAL_TEMPERATURE.bin').read_bytes()==struct.pack('=d',18.)
    report.update(kind=kind,actual_event_values=values,precision_digits=100,mass_residual_cm=str(mass),fresh_external_liquid_energy_J_cm2=str(expected),fresh_event_energy_residual_J_cm2=str(residual),reported_residual_used_as_closing_term=False)
  reports[mode]=report
 for a,b in [('capacity-direct','capacity-refuse'),('capacity-direct','unknown-policy'),('harvest-direct','harvest-refuse'),('combined-harvest-direct','combined-harvest-refuse')]:assert (output/a/'FINAL_OWNER.bin').read_bytes()==(output/b/'FINAL_OWNER.bin').read_bytes()
 assert (output/'zero/INITIAL_OWNER.bin').read_bytes()==(output/'zero/FINAL_OWNER.bin').read_bytes()
 assert (output/'cold/FINAL_OWNER.bin').read_bytes()[:116]==(output/'capacity-direct/FINAL_OWNER.bin').read_bytes()[:116]
 result=dict(status='STANDALONE_LIQUID_EVENT_STATE_REFUSAL_RETRY_AND_FRESH_CALORIMETRY_LOCAL_PASS',actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),compiler_sha256=pin,optimization=opt,new_event_state_units_compiled=0 if compiled_state else 1,new_neutral_callers_compiled=1,old_compiled_state_client_source=json.loads(old_file(prefix+'RESULT.json'))['actual_source'],old_compiled_client_sha256=H(old_driver),old_compiled_client_full_output_exact=True,old_compiled_client_native_8_bytes_exact=True,source_inverse=inverse,observations=reports,refusal_controls=sum(r['refusals'] for r in reports.values()),fresh_event_frames=sum('fresh_event_energy_residual_J_cm2' in r for r in reports.values()),all_semantic_owner_and_caller_refusals_preserved=True,direct_vs_refusal_retry_complete_owner_snapshots_exact=True,native_restore_and_rebind_invalidate_old_trial=True,zero_event_complete_owner_noop=True,delayed_harvest_pending_blocks_old_heat_and_native_IO=True,actual_original_event_delivery_in_this_component_test=False,actual_B1_steps_executed=0,original_legacy_compiles=0,old_original_project_periods_repeated=0,full_event_application_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,strict_all_private_B1_workspace_bytes_restored=False,excluded_pair_actual_selections=0)
 (output/'COMMANDS.json').write_text(json.dumps(commands,indent=2)+'\n');(output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ('source_inverse','observations')}));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output.resolve(),a.opt)
