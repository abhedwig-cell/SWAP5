"""One actual refused rain interval, read-only instrumented coherent builds."""
import argparse,json,struct,subprocess
from pathlib import Path
from run import command,sha

def main():
 p=argparse.ArgumentParser()
 for k in ('failed','build','result-dir'):p.add_argument('--'+k,type=Path,required=True)
 p.add_argument('--frozen-perched-bottom',action='store_true',help='Eight read-only frozen operator probes; no hydraulic step or admission claim')
 p.add_argument('--frozen-groundwater-drainage',action='store_true',help='Read-only actual CALCGWL/DRAMET3/DIVDRA limit; no hydraulic timestep')
 p.add_argument('--frozen-local-phase-limit',action='store_true',help='Read-only original own first-day local phase limit; no hydraulic timestep')
 p.add_argument('--matrix-phase-transfer',action='store_true',help='Explicit old509601state transfer to fresh certified509701physical model; not own restart')
 p.add_argument('--hydraulic-wall-transfer',action='store_true',help='Explicit old509701state transfer to fresh certified509801wall model; not own restart')
 p.add_argument('--initial',type=Path,help='Exact original inventory packet receipt for changed-model trial audit')
 p.add_argument('--failed-run',help='Named failed route in a multi-route receipt')
 a=p.parse_args();d=json.loads(a.failed.read_text());build=json.loads(a.build.read_text());assert d.get('outcome')in(None,'MODEL_REFUSAL')and build['build_complete']
 failed_run=d['runs'][a.failed_run]if a.failed_run else d['run']
 assert failed_run['returncode']not in(None,0)and not failed_run.get('censored',False)
 origin=a.failed.parent/(Path(failed_run['argv'][4]).name+'-refusal-origin.bin');raw=origin.read_bytes();start=struct.unpack_from('<d',raw,88)[0]
 line=next(l for l in failed_run['stdout'].splitlines()if l.strip().startswith('ANDELST_BOOTSTRAP_FAILURE '));v=line.split();assert float(v[2])==start
 end=start+float(v[3]);out=a.result_dir.resolve();out.mkdir(parents=True,exist_ok=False)
 argv=list(failed_run['argv']);assert len(argv)in(32,34)and argv[31]=='harvest-endpoints'
 assert sha(build['executable'])==build['executable_sha256']
 argv[0]=build['executable'];argv[3]='forcing-window-day-cold-next2';argv[4]=str(out/'diagnostic.bin');argv[5]=str(origin);argv[25]=format(end,'.17g');argv[26]=format(start,'.17g')
 argv[21]='next-day';argv[22]=str(out/'unused-day2.bin')
 if struct.unpack_from('<q',raw,24)[0]in(509701,509801):
  assert len(argv)==34
  argv[27]='continuous-head-native';argv[33]='wall-native'if struct.unpack_from('<q',raw,24)[0]==509801 else'phase-native'
 if a.frozen_perched_bottom:argv[19]='perched-bottom-contract'
 if a.frozen_groundwater_drainage:
  assert not a.frozen_perched_bottom and not a.matrix_phase_transfer
  argv[19]='groundwater-drainage-contract'
 if a.frozen_local_phase_limit:
  assert not a.frozen_perched_bottom and not a.frozen_groundwater_drainage and not a.matrix_phase_transfer
  argv[19]='local-phase-limit-contract'
 if a.matrix_phase_transfer:
  assert not a.frozen_perched_bottom and a.initial
  argv+=['','phase-transfer']
 if a.hydraulic_wall_transfer:
  assert not a.matrix_phase_transfer and not a.frozen_perched_bottom and not a.frozen_groundwater_drainage and a.initial
  assert len(argv)==34 and struct.unpack_from('<q',raw,24)[0]==509701
  argv[33]='wall-transfer'
 r=dict(scope='Single original actual first refusal interval from exact accepted native owner; IO-only diagnostics, unchanged physics/budgets, hard20s native cap. Refusal is not qualification.',optimization=build['optimization'],failed_receipt_sha256=sha(a.failed),build_receipt_sha256=sha(a.build),origin_sha256=sha(origin),start=start,end=end,complete=False)
 r['source_window_step_proposal']=build.get('source_window_step_proposal',False)
 r['parameter_id']=509801 if a.hydraulic_wall_transfer else 509701 if a.matrix_phase_transfer else struct.unpack_from('<q',raw,24)[0]
 if a.frozen_perched_bottom:r['scope']='Eight frozen constitutive-consistent probes across actual perched bottom geometry; finite gap reproduction only, no hydraulic timestep or physical correction qualification.'
 if a.frozen_groundwater_drainage:r['scope']='Read-only own accepted509701profile with one signed local head perturbation, existing public CALCGWL projection and actual original DRAMET3/DIVDRA response; no timestep, no changed physical law.'
 if a.frozen_local_phase_limit:r['scope']='Read-only actual own509701first-day accepted origin; constitutive-consistent signed head probes at observed node57, actual macro contact and frozen conductivity; no timestep or correction qualification.'
 if a.matrix_phase_transfer:r['scope']='Explicit typed physical transfer from original509601owner to fresh certified509701at same clock, then one original refused interval; not own restart or original-initial period.'
 if a.hydraulic_wall_transfer:r['scope']='Explicit typed physical transfer of actual own509701first-day origin to fresh certified509801hydraulic-potential wall model; same original refused interval. Not own restart or original-initial trajectory.'
 try:r['run']=command(argv,out,20);r['outcome']='COMPLETED'if r['run']['returncode']==0 else'MODEL_REFUSAL'
 except subprocess.TimeoutExpired as e:
  r['run']=dict(argv=argv,returncode=None,censored=True);r['outcome']='CENSORED_WALL_20'
  for stream,content in [('stdout',e.stdout),('stderr',e.stderr)]:
   (out/(stream+'.bin')).write_bytes(content if isinstance(content,bytes)else(content or '').encode())
 if r['outcome']=='MODEL_REFUSAL'and'ANDELST_INITIAL_FAIL'in r['run'].get('stdout',''):
  r['outcome']='FIXTURE_SCOPE_REFUSAL'
 r['complete']=r['outcome']=='COMPLETED';r['files']={f.name:dict(bytes=f.stat().st_size,sha256=sha(f))for f in out.glob('*.bin')}
 r['audits_complete']=False
 (out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
 assert origin.read_bytes()==raw
 if a.matrix_phase_transfer or a.hydraulic_wall_transfer:
  assert(out/'diagnostic.bin-source-model.bin').read_bytes()==raw
  transferred=(out/'diagnostic.bin-transferred-model.bin').read_bytes()
  words=lambda data:struct.unpack('<'+'q'*((len(data)-4)//8),data[:-4])
  old=words(raw);new=words(transferred);footer=len(old)-(4+2*old[13])
  target=509801 if a.hydraulic_wall_transfer else 509701
  assert len(old)==len(new)and new[3]==target and new[10]==0
  assert all(x==y for i,(x,y)in enumerate(zip(old,new))if i not in(3,10,footer+1))
  r['transfer_physical_and_history_words_exact']=True
  if r['complete']and not a.frozen_local_phase_limit:
   from certified_original_period import Inventory,rows
   inventory=Inventory(a.initial,target);rr=rows(r['run']['stdout'])[-1]
   residual=inventory(out/'diagnostic.bin')-inventory(out/'diagnostic.bin-transferred-model.bin')-rr[3]+rr[4]
   assert abs(residual)<=1e-9;r['independent_interval_inventory_residual_cm']=residual
 if a.frozen_perched_bottom and r['complete']:
  assert(out/'diagnostic.bin-before.bin').read_bytes()==(out/'diagnostic.bin-after.bin').read_bytes()==raw
  assert'PERCHED_BOTTOM_GAP_REPRODUCED'in r['run']['stdout']and'ANDELST_BOOTSTRAP_MASS'not in r['run']['stdout']
  r['physical_correction_qualified']=False
 if a.frozen_groundwater_drainage and r['complete']:
  assert(out/'diagnostic.bin-before.bin').read_bytes()==(out/'diagnostic.bin-after.bin').read_bytes()==raw
  assert'GROUNDWATER_DRAINAGE_TOPOLOGY_CONTRACT_CONFIRMED'in r['run']['stdout']and'ANDELST_BOOTSTRAP_MASS'not in r['run']['stdout']
  r['physical_correction_qualified']=False
 if a.frozen_local_phase_limit and r['complete']:
  expected=(out/'diagnostic.bin-transferred-model.bin').read_bytes()if a.hydraulic_wall_transfer else raw
  assert(out/'diagnostic.bin-before.bin').read_bytes()==(out/'diagnostic.bin-after.bin').read_bytes()==expected
  assert'LOCAL_PHASE_LIMIT_CONTRACT_OBSERVED'in r['run']['stdout']and'ANDELST_BOOTSTRAP_MASS'not in r['run']['stdout']
  r['physical_correction_qualified']=False
 r['audits_complete']=True
 (out/'result.json').write_text(json.dumps(r,indent=2)+'\n');print(build['optimization'],r['outcome'],r['run'].get('seconds'))
if __name__=='__main__':main()
