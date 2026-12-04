"""Typed immutable original-history binding through the actual native interface."""
import json,sys,struct,math
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'reversal-prefix-native'

def run(opt,node='1'):
    node=int(node);assert node in (1,2)
    raw=RAW if node==1 else PREVIOUS.parent/'clipped-prefix-native'
    raw.mkdir(exist_ok=True)
    i=1
    while (raw/f'{opt}-{i:03d}').exists():i+=1
    dest=raw/f'{opt}-{i:03d}';dest.mkdir()
    worker=Path(RES[opt]['path'])/f'worker-science03-{raw.name}-{i:03d}';worker.mkdir()
    build=json.loads((PREVIOUS.parent/'pooled-stock-host'/f'{opt}-dependency-build.json').read_text());entries=build['objects']
    for e in entries:assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
    flags=[f for f in entries[-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-I'+build['worker'],'-J'+str(worker)]
    native=json.loads((PREVIOUS.parent/'cached-positive-profile'/f'{opt}-result.json').read_text())
    prior_negative=PREVIOUS.parent/'prefix-reversal/identity-negative-input.bin'
    # One ULP in existing partly wet domain1, with exact native local upper
    # ratios and continuity. The prior subnormal domain2 negative violates
    # the native pooled stock order and is retained as a decoder negative.
    original=Path(native['input']).read_bytes();words=list(struct.unpack('<'+'q'*(len(original)//8),original))
    nd=nn=2;offset=7+nd+5*nd*nn+nn+5+1+nn+3*nn+2+nd+nn;stride=7+8*nd;changes=[]
    def real(i):return struct.unpack('<d',struct.pack('<q',words[i]))[0]
    def write(i,value):
        changes.append(dict(word=i,before=real(i),after=value));words[i]=struct.unpack('<q',struct.pack('<d',value))[0]
    for fi,ep in ((4,1),(6,0)):
        base=offset+fi*stride;ci=base+7+ep*nd;wi=base+7+(6+ep)*nd;ui=base+7+(4+ep)*nd
        v=math.nextafter(real(wi),math.inf);write(wi,v);write(ui,v/real(ci))
    negative=dest/'native-identity-negative.bin';negative.write_bytes(struct.pack('<'+'q'*len(words),*words))
    result=dict(worker=str(worker),compiler_sha256=sha(COMPILER),flags=flags,build=build,sources=[],input=native['input'],input_sha256=sha(native['input']),negative=str(negative),negative_sha256=sha(negative),negative_changes=changes,prior_negative=str(prior_negative),prior_negative_sha256=sha(prior_negative))
    def persist():(dest/'partial-result.json').write_text(json.dumps(result,indent=2)+'\n')
    objects=[]
    for name in ('src/process/macropore/mod_macropore_pooled_contact_path.f90','src/process/macropore/mod_macropore_pooled_geometry_integral.f90',
        'src/process/macropore/mod_macropore_reference_disc.f90','src/process/macropore/mod_macropore_pooled_reference.f90',
        'src/process/macropore/mod_macropore_reversal_kernel.f90','src/process/macropore/mod_macropore_reversal_history.f90',
        'src/process/macropore/mod_macropore_reversal_prefix.f90',
        'tests/macro_complete01/science03_reversal_prefix_probe.f90'):
        p=REPO/name;s=worker/p.name;s.write_bytes(p.read_bytes());obj=worker/(p.stem+'.o');trial=command([COMPILER,*flags,'-c',s,'-o',obj],worker)
        result['sources'].append(dict(source=str(s),source_sha256=sha(s),original_source=name,compile=trial));persist();assert trial['returncode']==0,trial
        result['sources'][-1].update(object=str(obj),object_sha256=sha(obj));objects.append(obj)
    exe=worker/'history.exe';rsp=worker/'link.rsp'
    rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"' for x in [*flags,*[e['object'] for e in entries[:-1]],*objects,'-o',exe])+'\n')
    result['link']=command([COMPILER,'@'+str(rsp)],worker);persist();assert result['link']['returncode']==0,result['link']
    result.update(executable=str(exe),executable_sha256=sha(exe),link_response=str(rsp),link_response_sha256=sha(rsp))
    mode='node2' if node==2 else 'controls'
    result['trial']=command([exe,result['input'],negative,mode],dest);persist()
    assert result['trial']['returncode']==0 and result['trial']['seconds']<20,result['trial']
    assert (dest/'own-component.bin').read_bytes()==Path(result['input']).read_bytes()
    cold=dest/'cold';cold.mkdir();result['cold']=command([exe,dest/'own-component.bin',negative,mode],cold);persist()
    assert result['cold']['returncode']==0 and result['cold']['stdout']==result['trial']['stdout'] and result['cold']['seconds']<20,result['cold']
    assert (cold/'own-component.bin').read_bytes()==Path(result['input']).read_bytes()
    result.update(native_prefix_integrated=True,selected_node=node,full_macro_goal_achieved=False,original_model_periods_launched=0)
    for p in (dest/'result.json',raw/f'{opt}-result.json'):p.write_text(json.dumps(result,indent=2)+'\n')
    print(opt,result['trial']['stdout'])
if __name__=='__main__':run(*sys.argv[1:])
