"""Selected integration equivalence, real rollback/retry and own native checks.

Each source/link/model command has its original20second bound. Compare every
native byte to the sealed private candidate; do not infer global qualification.
"""
import json,os,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from prepare_science03_young14_runtime import RAW
ROOT=PREVIOUS.parent

def run(opt):
    b=json.loads((RAW/(opt+'-dependency-build.json')).read_text());entries=b['objects'];worker=Path(b['worker'])
    ch=sha(COMPILER)
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
        for p,h in e['modules'].items():assert sha(p)==h
    dest=RAW/(opt+'-native001');dest.mkdir(exist_ok=True);runs={};programs={};comparisons={}
    if (dest/'partial-result.json').exists():
        resume=json.loads((dest/'partial-result.json').read_text())
        assert resume['build']==b
        runs=resume['runs'];programs=resume['programs'];comparisons=resume['comparisons']
    flags=[f for f in entries[-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-J'+str(worker)]
    inp=ROOT/'incremental-integrated20'/(opt+'-input.txt')
    old13=ROOT/'sat-fd-runtime64'/f'{opt}-native001/64-policy2/write/step013.bin'
    os.environ['SWAP5_DIAG_MATERIAL_EVENTS']='1';os.environ['SWAP5_DIAG_YOUNG_BOUND']='1'
    os.environ.pop('SWAP5_YOUNG14_CAPTURE',None)
    def persist():
        r=dict(build=b,folder=str(dest),programs=programs,runs=runs,comparisons=comparisons,
            all_native_bytes_exact=True,input_sha256=sha(inp),full_macro_goal_achieved=False)
        (dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n');return r
    def build(label,name=None):
        if label in programs and programs[label].get('executable_sha256'):
            p=programs[label]
            assert sha(p['source'])==p['source_sha256'] and sha(p['executable'])==p['executable_sha256']
            if p.get('object'):assert sha(p['object'])==p['object_sha256']
            assert sha(p['link_response'])==p['link_response_sha256']
            return Path(p['executable'])
        src=REPO/'tests/macro_complete01'/name if name else REPO/entries[-1]['source']
        obj=worker/(label+'.o');exe=worker/(label+'.exe');rsp=worker/(label+'.rsp')
        if name:
            cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker)
            programs[label]=dict(source=str(src),source_sha256=sha(src),compile=cr)
            persist();assert cr['returncode']==0,cr
            programs[label].update(object=str(obj),object_sha256=sha(obj));objects=[e['object'] for e in entries[:-1]]+[obj]
        else:
            programs[label]=dict(source=str(src),source_sha256=sha(src));objects=[e['object'] for e in entries]
        rsp.write_text('\n'.join('"'+str(a).replace('\\','/')+'"' for a in [*flags,*objects,'-o',exe])+'\n')
        link=command([COMPILER,'@'+str(rsp)],worker)
        programs[label].update(link=link,link_response=str(rsp),link_response_sha256=sha(rsp));persist();assert link['returncode']==0,link
        programs[label].update(executable=str(exe),executable_sha256=sha(exe));return exe
    def trial(exe,key,args,baseline,allow_refusal=False):
        out=dest/key
        if key in runs:r=runs[key]
        else:
            out.mkdir();r=command([exe,inp,*args,out],out);runs[key]=r;persist()
        assert r['returncode']==0 or allow_refusal and 'FMR_MATERIAL_FAIL trial completed' in r['stdout'],r
        actual={p.relative_to(out).as_posix():p for p in out.rglob('*.bin')}
        expected={p.relative_to(baseline).as_posix():p for p in baseline.rglob('*.bin')}
        expected.pop('captured.macro.bin',None)
        assert actual.keys()==expected.keys(),(key,actual.keys(),expected.keys())
        for name,p in actual.items():assert p.read_bytes()==expected[name].read_bytes(),(key,name)
        comparisons[key]=dict(native_files=len(actual),baseline=str(baseline),sha256={name:sha(p) for name,p in actual.items()})
        persist();print(opt,key,'ALL_NATIVE_BYTES_EXACT',len(actual),flush=True);return out
    # Original S7host/no-macro control, S8commit and S9direct/owncold.
    exe=build('fmr');base=ROOT/'sat-fd-runtime'/f'{opt}-native001'
    anchor=json.loads((ROOT/'incremental-integrated20'/(opt+'-result.json')).read_text())
    capsule=Path(anchor['folder'])/'write/step007.bin'
    for mode in ('original','write','read'):
        initial=dest/'fmr-write/checkpoint.bin' if mode=='read' else capsule
        trial(exe,'fmr-'+mode,[mode,initial],base/mode)
    # Full/halves of step14, no private source capture required.
    exe=build('candidate','science03_young14_private.f90')
    prior=json.loads((ROOT/'young14-young-box'/(opt+'-result.json')).read_text())
    trial(exe,'candidate',['candidate',old13],Path(prior['folder']))
    exe=build('retry','science03_young14_box_retry.f90')
    old=json.loads((ROOT/'young14-box-recovery'/(opt+'-result.json')).read_text());base=Path(old['folder'])
    for mode in ('reject-retry','direct','cold'):
        key='retry-'+mode;out=dest/key
        initial=dest/'retry-reject-retry/refusal014-owner.bin' if mode=='cold' else old13
        if key in runs:r=runs[key]
        else:
            out.mkdir();r=command([exe,inp,mode,initial,out,'17688'],out);runs[key]=r;persist()
        assert r['returncode']==0,r
        expected=base/key
        assert {p.name for p in out.glob('*.bin')}=={p.name for p in expected.glob('*.bin') if p.name!='captured.macro.bin'}
        for p in out.glob('*.bin'):assert p.read_bytes()==(expected/p.name).read_bytes(),(key,p.name)
        comparisons[key]=dict(native_files=len(list(out.glob('*.bin'))),baseline=str(expected));print(opt,key,'ALL_NATIVE_BYTES_EXACT',flush=True)
    exe=build('native','science03_young14_box_native.f90')
    for mode in ('write','read'):
        initial=dest/'native-write/checkpoint.bin' if mode=='read' else old13
        trial(exe,'native-'+mode,[mode,initial],base/('native-'+mode))
    # Only the existing16/32reference and selected64prefix, sameendpoint.
    for label,name,folder,cases in (
        ('reference','science03_two_sided_trajectory20.f90','young14-box-reference',((16,0),(16,2),(32,2))),
        ('prefix64','science03_two_sided_refine64.f90','young14-box64',((64,2),))):
        exe=build(label,name);previous=json.loads((ROOT/folder/(opt+'-result.json')).read_text())
        for steps,policy in cases:
            for mode in ('write','read'):
                key=f'{label}-{steps}-policy{policy}-{mode}';out=dest/key
                checkpoint=dest/f'{label}-{steps}-policy{policy}-write/checkpoint.bin'
                if key in runs:r=runs[key]
                else:
                    out.mkdir();r=command([exe,inp,mode,checkpoint,out,str(policy),str(steps)],out);runs[key]=r;persist()
                base=Path(previous['cases'][f'{steps}-policy{policy}']['folder'])/mode
                assert r['returncode']==previous['cases'][f'{steps}-policy{policy}']['runs'][0 if mode=='write' else 1]['returncode'],r
                expected={p.name:p for p in base.glob('*.bin')}
                # This runner keeps the same own checkpoint inside its write
                # route; the original fixture kept it in the parent folder.
                if mode=='write':expected['checkpoint.bin']=base.parent/'checkpoint.bin'
                assert {p.name for p in out.glob('*.bin')}==expected.keys(),(key,{p.name for p in out.glob('*.bin')},expected.keys())
                for p in out.glob('*.bin'):assert p.read_bytes()==expected[p.name].read_bytes(),(key,p.name)
                comparisons[key]=dict(native_files=len(list(out.glob('*.bin'))),baseline=str(base));persist()
                print(opt,key,'ALL_NATIVE_BYTES_EXACT',comparisons[key]['native_files'],flush=True)
    r=persist()
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')

if __name__=='__main__':run(sys.argv[1])
