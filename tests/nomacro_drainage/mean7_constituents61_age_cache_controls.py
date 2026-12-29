"""Actual numerical-cache persistence refusals with coherent public ZIP forgeries."""
from pathlib import Path
import argparse,hashlib,io,json,math,struct,subprocess,sys,time,traceback,zipfile
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
from explicit_bottom9_runtime import m
from mean7_constituents61_native import validate_candidate,FOOTER,TAG
from daily_coupling import CoupledDailyColumn
H=lambda b:hashlib.sha256(b).hexdigest()


def main():
 p=argparse.ArgumentParser()
 for key in ['inputs','reference-work','build','profile','output']:p.add_argument('--'+key,type=Path,required=True)
 p.add_argument('--bridge-profile',action='store_true');p.add_argument('--day',type=int,default=2)
 a=p.parse_args();a.output.mkdir();project=m.e.load(a.inputs,original_output=True);assert project.age and not a.bridge_profile
 meta,inputs=m.validate_bundle(a.build,a.reference_work,project)
 build=(a.build/'BUILD.json').read_bytes();prior=json.loads((a.profile/'RESULT.json').read_bytes())
 if a.bridge_profile:
  assert a.day==4 and prior['status']=='EXPLICIT_OLD_ORIGIN_NEW_READONLY_GUARD_NATIVE_REFUSAL_AND_DAY2_TO4_EXACT_PASS_NOT_ADMITTED' and prior['actual_new_BUILD_sha256']==H(build)
  producer=prior['actual_observer']
 else:
  assert prior['status']=='BOUNDED_MEAN7_CONSTITUENT61_FOURDAY_WATER_CONSTITUENT_EXACT_FULL_NATIVE_COLD_AND_OUTPUT_PASS_NOT_ADMITTED' and prior['actual_BUILD_sha256']==H(build)
  producer=prior['actual_source']
 source=a.profile/'trajectory'/f'accepted-column-1-day-{a.day}.zip';original=source.read_bytes()
 with zipfile.ZipFile(io.BytesIO(original)) as z:files={n:z.read(n) for n in z.namelist()}
 raw=files['macro.bin'];manifest=json.loads(files['checkpoint.json']);receipt=manifest['receipt'];validate_candidate(raw,receipt,project)
 n=project.nodes;size=40+16*(n+24);at=len(raw)-FOOTER.size-size;assert raw[at:at+8]==b'S5ARC061'
 first=at+40;mirror=first+8*(n+24);values=struct.unpack_from('<'+str(n+24)+'d',raw,first);assert sum(v!=0 for v in values)>0
 variants=[]
 def changed(name,edits):
  b=bytearray(raw)
  for pos,fmt,value in edits:struct.pack_into('<'+fmt,b,pos,value)
  variants.append((name,bytes(b)))
 changed('foreign-cache-tag',[(at,'8s',b'S5ARC062')])
 for index in range(4):
  value=struct.unpack_from('<i',raw,at+8+4*index)[0]+1
  changed('cache-header-one-copy-'+str(index),[(at+8+4*index,'i',value)])
  changed('cache-header-both-consistent-copies-'+str(index),[(at+8+4*index,'i',value),(at+24+4*index,'i',value)])
 for name,index in [('node-carry',0),('cumulative-carry',n),('effluent-carry',n+8)]:
  changed(name+'-one-copy',[(first+8*index,'d',1e-8)])
  for label,value in [('large-finite',1e10),('nan',math.nan),('infinite',math.inf)]:
   changed(name+'-both-'+label,[(first+8*index,'d',value),(mirror+8*index,'d',value)])
 old=raw[mirror+8*(n+23)];changed('shadow-only-last-word-bit',[(mirror+8*(n+23),'B',old^1)])
 variants.extend([('absent-numerical-cache',raw[:at]+raw[-FOOTER.size:]),('truncated-cache-shadow',raw[:mirror+8*(n+23)]+raw[-FOOTER.size:]),('extra-byte-before-immutable-footer',raw[:-FOOTER.size]+b'X'+raw[-FOOTER.size:])]);assert len(variants)==25
 q=dict(status='RUNNING_ACTUAL_AGE61_NUMERICAL_CACHE_COMPILED_AND_PUBLIC_REFUSALS',actual_observer=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),actual_model_producer=producer,actual_BUILD_sha256=H(build),actual_original_profile_result_sha256=H((a.profile/'RESULT.json').read_bytes()),actual_original_checkpoint_sha256=H(original),day=a.day,explicit_scientific_bridge_origin=a.bridge_profile,controls=[],Fortran_compiler_executions=0,support_C_compiler_commands=[],physical_model_days=0,original_BUILD_native_or_source_rebound=False,canonical_admission=False)
 q.update(actual_cache_tag='S5ARC061',actual_cache_bytes=size,actual_cache_values=list(values),actual_nonzero_cache_values=sum(v!=0 for v in values),cache_not_a_second_physical_inventory=True)
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');save()
 try:
  for role,value in [('genuine-before',raw),*variants,('genuine-after',raw)]:
   target=a.output/role;target.mkdir();origin=target/'origin';verified=m.h.verify_checkpoint(source,a.day,meta['binding'],origin);(origin/'macro.bin').write_bytes(value)
   worker=target/'original';m.h.prepare_column(inputs,worker,m.h.ColumnStart('original',a.day,origin,verified),True,True,project)
   started=time.perf_counter();v=subprocess.run([str(m.h.executable(a.build,'day_donor')),'./swap.swp'],cwd=worker,input=b'0 0\n',capture_output=True,timeout=20);(target/'donor.stdout').write_bytes(v.stdout);(target/'donor.stderr').write_bytes(v.stderr)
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
    try:CoupledDailyColumn(a.build,a.reference_work,target/'public',project,'mean7-constituents61',origin=forged,day=a.day,adopt_native=True)
    except ValueError as error:item.update(public_constructor_refusal=str(error),forged_zip_sha256=H(forged.read_bytes()))
    else:raise AssertionError('Mean7 footer forgery accepted by public constructor')
    finally:subprocess.Popen=old
    assert not attempts;item['public_model_process_attempts']=attempts
   q['controls'].append(item);save();print('ACTUAL_MEAN7_NATIVE_CONTROL',role,flush=True)
  assert source.read_bytes()==original and (a.build/'BUILD.json').read_bytes()==build and q['Fortran_compiler_executions']==0
  q.update(status='TWENTY_FIVE_COMPILED_AGE61_NUMERIC_CACHE_REFUSALS_PUBLIC_EARLY_REFUSALS_AND_TWO_GENUINE_INITIALIZATIONS_PASS',compiled_refusals=25,public_early_refusals=25,genuine_compiled_controls=2,native_initializations=27)
 except Exception as error:q.update(status='FAILED_ACTUAL_MEAN7_NATIVE_CONTROLS_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(q['status'],flush=True)


if __name__=='__main__':main()
