"""Genuine native footer and public early refusals; no model day or Fortran rebuild."""
from pathlib import Path
import argparse,hashlib,io,json,math,struct,subprocess,sys,time,traceback,zipfile
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
from explicit_bottom9_runtime import m
from mean7_dispatch61 import validate_candidate,owner
from daily_coupling import CoupledDailyColumn
H=lambda b:hashlib.sha256(b).hexdigest()


def main():
 p=argparse.ArgumentParser()
 for key in ['inputs','reference-work','build','profile','output']:p.add_argument('--'+key,type=Path,required=True)
 p.add_argument('--bridge-profile',action='store_true');p.add_argument('--day',type=int,default=2);p.add_argument('--inherit-controls',type=Path)
 a=p.parse_args();a.output.mkdir();project=m.e.load(a.inputs,original_output=True);FOOTER=owner(project).FOOTER;TAG=owner(project).TAG;meta,inputs=m.validate_bundle(a.build,a.reference_work,project)
 build=(a.build/'BUILD.json').read_bytes();prior=json.loads((a.profile/'RESULT.json').read_bytes())
 if a.bridge_profile:
  assert a.day==4 and prior['status']=='EXPLICIT_OLD_ORIGIN_NEW_READONLY_GUARD_NATIVE_REFUSAL_AND_DAY2_TO4_EXACT_PASS_NOT_ADMITTED' and prior['actual_new_BUILD_sha256']==H(build)
  producer=prior['actual_observer']
 else:
  assert prior['status']=='NEW_CROP_BOUNDARY66_MEAN7_FOURDAY_DAILY_PREFIX_CONSTITUENT_FULL_NATIVE_COLD_AND_OUTPUT_PASS_ADDITIONAL_INTERFACE_SCIENCE_PENDING' and prior['actual_BUILD_sha256']==H(build)
  producer=prior['actual_source']
 source=a.profile/'trajectory'/f'accepted-column-1-day-{a.day}.zip';original=source.read_bytes()
 with zipfile.ZipFile(io.BytesIO(original)) as z:files={n:z.read(n) for n in z.namelist()}
 raw=files['macro.bin'];manifest=json.loads(files['checkpoint.json']);receipt=manifest['receipt'];validate_candidate(raw,receipt,project);at=len(raw)-FOOTER.size;assert raw[at:at+8]==TAG
 variants=[]
 def changed(name,edits):
  b=bytearray(raw)
  for pos,fmt,value in edits:struct.pack_into('<'+fmt,b,pos,value)
  variants.append((name,bytes(b)))
 changed('old-water-codec',[(0,'8s',b'S5IOW001')]);changed('foreign-input-tag',[(at,'8s',b'S5KAV062')])
 changed('foreign-nonexistent-water-codec',[(0,'8s',b'S5WMT061')]);changed('foreign-constituent61-codec',[(0,'8s',b'S5MCT061' if project.age else b'S5MAT061')])
 for index in range(6):
  value=struct.unpack_from('<i',raw,at+8+4*index)[0]+1
  changed('header-one-copy-'+str(index),[(at+8+4*index,'i',value)])
  changed('header-both-consistent-copies-'+str(index),[(at+8+4*index,'i',value),(at+32+4*index,'i',value)])
 for name,start,mirror in [('table-sha',56,120),('project-binding',184,248)]:
  other=ord('0') if raw[at+start]!=ord('0') else ord('1')
  changed(name+'-one-copy',[(at+start,'B',other)]);changed(name+'-both-consistent-copies',[(at+start,'B',other),(at+mirror,'B',other)])
 clock=struct.unpack_from('<d',raw,at+312)[0]
 changed('clock-one-copy',[(at+312,'d',clock-1.)]);changed('clock-both-consistent-copies',[(at+312,'d',clock-1.),(at+320,'d',clock-1.)])
 for name,value in [('nan',math.nan),('infinite',math.inf)]:changed('clock-both-'+name,[(at+312,'d',value),(at+320,'d',value)])
 changed('footer-size-small',[(at+328,'i',FOOTER.size-1)]);changed('footer-size-negative',[(at+328,'i',-1)])
 variants.extend([('truncated',raw[:-1]),('trailing',raw+b'X'),('absent-input-footer',raw[:-FOOTER.size])]);assert len(variants)==29
 q=dict(status='RUNNING_ACTUAL_MEAN7_COMPILED_FOOTER_AND_PUBLIC_REFUSALS',actual_observer=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),actual_model_producer=producer,actual_BUILD_sha256=H(build),actual_original_profile_result_sha256=H((a.profile/'RESULT.json').read_bytes()),actual_original_checkpoint_sha256=H(original),day=a.day,explicit_scientific_bridge_origin=a.bridge_profile,controls=[],Fortran_compiler_executions=0,support_C_compiler_commands=[],physical_model_days=0,original_BUILD_native_or_source_rebound=False,canonical_admission=False)
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');save()
 inherited={};oldroot=None
 if a.inherit_controls:
  old_body=a.inherit_controls.read_bytes();old=json.loads(old_body);oldroot=a.inherit_controls.parent
  assert old['actual_model_producer']==producer and old['actual_BUILD_sha256']==H(build) and old['actual_original_checkpoint_sha256']==H(original)
  assert not subprocess.check_output(['git','diff','--name-only',old['actual_observer'],q['actual_observer'],'--','app','src','tools','reference'],cwd=R)
  inherited={v['role']:v for v in old['controls']};q['inherited_original_result']=str(a.inherit_controls);q['inherited_original_result_sha256']=H(old_body)
 q['new_native_initializations']=0;q['inherited_native_initializations']=0
 try:
  for role,value in [('genuine-before',raw),*variants,('genuine-after',raw)]:
   if role in inherited:
    item=dict(inherited[role]);previous=oldroot/role;assert item['native_sha256']==H(value) and (previous/'origin/macro.bin').read_bytes()==value
    out=(previous/'donor.stdout').read_bytes();err=(previous/'donor.stderr').read_bytes();genuine=role.startswith('genuine');assert (b'HYBRID_READY' in out)==genuine and b'HYBRID_DAY_RETURN' not in out
    if genuine:assert item['returncode']==100
    else:
     assert item['returncode']!=0 and item['python_structural_refusal'] and item['public_constructor_refusal'] and item['public_model_process_attempts']==[]
     with zipfile.ZipFile(previous/'coherent-manifest-forgery.zip') as z:forged_native=z.read('macro.bin');forged_manifest=json.loads(z.read('checkpoint.json'))
     assert forged_native==value and forged_manifest['files']['macro.bin']==H(value) and forged_manifest['binding']==manifest['binding'] and forged_manifest['receipt']==receipt
    item.update(inherited_original_control_without_replay=True,original_role_root=str(previous),original_actual_observer=old['actual_observer']);q['controls'].append(item);q['inherited_native_initializations']+=1;save();continue

   target=a.output/role;target.mkdir();origin=target/'origin';verified=m.h.verify_checkpoint(source,a.day,meta['binding'],origin);(origin/'macro.bin').write_bytes(value)
   worker=target/'original';m.h.prepare_column(inputs,worker,m.h.ColumnStart('original',a.day,origin,verified),True,True,project)
   q['new_native_initializations']+=1;started=time.perf_counter();v=subprocess.run([str(m.h.executable(a.build,'day_donor')),'./swap.swp'],cwd=worker,input=b'0 0\n',capture_output=True,timeout=20);(target/'donor.stdout').write_bytes(v.stdout);(target/'donor.stderr').write_bytes(v.stderr)
   genuine=role.startswith('genuine');ready=b'HYBRID_READY' in v.stdout;assert ready==genuine and b'HYBRID_DAY_RETURN' not in v.stdout,(role,v.stdout[-800:],v.stderr[-800:])
   if genuine:assert v.returncode==100 and b'Swap normal completion!' in v.stdout
   else:assert v.returncode!=0
   try:validate_candidate(value,receipt,project)
   except ValueError as error:refusal=str(error)
   else:refusal=None
   assert (refusal is None)==genuine
   item=dict(role=role,native_sha256=H(value),ready=ready,returncode=v.returncode,python_structural_refusal=refusal,native_initialization_seconds=time.perf_counter()-started)
   if not genuine:
    parts=dict(files);bad=json.loads(files['checkpoint.json']);bad['files']['macro.bin']=H(value);parts['macro.bin']=value;parts['checkpoint.json']=(json.dumps(bad,indent=2)+'\n').encode();forged=target/'coherent-manifest-forgery.zip'
    with zipfile.ZipFile(forged,'x',zipfile.ZIP_DEFLATED) as z:
     for name,b in parts.items():z.writestr(name,b)
    old=subprocess.Popen;attempts=[]
    def guarded(command,*args,**kwargs):
     stem=Path(str(command[0])).stem.lower()
     if stem in ('day_donor','day_kernel'):
      attempts.append(list(map(str,command)));raise AssertionError('Model launch before mean7 structural refusal')
     if stem=='gfortran':q['Fortran_compiler_executions']+=1;raise AssertionError('Physical rebuild forbidden in native footer controls')
     if stem in ('gcc','clang','cc'):q['support_C_compiler_commands'].append(list(map(str,command)))
     return old(command,*args,**kwargs)
    subprocess.Popen=guarded
    try:CoupledDailyColumn(a.build,a.reference_work,target/'public',project,'mean7-crop-boundary66',origin=forged,day=a.day,adopt_native=True)
    except ValueError as error:item.update(public_constructor_refusal=str(error),forged_zip_sha256=H(forged.read_bytes()))
    else:raise AssertionError('Mean7 footer forgery accepted by public constructor')
    finally:subprocess.Popen=old
    assert not attempts;item['public_model_process_attempts']=attempts
   q['controls'].append(item);save();print('ACTUAL_MEAN7_NATIVE_CONTROL',role,flush=True)
  assert source.read_bytes()==original and (a.build/'BUILD.json').read_bytes()==build and q['Fortran_compiler_executions']==0
  q.update(status='TWENTY_NINE_COMPILED_CROP_BOUNDARY66_FOOTER_KIND_REFUSALS_PUBLIC_EARLY_REFUSALS_AND_TWO_GENUINE_INITIALIZATIONS_PASS',compiled_refusals=29,public_early_refusals=29,genuine_compiled_controls=2,native_initializations=31)
 except Exception as error:q.update(status='FAILED_ACTUAL_MEAN7_NATIVE_CONTROLS_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(q['status'],flush=True)


if __name__=='__main__':main()
