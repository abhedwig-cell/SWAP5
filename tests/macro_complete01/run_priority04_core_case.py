"""One actual FMR column, real MvG/HeadCalc and one active standard domain."""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
def run(opt):
    resources=json.loads((REPO/'integration/macro-complete01/PRIORITY04_RESOURCES.json').read_text());raw=Path(resources['raw']);raw.mkdir(exist_ok=True)
    basis=json.loads((PREVIOUS.parent/'pooled-stock-host'/f'{opt}-dependency-build.json').read_text());entries=basis['objects']
    for e in entries:assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
    i=1
    while (raw/f'{opt}-{i:03d}').exists():i+=1
    dest=raw/f'{opt}-{i:03d}';dest.mkdir();worker=Path(resources[opt]['path'])/f'core-{i:03d}';worker.mkdir()
    label='tests/macro_complete01/priority04_core_case.f90';source=worker/Path(label).name;source.write_bytes((REPO/label).read_bytes());obj=worker/'probe.o'
    flags=[f for f in entries[-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-I'+basis['worker'],'-J'+str(worker)]
    r=dict(basis=basis,worker=str(worker),folder=str(dest),source=str(source),original_source=label,source_sha256=sha(source),compiler_sha256=sha(COMPILER),runs={})
    def persist():(dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n')
    r['compile']=command([COMPILER,*flags,'-c',source,'-o',obj],worker);persist();assert r['compile']['returncode']==0,r['compile']
    r.update(object=str(obj),object_sha256=sha(obj));exe=worker/'core.exe';rsp=worker/'link.rsp'
    rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"' for x in [*flags,*[e['object'] for e in entries[:-1]],obj,'-o',exe])+'\n')
    r['link']=command([COMPILER,'@'+str(rsp)],worker);persist();assert r['link']['returncode']==0,r['link']
    r.update(executable=str(exe),executable_sha256=sha(exe),link_response=str(rsp),link_response_sha256=sha(rsp))
    for case in ('exchange','rain'):
        out=dest/case;out.mkdir();t=command([exe,case],out);r['runs'][case]=t;persist();print(opt,case,t['returncode'],t['stdout'],t['stderr'],flush=True)
    r.update(core_milestone_complete=False,cold_restart_qualified=False,canonical_admitted=False,full_macro_goal_achieved=False)
    for p in (dest/'result.json',raw/f'{opt}-result.json'):p.write_text(json.dumps(r,indent=2)+'\n')
if __name__=='__main__':run(sys.argv[1])
