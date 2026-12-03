"""True active refusal/retry and actual direct versus own-native continuation."""
import json,shutil,os,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'young14-box-recovery';RAW.mkdir(exist_ok=True)

def run(opt):
    prior=json.loads((PREVIOUS.parent/'young14-young-box'/(opt+'-result.json')).read_text());entries=prior['build']['objects']
    number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir();worker=Path(RES[opt]['path'])/f'worker-science03-young14-box-recovery-{number:03d}';worker.mkdir()
    ch=sha(COMPILER)
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
        for path,digest in e['modules'].items():assert sha(path)==digest;shutil.copyfile(path,worker/Path(path).name)
    replacement=prior['replacement'];assert sha(replacement['source'])==replacement['source_sha256'] and sha(replacement['object'])==replacement['object_sha256']
    flags=[f for f in entries[-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-J'+str(worker)]
    objects=[replacement['object'] if Path(e['source']).name==Path(replacement['source']).name else e['object'] for e in entries[:-1]]
    records={};executables={}
    for label in ('retry','native'):
        src=REPO/('tests/macro_complete01/science03_young14_box_'+label+'.f90');obj=worker/(label+'.o')
        cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker);assert cr['returncode']==0,cr
        exe=worker/(label+'.exe');rsp=worker/(label+'.rsp');args=[*flags,*objects,obj,'-o',exe]
        rsp.write_text('\n'.join('"'+str(a).replace('\\','/')+'"' for a in args)+'\n');link=command([COMPILER,'@'+str(rsp)],worker);assert link['returncode']==0,link
        records[label]=dict(source=str(src),source_sha256=sha(src),object=str(obj),object_sha256=sha(obj),compile=cr,link=link,
            link_response=str(rsp),link_response_sha256=sha(rsp),executable=str(exe),executable_sha256=sha(exe));executables[label]=exe
    r=dict(prior=prior,programs=records,folder=str(dest),runs={})
    (dest/'build.json').write_text(json.dumps(r,indent=2)+'\n')
    original=Path(prior['trial']['argv'][3]);inp=prior['trial']['argv'][1]
    os.environ['SWAP5_DIAG_MATERIAL_EVENTS']='1';os.environ['SWAP5_DIAG_YOUNG_BOUND']='1'
    for label,mode in (('retry','reject-retry'),('retry','direct'),('retry','cold'),('native','write'),('native','read')):
        key=label+'-'+mode;out=dest/key;out.mkdir()
        initial=dest/'retry-reject-retry/refusal014-owner.bin' if key=='retry-cold' else dest/'native-write/checkpoint.bin' if key=='native-read' else original
        os.environ['SWAP5_YOUNG14_CAPTURE']=str(out/'captured')
        args=[executables[label],inp,mode,initial,out]+(['17688'] if label=='retry' else [])
        trial=command(args,out);r['runs'][key]=trial
        (dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n')
        assert trial['returncode']==0,dict(key=key,stdout=trial['stdout'][-2000:],stderr=trial['stderr'][-1500:])
        for p in out.glob('step*-before.bin'):assert p.read_bytes()==p.with_name(p.name.replace('-before','-after')).read_bytes()
    assert (dest/'retry-reject-retry/refusal014-owner.bin').read_bytes()==original.read_bytes()
    for mode in ('direct','cold'):assert (dest/f'retry-{mode}/result-owner.bin').read_bytes()==(dest/'retry-reject-retry/result-owner.bin').read_bytes()
    assert sha(dest/'native-write/checkpoint.bin')==prior['result_owner_sha256']
    for label in ('step015-before.bin','step015-after.bin','result-owner.bin'):
        assert (dest/'native-write'/label).read_bytes()==(dest/'native-read'/label).read_bytes(),label
    r['retry_owner_sha256']=sha(dest/'retry-direct/result-owner.bin');r['continuation_owner_sha256']=sha(dest/'native-read/result-owner.bin')
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    for key,trial in r['runs'].items():print(opt,key,'\n'.join(l for l in trial['stdout'].splitlines() if l.lstrip().startswith(('REFINE_ADMISSION','FMR_SOURCE'))),flush=True)

if __name__=='__main__':run(sys.argv[1])
