"""Current coupled Shared/full-phase heat flag and unchanged legacy controls."""
import argparse,hashlib,json
from pathlib import Path

def main():
 p=argparse.ArgumentParser();p.add_argument('out',type=Path);a=p.parse_args();a.out.mkdir(exist_ok=True)
 here=Path(__file__).resolve().parent;harness=here/'ground_one_newton_run.py';text=harness.read_text()
 text=text.replace(" driver_name=Path(extra[-1]).name\n", " driver_name=Path(extra[-1]).name\n extra.append(app+'mod_operational_b2_ground_pond.f90')\n",1)
 text=text.replace("[extra[0],extra[1],app+'tests/'+driver_name]", "[extra[0],extra[1],app+'tests/'+driver_name,app+'mod_operational_b2_ground_pond.f90']",1)
 anchor=" for src in sources:shutil.copyfile(src,frozen/src.name)\n"
 text=text.replace(anchor," for name in ['mod_b2_canopy_capacity_release.f90','mod_operational_b2_ground_pond.f90']:\n  q=next(s for s in sources if s.name==name);sources.remove(q);sources.insert(next(j for j,s in enumerate(sources) if s.name=='mod_operational_b2_ground_callback.f90'),q)\n"+anchor,1)
 anchor="  load('shared_probe',frozen/'shared_probe_patch.py').patch_shared(shared)\n"
 extra="""  pond=load('pond',ROOT/app/'ground_pond_patch.py');warm=load('warm',ROOT/app/'warm_unponded_interface_patch.py')
  pond.patch_shared(shared);pond.patch_callback(frozen/'mod_operational_b2_ground_callback.f90');pond.patch_ground_wrapper(g)
  warm.patch_pool(frozen/'mod_b2_surface_phase_pool.f90');warm.patch_callback(frozen/'mod_operational_b2_ground_callback.f90');warm.patch_shared(shared)
"""
 assert text.count(anchor)==1;text=text.replace(anchor,anchor+extra)
 anchor=' driver=frozen/driver_name\n'
 text=text.replace(anchor,anchor+" s=driver.read_text().replace(' use mod_b2_shared_surface_energy',' use mod_operational_b2_ground_pond\\n use mod_b2_shared_surface_energy',1).replace(' integer::i',' type(ground_pond_owner_t)::owner\\n type(ground_pond_snapshot_t)::snapshot\\n type(ground_pond_projection_t)::projection\\n integer::st\\n integer::i',1)\n s=s.replace(' r%sw_down=1d8',COMBINED+'\\n r%sw_down=1d8',1);driver.write_text(s,newline='\\n')\n",1)
 # The assembled harness has literal Python newline escapes, not source-line breaks.
 text=text.replace("\\\\n", "\\n")
 report={'scope':'COUPLED_NATIVE_COMPONENT_NO_HEADCALC_OR_FIELD_ADMISSION','runs':[]}
 for opt in ['O0','O2']:
  ns=dict(__file__=str(harness),__name__='warm_coupled',COMBINED=COMBINED);exec(compile(text,str(harness),'exec'),ns)
  out=a.out/opt;ns['run'](out,opt,numerical=True)
  old=Path('C:/Users/Veldh012/SWAP5-work/01a27a0c-edd8-7c51-aa55-d41b0ef63f68-065da384/point-coordinate-component')/(opt+'-candidate')/'physical.dat'
  actual=(out/'physical.dat').read_bytes();prior=old.read_bytes();assert actual[:len(prior)-8]==prior[:-8]
  report['runs'].append({'opt':opt,'returncode':0,'legacy_positive_bytes_exact':len(prior)-8,'receipt':str(out/'receipt.json')})
  (a.out/'CHECKS.json').write_text(json.dumps(report,indent=2)+'\n')
 report['status']='PASS_O0_O2';(a.out/'CHECKS.json').write_text(json.dumps(report,indent=2)+'\n')

COMBINED="""
 r=b2_surface_request_t();g=b2_phase_pool_state_t();c=b2_phase_pool_state_t();incoming=b2_phase_pool_forcing_t()
 call initialize_empty_ground_pond(owner,p,repeat('c',64),1,0d0,0d0,0d0,st)
 if(st/=GP_OK)error stop 'combined native origin'
 call observe_ground_pond(owner,0d0,0d0,0d0,snapshot,projection,st)
 call ground_pond_snapshot_state(snapshot,g,projection,st)
 r%operational_combined_pond=.true.;allocate(r%operational_pond_origin);r%operational_pond_origin=snapshot
 r%experimental_enabled=.true.;r%caloric_mode=.true.;r%caloric_inputs_available=.true.
 r%ra=50;r%rb=50;r%rf=150;r%stomatal=100
 r%seconds=900;r%air_c=15;r%air_q=.005d0;r%sw_down=300;r%lw_down=340
 r%heat_conductance=12;r%heat_intercept_c=8;r%hydraulic_capacity_mm=.5d0
 r%hydraulic%active_nodes=1;r%hydraulic%pressure_head=[-500d0];r%hydraulic%water_content=[.3d0];r%root_donor_c=[10d0]
 r%boesten_parameters%cofred=.54d0
 call trial_operational_ground_one_newton(p,g,c,r,y,ground,canopy,drain,ok,incoming,info)
 if(.not.ok.or..not.y%operational_ground%canonical_vapor_heat)error stop 'canonical warm coupled heat row'
 if(.not.ground%ledger%admissible.or.abs(info%energy_residual_j_m2)>1d-5*r%seconds)error stop 'canonical FULL caloric gate'
 if(info%soil_vapor_mm<=0.or.info%surface_liquid_vapor_mm/=0)error stop 'explicit soil vapor origin'
 print *, 'PASS_COMBINED_CANONICAL_HEAT',info%energy_residual_j_m2,y%temperature
"""
if __name__=='__main__':main()
