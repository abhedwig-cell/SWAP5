"""Read-only private trace distinguishes young derivative from old support guard."""
import json,shutil,os,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'young14-old-guard';RAW.mkdir(exist_ok=True)

def run(opt):
    prior=json.loads((PREVIOUS.parent/'young14-diagnostic'/(opt+'-result.json')).read_text());entries=prior['build']['objects']
    number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir();worker=Path(RES[opt]['path'])/f'worker-science03-young14-old-guard-{number:03d}';worker.mkdir()
    ch=sha(COMPILER)
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
        for path,digest in e['modules'].items():assert sha(path)==digest;shutil.copyfile(path,worker/Path(path).name)
    label='src/process/macropore/mod_macropore_growing_history_exchange.f90';e=next(e for e in entries if e['source']==label)
    src=worker/Path(label).name;text=(REPO/label).read_text()
    marker="      write(error_unit,'(A,A)')'GROWING_YOUNG_REFUSAL ',reason";assert text.count(marker)==1
    text=text.replace(marker,marker+"\n      write(error_unit,*)'GROWING_YOUNG_OLD_GUARDS ',initial_S0,result%old_darcy_margin,old_support_done, &\n        result%uniform_initial_max_integrated,result%refined_old_support_bound,old_phi_upper,old_youngest,old_age, &\n        candidate%material_history%frames(first)%wet_upper_begin_cm(domain), &\n        candidate%material_history%frames(first)%wet_upper_end_cm(domain)-candidate%material_history%frames(first)%wet_upper_begin_cm(domain)")
    src.write_text(text);obj=worker/(src.stem+'.o')
    flags=[f for f in e['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-J'+str(worker)]
    cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker);assert cr['returncode']==0,cr
    for path,digest in e['modules'].items():assert sha(worker/Path(path).name)==digest
    assert sha(prior['object'])==prior['object_sha256']
    exe=worker/'diagnostic.exe';rsp=worker/'link.rsp'
    args=[*flags,*[obj if q['source']==label else q['object'] for q in entries[:-1]],prior['object'],'-o',exe]
    rsp.write_text('\n'.join('"'+str(a).replace('\\','/')+'"' for a in args)+'\n')
    link=command([COMPILER,'@'+str(rsp)],worker);assert link['returncode']==0,link
    r=dict(prior=prior,replacement=dict(source=str(src),source_sha256=sha(src),object=str(obj),object_sha256=sha(obj),compile=cr),
        link=link,link_response=str(rsp),link_response_sha256=sha(rsp),executable=str(exe),executable_sha256=sha(exe),folder=str(dest),public_module_bytes_exact=True)
    args=prior['trial']['argv'].copy();args[0]=str(exe);args[4]=str(dest)
    os.environ['SWAP5_DIAG_MATERIAL_EVENTS']='1';os.environ['SWAP5_DIAG_YOUNG_BOUND']='1'
    trial=command(args,dest);r['trial']=trial
    (dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n')
    assert trial['returncode']==0 and trial['stdout']==prior['trial']['stdout'],trial
    for p in Path(prior['folder']).glob('*.bin'):assert p.read_bytes()==(dest/p.name).read_bytes()
    r['all_prior_stdout_and_native_bytes_exact']=True
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,'YOUNG14_PRIVATE_OLD_GUARDS_EXACT','\n'.join(l for l in trial['stderr'].splitlines() if l.lstrip().startswith('GROWING_YOUNG_OLD')),flush=True)

if __name__=='__main__':run(sys.argv[1])
