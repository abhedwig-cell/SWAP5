"""One-time production integration of the sealed private mathematical body.

No numerical edit is made here: remove only the enumerated diagnostic I/O.
Keep the old production body and the exact qualified private body as evidence.
"""
import json,re
from pathlib import Path
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'young14-runtime'
LABEL='src/process/macropore/mod_macropore_growing_history_exchange.f90'

def run():
    RAW.mkdir(exist_ok=False)
    prior=json.loads((PREVIOUS.parent/'young14-young-box/O0-result.json').read_text())
    private=Path(prior['replacement']['source'])
    assert sha(private)==prior['replacement']['source_sha256']
    for opt in ('O0','O2'):
        build=json.loads((PREVIOUS.parent/'sat-fd-runtime'/(opt+'-dependency-build.json')).read_text())
        old=next(e for e in build['objects'] if e['source']==LABEL)
        assert sha(REPO/LABEL)==old['source_sha256']
    (RAW/'before-growing-runtime.f90').write_bytes((REPO/LABEL).read_bytes())
    (RAW/'qualified-private.f90').write_bytes(private.read_bytes())
    x=private.read_text()
    marker='            if(nonzero_seed_static)call capture_static_seed_candidate()\n'
    assert x.count(marker)==1;x=x.replace(marker,'')
    a=x.index('    subroutine capture_static_seed_candidate()')
    z=x.index('    end subroutine',a)+len('    end subroutine')
    x=x[:a]+x[z:]
    labels=('STATIC_SEED_PAST_INTEGRATED','COARSE_SEED_CLOCK','COARSE_SEED_DARCY','OLD_EXCESS_ENCLOSED','CURRENT_YOUNG_BOX')
    removed=[];lines=x.splitlines(keepends=True);out=[];i=0
    while i<len(lines):
        line=lines[i]
        if any("write(error_unit,*)'"+label+" '" in line for label in labels):
            block=line;i+=1
            while block.rstrip().endswith('&'):
                block+=lines[i];i+=1
            removed.append(block)
        else:out.append(line);i+=1
    assert len(removed)==5
    x=''.join(out).replace('v\u00c2\u00b2','v\u00b2').replace('  contains\n\n\n\n','  contains\n')
    for label in labels+('SWAP5_YOUNG14_CAPTURE','capture_static_seed_candidate'):
        assert label not in x
    assert "subroutine diagnose_young_bound" in x
    (REPO/LABEL).write_text(x,encoding='utf-8')
    receipt=dict(source=LABEL,before_sha256=sha(RAW/'before-growing-runtime.f90'),qualified_private_sha256=sha(private),
        integrated_sha256=sha(REPO/LABEL),removed_diagnostic_statements=removed,
        only_removed_capture_routine_call_and_five_diagnostic_writes=True,
        nonnumerical_cleanup='Restore three original UTF-8 superscript comments and remove three blank lines.',full_macro_goal_achieved=False)
    (RAW/'integration.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt))

if __name__=='__main__':run()
