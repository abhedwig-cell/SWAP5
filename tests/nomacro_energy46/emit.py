"""Read exact retained E16 water inputs; no original model period execution."""
import argparse,copy,hashlib,io,json,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from app.soil_energy08.protocol import frames
H=lambda b:hashlib.sha256(b).hexdigest();DATA='3855c56fd53bc804511a314b3e849be69b36f145';PATH='integration/nomacro-energy16/RAW/ENERGY16_RAW_V1.zip';SHA='414f71979cf316ffe84e4ba027a935f20210204239ac15fde6b76b9c1f31f63b';HTTP='16125310068';HTTP_SHA='5a458de40ee5425c189f97f52409e4422ffece0d777f237edbf2f1edc7cbba2d'
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def emit(output):
 assert not git('status','--porcelain=v1','--untracked-files=all');output.mkdir(exist_ok=False);body=git('cat-file','blob',DATA+':'+PATH);assert H(body)==SHA;raw=zipfile.ZipFile(io.BytesIO(body));assert raw.testzip() is None;native=raw.read('audit/'+HTTP+'.zip');assert H(native)==HTTP_SHA;z=zipfile.ZipFile(io.BytesIO(native));assert z.testzip() is None
 trace=z.read('qualification/native/full/original/energy08-trace.txt');surface=z.read('qualification/native/full/original/energy16-surface.txt');records=list(frames(zipfile.Path(z,'qualification/native/full/original/energy08-trace.txt')));skins=[list(map(float,row.split()[1:])) for row in surface.decode().splitlines()];assert len(records)==len(skins)==81 and len(records[0][2]['dz'])==34
 cut=next(i for i,row in enumerate(records) if row[0]>=records[0][0]+1-1e-8);assert cut==52;refusal=1+next(i for i,row in enumerate(records) if row[1]==max(p[1] for p in records));assert refusal>=3
 contract=(ROOT/'tests/nomacro_energy46/CONTRACT_PROSPECTIVE_V1.json').read_bytes();binding=dict(model='retained-water34-explicit-bare-thermal46-v1',water_data=DATA,water_archive_sha256=SHA,original_HTTP_id=int(HTTP),original_HTTP_sha256=HTTP_SHA,original_trace_sha256=H(trace),original_surface_sha256=H(surface),contract_sha256=H(contract),original_water_source='f9a27900618b5a13aec250801f22122be256fc56',compiled_heat_source='bfbc097e450ef717e86bd18707116e056f74c236',raw_SW_J_m2_day=18000000,explicit_LWdown_J_m2_day=25920000,albedo=.15,emissivity=.98,sigma=5.67e-8,old_original_periods_executed=0,new_public_runtime_not_inferred=True)
 identity=H(json.dumps(binding,sort_keys=True,separators=(',',':')).encode());lines=[f'{len(records)} {cut} {refusal}',identity];cases=[]
 def vec(x):return ' '.join(format(float(v),'.17e') for v in x)
 def flags(x):return ' '.join(str(int(v)) for v in x)
 def packet(c):
  n=len(c['dz']);rows=[str(n)+' '+vec([c['reference'],c['water_cp'],c['gas_cp']])]
  for k in ['dz','porosity','solid','water0','water1','temperature0']:rows.append(vec(c[k]))
  rows.append(vec(c['conductance']))
  for k in ['water_face','gas_face','water_in','water_out','gas_in','gas_out','water_source_t','gas_source_t']:rows.append(vec(c[k]))
  for i in range(n):rows.append(flags([c['water_source_available'][i],c['gas_source_available'][i]]))
  for k in ['water_boundary_t','gas_boundary_t']:rows.append(vec(c[k]))
  for k in ['water_boundary_available','gas_boundary_available']:rows.append(flags(c[k]))
  for k in ['heat_into','contact','contact_t']:rows.append(vec(c[k]))
  for k in ['heat_available','contact_available']:rows.append(flags(c[k]))
  rows.append(flags([c[k] for k in ['phase_change_active','vapor_active','snow_active','macro_active','mechanical_active']]))
  return rows
 previous=None
 for i,((clock,dt,c,old),v) in enumerate(zip(records,skins),1):
  assert v[:2]==[clock,dt] and old['produced'];assert not any(c[k] for k in ['phase_change_active','vapor_active','snow_active','macro_active','mechanical_active']);assert v[8]==0 and v[11]==0 and c['water_face'][0]==-v[10] and c['contact'][0]==v[7] and c['gas_face']==[0]*35
  if previous is not None:assert previous==c['water0']
  previous=c['water1'];atmos=[18000000*dt,25920000*dt,86400*dt,.15,.98,5.67e-8,v[6]*10000,v[4]];water=[v[8],v[9],v[10],v[11],v[7]]
  lines += [vec([clock,dt]),vec(atmos),vec(water),*packet(c)];cases.append(dict(index=i,clock=clock,dt=dt,original_request=c,original_surface=v,atmosphere=atmos,bare_water=water))
 data=('\n'.join(lines)+'\n').encode();(output/'INPUT.dat').write_bytes(data);(output/'CASES.json').write_text(json.dumps(cases,indent=2)+'\n');result=dict(status='EXACT_RETAINED_ORIGINAL_WATER_FRAMES_NEW_THERMAL_INPUT_CONTROL_EMITTED_NOT_EXECUTED',actual_emission_source=git('rev-parse','HEAD').decode().strip(),input_binding=identity,binding=binding,frames=81,nodes=34,cold_cut_after_frame=cut,refusal_frame=refusal,input_sha256=H(data),cases_sha256=H((output/'CASES.json').read_bytes()),compiler_executions=0,model_periods_executed=0,excluded_pair_actual_selections=0);(output/'EMITTED46.json').write_text(json.dumps(result,indent=2)+'\n');print(result);return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();emit(a.output.resolve())
