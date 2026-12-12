"""Independent diagnostic images, actual failed B forcing, root mass and water closure."""
import argparse,json,math,struct
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science75.read_cold75 import quad
from tests.nomacro_science88.build_workspace88 import R,scope,PIN
ML=F(1,10**12)
PRODUCER='6bc5eaba82ae4febb322d4aae5996a5b322322a2'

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
 for raw,magic,size in [(w,layout['witness_magic'],88),(base,layout['base_magic'],136),(failed,layout['failure_magic'],44)]:
  assert raw[:4]==[int(magic,16),1,2,size-4] and len(raw)==size
 assert w[4:10]==[1,0,1,1,1,1] and w[10] in [1,2]
 assert failed[4:6]==[2,1] and failed[6]>=1 and failed[7:14]==[1,6601,0,0,0,0,1]
 f,at=fields(w,11,layout['witness_binary64_fields']);q={}
 for row in layout['witness_binary128_fields']:
  q[row['name']]=[quad(w,at+2*j) for j in range(row['count'])];at+=2*row['count']
 assert at==len(w)
 b,end=fields(base,4,layout['base_binary64_fields']);assert end==len(base)
 fb,end=fields(failed,14,layout['failure_binary64_fields']);assert end==len(failed)
 assert fb['actual_failed_B_root_rates']==b['root_B']==[F(.003),F(.004)]
 assert fb['top_B']==b['top_B'] and fb['point_K']==b['point_K']==f['point_K']
 assert fb['cleared_gross_rates']==[F(0)]*4 and fb['failed_bottom_flux']==[F(0)]
 assert fb['failed_top_flux'][0]!=0
 assert b['root_A']==[F(.001),F(.002)] and all(a!=v for a,v in zip(b['root_A'],b['root_B']))
 assert b['head']==[F(-100)]*2 and b['pond']==[F(.1)] and b['top_flux']==b['bottom_flux']==[F(0)]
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
 assert f['candidate_pond'][0]>0 and f['candidate_groundwater']==b['groundwater']
 assert f['bottom_flux']==[F(0)] and f['face_mass'][-1]==0 and f['face_mass'][0]>0 and f['top_flux'][0]<0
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
 column=sum(storage)+sum(f['root_mass'])-face[0]+face[-1];limit('whole_soil_column_water_mass_kg_m2',column,ML)
 # Independent actual native surface owner and frozen point-family law.
 ta,tb=b['top_A'],b['top_B']
 for top,rain,evap in [(ta,F(.1),F(.0001)),(tb,F(100),F(.0002))]:
  assert top[:3]==[F(.1),dt,rain] and top[3:7]==[F(0)]*4
  assert top[7:11]==[evap,F(.1),F(.001),F(1)] and top[11]>0
 assert f['workspace_gross_rates']==[F(.1),F(0),F(0),F(0)]
 sd,p0,p1,qtop,rain,bare,evap,runoff=f['surface_native']
 m0,m1,mrain,mbare,mevap,mrunoff,infil=f['surface_mass']
 assert sd==dt and p0==b['pond'][0] and p1==f['candidate_pond'][0]
 assert qtop==f['top_flux'][0] and rain==ta[2] and bare==mbare==0 and evap==ta[7]
 assert min(p0,p1,rain,evap,runoff,m0,m1,mrain,mevap,mrunoff,infil)>=0
 for label,value in [('initial_pond',m0-10*p0),('accepted_pond',m1-10*p1),('rain',mrain-10*dt*rain),('pond_evap',mevap-10*dt*evap),('runoff',mrunoff-10*runoff),('infiltration',infil-face[0]),('top_flux',face[0]+10*dt*qtop)]:
  limit('surface_unit_binding:'+label,value,ML/16)
 surface=10*(p1-p0)-10*dt*(rain-evap+qtop)+10*runoff
 # Exact rational inventory and rounded native binary128 are separate values.
 # A conservative forward bound covers the literal expression's <16 operations;
 # this is an arithmetic identity check, never a relaxation of physical ML.
 scale=10*(abs(p1)+abs(p0))+10*abs(dt)*(abs(rain)+abs(bare)+abs(evap)+abs(qtop))+10*abs(runoff)
 limit('surface_rational_vs_quad_arithmetic',surface-q['surface_mass_residual'][0],16*F(1,2**112)*scale)
 limit('native_quad_surface_mass_kg_m2',q['surface_mass_residual'][0],ML)
 limit('native_surface_mass_kg_m2',surface,ML)
 limit('extensive_surface_mass_kg_m2',m1-m0-mrain+infil+mevap+mrunoff,ML)
 limit('soil_plus_skin_exterior_mass_kg_m2',sum(storage)+m1-m0-mrain+mevap+mrunoff+sum(f['root_mass']),ML)
 with localcontext() as ctx:
  ctx.prec=100;dd=lambda v:D(v.numerator)/D(v.denominator)
  tr,ts,alpha,n,m,lam,omega=map(D.from_float,[.05,.45,.02,1.5,1/3,.5,7.])
  beta=D(10)**(-omega*dd(b['ice'][0])/(ts-tr))
  def conductivity(h):
   se=(1+abs(alpha*h)**n)**(-m)
   return beta*se**lam*(1-(1-se**(1/m))**m)**2
  atmospheric,saturated=conductivity(D(-275000)),beta
  gradient=(dd(p1)-dd(f['head_end'][0]))/D(5)+1
  for actual,expected in zip(f['point_K'],[atmospheric,saturated]):
   limit('frozen_point_family_bound_mass',10*dt*(actual-F(expected))*F(gradient),ML/16)
  node=conductivity(dd(b['head'][0]))
  limit('frozen_top_node_K_bound_mass',10*dt*(ta[11]-F(node))*F(gradient),ML/16)
  predicted=10*dd(dt)*(saturated+node)/2*gradient
  limit('independent_full_point_family_Darcy',face[0]-F(predicted),ML/16)
  old_warm_ghost=10*dd(dt)*(1+node)/2*gradient
  assert abs(face[0]-F(old_warm_ghost))>ML

 limit('native_integrated_balance_kg_m2',10*f['integrated_balance_cm'][0],ML)
 limit('native_rate_balance_kg_m2',10*dt*f['native_balance_rate_cm_day'][0],ML)
 limit('native_integrated_vs_inventory_column',column-10*f['integrated_balance_cm'][0],ML)
 return dict(maxima={k:float(v) for k,v in maxima.items()},actual_root_rates_A_cm_day=list(map(float,b['root_A'])),actual_failed_root_rates_B_cm_day=list(map(float,b['root_B'])),actual_root_mass_kg_m2=list(map(float,f['root_mass'])),actual_failed_backend_headcalc_calls=failed[6],actual_failed_Newton_iterations=failed[7],actual_failed_observer_status=failed[8],diagnostic_witness_words=len(w),base_request_and_provider_words=len(base),failed_B_forcing_words=len(failed),actual_surface_regime=w[10],actual_surface_mass_kg_m2=list(map(float,f['surface_mass'])),actual_point_K=list(map(float,f['point_K'])),actual_failed_top_flux_cm_day=float(fb['failed_top_flux'][0]))

