"""Explicit scientific adoption of an unchanged old native origin, never rebinding it."""
from pathlib import Path
import argparse,copy,hashlib,json,struct,subprocess,sys,time,traceback,zipfile
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
from explicit_bottom9_runtime import m
from mean7_constituents61_chemical_state import parent
H=lambda b:hashlib.sha256(b).hexdigest()
OLD_SOURCE='0bc5da3a9218468fd4c43afba7de691e0b7966be'
OLD_BUILD='5ae70129f59e6f2886a5ac2805bdbaa4f91a13d7ab74c3c997dc0e3572fb704b'


def compatibility(old,new):
 a=json.loads((old/'BUILD.json').read_bytes());b=json.loads((new/'BUILD.json').read_bytes())
 assert H((old/'BUILD.json').read_bytes())==OLD_BUILD
 assert a['project']==b['project'] and a['inputs']==b['inputs']
 assert set(a['identity']['donor_generated'])==set(b['identity']['donor_generated'])
 generated=[]
 for name,digest in a['identity']['donor_generated'].items():
  x=(old/name).read_bytes();y=(new/name).read_bytes()
  assert H(x)==digest and H(y)==b['identity']['donor_generated'][name]
  if name=='solute.f90':assert parent(y.decode('cp1252'))==x.decode('cp1252').replace('\r\n','\n')
  else:assert x==y,name
  generated.append(dict(path=name,old_sha256=H(x),new_sha256=H(y),exact_original_inverse=name=='solute.f90'))
 # This is an explicit compatibility proof, not either BUILD's validation identity.
 left=copy.deepcopy(a);right=copy.deepcopy(b)
 for value in (left,right):
  value.pop('executable_sha256')
  for identity in (value['identity'],value['binding']['build']):
   identity['donor_generated'].pop('solute.f90')
   identity['restart_publisher'].pop('library_sha256')
   special=identity['mean7_constituents61']
   for key in ('source_sha256','dispatcher_sha256'):special.pop(key)
   special.pop('chemical_stock_witness',None)
 assert left==right,'Unexpected native-adoption dependency change'
 for bundle,meta in ((old,a),(new,b)):
  for role,key in [('day_donor','donor'),('day_kernel','kernel')]:
   assert H(m.h.executable(bundle,role).read_bytes())==meta['executable_sha256'][key]
  m.h.validate_restart_publisher(bundle,meta['identity']['restart_publisher'])
 return a,dict(generated_sources=generated,unchanged_project_inputs_policies_provider_and_compiler=True,
              separately_hashed_original_and_new_executables=True,
              publisher_source_and_compiler_exact=True,
              old_publisher=a['identity']['restart_publisher'],new_publisher=b['identity']['restart_publisher'])


def changed_cml(end,project):
 records=[];at=0
 while at<len(end):
  size=struct.unpack_from('<i',end,at)[0]
  assert size>=0 and struct.unpack_from('<i',end,at+4+size)[0]==size
  records.append((at+4,end[at+4:at+4+size]));at+=size+8
 assert at==len(end)
 integer=lambda i:struct.unpack('<i',records[i][1])[0]
 assert [integer(i) for i in range(3)]==[1,0,project.nodes]
 assert len(records[3][1])==8*project.nodes and len(records[4][1])==8
 selectors=m.e.switches((Path(project.input_directory)/'swap.swp').read_text(encoding='cp1252'))
 at=5;assert integer(at)==selectors['SWSNOW']==0;at+=1
 evaporation=integer(at);assert evaporation==selectors['SWREDU'] and evaporation in (0,1,2)
 at+=1+(1 if evaporation==1 else 2 if evaporation==2 else 0)
 for key in ('SWHYST','SWHEA'):
  assert integer(at)==selectors[key]==0;at+=1
 assert integer(at)==selectors['SWSOLU']==1 and len(records[at+1][1])==8*project.nodes
 start=records[at+1][0];old=struct.unpack_from('<d',end,start)[0];assert old>0
 changed=bytearray(end);struct.pack_into('<d',changed,start,old*1.01)
 return bytes(changed),dict(record=at+1,original=old,changed=old*1.01)


