"""Independent exact real64 clock read and original unchanged-library custody."""
import argparse,io,json,struct,subprocess,zipfile
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H,RetainedArchive
R=Path(__file__).resolve().parents[2]

def inspect(read,inputs):
 profiles={};decoded=lambda x:struct.unpack('>d',bytes.fromhex(x))[0]
 for opt in ['O0','O2']:
  q=json.loads(read('raw/'+opt+'/EXECUTION121.json'));assert q['component_trial_calls']==3 and q['component_trials_produced']==2 and q['pre_physics_time_contract_refusals']==1 and q['old_physics_compiles']==q['original_periods_reexecuted']==q['actual_original_application_models']==0
  assert q['new_neutral_caller_compiles']==q['links']==q['actual_clock_caller_processes']==1 and len(q['events'])==3
  for e in q['events']:
   assert e['status']=='TERMINAL' and e['returncode']==0 and e['pid']>0 and not e.get('timed_out')
   for stream in ['stdout','stderr']:assert H(read('raw/'+opt+'/'+e['label']+'.'+stream))==e[stream+'_sha256']
  lines=read('raw/'+opt+'/clock.stdout').decode().splitlines();rows=[r.split() for r in lines if r.startswith('CLOCK121')];states=[r.split() for r in lines if r.startswith('UNCHANGED121')];assert rows==q['observations'] and states==q['unchanged_states'] and len(rows)==len(states)==3;values=[]
  for k,row in enumerate(rows,1):
   a,b,dt=map(decoded,row[2:5]);assert a==inputs['clock'] and b==a+dt
   assert dt==([1/128,inputs['original_physical_duration'],inputs['subtracted_counterfactual_duration']][k-1]);assert row[5:7]==['T','F' if k==2 else 'T']
   assert row[7:]==(['11901','11901','F','F','F'] if k==2 else ['0','0','T','T','T']);assert states[k-1][1]==str(k) and states[k-1][2]==states[k-1][3]
   values.append(dict(case=k,clock0=a,clock1=b,physical_duration=dt,duration_bits=row[4],forward_clock_exact=True,inverse_subtraction_exact=(dt==b-a),status=int(row[7]),original_input_role=inputs['cases'][k-1]['role']))
  assert values[1]['clock1']==values[2]['clock1'] and values[1]['duration_bits']!=values[2]['duration_bits'];profiles[opt]=values
 assert profiles['O0']==profiles['O2'];return dict(status='INDEPENDENT_ORIGINAL119_ABSOLUTE_CLOCK_SUBTRACTION_REFUSAL_AND_NON_EQUIVALENT_DURATION_COUNTERFACTUAL_VERIFIED',profiles=profiles,pre_physics_time_contract_refusals=2,manufactured_component_trial_controls_produced=4,original_application_periods=0,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False)

def retain(work,raw,output):
 assert not git('status','--porcelain');actor=git('rev-parse','HEAD').decode().strip();inputs=json.loads(git('show',actor+':integration/nomacro-science121/CLOCK_INPUTS_V1.json'));files={};bodies={};physical={}
 def add(n,b,p=None):
  assert n not in files;sha=H(b);files[n]=dict(member='bodies/'+sha,bytes=len(b),sha256=sha);bodies.setdefault(sha,b)
  if p is not None:physical[n]=p
 for p in sorted(raw.rglob('*')):
  if p.is_file():add('raw/'+p.relative_to(raw).as_posix(),p.read_bytes(),p)
 for opt in ['O0','O2']:
  base=work/('science121-clock-'+opt+'-v1');q=json.loads((raw/opt/'EXECUTION121.json').read_bytes())
  for p in sorted(base.rglob('*')):
   if p.is_file():add('products/'+opt+'/'+p.relative_to(base).as_posix(),p.read_bytes(),p)
  for path,sha in q['actual_source_sha256'].items():assert H(git('show',q['actual_source']+':'+path))==sha and git('show',q['actual_source']+':'+path)==git('show',actor+':'+path)
  exe='clock121.exe' if (base/'clock121.exe').exists() else 'clock121';assert H((base/exe).read_bytes())==q['binary_sha256']
 p=work/'science121-clock-core-cache-v1/PREPARED121.json';add('input-binding/PREPARED121.json',p.read_bytes(),p)
 independent=inspect(lambda n:physical[n].read_bytes(),inputs);add('independent/INDEPENDENT_ORIGINAL_CLOCK121.json',(json.dumps(independent,indent=2)+'\n').encode());add('actual-source/CLOCK_INPUTS_V1.json',git('show',actor+':integration/nomacro-science121/CLOCK_INPUTS_V1.json'))
 for path in ['tests/nomacro_science121/clock_driver.f90','tests/nomacro_science121/clock_gate.py','tests/nomacro_science121/retain_clock.py']:add('actual-source/'+path,git('show',actor+':'+path))
 mf=dict(schema='SCIENCE121_ORIGINAL_ABSOLUTE_CLOCK_DT_CONTRACT_REFUSAL_V1',actual_retention_source=actor,files=files,independent_read=independent,original_counterfactual_role_preserved=True,original119_physical_source_or_contract_changed=False,original_physical_duration_not_changed_as_workaround=True,whole_SWAP_energy_qualified=False,root_task_active=True);buf=io.BytesIO()
 with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  z.writestr('MANIFEST.json',json.dumps(mf,indent=2)+'\n')
  for sha,b in sorted(bodies.items()):z.writestr('bodies/'+sha,b)
 body=buf.getvalue();name='SCIENCE121_ORIGINAL_ABSOLUTE_CLOCK_DT_CONTRACT_REFUSAL_V1.zip';path='integration/nomacro-science121/RAW/'+name;ref='refs/heads/codex/nomacro-science121-original-clock-data-v1';assert not git('for-each-ref','--format=%(refname)',ref)
 def g(*a,body=None):return subprocess.check_output(['git',*a],cwd=R,input=body)
 oid=g('hash-object','-w','--stdin',body=body).decode().strip();tree=g('mktree',body=f'100644 blob {oid}\t{name}\n'.encode()).decode().strip()
 for n in ['RAW','nomacro-science121','integration']:tree=g('mktree',body=f'040000 tree {tree}\t{n}\n'.encode()).decode().strip()
 data=g('commit-tree',tree,'-p',actor,'-p','c55d4b4d2178f3a9c6beeaa7f5e3df127f4aa363',body=b'Retain genuine original119 absolute-clock precondition refusal and explicit changed-duration counterfactual before a new clock integration contract\n').decode().strip();g('update-ref',ref,data,'0'*40);pin=dict(data=data,ref=ref,path=path,blob=oid,bytes=len(body),sha256=H(body),logical_files=len(files),original_application_models=0,whole_SWAP_energy_qualified=False)
 ar=RetainedArchive(pin)
 for n,row in files.items():
  b=ar.read(n);assert H(b)==row['sha256'] and len(b)==row['bytes'];assert n not in physical or physical[n].read_bytes()==b
 assert inspect(ar.read,inputs)==independent;pin['all_actual_Git_and_original_and_independent_clock_bytes_read_back']=True;output.write_text(json.dumps(pin,indent=2)+'\n');g('push','origin',ref+':'+ref);print(json.dumps(pin));return pin
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--raw',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();retain(a.work,a.raw,a.output)
