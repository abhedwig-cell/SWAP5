"""Private paid O(nq) frozen-endpoint envelope, only existing explicit policy2."""
import sys
from run_science03 import REPO
from run_science03_cold_material import PREVIOUS
import run_science03_arrival28_diagnostic as base
import run_science03_refinement128_diagnostic as d
def sources():
    text=(REPO/base.LABEL).read_text(encoding='utf-8')
    a=text.index('  subroutine complete_grown_arrival_context(');z=text.index('  subroutine prepare_birth_derivative_plan(',a)
    head,body,tail=text[:a],text[a:z],text[z:]
    body=body.replace('    logical::keep_exact','    logical::keep_exact,linear_ready',1)
    marker='    call prepare_birth_derivative_plan(local,report,limit)';assert body.count(marker)==1
    body=body.replace(marker,'''    linear_ready=.false.
    if(keep_exact)then
      call try_linear_birth_derivative_plan(local,report,limit,linear_ready)
      if(.not.report%valid)return
    endif
    if(.not.linear_ready)call prepare_birth_derivative_plan(local,report,limit)''')
    helper=(REPO/'tests/macro_complete01/science03_arrival28_linear_slope.inc').read_text()
    return head+body+helper+'\n'+tail
if __name__=='__main__':
    root=PREVIOUS.parent;d.CACHE=root/'clock-prefix-runtime';d.ORIGINAL=root/'clock-prefix-runtime-trajectory'
    d.RAW=root/'arrival28-linear-private';d.RAW.mkdir(exist_ok=True);d.STEP=28;d.TRACE_PROVIDER=True;d.EXPECT_REJECT=False
    d.GROW=base.LABEL;d.growing=sources;d.run(sys.argv[1])
