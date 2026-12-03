"""Preserve native existing-owner probes and conditional functional diagnostics."""
import json,sys
from pathlib import Path
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
def load(p):return json.loads(Path(p).read_text())
if __name__=='__main__':
    past=sys.argv[1]=='past';root=PREVIOUS.parent;folder='history-past-capture' if past else 'history-prefix-capture'
    # Enrich provenance without re-executing any probe. Actual argv/results and
    # compiled caller bytes are unchanged. The source-bound fixture was also
    # pinned by the admitted original reference/128 records before these reads.
    for opt in ('O0','O2'):
        path=root/folder/(opt+'-result.json');r=load(path)
        fixture=Path(next(iter(r['runs'].values()))['trial']['argv'][1]);digest=sha(fixture)
        reference=load(root/'arrival-group-runtime-reference'/(opt+'-result.json'));trajectory=load(root/'arrival-group-runtime-trajectory'/(opt+'-result.json'))
        assert digest==reference['input_sha256']==trajectory['input_sha256']
        copy=Path(r['folder'])/'accepted-template-input.txt'
        if copy.exists():assert copy.read_bytes()==fixture.read_bytes()
        else:copy.write_bytes(fixture.read_bytes())
        r['post_run_template_input_check']=dict(path=str(fixture),sha256=digest,accepted_original_reference_sha256=reference['input_sha256'],
            archive_copy=str(copy),stage='Post-run verification against actual source-bound original inputs; original native/caller/argv bytes retained.')
        for p in (path,Path(r['folder'])/'result.json'):p.write_text(json.dumps(r,indent=2)+'\n')
    seal.RAW=root/folder;seal.NAME='SCIENCE03_HISTORY_BIRTH_TRANSPORT' if past else 'SCIENCE03_HISTORY_PREFIX_FUNCTIONAL'
    seal.FOLDERS=(folder,)
    seal.PRIORS=('SCIENCE03_ARRIVAL_GROUP_RUNTIME_EVIDENCE.zip',*seal.PRIORS)
    if past:seal.PRIORS=('SCIENCE03_HISTORY_PREFIX_FUNCTIONAL_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=('worker-science03-history-past-capture*',) if past else ('worker-science03-history-prefix-capture*',)
    seal.RUNNERS=('*science03_history_*','audit_science03_refinement128_assessment.py')
    seal.run()
