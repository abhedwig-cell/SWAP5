"""Actual unchanged-owner fresh evaluation gate, not a physical step."""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from qualify_science03_pooled_point_source import rows
RAW=PREVIOUS.parent/'native-potential-recheck'
def run(opt):
    RAW.mkdir(exist_ok=True);basis=json.loads((PREVIOUS.parent/'native-complete-potential'/f'{opt}-result.json').read_text());i=1
    while (RAW/f'{opt}-{i:03d}').exists():i+=1
    dest=RAW/f'{opt}-{i:03d}';dest.mkdir();resources=json.loads((REPO/'integration/macro-complete01/SCIENCE03_CURRENT_CURVE_RESOURCES.json').read_text())
    worker=Path(resources[opt]['path'])/f'worker-potential-recheck-{i:03d}';worker.mkdir()
    for e in basis['fresh_objects']:assert sha(REPO/e['original_source'])==e['source_sha256']==sha(e['source']) and sha(e['object'])==e['object_sha256']
    for e in basis['build']['objects']:assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
    flags=[f for f in basis['build']['objects'][-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-I'+str(Path(basis['executable']).parent),'-I'+basis['build']['worker'],'-J'+str(worker)]
    label='tests/macro_complete01/science03_native_potential_recheck_probe.f90';source=worker/Path(label).name;source.write_bytes((REPO/label).read_bytes());obj=worker/(source.stem+'.o')
    r=dict(basis=basis,worker=str(worker),folder=str(dest),source=str(source),original_source=label,source_sha256=sha(source),compiler_sha256=sha(COMPILER))
    def persist():(dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n')
    r['compile']=command([COMPILER,*flags,'-c',source,'-o',obj],worker);persist();assert r['compile']['returncode']==0,r['compile']
    r.update(object=str(obj),object_sha256=sha(obj));exe=worker/'recheck.exe';rsp=worker/'link.rsp'
    objects=[e['object'] for e in basis['build']['objects'][:-1]]+[e['object'] for e in basis['fresh_objects'][:-1]]+[obj]
    rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"' for x in [*flags,*objects,'-o',exe])+'\n')
    r['link']=command([COMPILER,'@'+str(rsp)],worker);persist();assert r['link']['returncode']==0,r['link']
    r.update(executable=str(exe),executable_sha256=sha(exe),link_response=str(rsp),link_response_sha256=sha(rsp),input=basis['input'],input_sha256=basis['input_sha256'])
    r['trial']=command([exe,r['input'],'0','20000','1','256','fresh-final'],dest);persist()
    assert r['trial']['returncode']==0 and r['trial']['seconds']<20,r['trial']
    assert rows(r['trial']['stdout'],'POTENTIAL_FRESH_FINAL')[0][1:]==['2','13','20001','F','owner-check']
    assert (dest/'own-component.bin').read_bytes()==Path(r['input']).read_bytes()
    r.update(status='FRESH_SAME_STATE_SOURCE_EVALUATION_REFUSES_UNCHANGED_PROPOSAL_BUDGET',physical_step_qualified=False,full_macro_goal_achieved=False)
    for p in (dest/'result.json',RAW/f'{opt}-result.json'):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,r['trial']['stdout'])
if __name__=='__main__':run(sys.argv[1])
