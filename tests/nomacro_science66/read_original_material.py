"""Read retained actual E52 material observations; no original period replay."""
import argparse,hashlib,io,json,struct,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from app.soil_energy08.protocol import read_request
BASE='2083ea288626197d2f3f615e3224aa5aa1ec5709';DATA='bbad2b6a9faa629100659407421f292c31e3dadb';SCI='5a6cca5101a367dc150415be4cdf028b88e595eb'
H=lambda b:hashlib.sha256(b).hexdigest();bits=lambda v:struct.pack('>d',v).hex().upper()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def main(output):
 actual=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
 paths=['app/soil_energy08/protocol.py','app/soil_energy08/packet.f90','app/soil_energy52/runtime.f90','src/process/mod_linear_mixture_sensible_storage.f90']
 for p in paths:assert git('show','HEAD:'+p)==git('show',BASE+':'+p)==git('show',SCI+':'+p)
 ixpath='integration/nomacro-energy52/RAW/ENERGY52_APPLICATION_NATIVE_RAW_V1.zip.parts.json';ixraw=git('show',DATA+':'+ixpath);ix=json.loads(ixraw);parts=[]
 for pin in ix['parts']:
  b=git('show',DATA+':'+pin['path']);assert len(b)==pin['bytes'] and H(b)==pin['sha256'];parts.append(b)
 raw=b''.join(parts);assert len(raw)==ix['bytes'] and H(raw)==ix['sha256'];outer=zipfile.ZipFile(io.BytesIO(raw));assert outer.testzip() is None;mf=json.loads(outer.read('MANIFEST.json'));assert mf['scientific_actor']==SCI
 routes=[];keys=['reference','water_cp','gas_cp','dz','porosity','solid']
 for name,pin in mf['original_HTTP'].items():
  b=outer.read(name);assert len(b)==pin['bytes'] and H(b)==pin['sha256'];z=zipfile.ZipFile(io.BytesIO(b));member='full/original/energy52-soil-parents.txt';body=z.read(member);lines=iter(body.decode().splitlines());header=next(lines).split();assert header==['SOIL_PARENT52','1','1','0','0'];q=read_request(lines)
  assert len(q['dz'])==34 and not any(q[k] for k in ['phase_change_active','vapor_active','snow_active','macro_active','mechanical_active'])
  material={k:q[k] for k in keys};routes.append(dict(original_HTTP=name,member=member,member_sha256=H(body),actual_source=SCI,material=material))
 assert len(routes)==4 and all(r['material']==routes[0]['material'] for r in routes)
 m=routes[0]['material'];seed=json.loads(git('show','HEAD:integration/nomacro-science66/INPUTS/original_warm_day1_seed.json'))['original_receipt']['receipt']
 assert m['porosity']==seed['theta_sat'] and m['dz']==seed['dz_cm'] and m['reference']==0
 rho_g=1.2;cpw=m['water_cp']*1000;cpg=m['gas_cp']*1e6/rho_g
 converted=dict(background_capacity_J_m2_K=[c*d*1e4 for c,d in zip(m['solid'],m['dz'])],water_cp_J_kg_K=cpw,gas_density_kg_m3=rho_g,gas_cp_J_kg_K=cpg)
 conversion=dict(original_solid='J/cm3/K',background='solid*dz_cm*10000 J/m2/K',original_water_cp='J/cm3/K',water_cp='original_water_cp*1000 J/kg/K for rho_w=1000kg/m3',original_gas_cp='J/cm3/K',dry_gas='original_gas_cp*1e6 J/m3/K divided by explicitly declared rho_g=1.2kg/m3; rigid constant-density displacement only',original_conductance='NOT_REUSED_AS_A_NEW_B1_TRAJECTORY_CONDUCTIVITY; it is an interval observation with its own original state/time')
 report=dict(status='FOUR_RETAINED_ORIGINAL_WARM_MATERIAL_OBSERVATIONS_IDENTICAL_AND_BOUND_TO_DAY1_GEOMETRY',actual_reader=actual,original_scientific_actor=SCI,
  original_data=DATA,original_index_path=ixpath,original_index_sha256=H(ixraw),actual_whole_raw_sha256=H(raw),routes=routes,
  source_inventory={p:H(git('show',BASE+':'+p)) for p in paths},original_material_four_contexts_exact=True,all_34_original_porosity_and_geometry_values_match_day1_seed=True,
  selected_unit_mapping=conversion,converted_material=converted,converted_background_binary64=[bits(v) for v in converted['background_capacity_J_m2_K']],
  selected_density_role='Explicit model parameter, not a measured original gas density',new_B1_conductivity_model_qualified=False,
  compiler_executions=0,model_executions=0,original_periods_reexecuted=0,old_closed_owner_executed=False,new_physical_coupling_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 assert actual==git('rev-parse','HEAD').decode().strip();output.write_text(json.dumps(report,indent=2)+'\n');print(report['status'])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);main(p.parse_args().output)
