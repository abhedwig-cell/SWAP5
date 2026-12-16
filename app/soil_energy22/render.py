"""Exact checked adapter inverse; unchanged original B1, new massless model ID."""
import hashlib,re,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='4881f3a5eb56626963c5e108d02fd968b4c7e4df'
H=lambda b:hashlib.sha256(b).hexdigest()

def adapter():
    original=subprocess.check_output(['git','cat-file','blob',BASE+':app/soil_energy08/original_temperature.f90'],cwd=ROOT)
    source=original.decode().replace('\r\n','\n');text=source;changes=[]
    def replace(old,new,count=1):
        nonlocal text
        assert text.count(old)==count,(old,text.count(old),count)
        text=text.replace(old,new);changes.append(dict(old=old,new=new,count=count))
    replace('mod_energy14_original_temperature','mod_energy22_original_temperature',3)
    replace('energy14_try_temperature','energy22_try_temperature',4)
    replace(' use mod_original_surface16,only:trial_original_surface16,E16_DOMAIN',
      ' use mod_original_surface22,only:trial_original_surface16=>trial_original_surface22,E16_DOMAIN=>E22_DOMAIN, &\n  configure_surface22,write_surface22')
    replace(' use mod_bare_surface_energy15,only:bare_surface15_forcing_t,bare_surface15_result_t',
      ' use mod_bare_surface_energy15,only:bare_surface15_forcing_t\n use mod_soil_canopy_energy20,only:bare_surface15_result_t=>soil_canopy20_result_t')
    replace(' real(real64)::surface_atmosphere(3),surface_contact',' real(real64)::surface_atmosphere(3),surface_contact,leaf_caloric_range(2)')
    replace("'SWAP5_ENERGY16'","'SWAP5_ENERGY22'")
    replace("'ENERGY16_BARE_SURFACE_V1'","'ENERGY22_INSTANTANEOUS_WET_SIMPLE_CROP_V1'")
    replace('   read(unit,*,iostat=ios)reservoir_t;close(unit)',
      "   read(unit,*,iostat=ios)reservoir_t\n   if(ios/=0)error stop 'Missing Energy22 reservoir data'\n   read(unit,*,iostat=ios)leaf_caloric_range\n   if(ios/=0)error stop 'Missing Energy22 explicit caloric range'\n   call configure_surface22(leaf_caloric_range)\n   close(unit)")
    replace('surface_result%surface_temperature','surface_result%skin_temperature',4)
    start=text.index("  write(surface_trace,'(a,20(1x,es26.17e3))')")
    end=text.index('  flush(surface_trace)',start)+len('  flush(surface_trace)')
    replace(text[start:end],'  call write_surface22(surface_trace,t1900,dt,surface_forcing,surface_result)')
    replace("file='energy16-surface.txt'","file='energy22-surface.txt'")
    replace("'ENERGY16_REJECTED_SURFACE '","'ENERGY22_REJECTED_SURFACE '")
    anchor='   ! Refused worker diagnostics are not an accepted trace or a balancing flux.'
    replace(anchor,"   open(newunit=unit,file='energy22-rejected-request.txt',status='unknown',position='append',action='write')\n   write(unit,'(a,i0)')'ENERGY22_REFUSAL',status\n   call write_energy08_request(unit,r);close(unit)\n"+anchor)
    reverse=text
    for q in reversed(changes):
        assert reverse.count(q['new'])==q['count'];reverse=reverse.replace(q['new'],q['old'])
    assert reverse==source
    return text.encode(),dict(original_source=BASE,original_sha256=H(original),generated_sha256=H(text.encode()),complete_inverse=True,changes=changes)

def native(parent_source):
    source=parent_source.decode().replace('\r\n','\n');text=source
    start=text.index('    subroutine hybrid_macro_checkpoint(');end=text.index('    end subroutine hybrid_macro_checkpoint',start)+len('    end subroutine hybrid_macro_checkpoint')
    body=text[start:end];magic=re.findall(r"magic/='([^']+)'",body)
    assert len(magic)==1 and len(magic[0])==8
    old="'"+magic[0]+"'";new="'S5IC2201'";assert body.count(old)==2
    generated=text[:start]+body.replace(old,new)+text[end:]
    assert generated.replace(new,old)==source
    return generated.encode(),dict(parent_sha256=H(parent_source),generated_sha256=H(generated.encode()),parent_magic=magic[0],new_magic='S5IC2201',added_bytes=0,massless_leaf_has_no_checkpoint_state=True,complete_inverse=True)
