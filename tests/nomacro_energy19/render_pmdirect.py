"""One original PM numerical core, unchanged old interfaces, optional observation."""
import hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='bdd2eb5179b67fb511989d2b2fbab91e099b26d9'
PATH='src/process/mod_pmdirect_swetr0_process.f90'
def render():
 original=subprocess.check_output(['git','cat-file','blob',BASE+':'+PATH],cwd=ROOT).decode();s=original;edits=[]
 def replace(old,new):
  nonlocal s
  assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new,1);edits.append(dict(old=old,new=new))
 replace('  public :: evaluate_pmdirect_unvegetated_surface17_daily\n','  public :: evaluate_pmdirect_unvegetated_surface17_daily\n  public :: evaluate_pmdirect_canopy_partition19_daily\n')
 marker='  pure subroutine evaluate_pmdirect_swetr0_daily_core('
 start=s.index(marker)
 wrapper='''  pure subroutine evaluate_pmdirect_canopy_partition19_daily(weather,site,canopy,result,diagnostics,raw_net,net,contact,tair,available)
    type(pmdirect_swetr0_weather_t),intent(in)::weather
    type(pmdirect_swetr0_site_t),intent(in)::site
    type(pmdirect_swetr0_canopy_t),intent(in)::canopy
    type(pmdirect_swetr0_daily_result_t),intent(out)::result
    type(pmdirect_swetr0_diagnostics_t),intent(out)::diagnostics
    ! Columns 1=soil, 2=canopy, 3=alternative pond; horizontal-area quantities.
    real(real64),intent(out)::raw_net(3),net(3),contact(3),tair
    logical,intent(out)::available
    call evaluate_pmdirect_swetr0_daily_core(weather,site,canopy,result,diagnostics, &
      partition_raw19=raw_net,partition_net19=net,partition_contact19=contact,partition_tair19=tair,partition_available19=available)
  end subroutine evaluate_pmdirect_canopy_partition19_daily

'''
 replace(marker,wrapper+marker)
 replace('diagnostics, surface_energy, bare_surface_available, pond_surface_energy)\n','diagnostics, surface_energy, bare_surface_available, pond_surface_energy, &\n    partition_raw19,partition_net19,partition_contact19,partition_tair19,partition_available19)\n')
 replace('    logical, intent(out), optional :: bare_surface_available\n','    logical, intent(out), optional :: bare_surface_available\n    real(real64),intent(out),optional::partition_raw19(3),partition_net19(3),partition_contact19(3),partition_tair19\n    logical,intent(out),optional::partition_available19\n')
 replace('    if(present(bare_surface_available)) bare_surface_available=.false.\n','    if(present(bare_surface_available)) bare_surface_available=.false.\n    if(present(partition_raw19))partition_raw19=0d0\n    if(present(partition_net19))partition_net19=0d0\n    if(present(partition_contact19))partition_contact19=0d0\n    if(present(partition_tair19))partition_tair19=0d0\n    if(present(partition_available19))partition_available19=.false.\n')
 replace('  end subroutine evaluate_pmdirect_swetr0_daily_core\n','''    if(present(partition_raw19).and.present(partition_net19).and.present(partition_contact19).and. &
      present(partition_tair19).and.present(partition_available19))then
      if(canopy%crop_emerged.and.canopy%lai>0d0.and.canopy%vegetation_cover_fraction>1d-6.and. &
        canopy%vegetation_cover_fraction<1d0-1d-6)then
        partition_raw19=[rns-rnl,rnc-rnl,rnp-rnl]*1d6
        partition_net19=partition_raw19*[1d0-canopy%vegetation_cover_fraction,canopy%vegetation_cover_fraction, &
          1d0-canopy%vegetation_cover_fraction]
        partition_contact19=rho*cp*1000d0/[ras,rac,ras]
        partition_tair19=tav
        partition_available19=all(ieee_is_finite(partition_raw19)).and.all(ieee_is_finite(partition_net19)).and. &
          all(ieee_is_finite(partition_contact19)).and.all(partition_contact19>0d0).and.ieee_is_finite(partition_tair19)
        if(.not.partition_available19)then
          partition_raw19=0d0;partition_net19=0d0;partition_contact19=0d0;partition_tair19=0d0
        endif
      endif
    endif
  end subroutine evaluate_pmdirect_swetr0_daily_core
''')
 restored=s
 for e in reversed(edits):assert restored.count(e['new'])==1;restored=restored.replace(e['new'],e['old'],1)
 assert restored==original
 return s.encode(),dict(base=BASE,path=PATH,baseline_sha256=hashlib.sha256(original.encode()).hexdigest(),current_sha256=hashlib.sha256(s.encode()).hexdigest(),whole_normalized_inverse=True,old_public_signatures_changed=False,old_type_layouts_changed=False,old_numerical_statements_changed=0,edits=edits)
if __name__=='__main__':
 body,record=render();(ROOT/PATH).write_bytes(body);(ROOT/'integration/nomacro-energy19/PM_SOURCE_INVERSE_V1.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf8')
