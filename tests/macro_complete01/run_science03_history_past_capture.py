"""Same native owners, chronological past-reference probes on the existing finest breakpoints."""
import sys
from run_science03_cold_material import PREVIOUS
import run_science03_history_prefix_capture as d
original_program=d.program
def program():
    text=original_program();a=text.index('  horizon_end=1d0+2d0**(-15);unit_work=0');z=text.index('  call encode_macropore_material_words(after%macropore,native_words',a)
    body='''  unit_work=0
  do query_index=0,48
    query_day=1d0+(time-1d0)*real(query_index,real64)/48
    remaining=20000-unit_work
    call require(remaining>0,'same chronological profile budget remains')
    call evaluate_history_reference(after%macropore%material_history,ref,1,query_day,2d-15,rr,remaining)
    unit_work=unit_work+rr%work_used
    write(*,'(A,I4,4ES27.17,3I10,L3)')'PREFIX_PAST_QUERY ',query_index,query_day,rr%reference, &
      rr%error_allowance,rr%reference-rr%error_allowance,rr%work_used,unit_work,rr%status,rr%valid
    call require(rr%valid.and.unit_work<=20000,'bounded chronological reference query')
  enddo
'''
    return text[:a]+body+text[z:]
if __name__=='__main__':
    d.program=program;d.PROFILE_KIND='chronological-past';d.RAW=PREVIOUS.parent/'history-past-capture';d.RAW.mkdir(exist_ok=True);d.run(sys.argv[1])
