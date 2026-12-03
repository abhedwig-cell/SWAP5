"""Same24literal raw candidates, old/private complete sources, no host budget claim."""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
ROOT=PREVIOUS.parent;RAW=ROOT/'old-enclosure-points'
LABEL='src/process/macropore/mod_macropore_growing_history_exchange.f90'
def load(p):return json.loads(Path(p).read_text())
def run(opt):
    new=load(ROOT/'old-enclosure-private'/(opt+'-result.json'));old=load(ROOT/'refinement21-private'/(opt+'-result.json'))
    entries=new['build']['objects'];ch=sha(COMPILER)
    worker=Path(RES[opt]['path'])/'worker-science03-old-enclosure-points';worker.mkdir()
    dest=RAW/(opt+'-001');dest.mkdir(parents=True)
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
        for p,h in e['modules'].items():assert sha(p)==h
    src=REPO/'tests/macro_complete01/science03_young14_source_unit.f90';obj=worker/'point.o'
    flags=[f for f in entries[-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+new['build']['worker'],'-J'+str(worker)]
    cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker);assert cr['returncode']==0,cr
    r=dict(build=new['build'],new=new,old=old,source=str(src),source_sha256=sha(src),object=str(obj),object_sha256=sha(obj),compile=cr,
        folder=str(dest),programs={},cases={},full_macro_goal_achieved=False)
    def persist():(dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n')
    for kind,body in (('old',old),('new',new)):
        assert sha(body['source'])==body['source_sha256'] and sha(body['object'])==body['object_sha256']
        exe=worker/(kind+'.exe');rsp=worker/(kind+'.rsp')
        rsp.write_text('\n'.join('"'+str(a).replace('\\','/')+'"' for a in [*flags,*[body['object'] if e['source']==LABEL else e['object'] for e in entries[:-1]],obj,'-o',exe])+'\n')
        link=command([COMPILER,'@'+str(rsp)],worker);assert link['returncode']==0,link
        r['programs'][kind]=dict(executable=str(exe),executable_sha256=sha(exe),link=link,link_response=str(rsp),link_response_sha256=sha(rsp));persist()
    diagnostic=load(ROOT/'refinement21-half-reference-diagnostic'/(opt+'-result.json'));inp=ROOT/'incremental-integrated20'/(opt+'-input.txt')
    for capture in sorted(Path(diagnostic['folder']).glob('point-*.macro.bin')):
        label=capture.name.removesuffix('.macro.bin');folder=dest/label;folder.mkdir()
        component=folder/'candidate.bin';component.write_bytes(capture.read_bytes());vals=capture.with_name(label+'.parameters.txt').read_text().split()
        component.with_name(component.name+'.parameters.txt').write_text(' '.join(vals[i] for i in (0,1,24,25,26))+'\n')
        case=dict(candidate_sha256=sha(capture));r['cases'][label]=case
        for kind in ('old','new'):
            out=folder/kind;out.mkdir();trial=command([r['programs'][kind]['executable'],inp,'source',component,out],out)
            case[kind]=trial;persist();assert trial['returncode']==0,trial
            assert (out/'source-owner.bin').read_bytes()==capture.read_bytes()
            status=next(l.split() for l in trial['stdout'].splitlines() if l.lstrip().startswith('STATIC_SEED_SOURCE_UNIT'))
            assert status[1:3]==['T','1'] and int(status[3])<=20000
        values=lambda t:next(l.split()[1:7] for l in t['stdout'].splitlines() if l.lstrip().startswith('STATIC_SEED_SOURCE_VALUES'))
        previous=values(case['old']);current=values(case['new'])
        assert [previous[i] for i in (0,1,2,3,5)]==[current[i] for i in (0,1,2,3,5)],'physical rate/components/reference changed at same raw point'
        assert 0<=float(current[4])<=float(previous[4]),'strict inheritedzero proof must not increase source allowance'
        case['physical_values_exact']=values(case['new'])
    assert len(r['cases'])==24
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,'24_LITERAL_RATES_COMPONENTS_REFERENCE_AND_NATIVE_OWNERS_EXACT_NEW_ERROR_NO_LARGER')
if __name__=='__main__':run(sys.argv[1])
