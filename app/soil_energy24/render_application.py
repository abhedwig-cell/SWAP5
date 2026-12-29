"""Checked derivative of the public instantaneous adapter, with a distinct model identity."""
import subprocess
from app.soil_energy24.render_original import ROOT,BASE,transform
def render():
 source=subprocess.check_output(['git','cat-file','blob',BASE+':app/soil_energy22/original_project.py'],cwd=ROOT)
 pairs=[
 ('from app.soil_energy22 import render','from app.soil_energy24 import render_original as render',1),
 ("'app/soil_energy22/original_surface.f90']","'app/soil_energy24/original_surface.f90','app/soil_energy24/integral_witness.f90']\nSOURCE_PATHS.insert(0,'app/soil_energy24/canopy_state.f90')",1),
 ("original-daily-simple-crop-instantaneous-interception-energy22-v1","original-daily-simple-crop-finite-rutter-water-energy24-v1",1),
 ("('soil_energy17','soil_energy22')","('soil_energy17','soil_energy22','soil_energy24')",1),
 ('Energy22','Energy24',source.decode().count('Energy22')),
 ("len(lines)!=5 or lines[0].strip()!='ENERGY22_INSTANTANEOUS_WET_SIMPLE_CROP_V1'","len(lines)!=6 or lines[0].strip()!='ENERGY24_FINITE_RUTTER_WATER_SIMPLE_CROP_V1'",1),
 ("bounds=list(map(float,lines[4].split()))","bounds=list(map(float,lines[4].split()));initial=float(lines[5])",1),
 ('not all(math.isfinite(x) for x in donor+reservoir+bounds) or bounds[0]<0 or bounds[1]<=bounds[0]','not all(math.isfinite(x) for x in donor+reservoir+bounds+[initial]) or bounds[0]<0 or bounds[1]<=bounds[0] or initial<bounds[0] or initial>bounds[1]',1),
 ('complete five-row','complete six-row',1),
 ('    component_receipt=recover(output,opt,H(compiler.read_bytes()))', '''    if components:
        prior=json.loads((components/'BUILD.json').read_bytes())
        assert prior['compiler_sha256']==H(compiler.read_bytes()) and prior['optimization']==opt
        for path in COMPONENT_PATHS:assert prior['sources'][path]==H((ROOT/path).read_bytes())
        component_receipt=json.loads(json.dumps(prior['reused_component_receipt']))
        for name,pin in component_receipt['objects'].items():
            body=(components/name).read_bytes();assert H(body)==pin;(output/name).write_bytes(body)
        component_receipt.update(production_compiles=0,commands=[],reused_actual_BUILD_sha256=H((components/'BUILD.json').read_bytes()))
    else:component_receipt=recover(output,opt,H(compiler.read_bytes()))''',1),
 ("from app.soil_energy22.render_interception import source as corrected_meteo","from app.soil_energy24.render_interception import source as corrected_meteo",1),
 ('energy22_temperature','energy24_temperature',3),
 ('energy22-donor','energy24-donor',4),
 ("'-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature'","'-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature','-Wl,--wrap=__mod_integral_MOD_integral'",1),
 ("native_magic='S5IC2201',additional_heat_native_bytes=0","native_magic='S5FW2401',additional_heat_native_bytes=8",1),
 ("'SWAP5_ENERGY22':'1'","'SWAP5_ENERGY24':'1'",1),
 ]
 return transform(source,pairs,'Distinct six-row finite Rutter application, exact checked source pair, actual integral wrapper, original B1 retained')
if __name__=='__main__':
 import json
 body,inverse=render();(ROOT/'app/soil_energy24/original_project.py').write_bytes(body);print(json.dumps(dict(bytes=len(body),inverse=inverse['complete_inverse'])))
