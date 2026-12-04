"""Compile an actual canonical source postimage with the selected core delta."""
import json,sys,subprocess,time
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
REC=REPO/'integration/macro-complete01/PRIORITY04_CANONICAL_POSTIMAGE.json'
def build(opt,flavor='postimage'):
    info=json.loads(REC.read_text());root=Path(info['root']);m=json.loads((root/'manifest.json').read_text());assert sha(root/'manifest.json')==info['manifest_sha256']
    dest=Path(info[opt]['path'])/flavor;dest.mkdir(exist_ok=False)
    flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-I'+str(dest),'-J'+str(dest)]
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    result=dict(canonical=info['canonical'],manifest_sha256=info['manifest_sha256'],flavor=flavor,compiler_sha256=sha(COMPILER),objects=[],folder=str(dest),flags=flags,complete=False)
    def persist():(dest/'build.json').write_text(json.dumps(result,indent=2)+'\n')
    for i,label in enumerate(m['sources']):
        p=root/label;expected=m['source_manifest'].get(label,{}).get('postimage_sha256',m['probe_sha256'] if label.endswith('priority04_core_case.f90') else m['stub_sha256']);assert sha(p)==expected,label
        if flavor=='baseline' and label in m['modified_sources'] and not m['source_manifest'][label].get('canonical_absent'):
            body=subprocess.check_output(['git','show',info['canonical']+':'+label],cwd=REPO);p=dest/Path(label).name;p.write_bytes(body);expected=m['source_manifest'][label]['canonical_sha256'];assert sha(p)==expected
        obj=dest/(str(i).zfill(3)+'-'+p.stem+'.o');timeout=60 if 'serialized_reference_backend' in p.name else 20
        c=command([COMPILER,*flags,'-c',p,'-o',obj],dest,timeout=timeout)
        row=dict(source=label,source_sha256=expected,compile=c);result['objects'].append(row);persist();assert c['returncode']==0,c
        row.update(object=str(obj),object_sha256=sha(obj))
        if i%15==0:print(opt,i+1,len(m['sources']),label,flush=True)
    exe=dest/'core.exe';rsp=dest/'link.rsp';rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"' for x in [*flags,*[x['object'] for x in result['objects']],'-o',exe]))
    result['link']=command([COMPILER,'@'+str(rsp)],dest);persist();assert result['link']['returncode']==0,result['link']
    result.update(executable=str(exe),executable_sha256=sha(exe),complete=True);persist();print(opt,flavor,'CANONICAL_BUILD_PASS',flush=True)
def route(opt):
    info=json.loads(REC.read_text());destroot=Path(info[opt]['path']);build=json.loads((destroot/'postimage/build.json').read_text());assert build['complete'];exe=Path(build['executable']);assert sha(exe)==build['executable_sha256']
    raw=Path(json.loads((REPO/'integration/macro-complete01/PRIORITY04_RESOURCES.json').read_text())['raw'])
    i=1
    while (raw/f'canonical-{opt}-{i:03d}').exists():i+=1
    folder=raw/f'canonical-{opt}-{i:03d}';folder.mkdir()
    result=dict(canonical=info['canonical'],build_sha256=sha(destroot/'postimage/build.json'),executable_sha256=sha(exe),folder=str(folder),runs={},files={},complete=False)
    def persist():(folder/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    def execute(case,*args,key=None):
        c=command([exe,case,*args],folder);result['runs'][key or case]=c;persist();print(opt,key or case,c['returncode'],flush=True);assert c['returncode']==0,c
    for case in ('exchange','rain','reject-retry'):execute(case)
    for tag,modes in [('rain',('cold-write','cold-read')),('drainage',('cold-write-drainage','cold-read-drainage')),('wetdry',('wetdry-write','wetdry-read'))]:
        checkpoint=folder/(tag+'-checkpoint.bin');direct=folder/(tag+'-direct.bin');cold=folder/(tag+'-cold.bin')
        execute(modes[0],checkpoint,direct);execute(modes[1],checkpoint,cold)
        assert direct.read_bytes()==cold.read_bytes(),tag+' cold mismatch'
        result['files'][tag]={p.name:dict(bytes=p.stat().st_size,sha256=sha(p)) for p in (checkpoint,direct,cold)}
    execute('drainage')
    checkpoint=folder/'rain-checkpoint.bin';original=checkpoint.read_bytes()
    for case in ('cold-existing-owner','cold-existing-file','cold-unsupported','cold-wrong-parameter','cold-wrong-template','cold-wrong-forcing'):execute(case,checkpoint,folder/'must-not-exist.bin')
    assert checkpoint.read_bytes()==original;assert not (folder/'must-not-exist.bin').exists()
    bad=bytearray(original);bad[30]^=1;corrupt=folder/'corrupt.bin';corrupt.write_bytes(bad);execute('cold-corrupt',corrupt)
    execute('matrix-only',folder/'matrix-off-postimage.bin')
    result.update(complete=True,canonical_admitted=False,full_macro_goal_achieved=False,maximum_route_seconds=max(x['seconds'] for x in result['runs'].values()));persist();(raw/f'canonical-{opt}-result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(opt,'SELECTED_CANONICAL_POSTIMAGE_ROUTES_PASS',flush=True)

def off_baseline(opt):
    info=json.loads(REC.read_text());root=Path(info[opt]['path']);b=json.loads((root/'baseline/build.json').read_text());assert b['complete'];exe=Path(b['executable']);assert sha(exe)==b['executable_sha256']
    raw=Path(json.loads((REPO/'integration/macro-complete01/PRIORITY04_RESOURCES.json').read_text())['raw']);result=json.loads((raw/f'canonical-{opt}-result.json').read_text());folder=Path(result['folder']);p=folder/'matrix-off-baseline.bin'
    c=command([exe,'matrix-only',p],folder);result['baseline_off']=dict(run=c,build_sha256=sha(root/'baseline/build.json'),executable_sha256=sha(exe));(folder/'result.json').write_text(json.dumps(result,indent=2)+'\n');assert c['returncode']==0,c
    assert p.read_bytes()==(folder/'matrix-off-postimage.bin').read_bytes()
    assert c['stdout']==result['runs']['matrix-only']['stdout']
    result['baseline_off'].update(native_bytes_exact=True,sha256=sha(p));(folder/'result.json').write_text(json.dumps(result,indent=2)+'\n');(raw/f'canonical-{opt}-result.json').write_text(json.dumps(result,indent=2)+'\n');print(opt,'ORIGINAL_CANONICAL_MACRO_OFF_BYTES_EXACT',flush=True)
if __name__=='__main__':
    if sys.argv[2]=='build':build(sys.argv[1])
    elif sys.argv[2]=='baseline':build(sys.argv[1],'baseline')
    elif sys.argv[2]=='route':route(sys.argv[1])
    elif sys.argv[2]=='off':off_baseline(sys.argv[1])
