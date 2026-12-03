"""Official API24literal controls and policy1native control, reusing verified callers."""
import json,os,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
ROOT=PREVIOUS.parent;RAW=ROOT/'bounded-runtime-controls';RAW.mkdir(exist_ok=True)
def load(p):return json.loads(Path(p).read_text())
def run(opt):
    b=load(ROOT/'bounded-runtime'/(opt+'-dependency-build.json'));entries=b['objects'];ch=sha(COMPILER)
    prior=load(ROOT/'bounded-policy-points'/(opt+'-result.json'));one=load(ROOT/'bounded-policy1'/(opt+'-result.json'))
    worker=Path(RES[opt]['path'])/'worker-science03-bounded-runtime-controls';worker.mkdir();dest=RAW/(opt+'-001');dest.mkdir()
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
        for p,h in e['modules'].items():assert sha(p)==h
    flags=[f for f in entries[-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+b['worker'],'-J'+str(worker)]
    r=dict(build=b,folder=str(dest),programs={},cases={},policy1_runs={},full_macro_goal_achieved=False)
    def persist():(dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n')
    def link(label,obj,record):
        exe=worker/(label+'.exe');rsp=worker/(label+'.rsp')
        rsp.write_text('\n'.join('"'+str(a).replace('\\','/')+'"' for a in [*flags,*[e['object'] for e in entries[:-1]],obj,'-o',exe])+'\n')
        lr=command([COMPILER,'@'+str(rsp)],worker);assert lr['returncode']==0,lr
        r['programs'][label]=dict(record,executable=str(exe),executable_sha256=sha(exe),link=lr,link_response=str(rsp),link_response_sha256=sha(rsp));persist();return exe
    for label in ('absent','false','true'):
        p=prior['programs'][label];assert sha(p['source'])==p['source_sha256'] and sha(p['object'])==p['object_sha256']
        link(label,p['object'],dict(source=p['source'],source_sha256=p['source_sha256'],object=p['object'],object_sha256=p['object_sha256'],
            same_qualified_public_ABI_caller_reused=True))
    inp=ROOT/'incremental-integrated20'/(opt+'-input.txt')
    for key,case in prior['cases'].items():
        folder=dest/key;folder.mkdir();component=Path(prior['folder'])/key/'candidate.bin';assert sha(component)==case['candidate_sha256']
        r['cases'][key]={}
        for label in ('absent','false','true'):
            out=folder/label;out.mkdir();trial=command([r['programs'][label]['executable'],inp,'source',component,out],out)
            r['cases'][key][label]=trial;persist();assert trial['returncode']==0 and trial['stdout']==case[label]['stdout'],trial
            assert (out/'source-owner.bin').read_bytes()==component.read_bytes()
    p=one['programs']['selected'];assert sha(p['source'])==p['source_sha256'];src=worker/'policy1.f90';src.write_bytes(Path(p['source']).read_bytes());obj=worker/'policy1.o'
    cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker);assert cr['returncode']==0,cr
    exe=link('policy1',obj,dict(source=str(src),source_sha256=sha(src),object=str(obj),object_sha256=sha(obj),compile=cr))
    checkpoint=dest/'policy1-checkpoint.bin';os.environ['SWAP5_DIAG_MATERIAL_EVENTS']='1';os.environ['SWAP5_DIAG_YOUNG_BOUND']='1'
    for mode in ('write','read'):
        out=dest/('policy1-'+mode);out.mkdir();trial=command([exe,inp,mode,checkpoint,out,'1','16'],out)
        r['policy1_runs'][mode]=trial;persist();assert trial['returncode']==0,trial
        for native in out.glob('*.bin'):assert native.read_bytes()==(Path(one['folder'])/('selected-'+mode)/native.name).read_bytes()
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,'OFFICIAL24_API_CONTROLS_AND_POLICY1_NATIVE_EXACT')
if __name__=='__main__':run(sys.argv[1])
