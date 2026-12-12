"""Actual current API: coherent carrier with inconsistent AGE or CDE stock, no day advance."""
from pathlib import Path
import argparse,hashlib,json,struct,subprocess,sys,traceback,zipfile
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
from explicit_bottom9_runtime import m
from daily_coupling import CoupledDailyColumn
H=lambda b:hashlib.sha256(b).hexdigest()
p=argparse.ArgumentParser()
for key in ['inputs','build','reference-work','profile','output']:p.add_argument('--'+key,type=Path,required=True)
p.add_argument('--soil-table-policy',required=True);p.add_argument('--water-polish-policy');p.add_argument('--day',type=int,default=115);a=p.parse_args();a.output.mkdir()
project=m.e.load(a.inputs,original_output=True,soil_table_policy=a.soil_table_policy,water_polish_policy=a.water_polish_policy);meta,_=m.validate_bundle(a.build,a.reference_work,project);checkpoint=a.profile/'trajectory'/f'accepted-column-1-day-{a.day}.zip';original=checkpoint.read_bytes();buildraw=(a.build/'BUILD.json').read_bytes()
with zipfile.ZipFile(checkpoint) as z:files={n:z.read(n) for n in z.namelist()}
if project.age:
 raw=files['macro.bin'];n=project.nodes;positions=[];at=0;marker=struct.pack('<2i',1,n)
 while (at:=raw.find(marker,at))>=0:
  if at+160<=len(raw):
   header=struct.unpack_from('<20i',raw,at)
   if raw[at:at+80]==raw[at+80:at+160] and 0<=header[2]<=5 and header[3]==6068+10*n+(3*n+3)*header[2]:positions.append((at,header))
  at+=1
 assert len(positions)==1;at,header=positions[0];pos=at+160+16*header[3];old=struct.unpack_from('<d',raw,pos)[0];changed=bytearray(raw);new=old+1.;struct.pack_into('<d',changed,pos,new);files['macro.bin']=bytes(changed);member='macro.bin';expected=b'Unbalanced original age native stock';kind='AGE_bulk_inconsistent_with_saved_total_and_concentration'
else:
 end=files['result.end'];records=[];at=0
 while at<len(end):
  size=struct.unpack_from('<i',end,at)[0];assert struct.unpack_from('<i',end,at+4+size)[0]==size;records.append((at+4,end[at+4:at+4+size]));at+=size+8
 ci=12 if struct.unpack('<i',records[10][1])[0] else 11;assert struct.unpack('<i',records[ci][1])[0]==1;pos=records[ci+1][0];old=struct.unpack_from('<d',end,pos)[0];assert old>0;new=old*1.01;changed=bytearray(end);struct.pack_into('<d',changed,pos,new);files['result.end']=bytes(changed);member='result.end';expected=b'Foreign coefficient56 CDE constitutive state';kind='CML_inconsistent_with_original_CMSY'
manifest=json.loads(files['checkpoint.json']);manifest['files'][member]=H(files[member]);files['checkpoint.json']=json.dumps(manifest,indent=2).encode()+b'\n'
forged=a.output/'coherent-carrier.zip'
with zipfile.ZipFile(forged,'x',zipfile.ZIP_DEFLATED) as z:
 for name,raw in files.items():z.writestr(name,raw)
q=dict(status='RUNNING_PUBLIC_PROCESS57_COHERENT_CARRIER_NATIVE_REFUSAL',actual_observer=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip(),actual_method_sha256=H(Path(__file__).read_bytes()),actual_BUILD_sha256=H(buildraw),original_native_sha256=H(original),coherent_carrier_sha256=H(forged.read_bytes()),physical_inconsistency=kind,original_value=old,changed_value=new,changed_member=member,commands=[],canonical_admission=False)
save=lambda:(a.output/'RESULT.json').write_bytes(json.dumps(q,indent=2).encode()+b'\n');save();old_popen=subprocess.Popen

def recorded(command,*args,**kwargs):
 words=list(map(str,command));base=Path(words[0]).stem.lower();q['commands'].append(dict(command=words,role='SUPPORT_C_COMPILER' if base=='gcc' else 'PHYSICAL_FORTRAN_COMPILER' if base=='gfortran' else 'NATIVE_START' if base in ['day_donor','day_kernel'] else 'CONTROL_OR_METADATA'));save();return old_popen(command,*args,**kwargs)
subprocess.Popen=recorded
try:
 c=CoupledDailyColumn(a.build,a.reference_work,a.output/'public',project,'process57-coherent-negative',origin=forged,day=a.day,adopt_native=True)
 assert c.day==a.day and c.revision==0
 try:c.prepare()
 except RuntimeError as error:q['actual_public_refusal']=str(error)
 else:raise AssertionError('Inconsistent actual native CML/CMSY publicly prepared')
 assert c.day==a.day and c.revision==0 and not list((a.output/'public').rglob(f'accepted-column-1-day-{a.day+1}.zip')) and not list((a.output/'public').rglob('*.pending'))
 logs={p.relative_to(a.output).as_posix():p.read_bytes() for p in (a.output/'public').rglob('*') if p.is_file() and p.suffix in ('.stdout','.stderr')};assert logs
 assert any(expected in raw for raw in logs.values()) and all(b'HYBRID_DAY_RETURN' not in raw and b'HYBRID_READY' not in raw for raw in logs.values())
 assert checkpoint.read_bytes()==original and (a.build/'BUILD.json').read_bytes()==buildraw
 q.update(status='PUBLIC_COHERENT_PROCESS57_NATIVE_REFUSAL_BEFORE_READY_NO_DAY_OR_PUBLICATION_PASS',actual_logs={name:dict(bytes=len(raw),sha256=H(raw)) for name,raw in logs.items()},support_C_compiler_executions=sum(v['role']=='SUPPORT_C_COMPILER' for v in q['commands']),physical_Fortran_compiler_executions=sum(v['role']=='PHYSICAL_FORTRAN_COMPILER' for v in q['commands']),model_days=0,source_or_BUILD_rebound=False,original_checkpoint_unchanged=True,public_day_unchanged=True,public_revision_unchanged=True,published_native_candidates=0)
except Exception as error:q.update(status='FAILED_PUBLIC_COHERENT_PROCESS57_CARRIER_CONTROL_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
finally:subprocess.Popen=old_popen;save()
print(q['status'],q.get('support_C_compiler_executions'),flush=True)
