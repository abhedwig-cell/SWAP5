"""Actual typed native curve, isolated registered build and native word owner."""
import json,sys,subprocess
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'current-curve-native'

def run(opt,resource):
    resource=Path(resource);assert resource.is_absolute() and resource.is_dir()
    RAW.mkdir(exist_ok=True);i=1
    while (RAW/f'{opt}-{i:03d}').exists():i+=1
    dest=RAW/f'{opt}-{i:03d}';dest.mkdir();worker=resource/f'worker-{i:03d}';worker.mkdir()
    build=json.loads((PREVIOUS.parent/'pooled-stock-host'/f'{opt}-dependency-build.json').read_text());entries=build['objects']
    for e in entries:assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
    flags=[f for f in entries[-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-I'+build['worker'],'-J'+str(worker)]
    native=json.loads((PREVIOUS.parent/'cached-positive-profile'/f'{opt}-result.json').read_text())
    result=dict(resource=str(resource),worker=str(worker),compiler_sha256=sha(COMPILER),flags=flags,build=build,sources=[],input=native['input'],input_sha256=sha(native['input']),implementation=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip())
    def persist():(dest/'partial-result.json').write_text(json.dumps(result,indent=2)+'\n')
    objects=[]
    for name in ('src/process/macropore/mod_macropore_pooled_contact_path.f90','src/process/macropore/mod_macropore_pooled_geometry_integral.f90',
        'src/process/macropore/mod_macropore_reference_disc.f90','src/process/macropore/mod_macropore_pooled_reference.f90',
        'src/process/macropore/mod_macropore_reversal_kernel.f90','src/process/macropore/mod_macropore_reversal_history.f90',
        'src/process/macropore/mod_macropore_current_reference_curve.f90','tests/macro_complete01/science03_current_curve_probe.f90'):
        p=REPO/name;s=worker/p.name;s.write_bytes(p.read_bytes());obj=worker/(p.stem+'.o');trial=command([COMPILER,*flags,'-c',s,'-o',obj],worker)
        result['sources'].append(dict(source=str(s),source_sha256=sha(s),original_source=name,compile=trial));persist();assert trial['returncode']==0,trial
        result['sources'][-1].update(object=str(obj),object_sha256=sha(obj));objects.append(obj)
    exe=worker/'curve.exe';rsp=worker/'link.rsp'
    rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"' for x in [*flags,*[e['object'] for e in entries[:-1]],*objects,'-o',exe])+'\n')
    result['link']=command([COMPILER,'@'+str(rsp)],worker);persist();assert result['link']['returncode']==0,result['link']
    result.update(executable=str(exe),executable_sha256=sha(exe),link_response=str(rsp),link_response_sha256=sha(rsp))
    result['trial']=command([exe,result['input']],dest);persist()
    assert result['trial']['returncode']==0 and result['trial']['seconds']<20,result['trial']
    assert (dest/'own-component.bin').read_bytes()==Path(result['input']).read_bytes()
    cold=dest/'cold';cold.mkdir();result['cold']=command([exe,dest/'own-component.bin'],cold);persist()
    assert result['cold']['returncode']==0 and result['cold']['stdout']==result['trial']['stdout'] and result['cold']['seconds']<20,result['cold']
    assert (cold/'own-component.bin').read_bytes()==Path(result['input']).read_bytes()
    result.update(native_curve_implemented=True,native_reference_published=False,physical_step_committed=False,full_macro_goal_achieved=False,original_model_periods_launched=0)
    for p in (dest/'result.json',RAW/f'{opt}-result.json'):p.write_text(json.dumps(result,indent=2)+'\n')
    print(opt,result['trial']['stdout'])
if __name__=='__main__':run(*sys.argv[1:])
