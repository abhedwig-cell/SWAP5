"""Explicit old-origin/new-readonly-guard adoption; original actors remain immutable."""
from pathlib import Path
from datetime import date
import argparse,copy,hashlib,json,math,re,struct,subprocess,sys,time,traceback,zipfile
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
from explicit_bottom9_runtime import m
from mean7_irrigation70_native_guard import parent as irrigation_parent,metadata as guard_metadata
from original_output_files import compare as compare_outputs
from groundwater_water_output import metadata as output_metadata
H=lambda b:hashlib.sha256(b).hexdigest()
OLD_SOURCE='7c54061f294f985c01efbffbab9c1e50ca09cbb9'
OLD_BUILD='ee1fb0ba147dd8a2f161b406bd123b1ba22f2858ebfc941c5d2e67d7f1a8f96f'
g=lambda *v:subprocess.check_output(['git',*v],cwd=R)

def compatibility(old,new,project,build_observer):
 before=(old/'BUILD.json').read_bytes();after=(new/'BUILD.json').read_bytes();a=json.loads(before);b=json.loads(after)
 assert H(before)==OLD_BUILD and H(after)==build_observer['actual_BUILD_sha256']
 assert a['project']==b['project'] and a['inputs']==b['inputs']
 assert a['identity']['host']==H(g('cat-file','blob',OLD_SOURCE+':app/hybrid_water/daily_host.py'))
 assert b['identity']['host']==H(g('cat-file','blob',build_observer['actual_source']+':app/hybrid_water/daily_host.py'))
 assert set(a['identity']['donor_generated'])==set(b['identity']['donor_generated'])
 rows=[]
 for name,pin in a['identity']['donor_generated'].items():
  x=(old/name).read_bytes();y=(new/name).read_bytes();assert H(x)==pin and H(y)==b['identity']['donor_generated'][name]
  if name=='irrigation.f90':assert irrigation_parent(y.decode('cp1252'),project)==x.decode('cp1252').replace('\r\n','\n')
  else:assert x==y,name
  rows.append(dict(file=name,original_sha256=H(x),current_sha256=H(y),whole_original_source_exact_or_declared_readonly_inverse=True))
 left=copy.deepcopy(a);right=copy.deepcopy(b)
 for value in (left,right):
  value.pop('executable_sha256')
  for identity in (value['identity'],value['binding']['build']):
   identity.pop('host');identity['donor_generated'].pop('irrigation.f90');identity['restart_publisher'].pop('library_sha256')
 assert right['identity'].pop('mean7_irrigation70_native_guard')==guard_metadata(project)
 assert right['binding']['build'].pop('mean7_irrigation70_native_guard')==guard_metadata(project)
 assert left==right,'Unexpected old-origin/new-readonly-guard dependency difference'
 objects=[]
 for bundle,meta,role in ((old,a,'original'),(new,b,'current')):
  for name,key in [('day_donor','donor'),('day_kernel','kernel')]:assert H(m.h.executable(bundle,name).read_bytes())==meta['executable_sha256'][key]
  m.h.validate_restart_publisher(bundle,meta['identity']['restart_publisher'])
  objects.append(dict(role=role,actual_executables=meta['executable_sha256'],actual_objects={p.name:H(p.read_bytes()) for p in bundle.glob('*.o')}))
 return a,b,dict(original_model_source=OLD_SOURCE,original_BUILD_sha256=H(before),actual_current_compiled_source=build_observer['actual_source'],actual_current_BUILD_sha256=H(after),whole_generated_sources=rows,actual_separately_identified_objects=objects,unchanged_project_inputs_provider_compiler_flags_numerical_policy_and_native_layout=True,original_BUILD_source_or_native_rebound=False)

