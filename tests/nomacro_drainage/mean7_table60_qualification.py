"""Two selected water-only mean7 contexts; reuse an accepted pilot literally."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'app/hybrid_water')]
from experimental_project import load
H=lambda b:hashlib.sha256(b).hexdigest()


def main():
 p=argparse.ArgumentParser()
 for key in ['inputs','reference-work','build','output']:p.add_argument('--'+key,type=Path,required=True)
 p.add_argument('--optimization',choices=['O0','O2'],required=True)
 for key in ['reuse-ordinary-profile','reuse-ordinary-build','reuse-ordinary-witness','reuse-ordinary-native','reuse-ordinary-public']:p.add_argument('--'+key,type=Path)
 a=p.parse_args();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 assert a.build.is_dir() and not list(a.build.iterdir());a.output.mkdir()
 manifest=json.loads((a.inputs/'INPUTS.json').read_bytes());rows=[v for v in manifest['cases'] if v['mean']==7];assert [v['name'] for v in rows]==['ordinary','log81']
 q=dict(status='RUNNING_BOUNDED_MEAN7_TWO_CONTEXT_NATIVE_PUBLIC_MATRIX',actual_observer=head,optimization=a.optimization,actual_input_manifest_sha256=H((a.inputs/'INPUTS.json').read_bytes()),contexts=[],commands=[],old_primary_periods_reexecuted=0,canonical_admission=False)
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');save()
 def run(cmd,label,cap):
  item=dict(role=label,command=list(map(str,cmd)));q['commands'].append(item);save();started=time.perf_counter()
  try:
   with (a.output/(label+'.stdout')).open('xb') as out,(a.output/(label+'.stderr')).open('xb') as err:v=subprocess.run(item['command'],cwd=R,stdout=out,stderr=err,timeout=cap)
   item['returncode']=v.returncode;v.check_returncode()
  except subprocess.TimeoutExpired:item['wall_censored']=True;item['returncode']=None;raise
  finally:item['seconds']=time.perf_counter()-started;save()
 try:
  for i,row in enumerate(rows):
   inputs=a.inputs/row['name'];project=load(inputs,original_output=True);assert dict(project.input_inventory)==row['input_inventory']
   reuse=i==0 and a.reuse_ordinary_profile is not None
   if reuse:
    assert a.optimization=='O0' and all(v is not None for v in [a.reuse_ordinary_build,a.reuse_ordinary_witness,a.reuse_ordinary_native,a.reuse_ordinary_public])
    profile=a.reuse_ordinary_profile;bundle=a.reuse_ordinary_build;witness=a.reuse_ordinary_witness;native=a.reuse_ordinary_native;public=a.reuse_ordinary_public
   else:
    root=a.build/('c'+str(i));root.mkdir();profile=a.output/('c'+str(i)+'-profile');bundle=root/'bundle';witness=a.output/('c'+str(i)+'-witness');native=a.output/('c'+str(i)+'-native');public=a.output/('c'+str(i)+'-public')
    run([sys.executable,'-B',R/'tests/nomacro_drainage/mean7_table60_feedback.py','--inputs',inputs,'--reference-work',a.reference_work,'--build',root,'--output',profile,'--optimization',a.optimization],'c'+str(i)+'-feedback',420)
   raw=(profile/'RESULT.json').read_bytes();prior=json.loads(raw);buildraw=(bundle/'BUILD.json').read_bytes();assert prior['status']=='BOUNDED_MEAN7_FOURDAY_WATER_DAILY_PREFIX_FULL_NATIVE_AND_USER_OUTPUT_EXACT_COLD_PASS_NOT_ADMITTED' and prior['optimization']==a.optimization and prior['actual_BUILD_sha256']==H(buildraw) and prior['input_inventory']==dict(project.input_inventory) and len(prior['own_cold'])==1
   item=dict(name=row['name'],profile=str(profile),build=str(bundle),actual_model_source=prior['actual_source'],actual_profile_sha256=H(raw),actual_BUILD_sha256=H(buildraw),retained_primary_without_reexecution=reuse);q['contexts'].append(item);save()
   if not reuse:
    probe=a.build/('probe'+str(i));probe.mkdir()
    for script,label,output,extra in [('mean7_table60_native_probe.py','witness',witness,['--work',probe]),('mean7_table60_native_controls.py','native',native,[]),('mean7_table60_public_transactions.py','public',public,['--day','2'])]:
     run([sys.executable,'-B',R/'tests/nomacro_drainage'/script,'--inputs',inputs,'--reference-work',a.reference_work,'--build',bundle,'--profile',profile,'--output',output,*extra],'c'+str(i)+'-'+label,600)
   for label,path,expected in [('witness',witness,'ACTUAL_PRODUCTION_MEAN7_OBJECT_ALL_LOADED_PARAMETER_BITS_AND_READONLY_MAIN_INVERSE_PASS_ZERO_MODEL_DAYS'),('native',native,'TWENTY_SEVEN_GENUINE_COMPILED_MEAN7_FOOTER_REFUSALS_PUBLIC_EARLY_REFUSALS_AND_TWO_GENUINE_INITIALIZATIONS_PASS'),('public',public,'PUBLIC_MEAN7_DISCARD_EXACT_REPLAY_ACCEPT_DISK_RECOVERY_AND_COMPLETE_NATIVE_IDENTITY_PASS')]:
    b=(path/'RESULT.json').read_bytes();value=json.loads(b);assert value['status']==expected and value['actual_BUILD_sha256']==H(buildraw);item[label]=str(path);item[label+'_result_sha256']=H(b)
   assert json.loads((native/'RESULT.json').read_bytes())['physical_model_days']==0
   assert (bundle/'BUILD.json').read_bytes()==buildraw;save();print('ACTUAL_MEAN7_CONTEXT_PASS',row['name'],a.optimization,'RETAINED' if reuse else 'NEW',flush=True)
  assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()==head and not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
  retained=4 if a.reuse_ordinary_profile is not None else 0
  q.update(status='TWO_MEAN7_CURRENT_NATIVE_INPUT_FOOTER_REFUSALS_FULL_COLD_AND_PUBLIC_CONTEXTS_PASS_NOT_ADMITTED',claimed_primary_days=8,new_primary_days=8-retained,retained_primary_days=retained,exact_full_native_user_output_cold_windows=2,compiled_native_refusals=54,genuine_compiled_controls=4,public_early_refusals=54,loaded_native_parameter_witnesses=2,public_endpoints=16,public_one_day_trials_separate=8)
 except subprocess.TimeoutExpired as error:q.update(status='CENSORED_MEAN7_CONTEXT_MATRIX_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 except Exception as error:q.update(status='FAILED_MEAN7_CONTEXT_MATRIX_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(q['status'],a.optimization,flush=True)


if __name__=='__main__':main()
