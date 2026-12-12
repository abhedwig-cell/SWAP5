"""Fresh independent reads of original HTTP artifacts; no model/compiler replay."""
import argparse,copy,hashlib,json,subprocess,sys,zipfile
from pathlib import Path,PurePosixPath
from decimal import Decimal as D
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science66.read_joint import main as fresh_read,state
H=lambda b:hashlib.sha256(b).hexdigest();ACTOR='c4658db6ae70c5cb3d1e5cabea44ac0d2e658a1d';RUN=48734062066
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def input_boundary(folder):
 seed=json.loads(git('show',ACTOR+':integration/nomacro-science66/INPUTS/original_warm_day1_seed.json'))['original_receipt']['receipt']
 material=json.loads(git('show',ACTOR+':integration/nomacro-science66/ORIGINAL_MATERIAL_OBSERVATION_V1.json'))['converted_material']
 decoded=json.loads(git('show',ACTOR+':integration/nomacro-science66/INPUT_DECODER_LOCAL_RESULT_V1.json'))['materials']
 a=state((folder/'N34/hot/step-1-before.bin').read_bytes())
 assert a['time']==seed['time'] and a['head']==seed['pressure_head_cm'] and a['theta']==seed['theta']
 assert [c['temperature'] for c in a['thermal']['soil']['cell']]==seed['temperature_C']
 lines=(folder/'N34/hot/joint66.txt').read_text().splitlines();observed=0
 for line in lines:
  fields=line.split()
  if not fields or fields[0] not in ['MATERIAL','HYDRAULIC']:continue
  j=int(fields[1])-1;values=list(map(float,fields[2:]));m={k:v['actual_value'] for k,v in decoded[0 if j<14 else 1].items()}
  if fields[0]=='MATERIAL':
   assert values==[seed['dz_cm'][j],material['background_capacity_J_m2_K'][j],m['ORES'],m['OSAT'],1000.,material['water_cp_J_kg_K'],material['gas_density_kg_m3'],material['gas_cp_J_kg_K']]
  else:assert values==[m['ORES'],m['OSAT'],m['KSATFIT'],m['ALFA'],m['LEXP'],m['NPAR'],1.-1./m['NPAR']]
  observed+=1
 assert observed==68
 return dict(original_H_theta_T_time_geometry_and_decoded_hydraulic_material_exact=True,all_34_original_cells_preserved=True,
   original_field_trajectory_equivalence_claimed=False,declared_bottom2_and_constant_conductance_fixture=True)
def main(cache,output):
 actual=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
 manifest=json.loads((cache/'DOWNLOAD_MANIFEST.json').read_bytes());runs=json.loads((cache/'ORIGINAL_RUNS66.json').read_bytes())['workflow_runs'];jobs=json.loads((cache/'ORIGINAL_JOBS66.json').read_bytes())['jobs']
 assert len(runs)==1 and runs[0]['id']==RUN and runs[0]['status']=='completed' and runs[0]['conclusion']=='success'
 assert len(jobs)==4 and all(j['run_id']==RUN and j['status']=='completed' and j['conclusion']=='success' for j in jobs)
 assert len(manifest['artifacts'])==4
 rows=[];hosts={};counts=dict(accepted=0,water_refusal=0,late_heat_refusal=0,native_refusal=0)
 for artifact in manifest['artifacts']:
  assert artifact['workflow_run']['head_sha']==ACTOR and artifact['workflow_run']['id']==RUN
  raw=(cache/(str(artifact['id'])+'.zip')).read_bytes();assert len(raw)==artifact['size_in_bytes'] and H(raw)==artifact['digest'][7:]
  destination=cache/'materialized'/str(artifact['id']);destination.mkdir(parents=True,exist_ok=False)
  member_pins={}
  with zipfile.ZipFile(cache/(str(artifact['id'])+'.zip')) as z:
   assert z.testzip() is None
   for info in z.infolist():
    p=PurePosixPath(info.filename);assert not p.is_absolute() and '..' not in p.parts and '\\' not in info.filename and ':' not in info.filename
    if info.is_dir():continue
    b=z.read(info.filename);target=destination.joinpath(*p.parts);target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b)
    member_pins[info.filename]=dict(bytes=len(b),sha256=H(b))
  source=json.loads((destination/'SOURCE66.json').read_bytes());result=json.loads((destination/'RESULT66.json').read_bytes())
  assert source['actual_source']==result['actual_source']==ACTOR and source['qualified_local_model_exact']
  for path,pin in source['source_snapshot_sha256'].items():
   b=(destination/'SOURCE_SNAPSHOT'/path).read_bytes();assert H(b)==pin and b==git('show',ACTOR+':'+path)
  folder=destination/'compiled';build=json.loads((folder/'BUILD.json').read_bytes())
  assert build['actual_source']==ACTOR and build['reused_core_objects']==0 and len([e for e in build['events'] if e['kind']=='compile'])==35
  boundary=input_boundary(folder);reports={}
  for n in [2,4,34]:
   target=output.parent/f'HTTP{artifact["id"]}_N{n}_FRESH_READ66.json';fresh_read(folder,target,n);r=json.loads(target.read_bytes())
   producer=json.loads((destination/f'PRODUCER_READ_N{n}.json').read_bytes());a=copy.deepcopy(r);b=copy.deepcopy(producer)
   assert a.pop('actual_reader')==actual and b.pop('actual_reader')==ACTOR and a==b
   reports[str(n)]=r
   for k,v in r['counts'].items():counts[k]+=v
  host='windows' if 'windows-latest' in artifact['name'] else 'ubuntu';opt=result['optimization'];assert opt in ['O0','O2']
  hosts.setdefault(host,{})[opt]=folder
  rows.append(dict(artifact=artifact,reports=reports,original_input_boundary=boundary,actual_member_sha256=member_pins))
 assert set(hosts)=={'windows','ubuntu'}
 for host,variants in hosts.items():
  assert set(variants)=={'O0','O2'}
  for n in [2,4,34]:
   for p in (variants['O0']/('N'+str(n))).rglob('*.bin'):
    assert p.read_bytes()==(variants['O2']/p.relative_to(variants['O0'])).read_bytes(),('Host O0/O2 full native mismatch',host,n,p)
 assert counts==dict(accepted=108,water_refusal=108,late_heat_refusal=108,native_refusal=168)
 assert actual==git('rev-parse','HEAD').decode().strip()
 r=dict(status='NATIVE_FOUR_BOUNDED_N2_N4_N34_FULL_ENERGY_OWN_NATIVE_ROLLBACK_INDEPENDENTLY_READ',actual_native_actor=ACTOR,actual_reader=actual,
   run_id=RUN,routes=rows,counts=counts,actual_component_processes=24,full_own_native_bytes=[816,992,3632],all_own_cold_exact=True,
   O0_O2_full_native_exact_on_each_host=True,cross_host_native_equality_claimed=False,native_four_bounded_N2_N4_N34_qualified=True,
   original_34_cell_input_boundary_exact=True,original_B1_heat_defect_established=False,whole_SWAP_energy_qualified=False,
   universal_private_state_rollback_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0,
   reader_model_executions=0,reader_compiler_executions=0)
 output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='routes'}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.cache,a.output)
