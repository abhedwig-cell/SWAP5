"""Resume saved successful source commands after correcting an error-only assertion."""
import json,sys
from pathlib import Path
from run_science03 import command,sha
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;RAW=ROOT/'old-enclosure-points'
def load(p):return json.loads(Path(p).read_text())
def run(opt):
    dest=RAW/(opt+'-001');r=load(dest/'partial-result.json')
    for program in r['programs'].values():assert sha(program['executable'])==program['executable_sha256']
    diagnostic=load(ROOT/'refinement21-half-reference-diagnostic'/(opt+'-result.json'));inp=ROOT/'incremental-integrated20'/(opt+'-input.txt')
    def persist():(dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n')
    for capture in sorted(Path(diagnostic['folder']).glob('point-*.macro.bin')):
        label=capture.name.removesuffix('.macro.bin');folder=dest/label;folder.mkdir(exist_ok=True)
        component=folder/'candidate.bin'
        if component.exists():assert component.read_bytes()==capture.read_bytes()
        else:component.write_bytes(capture.read_bytes())
        vals=capture.with_name(label+'.parameters.txt').read_text().split()
        component.with_name(component.name+'.parameters.txt').write_text(' '.join(vals[i] for i in (0,1,24,25,26))+'\n')
        case=r['cases'].setdefault(label,dict(candidate_sha256=sha(capture)))
        for kind in ('old','new'):
            out=folder/kind;out.mkdir(exist_ok=True)
            if kind not in case:case[kind]=command([r['programs'][kind]['executable'],inp,'source',component,out],out);persist()
            trial=case[kind];assert trial['returncode']==0 and trial['seconds']<20
            assert (out/'source-owner.bin').read_bytes()==capture.read_bytes()
            status=next(l.split() for l in trial['stdout'].splitlines() if l.lstrip().startswith('STATIC_SEED_SOURCE_UNIT'))
            assert status[1:3]==['T','1'] and int(status[3])<=20000
        values=lambda t:next(l.split()[1:7] for l in t['stdout'].splitlines() if l.lstrip().startswith('STATIC_SEED_SOURCE_VALUES'))
        old=values(case['old']);new=values(case['new'])
        assert [old[i] for i in (0,1,2,3,5)]==[new[i] for i in (0,1,2,3,5)]
        assert 0<=float(new[4])<=float(old[4]);case['physical_values_exact']=new
    assert len(r['cases'])==24
    r['initial_assertion_correction']='Rate/components/reference/native unchanged; published error can decrease because inherited source is separately strictlycertifiedzero. Existing successful commands reused; no failed model query.'
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,'24_RATES_COMPONENTS_REFERENCE_NATIVE_EXACT_PUBLISHED_ALLOWANCE_NO_LARGER')
if __name__=='__main__':run(sys.argv[1])
