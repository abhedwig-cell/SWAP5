"""Fresh O0/O2 arithmetic-only reversal kernel from original source words."""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'prefix-reversal'
def run(opt):
    i=1
    while (RAW/f'{opt}-kernel-{i:03d}.json').exists():i+=1
    worker=Path(RES[opt]['path'])/f'worker-science03-reversal-kernel-{i:03d}';worker.mkdir()
    flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-I'+str(worker),'-J'+str(worker)]
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    native=json.loads((PREVIOUS.parent/'cached-positive-profile'/f'{opt}-result.json').read_text());result=dict(worker=str(worker),compiler_sha256=sha(COMPILER),source_base='24f0bef159',flags=flags,sources=[],input=native['input'],input_sha256=sha(native['input']))
    objects=[]
    for name in ('src/process/macropore/mod_macropore_reference_disc.f90','src/process/macropore/mod_macropore_reversal_kernel.f90','tests/macro_complete01/science03_reversal_kernel_probe.f90'):
        p=REPO/name;dest=worker/p.name;dest.write_bytes(p.read_bytes());obj=worker/(p.stem+'.o');trial=command([COMPILER,*flags,'-c',dest,'-o',obj],worker)
        result['sources'].append(dict(source=str(dest),source_sha256=sha(dest),original_source=name,compile=trial));assert trial['returncode']==0,trial
        result['sources'][-1].update(object=str(obj),object_sha256=sha(obj));objects.append(obj)
    exe=worker/'kernel.exe';result['link']=command([COMPILER,*flags,*objects,'-o',exe],worker);assert result['link']['returncode']==0,result['link']
    result.update(executable=str(exe),executable_sha256=sha(exe));result['trial']=command([exe,result['input']],worker)
    assert result['trial']['returncode']==0 and result['trial']['seconds']<20,result['trial']
    (RAW/f'{opt}-kernel-{i:03d}.json').write_text(json.dumps(result,indent=2)+'\n');print(opt,result['trial']['stdout'])
if __name__=='__main__':run(sys.argv[1])
