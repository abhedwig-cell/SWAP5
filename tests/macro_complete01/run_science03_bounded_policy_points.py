"""Fresh ABI: absent/false source selection exactly incumbent; true exactly candidate."""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;RAW=ROOT/'bounded-policy-points'
def load(p):return json.loads(Path(p).read_text())
def run(opt):
    b=load(ROOT/'bounded-policy'/(opt+'-dependency-build.json'));old=load(ROOT/'refinement128-runtime'/(opt+'-dependency-build.json'))
    assert b['complete'] and b['fresh_compilations']==198;ch=sha(COMPILER)
    worker=Path(RES[opt]['path'])/'worker-science03-bounded-policy-points';worker.mkdir();dest=RAW/(opt+'-001');dest.mkdir(parents=True)
    for build in (b,old):
        for e in build['objects']:
            assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
            for p,h in e['modules'].items():assert sha(p)==h
    template=(REPO/'tests/macro_complete01/science03_young14_source_unit.f90').read_text()
    marker='    point_parameters(3),point_parameters(4),point_parameters(5),xn,wn,refused_source,20000)';assert template.count(marker)==1
    r=dict(build=b,incumbent_build=old,folder=str(dest),programs={},cases={},full_macro_goal_achieved=False)
    def persist():(dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n')
    for label in ('incumbent','absent','false','true'):
        build=old if label=='incumbent' else b;entries=build['objects']
        text=template if label in ('incumbent','absent') else template.replace(marker,marker[:-1]+',bounded_source_enclosures=.'+label+'.)')
        src=worker/(label+'.f90');src.write_text(text);obj=worker/(label+'.o');exe=worker/(label+'.exe');rsp=worker/(label+'.rsp')
        flags=[f for f in entries[-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+build['worker'],'-J'+str(worker)]
        cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker);assert cr['returncode']==0,cr
        rsp.write_text('\n'.join('"'+str(a).replace('\\','/')+'"' for a in [*flags,*[e['object'] for e in entries[:-1]],obj,'-o',exe])+'\n')
        link=command([COMPILER,'@'+str(rsp)],worker);assert link['returncode']==0,link
        r['programs'][label]=dict(source=str(src),source_sha256=sha(src),object=str(obj),object_sha256=sha(obj),compile=cr,
            executable=str(exe),executable_sha256=sha(exe),link=link,link_response=str(rsp),link_response_sha256=sha(rsp));persist()
    diagnostic=load(ROOT/'refinement21-half-reference-diagnostic'/(opt+'-result.json'));previous=load(ROOT/'old-enclosure-points'/(opt+'-result.json'))
    inp=ROOT/'incremental-integrated20'/(opt+'-input.txt')
    for capture in sorted(Path(diagnostic['folder']).glob('point-*.macro.bin')):
        label=capture.name.removesuffix('.macro.bin');folder=dest/label;folder.mkdir();component=folder/'candidate.bin';component.write_bytes(capture.read_bytes())
        vals=capture.with_name(label+'.parameters.txt').read_text().split();component.with_name(component.name+'.parameters.txt').write_text(' '.join(vals[i] for i in (0,1,24,25,26))+'\n')
        case=dict(candidate_sha256=sha(capture));r['cases'][label]=case
        for option in ('incumbent','absent','false','true'):
            out=folder/option;out.mkdir();trial=command([r['programs'][option]['executable'],inp,'source',component,out],out);case[option]=trial;persist()
            assert trial['returncode']==0 and (out/'source-owner.bin').read_bytes()==capture.read_bytes()
            status=next(l.split() for l in trial['stdout'].splitlines() if l.lstrip().startswith('STATIC_SEED_SOURCE_UNIT'))
            if option=='true':assert status[1:3]==['T','1'] and int(status[3])<=20000
            else:assert (status[1:3]==['T','1'] and int(status[3])<=20000) or status[1:4]==['F','2','20001']
        assert case['incumbent']['stdout']==case['absent']['stdout']==case['false']['stdout']
        values=lambda t:next(l.split()[1:7] for l in t['stdout'].splitlines() if l.lstrip().startswith('STATIC_SEED_SOURCE_VALUES'))
        assert values(case['true'])==previous['cases'][label]['physical_values_exact']
    assert len(r['cases'])==24
    r.update(absent_false_stdout_source_work_values_exact_to_incumbent=True,true_source_values_exact_to_qualified_candidate=True)
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,'24_ABSENT_FALSE_INCUMBENT_EXACT_TRUE_CANDIDATE_EXACT')
if __name__=='__main__':run(sys.argv[1])
