"""Final source uncertainty and original-source bypass at the smaller refusal."""
import json,shutil,os,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_cold_material import PREVIOUS
from run_science03_sat_fd_private import provider_source
RAW=PREVIOUS.parent/'sat-fd-diagnostic';RAW.mkdir(exist_ok=True)

def run(opt):
    point=json.loads((PREVIOUS.parent/'sat-fd-private'/(opt+'-result.json')).read_text())
    retry=json.loads((PREVIOUS.parent/'sat-fd-retry'/(opt+'-result.json')).read_text());entries=point['build']['objects']
    number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir();worker=Path(RES[opt]['path'])/f'worker-science03-sat-fd-diagnostic-{number:03d}';worker.mkdir()
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and sha(COMPILER)==e['compiler_sha256']
        for path,digest in e['modules'].items():assert sha(path)==digest;shutil.copyfile(path,worker/Path(path).name)
    replacements={};records=[]
    for label in ('src/runtime/mod_macropore_pooled_material_provider.f90','src/runtime/mod_macropore_single_column_runtime.f90'):
        e=next(e for e in entries if e['source']==label)
        if 'pooled_material' in label:text=provider_source()
        else:
            old=point['replacements'][1];assert sha(old['source'])==old['source_sha256'];text=Path(old['source']).read_text()
            marker='dt,pre_work,preflight_work,step%work_used,step%valid';assert text.count(marker)==1
            text=text.replace(marker,marker+',step%rate_error')
        src=worker/Path(label).name;src.write_text(text);obj=worker/(src.stem+'.o')
        flags=[f for f in e['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-J'+str(worker)]
        cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker);assert cr['returncode']==0,cr
        for path,digest in e['modules'].items():assert sha(worker/Path(path).name)==digest
        replacements[label]=obj;records.append(dict(source=str(src),source_sha256=sha(src),object=str(obj),object_sha256=sha(obj),compile=cr))
    result=dict(point=point,retry=retry,replacements=records,folder=str(dest),runs={},links={})
    for mode,prior in (('candidate',point),('original-direct',retry)):
        assert sha(prior['object'])==prior['object_sha256']
        exe=worker/(mode+'.exe');rsp=worker/(mode+'.rsp')
        args=[*flags,*[replacements.get(e['source'],e['object']) for e in entries[:-1]],prior['object'],'-o',exe]
        rsp.write_text('\n'.join('"'+str(a).replace('\\','/')+'"' for a in args)+'\n')
        link=command([COMPILER,'@'+str(rsp)],worker);assert link['returncode']==0,link
        result['links'][mode]=dict(link=link,executable=str(exe),executable_sha256=sha(exe),link_response=str(rsp),link_response_sha256=sha(rsp))
        old=prior['runs']['candidate' if mode=='candidate' else 'direct'];args=old['argv'].copy();args[0]=str(exe)
        out=dest/mode;out.mkdir();args[4]=str(out)
        os.environ['SWAP5_SAT_FD_MODE']='candidate' if mode=='candidate' else 'original';os.environ['SWAP5_DIAG_MATERIAL_EVENTS']='1'
        trial=command(args,out);result['runs'][mode]=trial
        (dest/'partial-result.json').write_text(json.dumps(result,indent=2)+'\n')
        assert trial['returncode']==0 and trial['stdout']==old['stdout'],trial
        for p in Path(old['argv'][4]).glob('*.bin'):assert p.read_bytes()==(out/p.name).read_bytes(),p.name
        if mode=='original-direct':assert 'SAT_FD_REUSE ' not in trial['stderr'] and 'growing-young-derivative-bound' in trial['stdout']
    result['all_prior_stdout_and_native_bytes_exact']=True;result['public_module_bytes_exact']=True
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(result,indent=2)+'\n')
    for mode,r in result['runs'].items():print(opt,mode,'\n'.join(l for l in r['stderr'].splitlines() if l.lstrip().startswith('SAT_FD_RUNTIME')),flush=True)

if __name__=='__main__':run(sys.argv[1])
