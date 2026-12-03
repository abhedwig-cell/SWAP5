"""Requalify the existing active refusal/retry/own-cold context against fresh current198 ABI."""
import json,sys,hashlib,zipfile
from pathlib import Path
from run_science03 import REPO,RECORD,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
ROOT=PREVIOUS.parent;RAW=ROOT/'pooled-stock-host-preservation';RAW.mkdir(exist_ok=True)

def retained(path):
    digest=sha(path)
    for name in ('SCIENCE03_ARRIVAL_GROUP_RUNTIME_EVIDENCE.zip','SCIENCE03_CLOCK_PREFIX_RUNTIME_EVIDENCE.zip'):
        receipt=json.loads((RECORD/name.replace('_EVIDENCE.zip','_PRESERVATION.json')).read_text());assert sha(RECORD/name)==receipt['sha256']
        with zipfile.ZipFile(RECORD/name) as z:
            matches=[r for r in json.loads(z.read('MANIFEST.json'))['files'] if r['sha256']==digest]
            if not matches:continue
            r=matches[0];owner=r.get('archive',name)
            if owner==name:data=z.read(r['member'])
            else:
                assert sha(RECORD/owner)==json.loads((RECORD/owner.replace('_EVIDENCE.zip','_PRESERVATION.json')).read_text())['sha256']
                with zipfile.ZipFile(RECORD/owner) as other:data=other.read(r['member'])
            assert hashlib.sha256(data).hexdigest()==digest and data==Path(path).read_bytes()
            return dict(archive=name,owner=owner,member=r['member'],role=r['path'],sha256=digest)
    raise AssertionError(('unpreserved old native input/output',str(path),digest))

def run(opt):
    build=json.loads((ROOT/'pooled-stock-host'/(opt+'-dependency-build.json')).read_text());entries=build['objects']
    assert build['all198_fresh'] and len(entries)==198
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and sha(COMPILER)==e['compiler_sha256']
        for p,h in e['modules'].items():assert sha(p)==h
    prior=json.loads((ROOT/'arrival-group-runtime-recovery'/(opt+'-result.json')).read_text())
    number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir();worker=Path(RES[opt]['path'])/f'worker-science03-pooled-stock-host-preservation-{number:03d}';worker.mkdir()
    r=dict(build=build,folder=str(dest),cap=prior['cap'],programs={},runs={},preserved_old_native=[])
    def persist():(dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n')
    flags=[f for f in entries[-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+build['worker'],'-J'+str(worker)]
    for label in ('retry','native'):
        old=prior['programs'][label];source=Path(old['source']);assert sha(source)==old['source_sha256']
        src=worker/(label+'.f90');src.write_bytes(source.read_bytes());obj=worker/(label+'.o');exe=worker/(label+'.exe');rsp=worker/(label+'.rsp')
        cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker)
        r['programs'][label]=dict(source=str(src),source_sha256=sha(src),compile=cr);persist();assert cr['returncode']==0,cr
        rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"' for x in [*flags,*[e['object'] for e in entries[:-1]],obj,'-o',exe])+'\n')
        lr=command([COMPILER,'@'+str(rsp)],worker);assert lr['returncode']==0,lr
        r['programs'][label].update(object=str(obj),object_sha256=sha(obj),executable=str(exe),executable_sha256=sha(exe),link=lr,link_response=str(rsp),link_response_sha256=sha(rsp));persist()
    for key in ('retry-reject-retry','retry-direct','retry-cold','native-write','native-read'):
        label=key.split('-')[0];old=prior['runs'][key];argv=list(old['argv']);out=dest/key;out.mkdir()
        source=Path(argv[3]);r['preserved_old_native'].append(retained(source))
        if key=='retry-cold':source=dest/'retry-reject-retry'/source.name
        if key=='native-read':source=dest/'native-write'/source.name
        argv[0]=r['programs'][label]['executable'];argv[3]=str(source);argv[4]=str(out)
        trial=command(argv,out);r['runs'][key]=trial;persist();assert trial['returncode']==0 and trial['seconds']<20,trial
        for p in out.glob('*.bin'):
            expected=Path(prior['folder'])/key/p.name;assert p.read_bytes()==expected.read_bytes(),str(p)
            r['preserved_old_native'].append(retained(expected))
        print(opt,key,'EXACT_PRECHANGE_NATIVE_BYTES_PASS',trial['seconds'],flush=True)
    r.update(all_old_context_native_bytes_exact=True,retry_owner_sha256=sha(dest/'retry-direct/result-owner.bin'),
        own28_sha256=sha(dest/'native-write/checkpoint.bin'),own29_sha256=sha(dest/'native-read/result-owner.bin'),
        model_period_invocations=0,production_default_changed=False,full_macro_goal_achieved=False)
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')

if __name__=='__main__':run(sys.argv[1])