def main():
 p=argparse.ArgumentParser()
 for key in ('inputs','old-build','build','reference-work','profile','output'):p.add_argument('--'+key,type=Path,required=True)
 a=p.parse_args();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 a.output.mkdir();q=dict(status='RUNNING_EXPLICIT_NATIVE_SCIENTIFIC_ADOPTION_NOT_ADMITTED',actual_observer=head,
  actual_original_model_source=OLD_SOURCE,actual_original_BUILD_sha256=OLD_BUILD,
  actual_new_BUILD_sha256=H((a.build/'BUILD.json').read_bytes()),original_source_BUILD_or_manifest_rebound=False,
  old_prefix_days_reexecuted=0,compiler_executions=0,controls=[],canonical_admission=False)
 save=lambda:(a.output/'RESULT.json').write_bytes(json.dumps(q,indent=2).encode()+b'\n');save()
 source=a.profile/'trajectory/accepted-column-1-day-2.zip';original=source.read_bytes()
 try:
  project=m.e.load(a.inputs,original_output=True,soil_table_policy='original-tspack-v1');assert project.solute
  meta,case=m.validate_bundle(a.build,a.reference_work,project)
  old,proof=compatibility(a.old_build,a.build);q['compatibility']=proof
  prior=json.loads((a.profile/'RESULT.json').read_bytes())
  assert prior['actual_source']==OLD_SOURCE and prior['actual_BUILD_sha256']==OLD_BUILD
  q['original_profile_sha256']=H((a.profile/'RESULT.json').read_bytes());q['original_day2_sha256']=H(original);save()
  with zipfile.ZipFile(source) as z:end=z.read('result.end');macro=z.read('macro.bin')
  changed,q['CML_change']=changed_cml(end,project)
  for i,(role,value) in enumerate([('genuine-before',end),('finite-CML-only-inconsistent-CMSY',changed),('genuine-after',end)]):
   target=a.output/('control-'+str(i));target.mkdir();origin=target/'origin'
   receipt=m.h.verify_checkpoint(source,2,old['binding'],origin)
   (origin/'result.end').write_bytes(value)
   worker=target/'original';m.h.prepare_column(case,worker,m.h.ColumnStart('original',2,origin,receipt),True,True,project)
   started=time.perf_counter();v=subprocess.run([str(m.h.executable(a.build,'day_donor')),'./swap.swp'],cwd=worker,input=b'0 0\n',capture_output=True,timeout=30)
   (target/'donor.stdout').write_bytes(v.stdout);(target/'donor.stderr').write_bytes(v.stderr)
   ready=b'HYBRID_READY' in v.stdout
   q['controls'].append(dict(role=role,ready=ready,returncode=v.returncode,seconds=time.perf_counter()-started,
    result_end_sha256=H(value),unchanged_macro_sha256=H(macro),stdout_sha256=H(v.stdout),stderr_sha256=H(v.stderr)));save()
   assert b'HYBRID_DAY_RETURN' not in v.stdout
   if role.startswith('genuine'):assert ready and v.returncode in (0,100)
   else:assert not ready and v.returncode!=0 and b'Foreign mean7 constituent61 CDE constitutive state' in v.stdout+v.stderr
  origin=a.output/'cold-origin';receipt=m.h.verify_checkpoint(source,2,old['binding'],origin)
  out=a.output/'trajectory';out.mkdir()
  result,seconds=m.bounded(90,lambda:m.h.run(m.h.executable(a.build,'day_donor'),m.h.executable(a.build,'day_kernel'),case,out,4,
   checkpoint_day=2,origin=origin,origin_receipt=receipt,runtime=True,publish_day=4,checkpoint_binding=meta['binding'],model=project.model,project=project))
  q['continuation_result']=result;q['continuation_seconds']=seconds;save();assert result['first_refusal'] is None,result
  actual=m.rows(out);m.check(actual)
  data=m.rows(a.profile/'trajectory');assert m.physical(actual)==m.physical(data[2:4])
  with zipfile.ZipFile(a.profile/'trajectory/accepted-column-1-day-4.zip') as x,zipfile.ZipFile(out/'accepted-column-1-day-4.zip') as y:
   for name in ('result.end','macro.bin'):assert x.read(name)==y.read(name),name
   assert json.loads(y.read('checkpoint.json'))['binding']==meta['binding']
  from original_output_files import compare
  from groundwater_water_output import metadata
  q['exact_original_outputs']=compare(a.profile/'trajectory/original',out/'original',metadata(project),2,4,project.start_date)
  assert source.read_bytes()==original and H((a.old_build/'BUILD.json').read_bytes())==OLD_BUILD
  q.update(status='EXPLICIT_OLD_ORIGIN_NEW_READONLY_GUARD_NATIVE_REFUSAL_AND_DAY2_TO4_EXACT_PASS_NOT_ADMITTED',new_continuation_days=2,
   exact_physical_and_complete_native=True,original_origin_and_BUILD_unchanged=True)
 except Exception as error:q.update(status='FAILED_EXPLICIT_NATIVE_STOCK_BRIDGE_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(q['status'],flush=True)


if __name__=='__main__':main()
