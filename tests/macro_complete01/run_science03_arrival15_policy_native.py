"""Selected policy-native/reference trajectories on the fresh complete private ABI."""
import json,os,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_arrival15_policy_build import RAW
ROOT=PREVIOUS.parent
RESUME=False

def run(opt):
    b=json.loads((RAW/(opt+'-dependency-build.json')).read_text());entries=b['objects'];assert b['complete'] and len(entries)==198
    worker=Path(b['worker']);ch=sha(COMPILER)
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
        for p,h in e['modules'].items():assert sha(p)==h
    existing=sorted(RAW.glob(opt+'-native*/partial-result.json')) if RESUME else []
    if existing:
        saved=json.loads(existing[-1].read_text());dest=existing[-1].parent
        assert saved['build']==b
        programs=saved['programs'];runs=saved['runs'];cases=saved['cases']
    else:
        number=1
        while (RAW/f'{opt}-native{number:03d}').exists():number+=1
        dest=RAW/f'{opt}-native{number:03d}';dest.mkdir();programs={};runs={};cases={}
    flags=[f for f in entries[-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-J'+str(worker)]
    inp=ROOT/'incremental-integrated20'/(opt+'-input.txt')
    def persist():
        r=dict(build=b,folder=str(dest),programs=programs,runs=runs,cases=cases,input_sha256=sha(inp),full_macro_goal_achieved=False)
        (dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n');return r
    def build(label,name=None):
        if label in programs:
            old=programs[label]
            assert sha(old['source'])==old['source_sha256'] and sha(old['object'])==old['object_sha256'] and sha(old['executable'])==old['executable_sha256']
            return Path(old['executable'])
        src=REPO/('tests/macro_complete01/'+name) if name else REPO/entries[-1]['source']
        exe=worker/(label+'.exe');rsp=worker/(label+'.rsp');cr=None
        if name:
            obj=worker/(label+'.o');cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker)
            assert cr['returncode']==0,cr;objects=[e['object'] for e in entries[:-1]]+[obj]
        else:obj=Path(entries[-1]['object']);objects=[e['object'] for e in entries]
        rsp.write_text('\n'.join('"'+str(a).replace('\\','/')+'"' for a in [*flags,*objects,'-o',exe])+'\n')
        link=command([COMPILER,'@'+str(rsp)],worker);assert link['returncode']==0,link
        programs[label]=dict(source=str(src),source_sha256=sha(src),object=str(obj),object_sha256=sha(obj),compile=cr,link=link,
            link_response=str(rsp),link_response_sha256=sha(rsp),executable=str(exe),executable_sha256=sha(exe));persist();return exe
    def invoke(key,exe,args):
        out=dest/key
        if key in runs:
            trial=runs[key];assert trial['argv']==list(map(str,[exe,*args]))
        else:
            out.mkdir();trial=command([exe,*args],out);runs[key]=trial;persist()
        assert trial['returncode']==0,dict(key=key,trial=trial)
        for p in out.glob('step*-before.bin'):assert p.read_bytes()==p.with_name(p.name.replace('-before','-after')).read_bytes()
        return out
    os.environ['SWAP5_DIAG_MATERIAL_EVENTS']='1';os.environ['SWAP5_DIAG_YOUNG_BOUND']='1'
    old=json.loads((ROOT/'young14-runtime'/(opt+'-result.json')).read_text());initial=Path(old['folder'])/'native-write/checkpoint.bin'
    exe=build('policy15','science03_young14_box_native.f90');out=dest/'own15'
    invoke('own15',exe,[inp,'read',initial,out])
    private=json.loads((ROOT/'arrival15-exact-prefix'/(opt+'-result.json')).read_text())
    for p in Path(private['folder']).glob('*.bin'):assert p.read_bytes()==(out/p.name).read_bytes()
    cases['own15']=dict(initial_sha256=sha(initial),owner_sha256=sha(out/'result-owner.bin'),prior_private_native_exact=True)
    print(opt,'POLICY2_OWN15_PRIVATE_NATIVE_EXACT',cases['own15']['owner_sha256'],flush=True)
    exe=build('policy-fmr')
    anchor=json.loads((ROOT/'incremental-integrated20'/(opt+'-result.json')).read_text());capsule=Path(anchor['folder'])/'write/step007.bin'
    for mode in ('original','write','read'):
        key='fmr-'+mode;out=dest/key;native=dest/'fmr-write/checkpoint.bin' if mode=='read' else capsule
        invoke(key,exe,[inp,mode,native,out]);print(opt,key,'PASS',flush=True)
    for label,name,cases_in in (
        ('reference','science03_two_sided_trajectory20.f90',((16,0),(16,2),(32,2))),
        ('prefix64','science03_two_sided_refine64.f90',((64,2),))):
        exe=build(label,name)
        for steps,policy in cases_in:
            case=f'{label}-{steps}-policy{policy}';checkpoint=dest/(case+'-checkpoint.bin')
            for mode in ('write','read'):
                key=case+'-'+mode;out=dest/key
                invoke(key,exe,[inp,mode,checkpoint,out,str(policy),str(steps)])
            left=dest/(case+'-write');right=dest/(case+'-read')
            for p in right.glob('*.bin'):assert p.read_bytes()==(left/p.name).read_bytes(),(case,p.name)
            cases[case]=dict(steps=steps,source_policy=policy,final_sha256=sha(left/'final.bin'),own_checkpoint_sha256=sha(checkpoint))
            if policy==0:assert cases[case]['final_sha256']=='20f0b7493650f8e966c3ad1b422c4465d0fa77f9040c738419df731f1734fd72'
            print(opt,case,'OWN_COLD_EXACT',cases[case]['final_sha256'],flush=True)
    r=persist()
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')

if __name__=='__main__':run(sys.argv[1])
