"""Decode and query the nine literal21 candidates, each standalone and paid."""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
from run_science03_refinement128_point_equivalence import program
import run_science03_refinement128_frames as frames
ROOT=PREVIOUS.parent;RAW=ROOT/'refinement21-points'
CACHE=ROOT/'refinement128-runtime'

def run(opt):
    frames.RAW=ROOT/'refinement21-diagnostic'
    if not (frames.RAW/(opt+'-frames.json')).exists():frames.run(opt)
    b=json.loads((CACHE/(opt+'-dependency-build.json')).read_text());entries=b['objects'];ch=sha(COMPILER)
    number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    worker=Path(RES[opt]['path'])/f'worker-science03-{RAW.name}-{number:03d}';worker.mkdir()
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir(parents=True)
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
        for p,h in e['modules'].items():assert sha(p)==h
    src=worker/'point.f90';src.write_text(program());obj=worker/'point.o';exe=worker/'point.exe';rsp=worker/'link.rsp'
    flags=[f for f in entries[-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+b['worker'],'-J'+str(worker)]
    cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker);assert cr['returncode']==0,cr
    rsp.write_text('\n'.join('"'+str(a).replace('\\','/')+'"' for a in [*flags,*[e['object'] for e in entries[:-1]],obj,'-o',exe])+'\n')
    link=command([COMPILER,'@'+str(rsp)],worker);assert link['returncode']==0,link
    r=dict(build=b,folder=str(dest),source=str(src),source_sha256=sha(src),object=str(obj),object_sha256=sha(obj),compile=cr,link=link,
        link_response=str(rsp),link_response_sha256=sha(rsp),executable=str(exe),executable_sha256=sha(exe),cases={},full_macro_goal_achieved=False)
    diagnostic=json.loads((ROOT/'refinement21-diagnostic'/(opt+'-result.json')).read_text())
    accepted=Path(diagnostic['trial']['argv'][3]);inp=ROOT/'incremental-integrated20'/(opt+'-input.txt')
    for capture in sorted(Path(diagnostic['folder']).glob('point-*.macro.bin')):
        label=capture.name.removesuffix('.macro.bin');folder=dest/label;folder.mkdir()
        component=folder/'candidate.bin';component.write_bytes(capture.read_bytes())
        vals=capture.with_name(label+'.parameters.txt').read_text().split()
        component.with_name(component.name+'.parameters.txt').write_text(' '.join(vals[i] for i in (0,1,24,25,26))+'\n')
        out=folder/'source';out.mkdir()
        saved=sorted(RAW.glob(opt+'-*/'+label+'/trial.json'))
        if saved:
            trial=json.loads(saved[0].read_text());previous=Path(trial['argv'][4])
            assert (previous/'source-owner.bin').read_bytes()==capture.read_bytes()
            (out/'source-owner.bin').write_bytes((previous/'source-owner.bin').read_bytes())
        else:trial=command([exe,inp,'source',component,out,accepted],out)
        (folder/'trial.json').write_text(json.dumps(trial,indent=2)+'\n')
        assert trial['returncode']==0,trial
        assert (out/'source-owner.bin').read_bytes()==capture.read_bytes()
        prefix=int(next(l.split()[1] for l in trial['stdout'].splitlines() if l.lstrip().startswith('REFINE128_STANDALONE_PREFIX_WORK')))
        source=next(l.split() for l in trial['stdout'].splitlines() if l.lstrip().startswith('STATIC_SEED_SOURCE_UNIT'))
        assert source[1:3]==['T','1'] and prefix+int(source[3])<=20000
        r['cases'][label]=dict(trial=trial,candidate_sha256=sha(capture),standalone_prefix_work=prefix,
            source_work=int(source[3]),physical_values=next(l.split()[1:7] for l in trial['stdout'].splitlines() if l.lstrip().startswith('STATIC_SEED_SOURCE_VALUES')))
    assert len(r['cases'])==9
    (RAW/(opt+'-result.json')).write_text(json.dumps(r,indent=2)+'\n');print(opt,'NINE_LITERAL21_SOURCE_POINTS_PAID_AND_NATIVE_UNCHANGED')

if __name__=='__main__':run(sys.argv[1])
