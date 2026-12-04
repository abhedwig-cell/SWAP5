"""Fresh native atomic selected reference publication and own native re-read."""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'reversal-publication'

def run(opt):
    RAW.mkdir(exist_ok=True);i=1
    while (RAW/f'{opt}-{i:03d}').exists():i+=1
    dest=RAW/f'{opt}-{i:03d}';dest.mkdir()
    worker=Path(RES[opt]['path'])/f'worker-science03-reversal-publication-{i:03d}';worker.mkdir()
    build=json.loads((PREVIOUS.parent/'pooled-stock-host'/f'{opt}-dependency-build.json').read_text());entries=build['objects']
    for e in entries:assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
    flags=[f for f in entries[-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-I'+build['worker'],'-J'+str(worker)]
    native=json.loads((PREVIOUS.parent/'clipped-prefix-native'/f'{opt}-result.json').read_text())
    result=dict(worker=str(worker),compiler_sha256=sha(COMPILER),flags=flags,build=build,sources=[],input=native['input'],input_sha256=sha(native['input']),negative=native['negative'],negative_sha256=sha(native['negative']))
    def persist():(dest/'partial-result.json').write_text(json.dumps(result,indent=2)+'\n')
    objects=[]
    for name in ('src/process/macropore/mod_macropore_pooled_contact_path.f90','src/process/macropore/mod_macropore_pooled_geometry_integral.f90',
        'src/process/macropore/mod_macropore_reference_disc.f90','src/process/macropore/mod_macropore_pooled_reference.f90',
        'src/process/macropore/mod_macropore_reversal_kernel.f90','src/process/macropore/mod_macropore_reversal_history.f90',
        'src/process/macropore/mod_macropore_reversal_prefix.f90','src/process/macropore/mod_macropore_reference_endpoint_root.f90',
        'src/process/macropore/mod_macropore_pooled_reference_factored.f90','src/process/macropore/mod_macropore_reversal_publication.f90',
        'tests/macro_complete01/science03_reversal_publication_probe.f90'):
        p=REPO/name;s=worker/p.name;s.write_bytes(p.read_bytes());obj=worker/(p.stem+'.o');trial=command([COMPILER,*flags,'-c',s,'-o',obj],worker)
        result['sources'].append(dict(source=str(s),source_sha256=sha(s),original_source=name,compile=trial));persist();assert trial['returncode']==0,trial
        result['sources'][-1].update(object=str(obj),object_sha256=sha(obj));objects.append(obj)
    exe=worker/'publication.exe';rsp=worker/'link.rsp'
    rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"' for x in [*flags,*[e['object'] for e in entries[:-1]],*objects,'-o',exe])+'\n')
    result['link']=command([COMPILER,'@'+str(rsp)],worker);persist();assert result['link']['returncode']==0,result['link']
    result.update(executable=str(exe),executable_sha256=sha(exe),link_response=str(rsp),link_response_sha256=sha(rsp))
    result['trial']=command([exe,result['input'],result['negative']],dest);persist()
    assert result['trial']['returncode']==0 and result['trial']['seconds']<20,result['trial']
    assert (dest/'own-component.bin').exists()
    cold=dest/'cold';cold.mkdir();result['cold']=command([exe,dest/'own-component.bin',result['negative']],cold);persist()
    assert result['cold']['returncode']==0 and result['cold']['stdout']==result['trial']['stdout'] and result['cold']['seconds']<20,result['cold']
    assert (cold/'own-component.bin').read_bytes()==(dest/'own-component.bin').read_bytes()
    projection=dest/'projection';projection.mkdir()
    result['projection']=command([exe,dest/'own-component.bin',result['negative'],'projection'],projection);persist()
    assert result['projection']['returncode']==0 and result['projection']['seconds']<20,result['projection']
    result.update(native_reference_published=True,physical_step_committed=False,full_macro_goal_achieved=False,original_model_periods_launched=0)
    for p in (dest/'result.json',RAW/f'{opt}-result.json'):p.write_text(json.dumps(result,indent=2)+'\n')
    print(opt,result['trial']['stdout'])
if __name__=='__main__':run(sys.argv[1])
