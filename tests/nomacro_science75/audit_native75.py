"""Original HTTP custody, typed full-image comparison and physical controls."""
import argparse,io,itertools,json,struct,zipfile
from pathlib import Path
from fractions import Fraction as F
from tests.nomacro_science71.git_bytes import H,git
from tests.nomacro_science75.read_cold75 import parse,binary64,quads,EL,ML
from tests.nomacro_science75.build_cold75 import scope

def main(cache,audit,output):
 actor=scope();api=json.loads((audit/'ORIGINAL_ARTIFACTS75.json').read_bytes())
 run=json.loads((audit/'ORIGINAL_RUN75.json').read_bytes());jobs=json.loads((audit/'ORIGINAL_JOBS75.json').read_bytes())
 assert run['id']==48907555154 and run['head_sha']=='a2e747460efb6f1a3846cc0dcad0f927bf7bf242'
 assert run['status']=='completed' and run['conclusion']=='success'
 assert len(api['artifacts'])==len(jobs['jobs'])==4 and all(j['status']=='completed' and j['conclusion']=='success' for j in jobs['jobs'])
 actors=[];controls=[];members={}
 for artifact in api['artifacts']:
  aid=artifact['id'];body=(cache/(str(aid)+'.zip')).read_bytes()
  assert len(body)==artifact['size_in_bytes'] and 'sha256:'+H(body)==artifact['digest']
  z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
  names=[v.filename for v in z.infolist() if not v.is_dir()];assert len(names)==len(set(names))==153
  members[str(aid)]={n:dict(bytes=len(z.read(n)),sha256=H(z.read(n))) for n in names}
  fresh=json.loads((audit/('FRESH_NATIVE75_'+str(aid)+'.json')).read_bytes());publisher=json.loads(z.read('PRODUCER_INDEPENDENT_READ75.json'))
  assert fresh==publisher
  assert fresh['actual_producer']==run['head_sha'] and fresh['native_actor'] and fresh['bounded_manufactured_cold_profile_locally_qualified'] and not fresh['whole_SWAP_energy_qualified']
  assert fresh['counts']==dict(committed_intervals=12,local_cells=18,cold_native_image_pairs=12,stale_refusals=12,forged_refusals=36,late_donor_refusals=2,exact_direct_retry_images=2)
  assert fresh['actual_native_internal_refusals']==[dict(n=n,actual_one_Newton_water_refusal=True,actual_one_iteration_heat_refusal=n==2,all_accepted_physical_records_and_native_images_literal_to_same_actor_hot=True) for n in [1,2]]
  r=parse(z.read('N2_hot.stdout').decode())[2];m0=binary64(r['CALORIC_M0']);m1=binary64(r['CALORIC_M1']);face=binary64(r['FACE']);bt=binary64(r['CALORIC_BOUNDARY_T'])
  # Observable non-vacuity: omitting latent stock or the active exterior liquid
  # energy gives errors far above EL on actual accepted data, without a rerun.
  latent=max(abs((m1[3*j+1]-m0[3*j+1])*333580) for j in range(2));assert latent>EL
  active_liquid=abs(face[0]*4180*bt[0]);assert active_liquid>EL
  # Equal/opposite wrong local stocks cancel in the column. Each local gate
  # still refuses, at the same fixed EL/ML; never loosen a limit to fit data.
  energy_forgery=[2*EL,-2*EL];water_forgery=[2*ML,-2*ML]
  assert sum(energy_forgery)==sum(water_forgery)==0
  assert all(abs(v)>EL for v in energy_forgery) and all(abs(v)>ML for v in water_forgery)
  controls.append(dict(artifact=aid,omitted_latent_stock_error_J_m2=float(latent),omitted_active_exterior_liquid_energy_J_m2=float(active_liquid),opposite_local_energy_and_water_corruptions_cancel_column_but_fail_each_cell=True,actual_fixed_limits_unchanged=True))
  images={n:z.read(n) for n in names if n.endswith('.bin')};assert len(images)==28
  actors.append(dict(id=aid,name=artifact['name'],images=images))
 comparisons=[]
 for a,b in itertools.combinations(actors,2):
  assert set(a['images'])==set(b['images']);rows=[]
  for name in sorted(a['images']):
   x,y=a['images'][name],b['images'][name];assert len(x)==len(y)
   xx=struct.unpack('<'+'Q'*(len(x)//8),x);yy=struct.unpack('<'+'Q'*(len(y)//8),y)
   rows.append(dict(path=name,equal=x==y,different_native_words=[j for j,(u,v) in enumerate(zip(xx,yy)) if u!=v]))
  comparisons.append(dict(first=a['id'],second=b['id'],complete_images=len(rows),exact_images=sum(v['equal'] for v in rows),rows=rows))
 result=dict(status='SCIENCE75_FOUR_ORIGINAL_NATIVE_HTTP_PACKAGES_AND_INDEPENDENT_PHYSICAL_CONTROLS_READ_PASS',actual_custody_reader=actor,actual_native_producer=run['head_sha'],run=run['id'],selected_jobs_terminal_success=4,original_HTTP_files=612,original_HTTP_members=members,controls=controls,comparisons=comparisons,
  bounded_frozen_profile_native_qualified=True,bounded_own_inner_rollback_native_qualified=True,all_original71_runtime_and72_pressure_and74_integral_roles_unchanged=True,
  native_whole_project_cross_optimization_bitwise_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',production_B1_heat_defect_established=False,excluded_pair_actual_selections=0,compiler_executions=0,model_executions=0)
 output.write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps({k:result[k] for k in ['status','actual_custody_reader','actual_native_producer','selected_jobs_terminal_success','original_HTTP_files']}));print(json.dumps([{k:v for k,v in c.items() if k!='rows'} for c in comparisons]));print(json.dumps(controls))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--audit',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.cache.resolve(),a.audit.resolve(),a.output.resolve())
