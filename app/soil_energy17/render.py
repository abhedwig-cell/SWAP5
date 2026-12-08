"""Checked, invertible extension of actual admitted thermal/native adapters."""
import hashlib,re,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];BASE='4881f3a5eb56626963c5e108d02fd968b4c7e4df'
H=lambda b:hashlib.sha256(b).hexdigest()
def adapter():
    original=subprocess.check_output(['git','cat-file','blob',BASE+':app/soil_energy08/original_temperature.f90'],cwd=ROOT)
    source=original.decode().replace('\r\n','\n');text=source;changes=[]
    def replace(old,new,count=1):
        nonlocal text
        assert text.count(old)==count,(old,text.count(old),count)
        text=text.replace(old,new);changes.append(dict(old=old,new=new,count=count))
    replace('mod_energy14_original_temperature','mod_energy17_original_temperature',3)
    replace('energy14_try_temperature','energy17_try_temperature',4)
    replace(' use mod_original_surface16,only:trial_original_surface16,E16_DOMAIN',
      ' use mod_original_surface17,only:trial_original_surface16=>trial_original_surface17,E16_DOMAIN=>E17_ORIGINAL_DOMAIN, &\n  configure_surface17,initialize_surface17,commit_surface17\n use mod_pond_heat_state17,only:pond_heat17_state_t')
    replace(' use mod_bare_surface_energy15,only:bare_surface15_forcing_t,bare_surface15_result_t',
      ' use mod_pond_surface_energy17,only:bare_surface15_forcing_t=>pond_surface17_forcing_t,bare_surface15_result_t=>pond_surface17_result_t')
    replace(' type(bare_surface15_result_t)::surface_result',' type(bare_surface15_result_t)::surface_result\n type(pond_heat17_state_t)::surface_candidate')
    replace(' real(real64)::surface_atmosphere(3),surface_contact',' real(real64)::surface_atmosphere(3),surface_contact,initial_pond_temperature,pond_film_resistance')
    replace(' integer,save::surface_trace=0',' integer,save::surface_trace=0,water_trace=0')
    replace(' use mod_soil_energy08\n',' use mod_soil_energy08\n use mod_energy17_water_acceptance,only:last_water17\n')
    replace("'SWAP5_ENERGY16'","'SWAP5_ENERGY17'")
    replace("'ENERGY16_BARE_SURFACE_V1'","'ENERGY17_POND_SURFACE_V1'")
    replace('   read(unit,*,iostat=ios)reservoir_t;close(unit)',
      "   read(unit,*,iostat=ios)reservoir_t\n   if(ios/=0)error stop 'Missing Energy17 reservoir data'\n   read(unit,*,iostat=ios)initial_pond_temperature,pond_film_resistance\n   if(ios/=0)error stop 'Explicit initial pond temperature and film resistance required'\n   call configure_surface17(initial_pond_temperature,pond_film_resistance)\n   close(unit)")
    replace(' call original_temperature(task)\n if((swtopbhea',
      ' call original_temperature(task)\n if(task/=2)then\n  call initialize_surface17(status)\n  if(status/=0)then\n   trial_status=status;exit thermal_trial\n  end if\n end if\n if((swtopbhea')
    replace('surface_forcing,surface_result,surface_atmosphere,status)',
      'surface_forcing,surface_result,surface_atmosphere,status,surface_candidate)')
    replace('  if(status/=0.or..not.surface_result%produced)then',
      "  if(status/=0.or..not.surface_result%produced)then\n   open(newunit=unit,file='energy17-rejected-request.txt',status='unknown',position='append',action='write')\n   write(unit,'(a,2(1x,es26.17e3),1x,i0)')'REJECTED_ENERGY17_STEP',t1900,dt,status\n   call write_energy08_request(unit,r);close(unit)")
    replace('  r%contact(1)=surface_contact;r%contact_t(1)=surface_result%surface_temperature',
      '  surface_contact=surface_forcing%soil_contact\n  r%contact(1)=surface_contact;r%contact_t(1)=surface_result%surface_temperature')
    replace(" if(trace==0)open(newunit=trace,file='energy08-trace.txt'",
      " if(surface_enabled)call commit_surface17(surface_candidate)\n if(trace==0)open(newunit=trace,file='energy08-trace.txt'")
    replace("file='energy16-surface.txt'","file='energy17-surface.txt'")
    replace("(a,20(1x,es26.17e3))')'ENERGY16_SURFACE'","(a,24(1x,es26.17e3))')'ENERGY17_SURFACE'")
    replace('   surface_result%surface_energy_residual,surface_result%combined_energy_residual\n',
      '   surface_result%surface_energy_residual,surface_result%combined_energy_residual, &\n   surface_forcing%pond0,surface_forcing%pond1,surface_forcing%pond_temperature0,surface_result%pond_storage_change\n')
    replace('  flush(surface_trace)\n',
      "  flush(surface_trace)\n  if(last_water17%evaluated)then\n   if(.not.last_water17%closed)error stop 'Energy17 numerical water closure unavailable at accepted heat step'\n   if(water_trace==0)open(newunit=water_trace,file='energy17-water.txt',status='new',action='write')\n   write(water_trace,'(a,2(1x,es26.17e3),1x,i0)')'ENERGY17_WATER',t1900,dt,size(last_water17%cell_residual)\n   write(water_trace,'(*(es46.35e4,1x))')last_water17%cell_residual\n   write(water_trace,'(*(es46.35e4,1x))')last_water17%cell_limit\n   write(water_trace,'(*(es46.35e4,1x))')last_water17%column_residual,last_water17%column_limit,last_water17%pond_residual,last_water17%pond_limit\n   flush(water_trace)\n  end if\n")
    replace("'ENERGY16_REJECTED_SURFACE '","'ENERGY17_REJECTED_SURFACE '")
    replace('surface_forcing%rain-r%water_face(1)-surface_forcing%evaporation-surface_forcing%runoff,surface_forcing%air_temperature',
      'surface_forcing%rain-r%water_face(1)-surface_forcing%evaporation-surface_forcing%runoff-(surface_forcing%pond1-surface_forcing%pond0),surface_forcing%air_temperature')
    reverse=text
    for q in reversed(changes):
        assert reverse.count(q['new'])==q['count'];reverse=reverse.replace(q['new'],q['old'])
    assert reverse==source
    body=text.encode();return body,dict(original_source=BASE,original_sha256=H(original),original_normalized_sha256=H(source.encode()),generated_sha256=H(body),complete_inverse=True,changes=changes)

