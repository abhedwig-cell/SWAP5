"""Checked opt-in Rutter bridge; original B1 and closed instantaneous profiles stay literal."""
import hashlib,subprocess
from pathlib import Path
from app.soil_energy22 import render as old_render
ROOT=Path(__file__).resolve().parents[2];BASE='bea0a3188afb3197395a4c1ea59acb6819438c25';H=lambda b:hashlib.sha256(b).hexdigest()
def transform(source,pairs,role):
 text=source.decode().replace('\r\n','\n');original=text;changes=[]
 for old,new,count in pairs:
  assert text.count(old)==count,(role,old,text.count(old),count);text=text.replace(old,new);changes.append(dict(old=old,new=new,count=count))
 reverse=text
 for q in reversed(changes):
  assert reverse.count(q['new'])==q['count'],(role,q['new'],reverse.count(q['new']));reverse=reverse.replace(q['new'],q['old'])
 assert reverse==original
 return text.encode(),dict(base=BASE,original_sha256=H(source),generated_sha256=H(text.encode()),complete_inverse=True,changes=changes,role=role)

def surface():
 source=subprocess.check_output(['git','cat-file','blob',BASE+':app/soil_energy22/original_surface.f90'],cwd=ROOT);text=source.decode();pairs=[]
 def add(a,b,count=1):pairs.append((a,b,count))
 for old,new in [('surface22','surface24'),('E22_','E24_'),('soil_canopy22','soil_canopy24'),('instantaneous_warm_massless_leaf_declared','finite_water_warm_leaf_declared'),('energy22-','energy24-'),('ENERGY22_','ENERGY24_'),('ORIGINAL22_','ORIGINAL24_')]:add(old,new,text.count(old))
 add('2201,E24_WATER=2202,E24_CONFIGURATION=2203','2401,E24_WATER=2402,E24_CONFIGURATION=2403')
 add(' implicit none',' use mod_canopy_state24,only:inventory24,commit_inventory24\n implicit none')
 add('wet_trace(6)','wet_trace(12)')
 add('  if(aintcdt/=aintc)return','  ! Rutter owns crsflx_in/out; aintc belongs to the instantaneous laws.')
 add('public::configure_surface24,trial_original_surface24,write_surface24','public::configure_surface24,trial_original_surface24,write_surface24,accept_surface24')
 add('ch,sw_inter,icrop,croptype','ch,sw_inter,icrop,croptype,sicact,crsflx_in,crsflx_out,siccaploss')
 add('real(real64)::water_error,water_scale','real(real64)::water_error,water_scale,stock0,stock1,initial_t,intercepted,vapor\n  integer::witness')
 add('  ! Original instantaneous Braden/Gash only; no finite Rutter storage.\n  if(sw_inter<0.or.sw_inter>2)return','  ! This separately named route owns finite original Rutter storage.\n  if(sw_inter<0.or.sw_inter>3.or.(fl_cropemergence.and.sw_inter/=3))return\n  if(siccaploss/=0d0)return\n  call inventory24(t1900,dt,sicact,stock0,stock1,initial_t,intercepted,vapor,witness,status)\n  if(status/=0)return\n  status=E24_DOMAIN\n  if(intercepted/=crsflx_in*dt.or.vapor/=crsflx_out*dt.or.intercepted/=aintcdt*dt)return\n  wet_trace=[intercepted,vapor,bulk_inlet_temperature,0d0,0d0,0d0,stock0,stock1,initial_t,0d0,0d0,0d0]')
 add('if(lai/=0d0.or.vcover/=0d0.or.qrosum/=0d0.or.any(qrot(1:n)/=0d0).or.aintcdt/=0d0)return','if(lai/=0d0.or.vcover/=0d0.or.qrosum/=0d0.or.any(qrot(1:n)/=0d0).or.aintcdt/=0d0.or.stock0/=0d0.or.stock1/=0d0.or.vapor/=0d0)return')
 add('  wet_request%interception_in=aintcdt*dt;wet_request%interception_vapor=aintcdt*dt','  wet_request%interception_in=intercepted;wet_request%interception_vapor=vapor\n  wet_request%water0=stock0;wet_request%water1=stock1;wet_request%temperature0=initial_t\n  wet_request%actual_inventory_owned=.true.;wet_request%initial_temperature_available=.true.')
 add('wet_result%canopy%interception_mass_residual,wet_result%canopy%intercepted_rain_energy,wet_result%canopy%intercepted_vapor_energy]', 'wet_result%canopy%interception_mass_residual,wet_result%canopy%intercepted_rain_energy,wet_result%canopy%intercepted_vapor_energy, &\n   stock0,stock1,initial_t,wet_result%canopy%storage_initial,wet_result%canopy%storage_final,wet_result%canopy%storage_change]')
 anchor=' subroutine write_surface24(unit,time,step,f,result)'
 add(anchor,''' subroutine accept_surface24(time,step,result,status)
  use plant_interface,only:sicact
  real(real64),intent(in)::time,step
  type(soil_canopy20_result_t),intent(in)::result
  integer,intent(out)::status
  real(real64)::s0,s1,t0,inflow,vapor,temperature
  integer::witness
  call inventory24(time,step,sicact,s0,s1,t0,inflow,vapor,witness,status)
  if(status/=0)return
  temperature=t0
  if(result%leaf%produced)temperature=result%leaf%leaf_temperature
  call commit_inventory24(time,step,temperature,status)
 end subroutine

'''+anchor)
 return transform(source,pairs,'Original read-only Rutter water owners and one finite soil/skin/leaf core; thermal state committed only after whole thermal acceptance')

