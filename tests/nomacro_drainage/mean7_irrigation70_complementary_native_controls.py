"""Same-build native fixed-input controls, zero physical model days."""
from pathlib import Path
from datetime import date
import argparse,hashlib,json,math,re,struct,subprocess,sys,time,traceback,zipfile
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
from explicit_bottom9_runtime import m
H=lambda b:hashlib.sha256(b).hexdigest()
def positions(raw,source,dates,irtype):
 first=source.index('   subroutine hybrid_irrigation_checkpoint(');last=source.index('   end subroutine',first);body=source[first:last];wire=body[body.index('read(unit,iostat=ios)'):body.index('if(ios/=0)')];fields=re.findall(r'hybrid_irrigation_snapshot%(\w+)',wire)
 assert fields[21:26]==['irconc','irdate','irrate','irdepth','ir_z']
 needle=struct.pack('<2d',*[float((date.fromisoformat(s)-date(1900,1,1)).days+1) for s in dates]);assert raw.count(needle)==1
 dates_at=raw.index(needle);ages=dates_at-8*36600;current=ages-496;types=current-20-4*36600
 assert struct.unpack_from('<2i',raw,types)==(irtype,irtype) and struct.unpack_from('<2d',raw,dates_at+8*36600)==(0.1*24*12,0.1*24*6)
 result=dict(IRDATE=dates_at,IRRATE=dates_at+8*36600,IRDEPTH=dates_at+16*36600,IRCONC=ages,IRTYPE=types,IR_Z=dates_at+24*36600,cursor=current-12)
 if irtype==2:assert struct.unpack_from('<2d',raw,result['IR_Z'])==(-20.,-40.)
 return result,fields
def main():
 p=argparse.ArgumentParser()
 for name in ('inputs','build','reference-work','profile','output','selection'):p.add_argument('--'+name,required=True,type=Path)
 a=p.parse_args();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip();assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 sr=a.selection.read_bytes();s=json.loads(sr);pr=(a.profile/'RESULT.json').read_bytes();prior=json.loads(pr);br=(a.build/'BUILD.json').read_bytes()
 assert H(pr)==s['actual_profile_sha256'] and H(br)==prior['actual_BUILD_sha256']==s['actual_BUILD_sha256'] and a.inputs.name==s['selected_case']
 assert not subprocess.check_output(['git','diff','--name-only',prior['actual_source'],head,'--','app','src','tools','reference'],cwd=R)
 project=m.e.load(a.inputs,original_output=True,water_polish_policy=s['water_polish_policy']);meta,case=m.validate_bundle(a.build,a.reference_work,project)
 a.output.mkdir();q=dict(status='RUNNING_SAME_BUILD_FIXED_IRRIGATION_NATIVE_CONTROLS',actual_observer=head,actual_compiled_source=prior['actual_source'],actual_BUILD_sha256=H(br),actual_profile_sha256=H(pr),selection_sha256=H(sr),compiler_executions=0,physical_model_days=0,controls=[],canonical_admission=False)
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');save()
 try:
  day=s['native_attack_day'];source=a.profile/'trajectory'/f'accepted-column-1-day-{day}.zip';original=source.read_bytes()
  with zipfile.ZipFile(source) as z:raw=z.read('macro.bin')
  at,fields=positions(raw,(a.build/'irrigation.f90').read_text(encoding='cp1252'),s['original_event_dates'],s['irtype']);attacks=[]
  def changed(label,pos,fmt,value):
   b=bytearray(raw);struct.pack_into('<'+fmt,b,pos,value);attacks.append((label,bytes(b)))
  for name in ('IRDATE','IRRATE','IRDEPTH','IRCONC'):
   pos=at[name]+8;changed('second-'+name+'-one-ULP',pos,'d',math.nextafter(struct.unpack_from('<d',raw,pos)[0],math.inf))
  changed('second-IRTYPE-valid-but-foreign',at['IRTYPE']+4,'i',(s['irtype']+1)%3)
  if s['irtype']==2:changed('original-IR_Z-one-ULP',at['IR_Z'],'d',math.nextafter(struct.unpack_from('<d',raw,at['IR_Z'])[0],math.inf))
  changed('negative-cursor',at['cursor'],'i',-1);changed('far-future-cursor',at['cursor'],'i',36601)
  for name in ('IRDATE','IRRATE','IRDEPTH','IRCONC'):
   for label,value in [('NaN',math.nan),('infinity',math.inf)]:changed(name+'-'+label,at[name]+8,'d',value)
  assert len(attacks)==s['native_negative_count']
  cases=[('genuine-before',day,raw),*[(n,day,v) for n,v in attacks],('genuine-after',day,raw)]
  for d in s['native_genuine_days']:
   with zipfile.ZipFile(a.profile/'trajectory'/f'accepted-column-1-day-{d}.zip') as z:cases.append(('genuine-checkpoint-day-'+str(d),d,z.read('macro.bin')))
  q['actual_private_wire_fields']=fields;save()
  for role,d,native in cases:
   origin_zip=a.profile/'trajectory'/f'accepted-column-1-day-{d}.zip';target=a.output/role;target.mkdir();origin=target/'origin';receipt=m.h.verify_checkpoint(origin_zip,d,meta['binding'],origin);(origin/'macro.bin').write_bytes(native)
   worker=target/'original';m.h.prepare_column(case,worker,m.h.ColumnStart('original',d,origin,receipt),True,True,project)
   tick=time.perf_counter();v=subprocess.run([str(m.h.executable(a.build,'day_donor')),'./swap.swp'],cwd=worker,input=b'0 0\n',capture_output=True,timeout=30)
   (target/'donor.stdout').write_bytes(v.stdout);(target/'donor.stderr').write_bytes(v.stderr);ready=b'HYBRID_READY' in v.stdout
   q['controls'].append(dict(role=role,original_native_day=d,actual_native_sha256=H(native),ready=ready,returncode=v.returncode,seconds=time.perf_counter()-tick,stdout_sha256=H(v.stdout),stderr_sha256=H(v.stderr)));save();assert b'HYBRID_DAY_RETURN' not in v.stdout
   if role.startswith('genuine'):assert ready and v.returncode==100 and b'Swap normal completion!' in v.stdout
   else:assert not ready and v.returncode!=0 and b'Foreign fixed irrigation70 native' in v.stdout+v.stderr
  assert source.read_bytes()==original and (a.build/'BUILD.json').read_bytes()==br and subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()==head
  q.update(status='SAME_BUILD_FIXED_IRRIGATION_NATIVE_INPUT_REFUSALS_AND_GENUINE_RESTORES_PASS_ZERO_MODEL_DAYS',actual_negative_count=len(attacks),actual_genuine_count=len(cases)-len(attacks),original_sources_BUILD_and_native_unchanged=True)
 except Exception as error:q.update(status='FAILED_SAME_BUILD_FIXED_IRRIGATION_NATIVE_CONTROLS_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(q['status'],flush=True)
if __name__=='__main__':main()
