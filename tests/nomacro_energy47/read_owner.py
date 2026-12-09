"""Fresh owner-prefix audit; inherit unchanged physical proof by exact bytes."""
import argparse,hashlib,json,pathlib,struct,subprocess,sys
from decimal import Decimal as D,localcontext
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy39.retained import archive
from tests.nomacro_energy46.reference import EX,stock,fields,water,incoming,full,cells,fixed,skin,optical
from app.soil_energy08.protocol import read_request,read_result
from tests.nomacro_energy47.source import check
H=lambda b:hashlib.sha256(b).hexdigest()
DATA='eb9567d4239ab544c697599d85f87dfe25511716'
def read(probe,retained,output):
 scope=check();history=archive(DATA,'integration/nomacro-energy46/RAW/ENERGY46_HISTORY_RAW_V1.zip','bedd9ab0fd65696a5db2114a251a058dcfe1c7b251fb9955f50ed17f4617c6dc');inventory=json.loads(history.read('ORIGINAL_FILE_INVENTORY.json'))
 def old(name):
  b=(retained/name).read_bytes();p=inventory['audit/'+name];assert len(b)==p['bytes'] and H(b)==p['sha256'];return b
 previous=json.loads(old('local-O0-v1/RESULT.json'));assert previous['actual_build_source']=='d79893344e357baaa70535e1257000a8fab8e1cb' and previous['actual_reader_source']=='85a53a567ed783f06e27e279a54315d0df7f526e' and previous['independent']['refusal']['actual_parents']==81
 original_parent=old('local-O0-v1/refusal/PARENTS.txt');actual_parent=(probe/'PARENTS.txt').read_bytes();assert actual_parent==original_parent
 assert H(actual_parent)==previous['files']['refusal/PARENTS.txt']['sha256'];assert sum(line.startswith(b'PARENT46') for line in actual_parent.splitlines())==81
 inputs=old('inputs-v1/INPUT.dat');assert (probe/'INPUT.dat').read_bytes()==inputs;cases=json.loads(old('inputs-v1/CASES.json'));state=old('local-O0-v1/full/STATE-000028.bin');assert struct.unpack_from('<3i',state,152)==(34,81,29);temperature=list(struct.unpack_from('<34d',state,236));assert list(map(float,(probe/'INITIAL_T.dat').read_text().split()))==temperature
 execution=json.loads((probe/'EXECUTION.json').read_bytes());binding=json.loads((probe/'BINDING.json').read_bytes());assert execution['returncode']==0 and execution['context']==binding['context']==H(json.dumps(binding['identity'],sort_keys=True,separators=(',',':')).encode());assert H((probe/'STDOUT.txt').read_bytes())==execution['stdout_sha256'];assert H(state)==binding['identity']['original_thermal28_sha256'] and H(inputs)==binding['identity']['retained_input_sha256']
 owner_actor=execution.get('actual_owner_compilation_source','b577b3dc0a331e940222348539698d035b555865');probe_actor=execution.get('actual_probe_compilation_source','900feb07f36d629b4a83547bf42ba075e803918f')
 for name in ['app/soil_energy47/owner.f90','tests/nomacro_energy47/owner_probe.f90','tests/nomacro_energy47/owner_probe_io.inc']:
  actor=owner_actor if name.endswith('owner.f90') else probe_actor;assert subprocess.check_output(['git','cat-file','blob',actor+':'+name],cwd=ROOT)==subprocess.check_output(['git','cat-file','blob','HEAD:'+name],cwd=ROOT)
 # Exact whole-cache/input-state equality, including real128 cumulative origins.
 for a,b in [('SEED_BEFORE.bin','SEED_AFTER.bin'),('POPULATED_BEFORE.bin','POPULATED_AFTER.bin'),('POPULATED_BEFORE.bin','AFTER_ALL_NEGATIVES.bin'),('BAD_CANDIDATE.bin','EMPTY_CANDIDATE.bin'),('VALID_DIRECT.bin','VALID_RETRY.bin')]:assert (probe/a).read_bytes()==(probe/b).read_bytes()
 # The inherited E46 report explicitly retains the two genuine hot produced
 # parents and the real4504 domain refusal. It is not replaced by a mock.
 assert previous['independent']['refusal']['refusal_seen'] and len(previous['independent']['refusal']['refusal_parents'])==2
 with localcontext() as ctx:
  ctx.prec=100;rows=iter((probe/'STDOUT.txt').read_text().splitlines());prior=iter(old('local-O0-v1/refusal/STDOUT.txt').decode().splitlines());reports=[];origin=None;exterior=D(0);water_origin=None;wext=D(0);vapor=D(0);maximum=D(0);cellmax=D(0)
  for index in [29,30]:
   h=next(rows).split();assert len(h)==7 and h[0]=='OWNER47' and list(map(int,h[1:3]))==[index,0] and int(h[3])==0 and int(h[5])==index-28
   old_header=next(prior).split()
   if old_header[0]=='REFUSAL46':assert old_header==['REFUSAL46','30','4504','2','0'];old_header=next(prior).split()
   assert old_header[0]=='FRAME46' and int(old_header[1])==index and old_header[2]=='0' and int(old_header[3])==int(h[4])
   c=read_request(rows);original_c=read_request(prior);assert c==original_c==incoming(cases[index-1],temperature)
   j=next(rows).split();old_j=next(prior).split();assert j==old_j and len(j)==14 and j[0]=='JOINT';ts,x=map(EX,map(float,j[1:3]));soil=read_result(rows,34);assert soil==read_result(prior,34) and soil['produced'];t=soil['temperature'];w=water(cases[index-1]);a=fields(cases[index-1]);cellmax=max(cellmax,cells(fixed(c,w,ts),t));delta,q,res,parts,air=full(c,w,a,t,ts)
   qa=sum(parts[:2])-parts[2];sk=skin(c,dict(w,radiation=float(qa/10000)),list(map(EX,t)),ts);opt=optical(a,x);assert abs(res)<=D('1e-9') and abs(sk)<=D('1e-9') and abs(qa-sum(opt[:2])+opt[2])<=D('1e-5')
   if origin is None:origin=stock(c,c['water0'],c['temperature0']);water_origin=sum((EX(d)*EX(v) for d,v in zip(c['dz'],c['water0'])),D(0))
   exterior+=q;wext+=sum((EX(v)-EX(o) for v,o in zip(c['water_in'],c['water_out'])),D(0))-EX(c['water_face'][-1])+EX(w['rain'])-EX(w['evaporation'])-EX(w['runoff']);vapor+=10*EX(w['evaporation']);final=stock(c,c['water1'],t);prefix=final-origin-exterior;mass=10*(sum((EX(d)*EX(v) for d,v in zip(c['dz'],c['water1'])),D(0))-water_origin-wext);assert abs(prefix)<=D('1e-9') and abs(mass)<=D('1e-12')
   o=next(rows).split();assert o[0]=='ORIGIN47' and len(o)==10;actual=list(map(D,o[1:]));true=[stock(c,c['water0'],c['temperature0']),final,q,res,origin,exterior,prefix,mass,vapor];assert all(abs(a-b)<=D('1e-25') for a,b in zip(actual,true));old_origin=next(prior).split();assert old_origin[0]=='ORIGIN46'
   maximum=max(maximum,abs(prefix));reports.append(dict(index=index,full_external_J_cm2=str(res),origin_J_cm2=str(prefix),water_origin_kg_m2=str(mass),actual_vapor_export_kg_m2=str(vapor),actual_complete_E45_and_E08_results_exact_to_original_E46=True));temperature=t
  assert next(prior,None) is None;assert next(rows).split()==['OWNER47_REAL_REFUSAL_PARENTS','2'] and next(rows).split()==['OWNER47_ZERO_PARENT_OWNERSHIP_NEGATIVES','3'] and next(rows,None) is None
  result=dict(status='TYPED_OWNER_TWO_REAL_INTERVALS_TRUE_ENERGY_ORIGIN_REAL_REFUSAL_ALL_OWNED_BYTES_DIRECT_RETRY_PASS_UNCHANGED_PHYSICAL_PROOF_INHERITED_BY_EXACT_TRACE',actual_reader_source=scope['actual_source'],actual_execution_source=execution['actual_source'],actual_owner_compilation_source=owner_actor,actual_probe_compilation_source=probe_actor,actual_E46_local_data=DATA,actual_E46_original_reader=previous['actual_reader_source'],actual_E46_original_build=previous['actual_build_source'],complete_actual_observed_parent_trace_byte_exact=True,actual_observed_parent_records=81,actual_parent_trace_sha256=H(actual_parent),old_parent_graphs_not_reexecuted_by_reader=True,unobserved_clean_direct_root_used=True,real_range_refusal_after_prior_accepted_interval=True,three_zero_parent_ownership_negatives=True,all_published_owned_state_cache_bytes_exact=True,valid_retry_without_owned_restore_exact=True,max_actual_cell_J_cm2=str(cellmax),max_fresh_origin_J_cm2=str(maximum),reports=reports,actual_water_application_qualified=False,whole_public_native_restart_qualified=False,native_four_contexts_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
 output.write_text(json.dumps(result,indent=2)+'\n');print(result);return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--probe',type=pathlib.Path,required=True);p.add_argument('--retained',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();read(a.probe,a.retained,a.output)