def main(directory,output):
 actor=scope();b=json.loads((directory/'BUILD.json').read_bytes());native=b.get('native_actor',False)
 assert b['status']=='LOCAL88_ACTUAL_CHANGED_ROOT_POINT_FAILURE_SAME_WORKSPACE_RETRY_EXECUTED_INDEPENDENT_READ_PENDING'
 assert b['actual_source']==(actor if native else PRODUCER)
 assert b['actual_compiles']==b['actual_links']==b['actual_model_processes']==1 and b['actual_backend_calls']==4 and b['observed_backend_call_start_markers']==[1,2,3,4]
 assert len(b['source_sha256'])==26 and len(b['reused_objects'])==25
 assert {p:H(v) for p,v in blobs(actor,b['source_sha256']).items()}==b['source_sha256']=={p:H(v) for p,v in blobs(b['actual_source'],b['source_sha256']).items()}
 assert H((directory/'root_point_workspace88.exe').read_bytes())==b['executable_sha256']
 assert [e['kind'] for e in b['events']]==['compile_fixture','link','model']
 for e in b['events']:
  assert e['returncode']==0
  for stream in ['stdout','stderr']:
   raw=(directory/(e['kind']+'.'+stream)).read_bytes();assert H(raw)==e[stream+'_sha256']
   if stream=='stderr':assert not raw
 for p,row in b['reused_objects'].items():assert H((directory/('object'+str(list(b['source_sha256']).index(p))+'.o')).read_bytes())==row['sha256']
 for name,row in b['original_modules'].items():assert H((directory/name).read_bytes())==row['sha256']
 lines=(directory/'model.stdout').read_text().splitlines();assert len(lines)==9
 assert lines[0]=='SCIENCE88_ACTUAL_ROOT_DYNAMIC_POINT_CHANGED_FAILED_FORCING_SAME_WORKSPACE_RETRY_V1'
 assert [s.split() for s in lines if s.startswith('ACTUAL_BACKEND_CALL ')]==[['ACTUAL_BACKEND_CALL',str(i)] for i in [1,2,3,4]]
 assert lines[4]=='ACTUAL_CHANGED_FAILED_B_ROOT_AND_POINT_SURFACE_CAPTURED_ACCEPTED_A_RECEIPTS_CLEARED'
 assert lines[7]=='EXACT_ROOT_POINT_BASELINE_RETRY_AND_FRESH_WITNESSES 88 136'
 assert lines[8]=='BOUNDED_ROOT_POINT_WORKSPACE_RECONSTRUCTION_NOT_UNIVERSAL_PRIVATE_ROLLBACK'
 layout=json.loads(git('show',actor+':tests/nomacro_science88/WITNESS_LAYOUT_V1.json'))
 images={name:(directory/name).read_bytes() for name in ['baseline.bin','retry.bin','fresh.bin','base-before.bin','base-after.bin','failed-B.bin']}
 physical=validate_images(images,layout)
 assert lines[3].split()==['ACTUAL_ONE_NEWTON_REFUSAL','2',str(physical['actual_failed_backend_headcalc_calls']),'1','6601']
 bindings=json.loads(git('show',actor+':integration/nomacro-science88/UNCHANGED_ENERGY87_BINDINGS_V1.json'))
 code=RetainedArchive(bindings['pins']['code87']);meta=RetainedArchive(bindings['pins']['metadata87'])
 assert code.manifest['actual_admission']['M']==meta.manifest['actual_metadata_actors']['P']=='fd4d8fb4eff4258c9755ff6811e74c4c5bcd3f2e'
 assert meta.manifest['actual_metadata_actors']['M']==bindings['baseline']=='3290bedb0d90ef961809f564623807ab9eb84444'
 assert code.manifest['actual_admission']['whole_SWAP_energy_qualified'] is False
 r=dict(status='BOUNDED88_ROOT_DYNAMIC_POINT_CHANGED_FAILED_FORCING_SAME_WORKSPACE_RETRY_AND_PRISTINE_CONTROL_READ_PASS',actual_reader=actor,actual_producer=b['actual_source'],native_actor=native,optimization=b['optimization'],**physical,source_sha256=b['source_sha256'],raw_images={k:dict(bytes=len(v),sha256=H(v)) for k,v in images.items()},counts=dict(actual_backend_calls=4,actual_changed_root_one_Newton_refusals=1,exact_baseline_retry_fresh_pairs=3,exact_base_request_provider_pairs=1,accepted_local_cells_independently_read=2),actual_accepted_A_value_packet_cleared_after_failed_B=True,same_workspace_direct_retry_without_reset_or_restore=True,unchanged_complete_energy87_admission_reused=bindings,unmodified_old_heat_periods_repeated=False,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',universal_private_rollback_qualified=False,runtime_robustness_qualified=False,excluded_pair_actual_selections=0)
 assert actor==scope();output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k not in ['source_sha256','raw_images','unchanged_complete_energy87_admission_reused']}))

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.directory.resolve(),a.output.resolve())
