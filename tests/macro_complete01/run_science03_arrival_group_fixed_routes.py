"""Corrected private group body: same original28/references/recovery/128/policy1."""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_cold_material import PREVIOUS
import run_science03_arrival28_linear_routes as d
ROOT=PREVIOUS.parent;CACHE=ROOT/'arrival-group-fixed'
def load(p):return json.loads(Path(p).read_text())
def probe(opt):
    raw=ROOT/'arrival-group-fixed-probe';raw.mkdir(exist_ok=True);dest=raw/(opt+'-001');dest.mkdir()
    b=load(CACHE/(opt+'-dependency-build.json'));entries=b['objects'];prior=load(ROOT/'arrival-group-private'/(opt+'-result.json'));caller=prior['replacements'][-1]
    worker=Path(RES[opt]['path'])/'worker-science03-arrival-group-fixed-probe';worker.mkdir();ch=sha(COMPILER)
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
        for p,h in e['modules'].items():assert sha(p)==h
    assert sha(caller['object'])==caller['object_sha256'] and sha(caller['source'])==caller['source_sha256']
    flags=[f for f in entries[-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+b['worker'],'-J'+str(worker)]
    exe=worker/'probe.exe';rsp=worker/'link.rsp'
    rsp.write_text('\n'.join('"'+str(a).replace('\\','/')+'"' for a in [*flags,*[e['object'] for e in entries[:-1]],caller['object'],'-o',exe])+'\n')
    lr=command([COMPILER,'@'+str(rsp)],worker);assert lr['returncode']==0,lr
    args=prior['trial']['argv'].copy();args[0]=str(exe);args[4]=str(dest);trial=command(args,dest)
    r=dict(build=b,folder=str(dest),caller=caller,trial=trial,executable=str(exe),executable_sha256=sha(exe),link=lr,link_response=str(rsp),link_response_sha256=sha(rsp))
    (dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n');assert trial['returncode']==0 and trial['stdout']==prior['trial']['stdout'],trial
    for p in Path(prior['folder']).glob('*.bin'):assert p.read_bytes()==(dest/p.name).read_bytes()
    r.update(result_owner_sha256=sha(dest/'result-owner.bin'),initial_owner_sha256=sha(args[3]),full_macro_goal_achieved=False)
    for p in (dest/'result.json',raw/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,'FIXED_GROUP_ORIGINAL28_EXACT',r['result_owner_sha256'])
def run(opt,case):
    if case=='probe':return probe(opt)
    if case=='policy1':
        import run_science03_clock_prefix_policy1 as p
        p.CACHE=CACHE;p.RAW=ROOT/'arrival-group-fixed-policy1';p.RAW.mkdir(exist_ok=True);return p.run(opt)
    d.TAG='arrival-group-fixed';d.CACHE=CACHE;d.CAP=18465;d.run(opt,case)
if __name__=='__main__':run(sys.argv[1],sys.argv[2])
