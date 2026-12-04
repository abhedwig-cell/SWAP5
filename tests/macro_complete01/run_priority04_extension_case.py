"""One preselected core extension; reuse the exact qualified hydraulic closure."""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha

def run(opt,case):
    assert case in ('drainage','wetdry')
    resources=json.loads((REPO/'integration/macro-complete01/PRIORITY04_RESOURCES.json').read_text());raw=Path(resources['raw'])
    cold=json.loads((raw/f'{opt}-cold-result.json').read_text());old=Path(cold['worker'])
    for row in cold['compiled']:
        assert sha(REPO/row['source'])==row['source_sha256'];assert sha(row['object'])==row['object_sha256']
    core=json.loads((raw/f'{opt}-result.json').read_text());changed={x['original_source']:x for x in core['changed_implementations']}
    newer={x['source']:x for x in cold['compiled']}
    for row in core['basis']['objects'][:-1]:
        c=newer.get(row['source'],changed.get(row['source'],row));assert sha(REPO/row['source'])==c['source_sha256'];assert sha(c['object'])==c['object_sha256']
    i=1
    while (raw/f'{opt}-{case}-{i:03d}').exists():i+=1
    dest=raw/f'{opt}-{case}-{i:03d}';dest.mkdir();worker=Path(resources[opt]['path'])/f'{case}-{i:03d}';worker.mkdir()
    p=REPO/'tests/macro_complete01/priority04_core_case.f90';snapshot=worker/p.name;snapshot.write_bytes(p.read_bytes());obj=worker/'probe.o'
    flags=[f for f in core['basis']['objects'][-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-I'+str(old),'-I'+core['basis']['worker'],'-J'+str(worker)]
    result=dict(optimization=opt,case=case,worker=str(worker),folder=str(dest),source_sha256=sha(snapshot),compiler_sha256=sha(COMPILER),dependency_cold_result_sha256=sha(raw/f'{opt}-cold-result.json'))
    def persist():(dest/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    result['compile']=command([COMPILER,*flags,'-c',snapshot,'-o',obj],worker);persist();assert result['compile']['returncode']==0,result['compile']
    exe=worker/'extension.exe';rsp=worker/'link.rsp'
    text=(old/'link.rsp').read_text().replace(str(old/'probe.o').replace('\\','/'),str(obj).replace('\\','/')).replace(str(old/'cold.exe').replace('\\','/'),str(exe).replace('\\','/'))
    rsp.write_text(text);result['link']=command([COMPILER,'@'+str(rsp)],worker);persist();assert result['link']['returncode']==0,result['link']
    result['executable_sha256']=sha(exe);result['run']=command([exe,*([case] if case=='drainage' else ['wetdry-write',dest/'wet-first.bin',dest/'wet-first-direct.bin'])],dest);persist();print(json.dumps(result['run']),flush=True)
    assert result['run']['returncode']==0,result['run'];assert result['run']['seconds']<20
    result['cold_runs']={}
    modes=('cold-write-drainage','cold-read-drainage') if case=='drainage' else ('wetdry-write','wetdry-read')
    for mode,capsule,output in [(modes[0],dest/'checkpoint.bin',dest/'direct.bin'),(modes[1],dest/'checkpoint.bin',dest/'restarted.bin')]:
        c=command([exe,mode,capsule,output],dest);result['cold_runs'][mode]=c;persist();assert c['returncode']==0,c
    assert (dest/'direct.bin').read_bytes()==(dest/'restarted.bin').read_bytes()
    result['cold_files']={p.name:dict(bytes=p.stat().st_size,sha256=sha(p)) for p in (dest/'checkpoint.bin',dest/'direct.bin',dest/'restarted.bin')}
    persist()
    (raw/f'{opt}-{case}-result.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':run(sys.argv[1],sys.argv[2])