def positions(raw,source):
 first=source.index('   subroutine hybrid_irrigation_checkpoint(');last=source.index('   end subroutine',first);body=source[first:last];wire=body[body.index('read(unit,iostat=ios)'):body.index('if(ios/=0)')];fields=re.findall(r'hybrid_irrigation_snapshot%(\w+)',wire)
 assert fields[:21]==['nod_ssdi','irr_depth','irr_rate','dayfix','irrigevent','irtype','isua','isuas','nirri','schedule','swcirrthres','cirr','cirrs','cirrthres','dcrit','ditab','dwatab','dt_irr_event','fidtab','gird','hcritab'] and fields[21:26]==['irconc','irdate','irrate','irdepth','ir_z']
 dates=[float((date.fromisoformat(s)-date(1900,1,1)).days+1) for s in ('2002-03-30','2002-04-02')];needle=struct.pack('<2d',*dates);assert raw.count(needle)==1
 dates_at=raw.index(needle);ages=dates_at-8*36600;current=ages-496;types=current-20-4*36600
 assert struct.unpack_from('<2i',raw,types)==(2,2)
 assert struct.unpack_from('<2d',raw,dates_at+8*36600)==(0.1*24*12,0.1*24*6)
 result=dict(IRDATE=dates_at,IRRATE=dates_at+8*36600,IRDEPTH=dates_at+16*36600,IRCONC=ages,IRTYPE=types,IR_Z=dates_at+24*36600,cursor=current-12)
 assert struct.unpack_from('<2d',raw,result['IR_Z'])==(-20.,-40.)
 return result,fields