def adapter():
 source,parent=old_render.adapter();text=source.decode();pairs=[]
 for old,new in [('energy22','energy24'),('ENERGY22','ENERGY24'),('surface22','surface24'),('E22_','E24_')]:pairs.append((old,new,text.count(old)))
 pairs.extend([
 ('  configure_surface24,write_surface24','  configure_surface24,write_surface24,accept_surface24\n use mod_canopy_state24,only:configure_state24',1),
 ('leaf_caloric_range(2)','leaf_caloric_range(2),initial_canopy_temperature',1),
 ('ENERGY24_INSTANTANEOUS_WET_SIMPLE_CROP_V1','ENERGY24_FINITE_RUTTER_WATER_SIMPLE_CROP_V1',1),
 ('   call configure_surface24(leaf_caloric_range)\n   close(unit)',"   call configure_surface24(leaf_caloric_range)\n   read(unit,*,iostat=ios)initial_canopy_temperature\n   if(ios/=0)error stop 'Missing Energy24 initial interception-water temperature'\n   call configure_state24(leaf_caloric_range,initial_canopy_temperature,ios)\n   if(ios/=0)error stop 'Invalid Energy24 initial or restored water temperature'\n   close(unit)",1),
 (' if(swbotbhea==1)tebot=tsoil(numnod)\n end block thermal_trial',' if(swbotbhea==1)tebot=tsoil(numnod)\n if(surface_enabled)then\n  call accept_surface24(t1900,dt,surface_result,status)\n  if(status/=0)then\n   trial_status=status;exit thermal_trial\n  endif\n endif\n end block thermal_trial',1)])
 body,inverse=transform(source,pairs,'Original B1 call and thermal save/restore remain literal; commit finite water heat only after all thermal acceptance checks');inverse['parent_adapter']=parent;return body,inverse

def native(parent_source):
 source,parent=old_render.native(parent_source)
 start=source.index(b'    subroutine hybrid_macro_checkpoint(');end=source.index(b'    end subroutine hybrid_macro_checkpoint',start)+len(b'    end subroutine hybrid_macro_checkpoint')
 original=source[start:end]
 pairs=[("'S5IC2201'","'S5FW2401'",2),('      use MOD_grid, only: numnod','      use mod_canopy_state24,only:checkpoint_state24\n      use MOD_grid, only: numnod',1)]
 for flag in ('.true.','.false.'):
  anchor='        call hybrid_cde_output_checkpoint(unit,'+flag+')'
  pairs.append((anchor,anchor+'\n        call checkpoint_state24(unit,'+flag+",ios)\n        if(ios/=0)error stop 'Invalid or pending Energy24 canopy heat checkpoint'",1))
 body,inverse=transform(original,pairs,'Distinct finite-water native identity and exactly one accepted real64 temperature; pending trial cannot checkpoint')
 inverse.update(parent_native=parent,new_magic='S5FW2401',added_bytes=8,original_Rutter_stock_saved_in_original_result_end=True)
 return source[:start]+body+source[end:],inverse

if __name__=='__main__':
 import json
 for name,method in [('original_surface.f90',surface),('original_temperature.f90',adapter)]:
  body,record=method();print(json.dumps(dict(path=name,bytes=len(body),sha256=H(body),complete_inverse=record['complete_inverse'])))
