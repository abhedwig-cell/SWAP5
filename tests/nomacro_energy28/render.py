"""Checked, completely invertible extension of actual emitted E08/Snow sources."""
import hashlib
H=lambda b:hashlib.sha256(b).hexdigest()
def transform(body,edits):
    original=body.decode('cp1252').replace('\r\n','\n');text=original;changes=[]
    for old,new,count in edits:
        assert text.count(old)==count,(old,text.count(old),count)
        text=text.replace(old,new);changes.append(dict(old=old,new=new,count=count))
    inverse=text
    for x in reversed(changes):
        assert inverse.count(x['new'])==x['count'],x['old']
        inverse=inverse.replace(x['new'],x['old'])
    assert inverse==original
    result=text.encode('cp1252')
    return result,dict(original_sha256=H(body),original_normalized_sha256=H(original.encode('cp1252')),
        generated_sha256=H(result),complete_inverse=True,changes=changes)
def temperature(body):
    return transform(body,[
      (' use mod_soil_energy08\n',' use mod_soil_energy08\n use mod_original_snow_energy28,only:step28\n',1),
      (' if(abs(ssnow)>0d0.or.any(rfcp(1:numnod)/=1d0).or.any(qimmob(1:numnod)/=0d0))',
       ' if(any(rfcp(1:numnod)/=1d0).or.any(qimmob(1:numnod)/=0d0))',1),
      (' r%water_face=-q(1:numnod+1)*dt;r%gas_face=0d0',
       ' r%water_face=-q(1:numnod+1)*dt;r%gas_face=0d0\n r%water_face(1)=-qtop*dt',1),
      (' r%contact=[dt*heacon(1)/disnod(1),0d0];r%contact_t=[tetop,tebot]',
       ' r%contact=0d0;r%contact_t=[0d0,tebot]',1),
      (' if(surface_enabled.and.(swtopbhea/=1.or.boundary_mode/=0))then',
       ' if(surface_enabled.or.swtopbhea/=1.or.swbotbhea/=1.or.boundary_mode/=0)then',1),
      ("    if(trim(header)/='ENERGY08_LOCAL_DISPLACEMENT_V1')error stop 'Unknown energy08 forcing model'",
       "    if(trim(header)/='ENERGY28_ORIGINAL_DAY_SNOW_SOIL_V1')error stop 'Unknown energy28 forcing model'",1),
      (' tsoil(1:numnod)=result%temperature',
       ' call step28(r,result,t1900,dt,status)\n if(status/=0)then\n  trial_status=status;exit thermal_trial\n end if\n tsoil(1:numnod)=result%temperature',1)])
def swap(body):
    return transform(body,[
      ('use MOD_snow,            only: snow','use MOD_snow,            only: snow\nuse mod_original_snow_energy28,only:snow28,finish28,pending_native_probe28',1),
      ('if (swsnow == 1 .AND. flDayStart) call Snow(2, tsoil(1), tav, epond, peva, empreva)',
       'if (swsnow == 1 .AND. flDayStart) then\n       call snow28(tsoil(1), tav, epond, peva, empreva)\n       if(pending_native_probe28())call hybrid_macro_checkpoint(.false.,t1900,dtold,sicact)\n      end if',1),
      ('      call TimeControl(3)','      call TimeControl(3)\n      if(flDayEnd)call finish28(t1900)',1)])
def main(body):
    return transform(body,[
      ('use iso_fortran_env, only: output_unit','use iso_fortran_env, only: output_unit\nuse mod_original_snow_energy28,only:seed28',1),
      ("   write(*,'(a,1x,f16.8)') 'HYBRID_READY', t1900","   call seed28()\n   write(*,'(a,1x,f16.8)') 'HYBRID_READY', t1900",1)])
def native(body):
    return transform(body,[
      ('    subroutine hybrid_macro_checkpoint(restoring, clock, old_step, canopy_stock)\n      use MOD_grid, only: numnod',
       '    subroutine hybrid_macro_checkpoint(restoring, clock, old_step, canopy_stock)\n      use MOD_grid, only: numnod\n      use mod_original_snow_energy28,only:native28,precheck_native28',1),
      ('S5ITW001','S5EW2801',2),
      ("        open(newunit=unit,file='macro.bin',access='stream',form='unformatted',status='new',action='write')",
       "        call precheck_native28(clock)\n        open(newunit=unit,file='macro.bin',access='stream',form='unformatted',status='new',action='write')",1),
      ('        call hybrid_output_calendar_checkpoint(unit,.true.)','        call hybrid_output_calendar_checkpoint(unit,.true.)\n        call native28(unit,.true.,clock)',1),
      ('        call hybrid_output_calendar_checkpoint(unit,.false.)','        call hybrid_output_calendar_checkpoint(unit,.false.)\n        call native28(unit,.false.,clock)',1)])
