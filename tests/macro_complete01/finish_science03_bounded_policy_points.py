"""Resume saved queries, preserving genuine incumbent/off budget refusals."""
import json,sys
from pathlib import Path
from run_science03 import command,sha
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;RAW=ROOT/'bounded-policy-points'
def load(p):return json.loads(Path(p).read_text())
def run(opt):
    dest=RAW/(opt+'-001');r=load(dest/'partial-result.json')
    for program in r['programs'].values():assert sha(program['executable'])==program['executable_sha256']
    diagnostic=load(ROOT/'refinement21-half-reference-diagnostic'/(opt+'-result.json'));previous=load(ROOT/'old-enclosure-points'/(opt+'-result.json'))
    inp=ROOT/'incremental-integrated20'/(opt+'-input.txt')
    def persist():(dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n')
    for capture in sorted(Path(diagnostic['folder']).glob('point-*.macro.bin')):
        label=capture.name.removesuffix('.macro.bin');folder=dest/label;folder.mkdir(exist_ok=True);component=folder/'candidate.bin'
        if component.exists():assert component.read_bytes()==capture.read_bytes()
        else:component.write_bytes(capture.read_bytes())
        vals=capture.with_name(label+'.parameters.txt').read_text().split();component.with_name(component.name+'.parameters.txt').write_text(' '.join(vals[i] for i in (0,1,24,25,26))+'\n')
        case=r['cases'].setdefault(label,dict(candidate_sha256=sha(capture)))
        for option in ('incumbent','absent','false','true'):
            out=folder/option;out.mkdir(exist_ok=True)
            if option not in case:case[option]=command([r['programs'][option]['executable'],inp,'source',component,out],out);persist()
            trial=case[option];assert trial['returncode']==0 and trial['seconds']<20 and (out/'source-owner.bin').read_bytes()==capture.read_bytes()
            status=next(l.split() for l in trial['stdout'].splitlines() if l.lstrip().startswith('STATIC_SEED_SOURCE_UNIT'))
            if option=='true':assert status[1:3]==['T','1'] and int(status[3])<=20000
            else:assert (status[1:3]==['T','1'] and int(status[3])<=20000) or status[1:4]==['F','2','20001']
        assert case['incumbent']['stdout']==case['absent']['stdout']==case['false']['stdout']
        values=lambda t:next(l.split()[1:7] for l in t['stdout'].splitlines() if l.lstrip().startswith('STATIC_SEED_SOURCE_VALUES'))
        assert values(case['true'])==previous['cases'][label]['physical_values_exact']
    assert len(r['cases'])==24
    r.update(absent_false_stdout_source_work_values_exact_to_incumbent=True,true_source_values_exact_to_qualified_candidate=True,
        initial_assertion_correction='Incumbent raw standalone points may genuinely exhaust20000; retain their exact status/work/partial values as default/off controls, not a successfulsource claim. Existing successful commands reused.')
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,'24_ABSENT_FALSE_INCUMBENT_EXACT_INCLUDING_REFUSALS_TRUE_CANDIDATE_EXACT')
if __name__=='__main__':run(sys.argv[1])
