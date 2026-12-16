"""Probe a single finite CML/CMSY inconsistency before any dynamic model day."""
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
 project=m.e.load(a.inputs,original_output=True,soil_table_policy=a.soil_table_policy,water_polish_policy=a.water_polish_policy);assert project.solute
 meta,inputs=m.validate_bundle(a.build,a.reference_work,project);buildraw=(a.build/'BUILD.json').read_bytes();prior=json.loads((a.profile/'RESULT.json').read_bytes());assert prior['actual_BUILD_sha256']==H(buildraw)
 source=a.profile/'trajectory'/f'accepted-column-1-day-{a.day}.zip';original=source.read_bytes()
 with zipfile.ZipFile(source) as z:files={name:z.read(name) for name in z.namelist()}
 end=files['result.end'];records=[];at=0
 while at<len(end):
  size=struct.unpack_from('<i',end,at)[0];assert struct.unpack_from('<i',end,at+4+size)[0]==size;records.append((at+4,end[at+4:at+4+size]));at+=size+8
 assert at==len(end)
 from experimental_project import switches
 selectors=switches((a.inputs/'swap.swp').read_text(encoding='cp1252'))
 integer=lambda i:struct.unpack('<i',records[i][1])[0]
 assert integer(0)==1 and integer(1)==0 and integer(2)==project.nodes
 assert len(records[3][1])==8*project.nodes and len(records[4][1])==8
 at=5;assert integer(at)==selectors['SWSNOW']==0;at+=1
 evaporation=integer(at);assert evaporation==selectors['SWREDU'] and evaporation in (0,1,2);at+=1+(1 if evaporation==1 else 2 if evaporation==2 else 0)
 assert integer(at)==selectors['SWHYST']==0;at+=1
 assert integer(at)==selectors['SWHEA']==0;at+=1
 ci=at;assert integer(ci)==selectors['SWSOLU']==1 and len(records[ci+1][1])==8*project.nodes
 writer=(a.build/'swapoutput.f90').read_bytes();assert H(writer)==meta['identity']['donor_generated']['swapoutput.f90']
 start=records[ci+1][0];old=struct.unpack_from('<d',end,start)[0];assert old>0
 changed=bytearray(end);struct.pack_into('<d',changed,start,old*1.01)
 a.output.mkdir();q=dict(actual_original_native_writer_sha256=H(writer),actual_CML_record_index=ci+1,status='RUNNING_GENUINE_AND_SINGLE_FINITE_CML_NATIVE_STOCK_CONSISTENCY_PROBE',actual_observer=head,actual_original_model_producer=prior['actual_source'],actual_BUILD_sha256=H(buildraw),actual_original_checkpoint_sha256=H(original),single_CML_original=old,single_CML_changed=old*1.01,CMSY_macro_bytes_unchanged=True,original_input_inventory=dict(project.input_inventory),controls=[],model_days=0,compiler_executions=0,canonical_admission=False)
 save=lambda:(a.output/'RESULT.json').write_bytes(json.dumps(q,indent=2).encode()+b'\n');save()
 for index,(role,value) in enumerate([('genuine-before',end),('finite-CML-only-inconsistent-with-conserved-CMSY',bytes(changed)),('genuine-after',end)]):
  target=a.output/('control-'+str(index));target.mkdir();origin=target/'origin';verified=m.h.verify_checkpoint(source,a.day,meta['binding'],origin);(origin/'result.end').write_bytes(value)
  worker=target/'original';m.h.prepare_column(inputs,worker,m.h.ColumnStart('original',a.day,origin,verified),True,True,project)
  started=time.perf_counter();v=subprocess.run([str(m.h.executable(a.build,'day_donor')),'./swap.swp'],cwd=worker,input=b'0 0\n',capture_output=True,timeout=30)
  (target/'donor.stdout').write_bytes(v.stdout);(target/'donor.stderr').write_bytes(v.stderr);ready=b'HYBRID_READY' in v.stdout;assert b'HYBRID_DAY_RETURN' not in v.stdout
  item=dict(role=role,actual_result_end_sha256=H(value),actual_macro_sha256=H(files['macro.bin']),returncode=v.returncode,ready=ready,seconds=time.perf_counter()-started,stdout_sha256=H(v.stdout),stderr_sha256=H(v.stderr));q['controls'].append(item);save()
  if role.startswith('genuine'):assert ready and v.returncode in (0,100)
  elif a.expect_refusal:assert not ready and v.returncode!=0 and b'Foreign mean7 constituent61 CDE constitutive state' in v.stdout+v.stderr
 q.update(status='REAL_COMPILED_CDE_NATIVE_STOCK_INCONSISTENCY_REFUSED_BEFORE_READY_PASS' if not q['controls'][1]['ready'] else 'REAL_COMPILED_FINITE_CML_CMSY_INCONSISTENCY_REACHED_READY_GAP_NOT_QUALIFIED',required_refusal=a.expect_refusal,original_checkpoint_and_BUILD_unchanged=source.read_bytes()==original and (a.build/'BUILD.json').read_bytes()==buildraw);save();assert q['original_checkpoint_and_BUILD_unchanged']
 print(q['status'],flush=True)


if __name__=='__main__':main()
