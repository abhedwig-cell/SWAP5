"""Preregistered remaining Windows actors; retain every stage without primary replay."""
from pathlib import Path
from contextlib import ExitStack
import argparse,hashlib,json,os,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from frost_boundary_git_archive import GitArchiveSource
from optional_selector33_archives import Archive
from mean7_irrigation70_cohort_module_science import prove
H=lambda b:hashlib.sha256(b).hexdigest()
CLEAN=Path('C:/Users/Veldh012/OneDrive - Wageningen University & Research/Documents/ChatGPT/SWAP5-finaliseren/tools/storage/cleanup.py')
TASK='01a1e8b4-228b-75f1-8ac4-b07ca1e15713';REF='refs/heads/codex/nomacro-original-functional-closure70-data01'
def main():
 p=argparse.ArgumentParser()
 for n in ('selection','inputs','source-A-report','reference-work','evidence','output'):p.add_argument('--'+n,required=True,type=Path)
 a=p.parse_args();g=lambda *v:subprocess.check_output(['git',*v],cwd=R);head=g('rev-parse','HEAD').decode().strip();assert not g('status','--porcelain=v1','--untracked-files=all','--ignored')
 sr=a.selection.read_bytes();s=json.loads(sr);manifest=(a.inputs/'INPUTS.json').read_bytes();assert H(manifest)==s['input_manifest_sha256'] and H(a.source_A_report.read_bytes())==s['source_A_report_sha256']
 assert not g('diff','--name-only',s['source_postimage'],head,'--','app','src','tools','reference')
 retainer=a.evidence/'mean7-irrigation70-retain-actual-selected-roles-v1.py';assert H(retainer.read_bytes())==s['retainer_sha256']
 a.output.mkdir();q=dict(status='RUNNING_SELECTED_REMAINING_WINDOWS_IRRIGATION70_COHORT_NOT_QUALIFIED',actual_source=head,selection_sha256=H(sr),rows=[],commands=[],old_primary_periods_reexecuted=0,canonical_admission=False)
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');save()
 def command(cmd,label,root,timeout=4500):
  tick=time.perf_counter()
  with (root/(label+'.stdout')).open('xb') as out,(root/(label+'.stderr')).open('xb') as err:v=subprocess.run(list(map(str,cmd)),cwd=R,stdout=out,stderr=err,timeout=timeout)
  q['commands'].append(dict(role=label,command=list(map(str,cmd)),returncode=v.returncode,seconds=time.perf_counter()-tick,stdout_sha256=H((root/(label+'.stdout')).read_bytes()),stderr_sha256=H((root/(label+'.stderr')).read_bytes())));save();v.check_returncode()
 def allocate(name,opt):
  raw=subprocess.check_output([sys.executable,'-B',str(CLEAN),'allocate','--task',TASK,'--kind','build','--name',name,'--variant',opt,'--source-ref',head,'--recipe','mean7_irrigation70_windows_cohort.py selected original fixed-event primary/cold or readonly object witness; exact persisted recipe and flags in BUILD'],cwd=R)
  return Path(json.loads(raw)['path'])
 def retain(root,row,phase,roots,reports,extra=None):
  pins=[]
  for member,path in reports.items():b=path.read_bytes();pins.append(dict(member=member,path=str(path),sha256=H(b),status=json.loads(b)['status']))
  name=f'SWKMEAN70_ACTUAL_WINDOWS_{row["optimization"]}_{row["case"].replace("-","_").upper()}_{phase.upper()}_COHORT_V14'
  spec=dict(actual_retention_source=head,previous_data=g('rev-parse',REF).decode().strip(),stem=name,index_name=name,custody_report=name+'_CUSTODY.json',commit_message='Preserve actual selected Windows irrigation70 '+row['case']+' '+row['optimization']+' '+phase,required_reports=pins,roots={n:str(v) for n,v in roots.items()},files={'actual-preregistered-selection.json':str(a.selection),'actual-context-selection.json':str(root/'NATIVE_PUBLIC_SELECTION.json'),'actual-controller.py':str(Path(__file__)),'actual-module-reader.py':str(R/'tests/nomacro_drainage/mean7_irrigation70_cohort_module_science.py')},original_roles=dict(actual_model_producer=head,actual_observer=head,case=row['case'],optimization=row['optimization'],actual_BUILD_sha256=row.get('actual_BUILD_sha256'),SOURCE_BUILD_native_unchanged=True),bounded_claim=dict(phase=phase,context_joint_B_pass=phase=='joint',new_numeric_queries=0,canonical_admission=False,whole_scientific_qualification=False))
  if extra:spec['files'].update(extra)
  path=root/(phase+'-retention-spec.json');path.write_text(json.dumps(spec,indent=2)+'\n',encoding='utf8');command([sys.executable,'-B',retainer,'--spec',path],phase+'-git-custody',root,300)
  custody=json.loads((a.evidence/spec['custody_report']).read_bytes());assert custody['actual_Git_CRC_every_member_readback'];return custody
 try:
  with ExitStack() as stack:
   old=GitArchiveSource(R,'c8bb584f234b3b9fa98cec550548a85080b98b34');archive=Archive(old,'SWKMEAN69_ORIGINAL_WINDOWS_B_JOINT_SNOW_LOWER_BOUNDARY_CROP_EVENT_NATIVE_CACHE_PUBLIC_AND_SOURCE_ROLES_RAW_V2',stack);science=Archive(old,'SWKMEAN69_QUALIFIED_FOUR_HOST_INDEPENDENT_SNOW_CROP_ROOT_EVENT_NATIVE_PUBLIC_NUMERIC_A_SOURCE_AND_PARENT_ROLES_RAW_V4',stack)
   for i,selected in enumerate(s['selected_pairs']):
    assert g('rev-parse','HEAD').decode().strip()==head and not g('status','--porcelain=v1','--untracked-files=all','--ignored')
    subprocess.check_call([sys.executable,'-B',CLEAN,'check-space'],stdout=subprocess.DEVNULL)
    name=selected['case'];opt=selected['optimization'];item=next(v for v in json.loads(manifest)['cases'] if v['name']==name);root=a.output/(str(i)+'-'+name+'-'+opt);root.mkdir();row=dict(case=name,optimization=opt,status='RUNNING_PRIMARY',actual_source=head);q['rows'].append(row);save()
    build=allocate('m70-cohort-'+str(i)+'-'+name+'-'+opt+'-v1',opt);profile=root/'primary'
    command([sys.executable,'-B',R/'tests/nomacro_drainage/mean7_irrigation70_feedback.py','--inputs',a.inputs/name,'--reference-work',a.reference_work,'--build',build,'--output',profile,'--source-A-report',a.source_A_report,'--optimization',opt,'--selection',a.selection],'primary',root)
    pr=(profile/'RESULT.json').read_bytes();primary=json.loads(pr);assert primary['status'].startswith('SELECTED_FIXED_IRRIGATION70_') and '_PASS_' in primary['status'];row['actual_BUILD_sha256']=primary['actual_BUILD_sha256']
    module=prove(archive,science,build/'bundle',item['kind'],opt,head);module_path=root/'MODULE_A.json';module_path.write_text(json.dumps(module,indent=2)+'\n',encoding='utf8')
    ns=json.loads((R/'integration/f-ci/nomacro-complete01/SWKMEAN70_COMPLEMENTARY_AGE_NATIVE_PUBLIC_SELECTION_V1.json').read_bytes());days=item.get('days',7);native_days=item.get('native_theta_days',[2,5,6]);gifts=item.get('active_gift_days',[2,5])
    ns.update(status='PREREGISTERED_BY_PERSISTED_COHORT_PROCEDURE_ACTUAL_PROFILE_BOUND_NATIVE_AND_PUBLIC_SELECTION',actual_profile_sha256=H(pr),actual_BUILD_sha256=primary['actual_BUILD_sha256'],actual_model_producer=head,selected_case=name,irtype=item['irtype'],native_negative_count=16 if item['irtype']==2 else 15,native_theta_days=native_days,native_genuine_days=native_days,active_gift_days=gifts,original_event_dates=['2002-03-30','2002-03-31' if days==4 else '2002-04-02'],native_attack_day=1,public_actual_gift_days=[d for d in (2,3) if d in gifts])
    ns_path=root/'NATIVE_PUBLIC_SELECTION.json';ns_path.write_text(json.dumps(ns,indent=2)+'\n',encoding='utf8')
    row['primary_custody']=retain(root,row,'primary',{'actual-primary-cold':profile,'actual-uninstrumented-build':build},{'actual-primary-report.json':profile/'RESULT.json','actual-module-A.json':module_path});row['status']='PRIMARY_MODULE_CUSTODY_PASS_NATIVE_PUBLIC_PENDING';save()
    common=['--inputs',a.inputs/name,'--reference-work',a.reference_work,'--build',build/'bundle','--profile',profile,'--selection',ns_path]
    command([sys.executable,'-B',R/'tests/nomacro_drainage/mean7_irrigation70_complementary_native_controls.py',*common,'--output',root/'native'],'native-controls',root,180)
    witness_build=allocate('m70-cohort-theta-'+str(i)+'-'+opt+'-v1',opt)
    command([sys.executable,'-B',R/'tests/nomacro_drainage/mean7_irrigation70_complementary_native_theta_probe.py',*common,'--work',witness_build,'--output',root/'theta'],'readonly-witness',root,180)
    command([sys.executable,'-B',R/'tests/nomacro_drainage/mean7_irrigation70_complementary_native_law_science.py','--inputs',a.inputs/name,'--profile',profile,'--witness',root/'theta','--build',build/'bundle','--report',root/'NODE_LAWS.json'],'independent-node-laws',root,60)
    command([sys.executable,'-B',R/'tests/nomacro_drainage/mean7_irrigation70_complementary_public.py',*common,'--output',root/'public'],'public-transactions',root,4000)
    row['joint_custody']=retain(root,row,'joint',{'actual-native-controls':root/'native','actual-readonly-witness':root/'theta','actual-readonly-build':witness_build,'actual-public':root/'public'},{'actual-native-report.json':root/'native/RESULT.json','actual-node-laws.json':root/'NODE_LAWS.json','actual-public-report.json':root/'public/RESULT.json'})
    row.update(status='SELECTED_CONTEXT_NUMERIC_A_JOINT_EVENT_NATIVE_POINTLAW_PUBLIC_COLD_AND_GIT_CUSTODY_PASS',primary_days=days,cold_window=item.get('cold_window',[3,7]),active_gift_days=gifts);save()
    for path in (build,witness_build):subprocess.check_call([sys.executable,'-B',CLEAN,'release','--task',TASK,'--path',path],stdout=subprocess.DEVNULL)
    # Cleanup runs in a separate process whose arguments do not contain released paths.
    for apply in (False,True):
     label='cleanup-'+('apply' if apply else 'preview');cmd=[sys.executable,'-B',CLEAN,'cleanup','--task',TASK]+(['--apply'] if apply else [])
     with (root/(label+'.json')).open('xb') as out:v=subprocess.run(cmd,stdout=out,cwd=CLEAN.parents[2])
     report=json.loads((root/(label+'.json')).read_bytes());unexpected=[v for v in report['results'] if v['status']=='blocked' and v.get('reason')!='Resource is absent; no deletion attempted'];assert not unexpected,unexpected
     assert v.returncode in (0,3)
   q.update(status='ALL_SELECTED_REMAINING_WINDOWS_IRRIGATION70_A_JOINT_B_NATIVE_PUBLIC_COLD_CUSTODY_PASS_PORTABLE_AND_ADMISSION_PENDING',actual_context_count=len(q['rows']))
 except Exception as error:q.update(status='FAILED_OR_CENSORED_SELECTED_WINDOWS_COHORT_ORIGINAL_ROLES_RETAINED_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(q['status'],flush=True)
if __name__=='__main__':main()
