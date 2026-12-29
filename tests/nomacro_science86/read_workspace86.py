"""Independent diagnostic images, actual failed B forcing, root mass and water closure."""
import argparse,json,math,struct
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science75.read_cold75 import quad
from tests.nomacro_science86.build_workspace86 import R,scope,PIN
ML=F(1,10**12)
PRODUCER='602bb0cfb5390c13d201dca0fc4690267bf9fe95'

def words(body):
 assert len(body)%8==0;return list(struct.unpack('<'+'Q'*(len(body)//8),body))

def f64(values):
 out=[]
 for word in values:
  v=struct.unpack('<d',struct.pack('<Q',word))[0];assert math.isfinite(v);out.append(F(v))
 return out

def fields(w,at,layout):
 out={}
 for row in layout:
  n=row['count'];assert n>0 and row['name'] not in out;out[row['name']]=f64(w[at:at+n]);assert len(out[row['name']])==n;at+=n
 return out,at

def validate_images(images,layout):
 assert set(images)=={'baseline.bin','retry.bin','fresh.bin','base-before.bin','base-after.bin','failed-B.bin'}
 assert images['baseline.bin']==images['retry.bin']==images['fresh.bin']
 assert images['base-before.bin']==images['base-after.bin']
 w=words(images['baseline.bin']);base=words(images['base-before.bin']);failed=words(images['failed-B.bin'])
 for raw,magic,size in [(w,layout['witness_magic'],63),(base,layout['base_magic'],110),(failed,layout['failure_magic'],14)]:
  assert raw[:4]==[int(magic,16),1,2,size-4] and len(raw)==size
 assert w[4:9]==[1,0,1,0,0]
 assert failed[4:6]==[2,1] and failed[6]>=1 and failed[7:12]==[1,6601,0,0,0]
 f,at=fields(w,9,layout['witness_binary64_fields']);q={}
 for row in layout['witness_binary128_fields']:
  q[row['name']]=[quad(w,at+2*j) for j in range(row['count'])];at+=2*row['count']
 assert at==len(w)
 b,end=fields(base,4,layout['base_binary64_fields']);assert end==len(base)
 assert f64(failed[12:])==b['root_B']==[F(.003),F(.004)]
 assert b['root_A']==[F(.001),F(.002)] and all(a!=v for a,v in zip(b['root_A'],b['root_B']))
 assert b['head']==[F(-100)]*2 and b['pond']==b['top_flux']==b['bottom_flux']==[F(0)]
 assert b['groundwater']==[F(-200)] and b['ice']==[F(.01),F(.02)] and b['dz']==[F(10)]*2
 assert b['dt']==[F(.001)] and b['omega']==[F(7)] and len(b['cofgen'])==84
 # Literal85 fixture uses default-real `1e-12`, then assigns to real64.
 # Preserve that actual binary32-to-binary64 promotion, not a new binary64 input.
 promoted_cof23=struct.unpack('<f',struct.pack('<f',1e-12))[0]
 expected={0:.05,1:.45,2:1.,3:.02,4:.5,5:1.5,6:1/3,7:.02,9:1.,10:.999,11:.99,21:-1e6,22:promoted_cof23}
 for j in range(2):
  for k,value in expected.items():assert b['cofgen'][42*j+k]==F(value),(j,k)
 assert f['candidate_head']==f['binding_head']==f['head_end']
 assert f['candidate_theta']==f['binding_theta']==f['theta_end']
 assert f['head_start']==b['head'] and f['theta_start']==b['theta'] and f['dz']==b['dz'] and f['dt']==b['dt']
 assert f['candidate_pond']==[F(0)] and f['candidate_groundwater']==b['groundwater']
 assert f['top_flux']==f['bottom_flux']==[F(0)] and f['face_mass'][0]==f['face_mass'][-1]==0
 assert f['native_root_rate']==b['root_A'] and f['native_ordinary_source']==f['native_ordinary_sink']==[F(0)]*2
 assert f['gross_source']==[F(0)]*2 and f['total_sink']==f['root_mass']
 maxima={}
 def limit(name,value,tolerance):
  value=abs(value);assert value<=tolerance,(name,float(value),float(tolerance));maxima[name]=max(maxima.get(name,F(0)),value)
 dt=b['dt'][0];face=f['face_mass'];assert face[1]!=0
 limit('actual_interior_face_product',face[1]-10*dt*f['actual_kmean'][1]*f['native_head_gradient'][0],ML/16)
 storage=[]
 for j in range(2):
  assert f['root_mass'][j]>0
  limit('actual_root_mass_binding',f['root_mass'][j]-10*dt*f['native_root_rate'][j],ML/16)
  s=10*b['dz'][j]*(f['theta_end'][j]-b['theta'][j]);storage.append(s)
  residual=s-face[j]+face[j+1]-f['gross_source'][j]+f['total_sink'][j]
  assert residual==q['local_mass'][j]
  assert q['native_local_mass'][j]==10*dt*f['native_residual'][j]
  limit('local_water_mass_kg_m2',residual,ML)
  limit('actual_native_vs_inventory_water',q['native_local_mass'][j]-residual,ML)
  for h,theta in [(b['head'][j],b['theta'][j]),(f['head_end'][j],f['theta_end'][j])]:
   assert h<0 and b['cofgen'][42*j]<theta<b['cofgen'][42*j+1]
   with localcontext() as ctx:
    ctx.prec=100;dd=lambda v:D(v.numerator)/D(v.denominator)
    tr,ts,alpha,n,m=[dd(b['cofgen'][42*j+k]) for k in [0,1,3,5,6]]
    oracle=tr+(ts-tr)*(1+(-alpha*dd(h))**n)**(-m)+dd(b['ice'][j])
   limit('independent_fixed_ice_retention_inventory',10*b['dz'][j]*(theta-F(oracle)),ML/16)
 column=sum(storage)+sum(f['root_mass']);limit('whole_column_water_mass_kg_m2',column,ML)
 limit('native_integrated_balance_kg_m2',10*f['integrated_balance_cm'][0],ML)
 limit('native_rate_balance_kg_m2',10*dt*f['native_balance_rate_cm_day'][0],ML)
 limit('native_integrated_vs_inventory_column',column-10*f['integrated_balance_cm'][0],ML)
 return dict(maxima={k:float(v) for k,v in maxima.items()},actual_root_rates_A_cm_day=list(map(float,b['root_A'])),actual_failed_root_rates_B_cm_day=list(map(float,b['root_B'])),actual_root_mass_kg_m2=list(map(float,f['root_mass'])),actual_failed_backend_headcalc_calls=failed[6],actual_failed_Newton_iterations=failed[7],actual_failed_observer_status=failed[8],diagnostic_witness_words=len(w),base_request_and_provider_words=len(base),failed_B_forcing_words=len(failed))

def main(directory,output):
 actor=scope();b=json.loads((directory/'BUILD.json').read_bytes());native=b.get('native_actor',False)
 assert b['status']=='LOCAL86_ACTUAL_CHANGED_ROOT_FAILURE_SAME_WORKSPACE_RETRY_EXECUTED_INDEPENDENT_READ_PENDING'
 assert b['actual_source']==(actor if native else PRODUCER)
 assert b['actual_compiles']==b['actual_links']==b['actual_model_processes']==1 and b['actual_backend_calls']==4 and b['observed_backend_call_start_markers']==[1,2,3,4]
 assert len(b['source_sha256'])==26 and len(b['reused_objects'])==25
 assert {p:H(v) for p,v in blobs(actor,b['source_sha256']).items()}==b['source_sha256']=={p:H(v) for p,v in blobs(b['actual_source'],b['source_sha256']).items()}
 assert H((directory/'root_workspace86.exe').read_bytes())==b['executable_sha256']
 assert [e['kind'] for e in b['events']]==['compile_fixture','link','model']
 for e in b['events']:
  assert e['returncode']==0
  for stream in ['stdout','stderr']:
   raw=(directory/(e['kind']+'.'+stream)).read_bytes();assert H(raw)==e[stream+'_sha256']
   if stream=='stderr':assert not raw
 for p,row in b['reused_objects'].items():assert H((directory/('object'+str(list(b['source_sha256']).index(p))+'.o')).read_bytes())==row['sha256']
 for name,row in b['original_modules'].items():assert H((directory/name).read_bytes())==row['sha256']
 lines=(directory/'model.stdout').read_text().splitlines();assert len(lines)==9
 assert lines[0]=='SCIENCE86_ACTUAL_ACTIVE_ROOT_CHANGED_FAILED_FORCING_SAME_WORKSPACE_RETRY_V1'
 assert [s.split() for s in lines if s.startswith('ACTUAL_BACKEND_CALL ')]==[['ACTUAL_BACKEND_CALL',str(i)] for i in [1,2,3,4]]
 assert lines[4]=='ACTUAL_CHANGED_FAILED_B_ROOT_FORCING_CAPTURED_ACCEPTED_A_PACKET_CLEARED'
 assert lines[7]=='EXACT_ACTIVE_ROOT_BASELINE_RETRY_AND_FRESH_WITNESSES 63 110'
 assert lines[8]=='BOUNDED_ACTIVE_ROOT_WORKSPACE_RECONSTRUCTION_NOT_UNIVERSAL_PRIVATE_ROLLBACK'
 layout=json.loads(git('show',actor+':tests/nomacro_science86/WITNESS_LAYOUT_V1.json'))
 images={name:(directory/name).read_bytes() for name in ['baseline.bin','retry.bin','fresh.bin','base-before.bin','base-after.bin','failed-B.bin']}
 physical=validate_images(images,layout)
 assert lines[3].split()==['ACTUAL_ONE_NEWTON_REFUSAL','2',str(physical['actual_failed_backend_headcalc_calls']),'1','6601']
 bindings=json.loads(git('show',actor+':integration/nomacro-science86/UNCHANGED_ENERGY85_BINDINGS_V1.json'))
 code=RetainedArchive(bindings['pins']['code85']);meta=RetainedArchive(bindings['pins']['metadata85'])
 assert code.manifest['actual_admission']['M']==meta.manifest['actual_metadata_actors']['P']=='053c97f841d845cdab968447938b727b41d2a88c'
 assert meta.manifest['actual_metadata_actors']['M']==bindings['baseline']=='d659357f8c16ac808d5a49ecceec5b419a5af674'
 assert code.manifest['actual_admission']['whole_SWAP_energy_qualified'] is False
 r=dict(status='BOUNDED86_ACTIVE_ROOT_CHANGED_FAILED_FORCING_SAME_WORKSPACE_RETRY_AND_PRISTINE_CONTROL_READ_PASS',actual_reader=actor,actual_producer=b['actual_source'],native_actor=native,optimization=b['optimization'],**physical,source_sha256=b['source_sha256'],raw_images={k:dict(bytes=len(v),sha256=H(v)) for k,v in images.items()},counts=dict(actual_backend_calls=4,actual_changed_root_one_Newton_refusals=1,exact_baseline_retry_fresh_pairs=3,exact_base_request_provider_pairs=1,accepted_local_cells_independently_read=2),actual_accepted_A_value_packet_cleared_after_failed_B=True,same_workspace_direct_retry_without_reset_or_restore=True,unchanged_complete_energy85_admission_reused=bindings,unmodified_old_heat_periods_repeated=False,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',universal_private_rollback_qualified=False,runtime_robustness_qualified=False,excluded_pair_actual_selections=0)
 assert actor==scope();output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k not in ['source_sha256','raw_images','unchanged_complete_energy85_admission_reused']}))

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.directory.resolve(),a.output.resolve())
