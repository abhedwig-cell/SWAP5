"""Read-only actual physical peakwork/error and temporal trace for private18."""
import json,shutil,os,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
ROOT=PREVIOUS.parent;RAW=ROOT/'refinement128-private-diagnostic';RAW.mkdir(exist_ok=True)
PRIOR=ROOT/'refinement128-private'
FRESH_ABI=False
EXTRA_SHADOWS={}
def run(opt):
    prior=json.loads((PRIOR/(opt+'-result.json')).read_text());entries=prior['build']['objects'];ch=sha(COMPILER)
    dest=RAW/(opt+'-001');dest.mkdir();worker=Path(RES[opt]['path'])/('worker-science03-'+RAW.name);worker.mkdir()
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
        for p,h in e['modules'].items():assert sha(p)==h;shutil.copyfile(p,worker/Path(p).name)
    assert sha(prior['object'])==prior['object_sha256']
    replacements={} if FRESH_ABI else {'src/process/macropore/mod_macropore_growing_history_exchange.f90':prior['object']};records=[]
    for label in dict.fromkeys(('src/runtime/mod_macropore_single_column_runtime.f90','src/transaction/mod_transaction_reference.f90',*EXTRA_SHADOWS)):
        e=next(e for e in entries if e.get('original_source',e['source'])==label);text=(REPO/e['source']).read_text(encoding='utf-8')
        if label in EXTRA_SHADOWS:text=EXTRA_SHADOWS[label]()
        elif label.endswith('mod_transaction_reference.f90'):
            marker='      result%temporal_error = terr';assert text.count(marker)==1
            text=text.replace(marker,marker+"\n      write(0,*)'REFINE128_TEMPORAL ',t0,attempt_dt,terr,policy%temporal_tolerance")
        else:
            marker='    result%final_relative_exchange_change=0;result%status=MACRO_RUNTIME_CONVERGED';assert text.count(marker)==1
            text=text.replace(marker,marker+"\n    write(0,*)'REFINE128_PHYSICAL ',accepted%material_history%accepted_day,dt,result%material_work_used, &\n      result%material_rate_error_cm_per_day,result%material_maximum_compartment_residual_cm,result%material_inventory_residual_cm")
        src=worker/Path(label).name;src.write_text(text,encoding='utf-8');obj=worker/(src.stem+'.o')
        flags=[f for f in e['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-J'+str(worker)]
        cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker);assert cr['returncode']==0,cr
        for p,h in e['modules'].items():assert sha(worker/Path(p).name)==h,'Diagnostic changed ABI'
        replacements[label]=obj;records.append(dict(source=str(src),source_sha256=sha(src),object=str(obj),object_sha256=sha(obj),compile=cr))
    program=prior if FRESH_ABI else prior['driver'];assert sha(program['object'])==program['object_sha256']
    exe=worker/'diagnostic.exe';rsp=worker/'link.rsp'
    rsp.write_text('\n'.join('"'+str(a).replace('\\','/')+'"' for a in [*flags,*[replacements.get(e.get('original_source',e['source']),e['object']) for e in entries[:-1]],program['object'],'-o',exe])+'\n')
    link=command([COMPILER,'@'+str(rsp)],worker);assert link['returncode']==0,link
    args=prior['trial']['argv'].copy();args[0]=str(exe);args[4]=str(dest)
    os.environ['SWAP5_DIAG_MATERIAL_EVENTS']='1';os.environ['SWAP5_DIAG_YOUNG_BOUND']='1'
    trial=command(args,dest);assert trial['returncode']==0 and trial['stdout']==prior['trial']['stdout'],trial
    for p in Path(prior['folder']).glob('*.bin'):assert p.read_bytes()==(dest/p.name).read_bytes()
    r=dict(prior=prior,replacements=records,folder=str(dest),trial=trial,link=link,link_response=str(rsp),link_response_sha256=sha(rsp),
        executable=str(exe),executable_sha256=sha(exe),public_module_bytes_exact=True,all_prior_stdout_and_native_bytes_exact=True)
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,'\n'.join(l for l in trial['stderr'].splitlines() if l.lstrip().startswith(('REFINE128_PHYSICAL','REFINE128_TEMPORAL'))),flush=True)
if __name__=='__main__':run(sys.argv[1])