def hydraulic(parent_source):
    source=parent_source.decode().replace('\r\n','\n');text=source;changes=[]
    def replace(old,new):
        nonlocal text
        assert text.count(old)==1,(old,text.count(old));text=text.replace(old,new,1);changes.append(dict(old=old,new=new,count=1))
    replace('\nsubroutine headcalc\n','\nsubroutine headcalc\n   use mod_energy17_water_acceptance,only:assess_energy17_water,last_water17,water_acceptance17_t\n')
    replace('   mass_polish_at = 0\n','   mass_polish_at = 0\n   last_water17=water_acceptance17_t()\n')
    replace('!  Convergence could not been reached\n',"!  Convergence could not been reached\n   if(fldtmin)error stop 'ENERGY17_UNCONVERGED_MINIMUM_STEP_REFUSED'\n")
    anchor='      if (budget_enabled .and. .not.flnonconv) then'
    guard='''      if (.not.flnonconv) then
         call assess_energy17_water(dt,F(1:NN),dz(1:NN),thetm1(1:NN),theta(1:NN),pondm1,pond, &
            (nraidt+nird+melt+runon)*dt,(reva+epd)*dt,runots,qtop*dt,last_water17)
         if (.not.last_water17%closed) flnonconv=.true.
      end if
'''
    replace(anchor,guard+anchor)
    reverse=text
    for q in reversed(changes):
        assert reverse.count(q['new'])==1;reverse=reverse.replace(q['new'],q['old'],1)
    assert reverse==source
    body=text.encode();return body,dict(original_parent_generated_sha256=H(parent_source),generated_sha256=H(body),complete_inverse=True,numerical_policy='ENERGY17_WATER_CLOSURE_V1',changes=changes)

def native(parent_source):
    text=parent_source.decode().replace('\r\n','\n');source=text
    start=text.index('    subroutine hybrid_macro_checkpoint(');end=text.index('    end subroutine hybrid_macro_checkpoint',start)+len('    end subroutine hybrid_macro_checkpoint')
    body=text[start:end];original=body;changes=[]
    def replace(old,new,count=1):
        nonlocal body
        assert body.count(old)==count,(old,body.count(old));body=body.replace(old,new);changes.append(dict(old=old,new=new,count=count))
    magic=re.findall(r"magic/='([^']+)'",body);assert len(magic)==1 and len(magic[0])==8
    replace("'"+magic[0]+"'","'S5EP1701'",2)
    replace('      use MOD_grid, only: numnod','      use mod_original_surface17,only:checkpoint_surface17\n      use MOD_grid, only: numnod')
    replace('        read(unit,iostat=ios) trailing','        call checkpoint_surface17(unit,.true.)\n        read(unit,iostat=ios) trailing')
    replace('      end if\n      close(unit)','        call checkpoint_surface17(unit,.false.)\n      end if\n      close(unit)')
    reverse=body
    for q in reversed(changes):
        assert reverse.count(q['new'])==q['count'];reverse=reverse.replace(q['new'],q['old'])
    assert reverse==original
    result=(text[:start]+body+text[end:]).encode()
    return result,dict(original_parent_generated_sha256=H(parent_source),original_parent_normalized_sha256=H(source.encode()),generated_sha256=H(result),parent_magic=magic[0],new_magic='S5EP1701',added_bytes=28,complete_inverse=True,changes=changes)
