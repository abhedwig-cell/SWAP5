"""True fixed-cap refusal/half retry plus actual own15cold16continuation."""
import json,re,os,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
ROOT=PREVIOUS.parent;RAW=ROOT/'arrival15-policy-recovery';RAW.mkdir(exist_ok=True)
CACHE=ROOT/'arrival15-policy'

def program(label):
    name='science03_young14_box_'+label+'.f90';x=(REPO/'tests/macro_complete01'/name).read_text()
    x=x.replace('time==1d0+13*dt','time==1d0+14*dt')
    if label=='native':
        x=x.replace('accepted_day==1d0+14*dt','accepted_day==1d0+15*dt')
        x=x.replace('time==1d0+14*dt,\'own14native time\'','time==1d0+15*dt,\'own15native time\'')
    x=re.sub(r'j=(14|15)\b',lambda m:'j='+str(int(m[1])+1),x)
    if label=='retry':x=x.replace('budget==17688','budget==14587')
    return x

def run(opt):
    prior=json.loads((CACHE/(opt+'-result.json')).read_text());b=prior['build'];entries=b['objects'];ch=sha(COMPILER)
    number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir()
    worker=Path(RES[opt]['path'])/('worker-science03-'+RAW.name+('' if number==1 else f'-{number:03d}'));worker.mkdir()
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
    # Use exactly this fresh interface directory for all modules and objects.
    flags=[f for f in entries[-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+b['worker'],'-J'+str(worker)]
    r=dict(prior=prior,programs={},runs={},folder=str(dest),cap=14587,full_macro_goal_achieved=False)
    def persist():
        (dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n')
    exe={}
    for label in ('retry','native'):
        src=worker/(label+'.f90');src.write_text(program(label));obj=worker/(label+'.o');exe[label]=worker/(label+'.exe');rsp=worker/(label+'.rsp')
        cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker);assert cr['returncode']==0,cr
        rsp.write_text('\n'.join('"'+str(a).replace('\\','/')+'"' for a in [*flags,*[e['object'] for e in entries[:-1]],obj,'-o',exe[label]])+'\n')
        link=command([COMPILER,'@'+str(rsp)],worker);assert link['returncode']==0,link
        r['programs'][label]=dict(source=str(src),source_sha256=sha(src),object=str(obj),object_sha256=sha(obj),compile=cr,link=link,
            link_response=str(rsp),link_response_sha256=sha(rsp),executable=str(exe[label]),executable_sha256=sha(exe[label]));persist()
    original=Path(prior['runs']['own15']['argv'][3]);inp=ROOT/'incremental-integrated20'/(opt+'-input.txt')
    os.environ['SWAP5_DIAG_MATERIAL_EVENTS']='1';os.environ['SWAP5_DIAG_YOUNG_BOUND']='1'
    for label,mode in (('retry','reject-retry'),('retry','direct'),('retry','cold'),('native','write'),('native','read')):
        key=label+'-'+mode;out=dest/key;out.mkdir()
        initial=dest/'retry-reject-retry/refusal015-owner.bin' if key=='retry-cold' else dest/'native-write/checkpoint.bin' if key=='native-read' else original
        args=[exe[label],inp,mode,initial,out]+(['14587'] if label=='retry' else [])
        trial=command(args,out);r['runs'][key]=trial;persist();assert trial['returncode']==0,trial
        for p in out.glob('step*-before.bin'):assert p.read_bytes()==p.with_name(p.name.replace('-before','-after')).read_bytes()
        print(opt,key,'\n'.join(l for l in trial['stdout'].splitlines() if l.lstrip().startswith(('REFINE_ADMISSION','FMR_SOURCE'))),flush=True)
    assert (dest/'retry-reject-retry/refusal015-owner.bin').read_bytes()==original.read_bytes()
    for mode in ('direct','cold'):assert (dest/f'retry-{mode}/result-owner.bin').read_bytes()==(dest/'retry-reject-retry/result-owner.bin').read_bytes()
    assert sha(dest/'native-write/checkpoint.bin')==prior['cases']['own15']['owner_sha256']
    for p in (dest/'native-read').glob('*.bin'):assert p.read_bytes()==(dest/'native-write'/p.name).read_bytes()
    r.update(retry_owner_sha256=sha(dest/'retry-direct/result-owner.bin'),own15_sha256=sha(dest/'native-write/checkpoint.bin'),
        own16_sha256=sha(dest/'native-read/result-owner.bin'))
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')

if __name__=='__main__':run(sys.argv[1])
