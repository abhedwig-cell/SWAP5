"""Selected crop63 joint corners; keep producer identities and never repeat prototypes."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()


def main():
 p=argparse.ArgumentParser()
 for key in ('inputs','reference-work','build-root','output'):p.add_argument('--'+key,type=Path,required=True)
 p.add_argument('--optimization',choices=('O0','O2'),required=True)
 p.add_argument('--reuse-prototypes',type=Path)
 p.add_argument('--resume-campaign',type=Path)
 p.add_argument('--case',action='append')
 a=p.parse_args();assert a.build_root.is_dir() and not list(a.build_root.iterdir()) and not a.output.exists();a.output.mkdir()
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 selection=json.loads((R/'integration/f-ci/nomacro-complete01/SWKMEAN63_PROSPECTIVE_SOURCE_AND_INTERFACE_TEST_SELECTION_V1.json').read_bytes())
 assert selection['test_selection']['broad_execution_selected_now'] is True
 raw=(a.inputs/'INPUTS.json').read_bytes();manifest=json.loads(raw);assert len(manifest['cases'])==14
 cases=[v for v in manifest['cases'] if not a.case or v['name'] in a.case]
 assert cases and (not a.case or len(cases)==len(a.case))
 resumed=None
 if a.resume_campaign:
  resumed=json.loads((a.resume_campaign/'CAMPAIGN.json').read_bytes())
  assert resumed['actual_input_manifest_sha256']==H(raw) and resumed['optimization']==a.optimization
  assert not subprocess.check_output(['git','diff','--name-only',resumed['actual_source'],head,'--','app','src','tools','reference'],cwd=R)
 q=dict(status='RUNNING_SELECTED_CROP63_JOINT_CORNERS',actual_source=head,optimization=a.optimization,
        actual_input_manifest_sha256=H(raw),contexts=[],commands=[],new_primary_days=0,inherited_primary_days=0,
        new_own_cold_windows=0,public_one_day_trials_separate=0,old_qualified_periods_reexecuted=0,
        historical_field_calibration=False,canonical_admission=False)
 q['selected_case_names']=[v['name'] for v in cases]
 if resumed:
  q['contexts']=list(resumed['contexts'])
  q['inherited_primary_days']=4*len(q['contexts'])
  q['original_resume_campaign']=str(a.resume_campaign)
  q['original_resume_campaign_sha256']=H((a.resume_campaign/'CAMPAIGN.json').read_bytes())
 save=lambda:(a.output/'CAMPAIGN.json').write_text(json.dumps(q,indent=2)+'\n')
 save()
 def run(script,args,role,cap):
  assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()==head
  command=[sys.executable,'-B',R/'tests/nomacro_drainage'/script,*args]
  item=dict(role=role,command=list(map(str,command)));q['commands'].append(item);save();tick=time.perf_counter()
  try:
   with (a.output/(role+'.stdout')).open('xb') as out,(a.output/(role+'.stderr')).open('xb') as err:
    result=subprocess.run(item['command'],cwd=R,stdout=out,stderr=err,timeout=cap)
   item['returncode']=result.returncode;result.check_returncode()
  except subprocess.TimeoutExpired:item.update(returncode=None,wall_censored=True);raise
  finally:item['seconds']=time.perf_counter()-tick;save()
 try:
  for item in cases:
   name=item['name'];inputs=a.inputs/name
   assert all(H((inputs/n).read_bytes())==pin for n,pin in item['input_inventory'].items())
   completed=[c for c in resumed['contexts'] if c['name']==name] if resumed else []
   if completed:
    assert len(completed)==1
    save();continue
   reuse={'water-simple-log81-numerical-wet':('simple','mean63-simple-lognum-wet-O0-prototype-v1','mean63-current-guard-simple-own-cold-v1'),
          'water-wofost-ordinary-numerical-wet':('wof','mean63-wof-ordinary-num-wet-O0-prototype-v1','mean63-current-guard-own-cold-v1')}
   if a.reuse_prototypes and a.optimization=='O0' and name in reuse:
    kind,profile,guard=reuse[name]
    prior=json.loads((a.reuse_prototypes/profile/'RESULT.json').read_bytes())
    science=json.loads((a.reuse_prototypes/('SWKMEAN63_'+kind.upper()+'_INDEPENDENT_NATIVE_SCIENCE_V1.json')).read_bytes())
    current=json.loads((a.reuse_prototypes/guard/'RESULT.json').read_bytes())
    assert prior['actual_source']=='e717c8621a0416bcd9dbd01837ede46ec8990a6d'
    assert prior['input_inventory']==item['input_inventory'] and science['actual_BUILD_sha256']==prior['actual_BUILD_sha256']
    assert science['status']=='INDEPENDENT_ACTIVE_CROP_ROOT_NATIVE_DIMENSIONAL_THERMAL_UPTAKE_EVENT_AND_COLD_PASS'
    assert current['status']=='CURRENT_READONLY_CROP63_GUARD_EXACT_ORIGINAL_NATIVE_TWO_DAY_COLD_HARVEST_AND_USER_OUTPUT_PASS'
    assert current['original_BUILD_sha256']==prior['actual_BUILD_sha256']
    q['contexts'].append(dict(name=name,role='ORIGINAL_PROTOTYPE_INHERITED_UNCHANGED_WITH_EXPLICIT_CURRENT_READONLY_GUARD_COLD',
          original_primary_source=prior['actual_source'],original_profile=str(a.reuse_prototypes/profile),
          original_BUILD_sha256=prior['actual_BUILD_sha256'],current_guard_cold_result_sha256=H((a.reuse_prototypes/guard/'RESULT.json').read_bytes())))
    q['inherited_primary_days']+=4;save();continue
   adopt=a.resume_campaign/(name+'-primary') if resumed else None
   if adopt and adopt.is_dir():
    original=json.loads((adopt/'RESULT.json').read_bytes());build=Path(original['bundle']).parent
    extra=['--adopt-primary',adopt]
   else:build=a.build_root/name;build.mkdir();extra=[]
   profile=a.output/(name+'-primary')
   run('mean7_crop63_feedback.py',['--inputs',inputs,'--reference-work',a.reference_work,'--build',build,'--output',profile,'--optimization',a.optimization,*extra],name+'-primary-and-own-cold',600)
   if extra:q['inherited_primary_days']+=4
   else:q['new_primary_days']+=4
   q['new_own_cold_windows']+=1;save()
   work=a.build_root/(name+'-read-only');work.mkdir();probe=a.output/(name+'-native')
   run('mean7_crop63_native_probe.py',['--inputs',inputs,'--reference-work',a.reference_work,'--build',build/'bundle','--profile',profile,'--work',work,'--output',probe],name+'-zero-day-native',180)
   run('mean7_crop63_native_science.py',['--inputs',inputs,'--build',build/'bundle','--profile',profile,'--probe',probe,'--output',a.output/(name+'-independent-science.json')],name+'-independent-science',90)
   public={'water-simple-ordinary-analytical-dry','reactive-cde-wofost-ordinary-numerical-wet','age-wofost-log81-numerical-dry'}
   if name in public:
    run('mean7_crop63_public_transactions.py',['--inputs',inputs,'--reference-work',a.reference_work,'--build',build/'bundle','--profile',profile,'--day','2','--output',a.output/(name+'-public')],name+'-public-transactions',600)
    q['public_one_day_trials_separate']+=4
   if name=='water-wofost-ordinary-numerical-wet':
    run('mean7_crop63_native_controls.py',['--inputs',inputs,'--reference-work',a.reference_work,'--build',build/'bundle','--profile',profile,'--probe',probe,'--output',a.output/(name+'-coherent-native-controls')],name+'-coherent-native-controls',120)
    assert json.loads((a.output/(name+'-coherent-native-controls')/'RESULT.json').read_bytes())['status']=='ACTUAL_CROP63_NONFINITE_CROP_NATIVE_REFUSALS_PASS_ZERO_MODEL_DAYS'
   actual=json.loads((profile/'RESULT.json').read_bytes())
   q['contexts'].append(dict(name=name,role='ORIGINAL_PRIMARY_RETAINED_NEW_MISSING_COLD_AND_SCIENCE_COMPLETED' if extra else 'NEW_CURRENT_SOURCE_PRIMARY_NATIVE_INDEPENDENT_POINT_LAWS_AND_COLD',
          profile=str(profile),actual_source=actual['actual_source'],actual_observer=head,actual_BUILD_sha256=actual['actual_BUILD_sha256']));save()
   print('CROP63_CONTEXT_PASS',a.optimization,name,flush=True)
  q['status']='SELECTED_CROP63_JOINT_CORNERS_NATIVE_POINT_LAWS_STRESS_COLD_AND_PUBLIC_PASS_NOT_ADMITTED'
 except Exception as error:q.update(status='FAILED_OR_CENSORED_SELECTED_CROP63_COHORT_ACTUAL_ROLES_RETAINED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(q['status'],a.optimization,flush=True)


if __name__=='__main__':main()
