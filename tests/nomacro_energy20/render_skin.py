"""One literal E15 physical body; explicit new domain, old public ABI unchanged."""
import hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];BASE='c9684dfaa887d0761c069984b64a8f15b97749d9';PATH='src/process/mod_bare_surface_energy15.f90';H=lambda b:hashlib.sha256(b).hexdigest()
def render():
 original=subprocess.check_output(['git','cat-file','blob',BASE+':'+PATH],cwd=ROOT).decode();s=original;edits=[]
 def replace(old,new):
  nonlocal s
  assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new,1);edits.append(dict(old=old,new=new))
 replace(' public::trial_bare_surface15\n',' public::trial_bare_surface15,trial_partitioned_soil_skin20\n')
 wrapper=''' subroutine trial_bare_surface15(r,f,result)
  type(soil_energy08_request_t),intent(in)::r
  type(bare_surface15_forcing_t),intent(in)::f
  type(bare_surface15_result_t),intent(out)::result
  call trial_massless_skin20_core(r,f,result,f%bare_massless_domain_declared)
 end subroutine
 subroutine trial_partitioned_soil_skin20(r,f,under_canopy_domain_declared,result)
  type(soil_energy08_request_t),intent(in)::r
  type(bare_surface15_forcing_t),intent(in)::f
  logical,intent(in)::under_canopy_domain_declared
  type(bare_surface15_result_t),intent(out)::result
  result=bare_surface15_result_t()
  if(f%bare_massless_domain_declared)then
   result%status=E15_DOMAIN;return
  endif
  call trial_massless_skin20_core(r,f,result,under_canopy_domain_declared)
  ! The active-canopy entry never publishes bare-soil or whole-SWAP completeness.
  result%complete_for_bare_soil_contract=.false.
 end subroutine
'''
 replace(' subroutine trial_bare_surface15(r,f,result)\n',wrapper+' subroutine trial_massless_skin20_core(r,f,result,domain_declared)\n')
 replace('  type(soil_energy08_request_t)::q\n','  logical,intent(in)::domain_declared\n  type(soil_energy08_request_t)::q\n')
 replace('.or..not.f%bare_massless_domain_declared)return','.or..not.domain_declared)return')
 restored=s
 for e in reversed(edits):assert restored.count(e['new'])==1;restored=restored.replace(e['new'],e['old'],1)
 assert restored==original
 assert s.count('call trial_soil_energy08(')==1
 return s.encode(),dict(base=BASE,path=PATH,baseline_sha256=H(original.encode()),current_sha256=H(s.encode()),whole_source_inverse=True,old_public_signatures_changed=False,old_type_layouts_changed=False,physical_statements_changed=0,actual_soil_solve_calls_in_one_shared_body=1,edits=edits)
if __name__=='__main__':
 body,record=render();(ROOT/PATH).write_bytes(body);(ROOT/'integration/nomacro-energy20/SKIN_SOURCE_INVERSE_V1.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf8')
