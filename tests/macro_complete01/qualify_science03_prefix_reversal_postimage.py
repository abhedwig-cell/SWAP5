"""Bind fresh persisted-postimage runs to the accepted numeric checks."""
import json,subprocess
from pathlib import Path
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'prefix-reversal';COMBINED=PREVIOUS.parent/'potential-reference'
def load(p):return json.loads(Path(p).read_text())
def strip(v):
    if isinstance(v,dict):return {k:strip(x) for k,x in v.items() if k!='seconds'}
    if isinstance(v,list):return list(map(strip,v))
    return v

def run():
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip()
    assert head.startswith('32f27c4509')
    bindings=[]
    for first,last in ((RAW/'prefix-004.json',RAW/'prefix-005.json'),(RAW/'controls-001.json',RAW/'controls-002.json')):
        a,b=load(first),load(last);assert strip(a)==strip(b)
        bindings.append(dict(before=str(first),after=str(last),same_all_non_timing_fields=True))
    for before,after in ((5,8),(6,9),(7,10)):
        a=COMBINED/f'combined-{before:03d}.json';b=COMBINED/f'combined-{after:03d}.json';assert strip(load(a))==strip(load(b))
        bindings.append(dict(before=str(a),after=str(b),same_all_non_timing_fields=True))
    kernel=load(RAW/'native-kernel-audit.json');sources=[]
    for opt,r in kernel['variants'].items():
        for entry in r['sources']:
            data=(REPO/entry['original_source']).read_bytes();blob=subprocess.check_output(['git','show',head+':'+entry['original_source']],cwd=REPO)
            assert data.replace(b'\r\n',b'\n')==blob and sha(REPO/entry['original_source'])==entry['source_sha256']
            sources.append(dict(opt=opt,path=entry['original_source'],source_sha256=entry['source_sha256'],persisted_blob_matches_normalized_source=True))
    result=load(RAW/'audit.json');result.update(persisted_postimage=head,persisted_postimage_run_bindings=bindings,persisted_native_source_bindings=sources,
        native_kernel=kernel,native_arithmetic_kernel_implemented=True,native_prefix_integrator_implemented=False,native_reference_published=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print('PERSISTED_PREFIX_REFERENCE_AND_NATIVE_KERNEL_POSTIMAGE_PASS',head)
if __name__=='__main__':run()
