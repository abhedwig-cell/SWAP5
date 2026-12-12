"""Probe actual AGE private-stock and concentration inconsistencies before READY."""
from pathlib import Path
import argparse,hashlib,json,struct,subprocess,sys,time,zipfile
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
from explicit_bottom9_runtime import m
H=lambda b:hashlib.sha256(b).hexdigest()


def main():
 p=argparse.ArgumentParser()
 for key in ['inputs','build','reference-work','profile','output']:p.add_argument('--'+key,type=Path,required=True)
 p.add_argument('--day',type=int,required=True);p.add_argument('--soil-table-policy',required=True);p.add_argument('--water-polish-policy');p.add_argument('--expect-refusal',action='store_true');a=p.parse_args()
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip();assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 project=m.e.load(a.inputs,original_output=True,soil_table_policy=a.soil_table_policy,water_polish_policy=a.water_polish_policy);assert project.age and not project.solute
 meta,inputs=m.validate_bundle(a.build,a.reference_work,project);buildraw=(a.build/'BUILD.json').read_bytes();prior=json.loads((a.profile/'RESULT.json').read_bytes());assert prior['actual_BUILD_sha256']==H(buildraw)
 source=a.profile/'trajectory'/f'accepted-column-1-day-{a.day}.zip';original=source.read_bytes()
 with zipfile.ZipFile(source) as z:files={name:z.read(name) for name in z.namelist()}
 macro=files['macro.bin'];n=project.nodes;positions=[];offset=0;marker=struct.pack('<2i',1,n)
 while (offset:=macro.find(marker,offset))>=0:
  if offset+160<=len(macro):
   header=struct.unpack_from('<20i',macro,offset)
   if macro[offset:offset+80]==macro[offset+80:offset+160] and 0<=header[2]<=5 and header[3]==6068+10*n+(3*n+3)*header[2]:positions.append((offset,header))
  offset+=1
 assert len(positions)==1;offset,header=positions[0];start=offset+160+16*header[3]
 old=struct.unpack_from('<d',macro,start)[0];assert old>=0
 changed=bytearray(macro);struct.pack_into('<d',changed,start,old+1.)
 concentration=bytearray(macro);old_age=struct.unpack_from('<d',macro,start+8*n)[0];struct.pack_into('<d',concentration,start+8*n,old_age+1.)
 end=macro
 a.output.mkdir();q=dict(status='RUNNING_ACTUAL_AGE_NATIVE_STOCK_AND_CONCENTRATION_PROBE',actual_observer=head,actual_original_model_producer=prior['actual_source'],actual_BUILD_sha256=H(buildraw),actual_original_checkpoint_sha256=H(original),single_AGE_bulk_original=old,single_AGE_bulk_changed=old+1.,original_result_end_unchanged=True,original_input_inventory=dict(project.input_inventory),controls=[],model_days=0,compiler_executions=0,canonical_admission=False)
 save=lambda:(a.output/'RESULT.json').write_bytes(json.dumps(q,indent=2).encode()+b'\n');save()
 for index,(role,value) in enumerate([('genuine-before',end),('finite-AGE-bulk-only',bytes(changed)),('finite-AGE-concentration-only',bytes(concentration)),('genuine-after',end)]):
  target=a.output/('control-'+str(index));target.mkdir();origin=target/'origin';verified=m.h.verify_checkpoint(source,a.day,meta['binding'],origin);(origin/'macro.bin').write_bytes(value)
  worker=target/'original';m.h.prepare_column(inputs,worker,m.h.ColumnStart('original',a.day,origin,verified),True,True,project)
  started=time.perf_counter();v=subprocess.run([str(m.h.executable(a.build,'day_donor')),'./swap.swp'],cwd=worker,input=b'0 0\n',capture_output=True,timeout=30)
  (target/'donor.stdout').write_bytes(v.stdout);(target/'donor.stderr').write_bytes(v.stderr);ready=b'HYBRID_READY' in v.stdout;assert b'HYBRID_DAY_RETURN' not in v.stdout
  item=dict(role=role,actual_result_end_sha256=H(files['result.end']),actual_macro_sha256=H(value),returncode=v.returncode,ready=ready,seconds=time.perf_counter()-started,stdout_sha256=H(v.stdout),stderr_sha256=H(v.stderr));q['controls'].append(item);save()
  if role.startswith('genuine'):assert ready and v.returncode in (0,100)
  elif a.expect_refusal:assert not ready and v.returncode!=0 and b'Unbalanced original age native stock' in v.stdout+v.stderr
 q.update(status='REAL_COMPILED_AGE_NATIVE_STOCK_AND_CONCENTRATION_REFUSALS_BEFORE_READY_PASS' if not any(row['ready'] for row in q['controls'] if not row['role'].startswith('genuine')) else 'REAL_COMPILED_AGE_NATIVE_INCONSISTENCY_REACHED_READY_GAP_NOT_QUALIFIED',required_refusal=a.expect_refusal,original_checkpoint_and_BUILD_unchanged=source.read_bytes()==original and (a.build/'BUILD.json').read_bytes()==buildraw);save();assert q['original_checkpoint_and_BUILD_unchanged']
 print(q['status'],flush=True)


if __name__=='__main__':main()
