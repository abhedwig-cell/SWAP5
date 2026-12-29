"""Checked runtime forks: new forcing identity and early actual native binding."""
from app.soil_energy24 import render_original as old
from app.soil_energy24.render_original import transform
BASE='ea434fb4c107e5c4c4556e8847ca5a7feaa212d2'
HEADER='ENERGY26_FINITE_RUTTER_LIQUID_EXPORT_SIMPLE_CROP_V1'
def adapter():
 source,parent=old.adapter()
 pairs=[('ENERGY24_FINITE_RUTTER_WATER_SIMPLE_CROP_V1',HEADER,1),('Missing Energy24 initial interception-water temperature','Missing Energy26 initial interception-water temperature',1),('Invalid Energy24 initial or restored water temperature','Invalid Energy26 initial or restored water temperature',1)]
 body,identity=transform(source,pairs,'New explicit seven-row model header; original E24 B1/thermal trial, save/restore and acceptance bodies remain literal. Event policy is configured before integral3 by the delivery witness, not after pending heat starts.')
 identity.update(base=BASE,parent_adapter=parent,physical_native_layout_unchanged=True,original_B1_and_thermal_numeric_statements_literal=True)
 return body,identity

def surface():
 source=old.ROOT.joinpath('app/soil_energy24/original_surface.f90').read_bytes()
 return transform(source,[('  if(croptype(icrop)/=1)return','  if(fl_cropemergence.and.croptype(icrop)/=1)return',1)],'Check the active crop only: an original calendar may point at a later detailed crop while the current canopy and roots are exactly zero. All original zero-canopy/root and bare thermal gates remain literal.')
def native(parent_source):
 source,parent=old.native(parent_source);start=source.index(b'    subroutine hybrid_macro_checkpoint(');end=source.index(b'    end subroutine hybrid_macro_checkpoint',start)+len(b'    end subroutine hybrid_macro_checkpoint');before=source[start:end]
 pairs=[('      use mod_canopy_state24,only:checkpoint_state24','      use mod_canopy_state24,only:checkpoint_state24\n      use mod_event_delivery26,only:native_export26',1),("        if(.not.is_iostat_end(ios)) error stop 'Trailing nonmacro checkpoint bytes'","        if(.not.is_iostat_end(ios)) error stop 'Trailing nonmacro checkpoint bytes'\n        call native_export26(canopy_stock,.true.)",1),("      else\n        open(newunit=unit,file='macro.bin'","      else\n        call native_export26(canopy_stock,.false.)\n        open(newunit=unit,file='macro.bin'",1)]
 body,identity=transform(before,pairs,'Bind the actual successfully decoded native canopy stock immediately after complete native heat restoration; validate already owned stock before opening native output. No physics or physical serialization change.')
 identity.update(base=BASE,parent_native=parent,native_magic='S5FW2401',native_layout='Literal E24 format, original stocks plus accepted T8; new model/binding contract prevents mixing profiles',added_native_bytes_vs_E24=0,all_original_macro_physics_and_IO_statements_literal=True)
 return source[:start]+body+source[end:],identity
