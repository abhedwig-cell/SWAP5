"""Selected full spatial source cost/coverage; no outer-error admission."""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'curve-source-profile'
def run(opt):
    RAW.mkdir(exist_ok=True);basis=json.loads((PREVIOUS.parent/'curve-source-owner'/f'{opt}-result.json').read_text());i=1
    while (RAW/f'{opt}-{i:03d}').exists():i+=1
    dest=RAW/f'{opt}-{i:03d}';dest.mkdir();resources=json.loads((REPO/'integration/macro-complete01/SCIENCE03_CURRENT_CURVE_RESOURCES.json').read_text())
    worker=Path(resources[opt]['path'])/f'worker-curve-profile-{i:03d}';worker.mkdir()
    for e in basis['build']['objects']:assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
    for e in basis['fresh_objects']:assert sha(REPO/e['original_source'])==e['source_sha256']==sha(e['source']) and sha(e['object'])==e['object_sha256']
    owner_worker=Path(basis['executable']).parent
    flags=[f for f in basis['build']['objects'][-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-I'+str(owner_worker),'-I'+basis['build']['worker'],'-J'+str(worker)]
    label='tests/macro_complete01/science03_curve_profile_probe.f90';source=worker/Path(label).name;source.write_bytes((REPO/label).read_bytes());obj=worker/(source.stem+'.o')
    r=dict(basis=basis,folder=str(dest),worker=str(worker),compiler_sha256=sha(COMPILER),source=str(source),original_source=label,source_sha256=sha(source),runs={})
    def persist():(dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n')
    r['compile']=command([COMPILER,*flags,'-c',source,'-o',obj],worker);persist();assert r['compile']['returncode']==0,r['compile']
    r.update(object=str(obj),object_sha256=sha(obj));exe=worker/'profile.exe';rsp=worker/'link.rsp'
    objects=[e['object'] for e in basis['build']['objects'][:-1]]+[e['object'] for e in basis['fresh_objects'][:-1]]+[obj]
    rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"' for x in [*flags,*objects,'-o',exe])+'\n')
    r['link']=command([COMPILER,'@'+str(rsp)],worker);persist();assert r['link']['returncode']==0,r['link']
    r.update(executable=str(exe),executable_sha256=sha(exe),link_response=str(rsp),link_response_sha256=sha(rsp),input=basis['input'],input_sha256=basis['input_sha256'])
    from qualify_science03_pooled_point_source import rows
    def trial(label,cap,mode,capsule=None):
        out=dest/label;out.mkdir();t=command([exe,capsule or r['input'],'0',str(cap),'1','256',mode],out);r['runs'][label]=t;persist()
        assert t['returncode']==0 and t['seconds']<20,t
        assert (out/'own-component.bin').read_bytes()==Path(r['input']).read_bytes()
        print(opt,label,rows(t['stdout'],'PROFILE_RESULT'),flush=True);return t
    full=trial('phi',20000,'phi');trial('darcy',20000,'darcy');total=int(rows(full['stdout'],'PROFILE_RESULT')[0][-2])
    assert rows(full['stdout'],'PROFILE_RESULT')[0][1]=='T'
    late=trial('late',total-1,'phi');assert rows(late['stdout'],'PROFILE_RESULT')[0][1]=='F' and not rows(late['stdout'],'PROFILE_ESTIMATE')
    fresh=trial('fresh',20000,'phi',dest/'late/own-component.bin');assert fresh['stdout']==full['stdout']
    r.update(total_work=total,external_visits=35,complete_flux_quadrature_qualified=False,whole_coupled_source_qualified=False,physical_step_committed=False,original_periods_launched=0,full_macro_goal_achieved=False)
    for p in (dest/'result.json',RAW/f'{opt}-result.json'):p.write_text(json.dumps(r,indent=2)+'\n')
if __name__=='__main__':run(sys.argv[1])
