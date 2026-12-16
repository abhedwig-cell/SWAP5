"""Explicit, reversible E21-to-E22 binding; original sources remain preserved."""
import hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];BASE='8bbe16b51e120527b56809f884e9ebe76083215b';H=lambda b:hashlib.sha256(b).hexdigest()

def generate(path):
 original=subprocess.check_output(['git','cat-file','blob',BASE+':app/soil_energy21/'+path],cwd=ROOT).decode().replace('\r\n','\n');text=original;changes=[]
 def replace(old,new,count=1):
  nonlocal text
  assert text.count(old)==count,(path,old,text.count(old),count);text=text.replace(old,new);changes.append(dict(old=old,new=new,count=count))
 # New explicitly named model, native identity and files; no closed E21 edit.
 for old,new in [('energy21','energy22'),('Energy21','Energy22'),('ENERGY21','ENERGY22'),('surface21','surface22'),('E21_','E22_'),('S5EC2101','S5IC2201')]:
  if text.count(old):replace(old,new,text.count(old))
 if path=='original_surface.f90':
  replace('ORIGINAL21_INPUT','ORIGINAL22_INPUT')
  replace('E22_DOMAIN=2101,E22_WATER=2102,E22_CONFIGURATION=2103','E22_DOMAIN=2201,E22_WATER=2202,E22_CONFIGURATION=2203')
  replace('soil_canopy20_result_t,trial_soil_canopy20','soil_canopy20_result_t,soil_canopy22_request_t,soil_canopy22_result_t,trial_soil_canopy22')
  replace(' integer,save::input_trace=0,input_trial_sequence=0',' integer,save::input_trace=0,input_trial_sequence=0\n real(real64),save::wet_trace(6)=0d0')
  replace('swetr,swmetdetail','swetr,swmetdetail,swrain')
  replace('nraidt,grai,aintcdt,aintc,wfrac','nraidt,grai,aintcdt,aintc,wfrac,graidt')
  replace('use mod_irrigation,only:nird','use mod_irrigation,only:nird,gird')
  replace('  type(soil_canopy20_request_t)::request','  type(soil_canopy20_request_t)::request\n  type(soil_canopy22_request_t)::wet_request\n  type(soil_canopy22_result_t)::wet_result\n  real(real64)::water_error,water_scale')
  replace('atmosphere=0d0;status=E22_CONFIGURATION','atmosphere=0d0;wet_trace=0d0;status=E22_CONFIGURATION')
  replace('qrosum,aintcdt,aintc,wfrac,pond,pondm1,epd,lai,vcover,tav,tmn,tmx','qrosum,aintcdt,aintc,wfrac,pond,pondm1,epd,lai,vcover,tav,tmn,tmx,graidt,gird,nraidt,nird,bulk_inlet_temperature,runon,runots,reva')
  replace('if(swetr/=0.or.swmetdetail/=0.or.swdivide/=1)return','if(swetr/=0.or.swmetdetail/=0.or.swdivide/=1.or.swrain/=0)return')
  start=text.index('  ! Instantaneous interception laws');end=text.index('  if(any(.not.ieee_is_finite([pond,pondm1,epd])))',start)
  replace(text[start:end],'''  ! Original instantaneous Braden/Gash only; no finite Rutter storage.
  if(sw_inter<0.or.sw_inter>2)return
  if(sw_inter==0.and.fl_cropemergence)return
  if(any(.not.ieee_is_finite([aintcdt,aintc,wfrac,graidt,gird,nraidt,nird])))return
  if(any([aintcdt,aintc,wfrac,graidt,gird,nraidt,nird]<0d0).or.wfrac>1d0)return
  if(aintcdt/=aintc)return
  if(graidt/=grai)return
  ! Fresh gross/net/interception volume check, never a balancing remainder.
  water_error=(graidt+gird-nraidt-nird-aintcdt)*dt
  water_scale=(graidt+gird+nraidt+nird+aintcdt)*dt
  if(abs(water_error)>min(1d-10,128d0*epsilon(1d0)*water_scale))return
''')
  replace('if(lai/=0d0.or.vcover/=0d0.or.qrosum/=0d0.or.any(qrot(1:n)/=0d0))return','if(lai/=0d0.or.vcover/=0d0.or.qrosum/=0d0.or.any(qrot(1:n)/=0d0).or.aintcdt/=0d0)return')
  replace('  request%dry_massless_domain_declared=.true.\n  call trial_soil_canopy20(request,result);status=result%status','''  request%dry_massless_domain_declared=.false.
  wet_request%coupled=request
  wet_request%interception_in=aintcdt*dt;wet_request%interception_vapor=aintcdt*dt
  wet_request%rain_temperature=bulk_inlet_temperature
  wet_request%actual_interception_owned=.true.;wet_request%rain_donor_available=.true.
  wet_request%instantaneous_warm_massless_leaf_declared=.true.
  call trial_soil_canopy22(wet_request,wet_result);status=wet_result%status
  if(.not.wet_result%produced)return
  result=wet_result%coupled
  wet_trace=[wet_request%interception_in,wet_request%interception_vapor,bulk_inlet_temperature, &
   wet_result%canopy%interception_mass_residual,wet_result%canopy%intercepted_rain_energy,wet_result%canopy%intercepted_vapor_energy]''')
  replace('  flush(unit)','  write(unit,\'(*(es26.17e3,1x))\')wet_trace\n  flush(unit)')
 elif path=='render.py':
  replace("'ENERGY22_DRY_SIMPLE_CROP_V1'","'ENERGY22_INSTANTANEOUS_WET_SIMPLE_CROP_V1'")
 elif path=='original_project.py':
  replace("MODEL='original-daily-simple-crop-dry-massless-energy22-v1'","MODEL='original-daily-simple-crop-instantaneous-interception-energy22-v1'")
  replace("'ENERGY22_DRY_SIMPLE_CROP_V1'","'ENERGY22_INSTANTANEOUS_WET_SIMPLE_CROP_V1'")
  replace("    lines=forcing.read_text",r'''    if inputs.one(text,'SWRAIN',r'[+-]?\d+')!='0':raise ValueError('Energy22 requires daily original rainfall mode0')
    lines=forcing.read_text''')
  start=text.index('    reused={};component_receipt=None;component_provenance=None');end=text.index('    adapter,adapter_identity=',start)
  replace(text[start:end],'''    from app.soil_energy22.components import recover
    component_receipt=recover(output,opt,H(compiler.read_bytes()))
    reused=component_receipt['objects'];component_provenance=component_receipt['provenance']
    components=output
''')
  replace("    hydro,hydro_identity=hydraulic((parent/'headcalc.f90').read_bytes())","    hydro,hydro_identity=hydraulic((parent/'headcalc.f90').read_bytes())\n    from app.soil_energy22.render_interception import source as corrected_meteo\n    meteo,meteo_identity=corrected_meteo();(output/'MOD_meteo.f90').write_bytes(meteo)")
  replace("output/'energy22_temperature.f90',output/'macropore.f90',output/'headcalc.f90']","output/'energy22_temperature.f90',output/'macropore.f90',output/'headcalc.f90',output/'MOD_meteo.f90']")
  replace("('macropore.o','headcalc.o')","('macropore.o','headcalc.o','MOD_meteo.o','meteo.o')")
  replace("output/'energy22_temperature.o',output/'macropore.o',output/'headcalc.o']","output/'energy22_temperature.o',output/'macropore.o',output/'headcalc.o',output/'MOD_meteo.o']")
  replace('hydraulic_inverse=hydro_identity,','hydraulic_inverse=hydro_identity,interception_routing_inverse=meteo_identity,corrected_original_units_compiled=1,')
 else:raise ValueError(path)
 reverse=text
 for c in reversed(changes):
  assert reverse.count(c['new'])==c['count'],(path,c['new'],reverse.count(c['new']),c['count']);reverse=reverse.replace(c['new'],c['old'])
 assert reverse==original
 return text.encode(),dict(base=BASE,original_path='app/soil_energy21/'+path,original_sha256=H(original.encode()),generated_sha256=H(text.encode()),complete_inverse=True,changes=changes)

if __name__=='__main__':
 records={}
 for path in ('original_surface.f90','render.py','original_project.py'):
  body,record=generate(path);(ROOT/'app/soil_energy22'/path).write_bytes(body);records[path]=record
 (ROOT/'integration/nomacro-energy22/APPLICATION_SOURCE_INVERSE_V1.json').write_text(json.dumps(records,indent=2)+'\n')
