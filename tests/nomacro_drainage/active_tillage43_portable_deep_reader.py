"""Compile-reader deep native mutants, retaining literal producer transitions and zero days."""
from pathlib import Path
import hashlib,json,struct,subprocess,sys,zipfile
R=Path(__file__).resolve().parents[2];E=Path(__file__).parent;W=E.parent
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'tests/nomacro_scheduled_subsurface'),str(R/'app/hybrid_water')]
from explicit_bottom9_runtime import m
from active_tillage43 import POLICY,validate_candidate,immutable_reader_checks
from active_tillage43_host_science import crc64
SHA=lambda b:hashlib.sha256(b).hexdigest()
import argparse
p=argparse.ArgumentParser()
p.add_argument('--optimization',choices=('O0','O2'),required=True)
for name in ('observed','reference-work','output'):p.add_argument('--'+name,type=Path,required=True)
args=p.parse_args();root=args.output;root.mkdir();reports=[]
from active_tillage43_transactions import controls as public_controls
prefix='/home/runner/work/_temp/tillage43/'
def mapped(path):
 assert str(path).startswith(prefix);return args.observed/str(path).removeprefix(prefix)
for opt in (args.optimization,):
 batch=json.loads((args.observed/'observations/BATCH.json').read_bytes())
 for case in ('mild-single','mild-future-event','model3-redist1-repeat'):
  item=next(i for i in batch['contexts'] if i['case']==case);profile=mapped(item['runtime']);q=json.loads((profile/'RESULT.json').read_bytes());original=mapped(item['bundle']);original_meta=json.loads((original/'BUILD.json').read_bytes())
  project=m.e.load(args.observed/'inputs'/case,original_output=True,time_step_policy='configured-dtmax-physical-growth-v2',tillage_reference=POLICY)
  build=root/'builds'/case/'bundle';build.parent.mkdir(parents=True)
  command=[sys.executable,'-B',str(R/'tools/solute/run_water.py'),'--model','HYBRID_NOMACRO_WATER','--experimental-project',str(args.observed/'inputs'/case),'--original-output','--experimental-tillage-reference',POLICY,'--experimental-time-step-policy','configured-dtmax-physical-growth-v2','--reference-work',str(args.reference_work),'--build-only','--donor-opt',opt,'--kernel-opt',opt,'--output',str(build)]
  with (root/(case+'-build.stdout')).open('xb') as stdout,(root/(case+'-build.stderr')).open('xb') as stderr:subprocess.run(command,cwd=R,stdout=stdout,stderr=stderr,check=True)
  meta,inputs=m.validate_bundle(build,args.reference_work,project)
  changed=[]
  for name in meta['identity']['donor_generated']:
   a=(original/name).read_bytes();b=(build/name).read_bytes()
   if a==b:continue
   assert name=='hybrid_tillage_process_state.f90'
   before=a.decode();after=b.decode();after=after.replace('::state,configured','::state')
   inserted=" call hybrid_tillage_capture_coupled(binding,configured,ok)\n if(.not.ok.or.configured%phase/=1)error stop 'Missing original immutable tillage reader context'\n"+immutable_reader_checks()+'\n'
   if '\r\n' in after:inserted=inserted.replace('\n','\r\n')
   assert inserted in after;assert after.replace(inserted,'')==before
   changed.append(name)
  assert changed==(['hybrid_tillage_process_state.f90'] if opt=='O2' else [])
  full=profile/'trajectory';day=4 if case=='mild-future-event' else 15;source=full/f'accepted-column-1-day-{day}.zip'
  with zipfile.ZipFile(source) as z:raw=z.read('macro.bin')
  total,=struct.unpack_from('<q',raw,len(raw)-8);footer=len(raw)-total;payload=footer+160;_,phase,nl,nn,nc=struct.unpack_from('<5i',raw,payload+136);at=payload+164
  for kind,n in [('i',nn),('i',nl),('d',nn),('d',nn),('d',nn),('d',nl),('d',nc*nl),('d',nc*nn),('d',nn),('d',nn),('d',nn),('d',nn),('d',nl),('d',nl)]:at+=(4 if kind=='i' else 8)*n
  private=at+8;schema,ntill,itill,ntypes,model,redist,nsoil,ncp=struct.unpack_from('<8i',raw,private+136)
  fields={};at=private+176
  for name,n in [('Type_Tillage',ntill),('iType_Tillage',ntypes),('iTT1',ntill),('iTT2',ntill)]:fields[name]=at;at+=4*n
  order=[('Date_tillage',ntill+1),('Z_tillage',ntill),('I_tillage',ntill),('TAB_Rho_tillage',ntypes),('TAB_Rho_cons',ntypes),('TAB_K_R_cons',ntypes)]
  if phase==2:order += [('Rho_tillage',nsoil),('Rho_cons',nsoil),('K_R_cons',nsoil)]
  if model==3:
   order += [('TAB_Rho_match',ntypes),('TAB_N_match',ntypes)]
   if phase==2:order += [('Rho_match',nsoil),('N_match',nsoil),('Slope_match',nsoil)]
  for name,n in order:fields[name]=at;at+=8*n
  assert at==private+struct.unpack_from('<q',raw,private-8)[0],(phase,at,private)
  mutations=[('other-valid-redistribution',private+156,'i',1 if redist==2 else 2)]
  for field,delta in [('Date_tillage',1),('Z_tillage',-1),('I_tillage',.01),('TAB_Rho_tillage',1),('TAB_Rho_cons',1),('TAB_K_R_cons',.001),('Rho_tillage',1),('Rho_cons',1),('K_R_cons',.001),('TAB_Rho_match',1),('TAB_N_match',.01),('Rho_match',1),('N_match',.01)]:
   if field in fields:offset=fields[field];mutations.append(('changed-'+field,offset,'d',struct.unpack_from('<d',raw,offset)[0]+delta))
  candidates=[('genuine-before',raw)]
  for name,offset,kind,value in mutations:
   mutant=bytearray(raw);struct.pack_into('<'+kind,mutant,offset,value);inner_crc=footer+total-32-8;struct.pack_into('<Q',mutant,inner_crc,crc64(mutant[payload+136:inner_crc]));struct.pack_into('<Q',mutant,len(raw)-16,crc64(mutant[footer:-16]));candidates.append((name,bytes(mutant)))
  candidates.append(('genuine-after',raw));observed=[]
  for name,value in candidates:
   target=root/(opt+'-'+case)/name;target.mkdir(parents=True);origin=target/'origin';receipt=m.h.verify_checkpoint(source,day,original_meta['binding'],origin);(origin/'macro.bin').write_bytes(value);worker=target/'original';m.h.prepare_column(inputs,worker,m.h.ColumnStart('original',day,origin,receipt),True,True,project)
   child=subprocess.run([str(m.h.executable(build,'day_donor')),'./swap.swp'],cwd=worker,input=b'0 0\n',capture_output=True,timeout=20);(target/'donor.stdout').write_bytes(child.stdout);(target/'donor.stderr').write_bytes(child.stderr)
   assert b'HYBRID_DAY_RETURN' not in child.stdout;ready=b'HYBRID_READY' in child.stdout
   try:validate_candidate(value,receipt,project)
   except ValueError as error:refusal=str(error)
   else:refusal=None
   genuine=name.startswith('genuine');assert ready==genuine and (refusal is None)==genuine,(case,name,child.stderr[-500:])
   observed.append(dict(role=name,sha256=SHA(value),compiled_ready=ready,returncode=child.returncode,receipt_refusal=refusal))
  reports.append(dict(optimization=opt,case=case,phase=phase,day=day,actual_reader_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip(),actual_original_native_producer=q['actual_binary_producer_source'],actual_reader_BUILD_sha256=SHA((build/'BUILD.json').read_bytes()),actual_original_BUILD_sha256=SHA((original/'BUILD.json').read_bytes()),actual_original_checkpoint_sha256=SHA(source.read_bytes()),generated_physical_source_inverse_exact=True,changed_generated_files=changed,controls=observed,physical_model_days=0))
  public_controls(args.observed/'inputs'/case,build,args.reference_work,profile,root/(opt+'-'+case+'-public'))
  print('CURRENT_COMPILED_DEEP_READER_AND_SOURCE_INVERSE_PASS',opt,case,phase,len(observed),flush=True)
(root/'RESULT.json').write_text(json.dumps(dict(contexts=reports,status='CURRENT_COMPILED_DEEP_NATIVE_REFUSALS_GENUINE_TRANSITIONS_AND_SOURCE_INVERSE_PASS',compiled_reader_physical_model_days=0,actual_public_targeted_trial_model_days=9,full_qualified_periods_reexecuted=0,original_accepted_streams_rewritten=False),indent=2)+'\n')