def main():
 p=argparse.ArgumentParser()
 for name in ('inputs','old-build','build','reference-work','profile','output','build-observer'):p.add_argument('--'+name,required=True,type=Path)
 p.add_argument('--phase',choices=('native','recover-native','cold'),required=True);a=p.parse_args()
 head=g('rev-parse','HEAD').decode().strip();assert not g('status','--porcelain=v1','--untracked-files=all','--ignored')
 selection=json.loads((R/'integration/f-ci/nomacro-complete01/SWKMEAN70_READONLY_NATIVE_B_SELECTION_V1.json').read_bytes())
 assert a.inputs.name==selection['selected_case'] and selection['selected_new_primary_days']==0
 observer=json.loads(a.build_observer.read_bytes());assert observer['status']=='ACTUAL_READONLY_NATIVE_GUARD_BUILD_PASS_ZERO_MODEL_DAYS'
 assert not g('diff','--name-only',observer['actual_source'],head,'--','app','src','tools','reference')
 project=m.e.load(a.inputs,original_output=True,water_polish_policy=selection['water_polish_policy']);meta,case=m.validate_bundle(a.build,a.reference_work,project)
 old,current,proof=compatibility(a.old_build,a.build,project,observer)
 prior=json.loads((a.profile/'RESULT.json').read_bytes());assert prior['actual_source']==OLD_SOURCE and prior['actual_BUILD_sha256']==OLD_BUILD and prior['new_primary_model_days']==7
 out=a.output/a.phase;out.mkdir();q=dict(status='RUNNING_EXPLICIT_IRRIGATION70_READONLY_NATIVE_'+a.phase.upper(),actual_observer=head,actual_compiled_source=observer['actual_source'],actual_original_primary_source=OLD_SOURCE,compatibility=proof,old_primary_days_reexecuted=0,compiler_executions=0,controls=[],canonical_admission=False)
 save=lambda:(out/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');save()
 try:
  if a.phase=='native':
   source=a.profile/'trajectory/accepted-column-1-day-4.zip';original=source.read_bytes()
   with zipfile.ZipFile(source) as z:raw=z.read('macro.bin')
   at,fields=positions(raw,(a.old_build/'irrigation.f90').read_text(encoding='cp1252'));attacks=[]
   def changed(label,pos,fmt,value):
    value_raw=bytearray(raw);struct.pack_into('<'+fmt,value_raw,pos,value);attacks.append((label,bytes(value_raw)))
   for name in ('IRDATE','IRRATE','IRDEPTH','IRCONC'):
    pos=at[name]+8;v=struct.unpack_from('<d',raw,pos)[0];changed('second-'+name+'-one-ULP',pos,'d',math.nextafter(v,math.inf))
   changed('second-IRTYPE-valid-but-foreign',at['IRTYPE']+4,'i',0)
   pos=at['IR_Z'];changed('original-IR_Z-one-ULP',pos,'d',math.nextafter(struct.unpack_from('<d',raw,pos)[0],math.inf))
   changed('negative-cursor',at['cursor'],'i',-1);changed('far-future-cursor',at['cursor'],'i',36601)
   for name in ('IRDATE','IRRATE','IRDEPTH','IRCONC'):
    for label,value in [('NaN',math.nan),('infinity',math.inf)]:changed(name+'-'+label,at[name]+8,'d',value)
   assert len(attacks)==len(selection['native_initialization_selection']['negative_controls'])==16
   cases=[('genuine-before',4,raw),*[(name,4,value) for name,value in attacks],('genuine-after',4,raw)]
   for day in selection['native_initialization_selection']['original_genuine_checkpoint_days']:
    with zipfile.ZipFile(a.profile/'trajectory'/f'accepted-column-1-day-{day}.zip') as z:cases.append(('genuine-checkpoint-day-'+str(day),day,z.read('macro.bin')))
   q.update(actual_private_wire_fields=fields,physical_model_days=0,selected_negative_controls=16,selected_genuine_controls=9);save()
   for role,day,native in cases:
    origin_zip=a.profile/'trajectory'/f'accepted-column-1-day-{day}.zip';target=out/role;target.mkdir();origin=target/'origin';receipt=m.h.verify_checkpoint(origin_zip,day,old['binding'],origin);(origin/'macro.bin').write_bytes(native)
    worker=target/'original';m.h.prepare_column(case,worker,m.h.ColumnStart('original',day,origin,receipt),True,True,project)
    started=time.perf_counter();v=subprocess.run([str(m.h.executable(a.build,'day_donor')),'./swap.swp'],cwd=worker,input=b'0 0\n',capture_output=True,timeout=30)
    (target/'donor.stdout').write_bytes(v.stdout);(target/'donor.stderr').write_bytes(v.stderr);ready=b'HYBRID_READY' in v.stdout
    q['controls'].append(dict(role=role,original_native_day=day,actual_native_sha256=H(native),ready=ready,returncode=v.returncode,seconds=time.perf_counter()-started,stdout_sha256=H(v.stdout),stderr_sha256=H(v.stderr)));save()
    assert b'HYBRID_DAY_RETURN' not in v.stdout
    if role.startswith('genuine'):assert ready and v.returncode==100 and b'Swap normal completion!' in v.stdout,(role,v.stdout[-800:],v.stderr[-800:])
    else:assert not ready and v.returncode!=0 and b'Foreign fixed irrigation70 native' in v.stdout+v.stderr,(role,v.stdout[-800:],v.stderr[-800:])
   assert source.read_bytes()==original
   q.update(status='SIXTEEN_REAL_COMPILED_FUTURE_INPUT_PARAMETER_REFUSALS_NINE_GENUINE_OLD_ORIGIN_INITIALIZATIONS_PASS_ZERO_MODEL_DAYS')
  elif a.phase=='recover-native':
   correction=json.loads((R/'integration/f-ci/nomacro-complete01/SWKMEAN70_NATIVE_ENDPOINT_OBSERVER_SELECTION_V2.json').read_bytes())
   original_record=(a.output/'native/RESULT.json').read_bytes();native=json.loads(original_record)
   assert H(original_record)==correction['original_observer_record_sha256'] and native['status']=='FAILED_EXPLICIT_READONLY_IRRIGATION_NATIVE_BRIDGE_NOT_QUALIFIED'
   assert native['compatibility']==proof and len(native['controls'])==25
   assert native['controls'][-1]['role']=='genuine-checkpoint-day-7' and native['controls'][-1]['ready'] is False and native['controls'][-1]['returncode']==0
   genuine=negative=0
   for row in native['controls']:
    target=a.output/'native'/row['role'];stdout=(target/'donor.stdout').read_bytes();stderr=(target/'donor.stderr').read_bytes()
    assert H(stdout)==row['stdout_sha256'] and H(stderr)==row['stderr_sha256'] and b'HYBRID_DAY_RETURN' not in stdout
    if row is native['controls'][-1]:continue
    if row['role'].startswith('genuine'):
     assert row['ready'] and row['returncode']==100 and b'HYBRID_READY' in stdout and b'Swap normal completion!' in stdout;genuine+=1
    else:
     assert not row['ready'] and row['returncode']!=0 and b'Foreign fixed irrigation70 native' in stdout+stderr;negative+=1
   assert genuine==8 and negative==16
   source=a.profile/'trajectory/accepted-column-1-day-7.zip';original=source.read_bytes();origin=out/'original-terminal-origin';receipt=m.h.verify_checkpoint(source,7,old['binding'],origin)
   worker=out/'original-terminal-program';m.h.prepare_column(case,worker,m.h.ColumnStart('original',7,origin,receipt),True,True,project)
   v=subprocess.run([str(m.h.executable(a.old_build,'day_donor')),'./swap.swp'],cwd=worker,input=b'0 0\n',capture_output=True,timeout=30)
   (out/'original-terminal.stdout').write_bytes(v.stdout);(out/'original-terminal.stderr').write_bytes(v.stderr)
   terminal=a.output/'native/genuine-checkpoint-day-7'
   assert v.returncode==0 and b'HYBRID_READY' not in v.stdout and b'HYBRID_DAY_RETURN' not in v.stdout
   assert v.stdout==(terminal/'donor.stdout').read_bytes() and v.stderr==(terminal/'donor.stderr').read_bytes()
   assert source.read_bytes()==original
   q.update(status='INDEPENDENT_ORIGINAL_SIXTEEN_NATIVE_INPUT_REFUSALS_EIGHT_VALID_RESTORES_AND_UNCHANGED_TERMINAL_BASELINE_PASS_ZERO_MODEL_DAYS',original_observer_record_sha256=H(original_record),original_observer_failure_preserved=True,actual_verified_compiled_refusals=16,actual_verified_genuine_native_restores=8,original_and_new_terminal_pre_ready_outputs_identical=True,terminal_endpoint_counted_as_native_restore=False,new_terminal_baseline_executions=1,physical_model_days=0,original_qualified_controls_reexecuted=0)
  else:
   recovery=a.output/'recover-native/RESULT.json'
   if recovery.exists():
    native=json.loads(recovery.read_bytes());assert native['status']=='INDEPENDENT_ORIGINAL_SIXTEEN_NATIVE_INPUT_REFUSALS_EIGHT_VALID_RESTORES_AND_UNCHANGED_TERMINAL_BASELINE_PASS_ZERO_MODEL_DAYS'
    assert native['original_observer_record_sha256']==H((a.output/'native/RESULT.json').read_bytes())
   else:
    native=json.loads((a.output/'native/RESULT.json').read_bytes());assert native['status']=='SIXTEEN_REAL_COMPILED_FUTURE_INPUT_PARAMETER_REFUSALS_NINE_GENUINE_OLD_ORIGIN_INITIALIZATIONS_PASS_ZERO_MODEL_DAYS'
   source=a.profile/'trajectory/accepted-column-1-day-3.zip';original=source.read_bytes();origin=out/'origin';receipt=m.h.verify_checkpoint(source,3,old['binding'],origin);trajectory=out/'trajectory';trajectory.mkdir()
   result,seconds=m.bounded(selection['selected_cold_wall_cap_seconds'],lambda:m.h.run(m.h.executable(a.build,'day_donor'),m.h.executable(a.build,'day_kernel'),case,trajectory,7,checkpoint_day=3,origin=origin,origin_receipt=receipt,runtime=True,publish_day=7,checkpoint_binding=meta['binding'],model=project.model,project=project))
   q.update(continuation_result=result,continuation_seconds=seconds);save();assert result['first_refusal'] is None,result
   actual=m.rows(trajectory);m.check(actual);data=m.rows(a.profile/'trajectory');assert m.physical(actual)==m.physical(data[3:7])
   with zipfile.ZipFile(a.profile/'trajectory/accepted-column-1-day-7.zip') as x,zipfile.ZipFile(trajectory/'accepted-column-1-day-7.zip') as y:
    for name in ('result.end','macro.bin'):assert x.read(name)==y.read(name),name
    assert json.loads(y.read('checkpoint.json'))['binding']==meta['binding']
   q['exact_original_outputs']=compare_outputs(a.profile/'trajectory/original',trajectory/'original',output_metadata(project),3,7,project.start_date)
   assert source.read_bytes()==original
   q.update(status='EXPLICIT_ORIGINAL_ORIGIN_NEW_READONLY_IRRIGATION_GUARD_DAY3_TO7_EXACT_PHYSICAL_COMPLETE_NATIVE_AND_OUTPUT_PASS',new_continuation_days=4,exact_physical_and_complete_native=True,original_source_BUILD_and_origin_unchanged=True)
  assert H((a.old_build/'BUILD.json').read_bytes())==OLD_BUILD
  assert H((a.build/'BUILD.json').read_bytes())==observer['actual_BUILD_sha256']
  assert g('rev-parse','HEAD').decode().strip()==head and not g('status','--porcelain=v1','--untracked-files=all','--ignored')
 except (TimeoutError,subprocess.TimeoutExpired) as error:q.update(status='CENSORED_EXPLICIT_READONLY_IRRIGATION_NATIVE_BRIDGE_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 except Exception as error:q.update(status='FAILED_EXPLICIT_READONLY_IRRIGATION_NATIVE_BRIDGE_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(q['status'],flush=True)

if __name__=='__main__':main()
