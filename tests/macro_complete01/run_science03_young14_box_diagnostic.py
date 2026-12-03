"""Read-only actual physical work/error and transaction temporal trace."""
import json,shutil,os,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'young14-box-diagnostic';RAW.mkdir(exist_ok=True)

def run(opt):
    prior=json.loads((PREVIOUS.parent/'young14-young-box'/(opt+'-result.json')).read_text());entries=prior['build']['objects']
    number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir();worker=Path(RES[opt]['path'])/f'worker-science03-young14-box-diagnostic-{number:03d}';worker.mkdir()
    ch=sha(COMPILER)
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
        for path,digest in e['modules'].items():assert sha(path)==digest;shutil.copyfile(path,worker/Path(path).name)
    replacement=prior['replacement'];assert sha(replacement['source'])==replacement['source_sha256'] and sha(replacement['object'])==replacement['object_sha256']
    replacements={'src/process/macropore/mod_macropore_growing_history_exchange.f90':replacement['object']};records=[replacement]
    for label in ('src/runtime/mod_macropore_single_column_runtime.f90','src/transaction/mod_transaction_reference.f90'):
        e=next(e for e in entries if e['source']==label);text=(REPO/label).read_text()
        if label.endswith('mod_transaction_reference.f90'):
            marker='      result%temporal_error = terr';assert text.count(marker)==1
            text=text.replace(marker,marker+"\n      write(0,*)'YOUNG_BOX_ACTUAL_TEMPORAL ',t0,attempt_dt,terr,policy%temporal_tolerance")
        else:
            marker='    result%final_relative_exchange_change=0;result%status=MACRO_RUNTIME_CONVERGED';assert text.count(marker)==1
            text=text.replace(marker,marker+"\n    write(0,*)'YOUNG_BOX_PHYSICAL ',accepted%material_history%accepted_day,dt,result%material_work_used, &\n      result%material_rate_error_cm_per_day,result%material_maximum_compartment_residual_cm, &\n      result%material_inventory_residual_cm")
        src=worker/Path(label).name;src.write_text(text);obj=worker/(src.stem+'.o')
        flags=[f for f in e['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-J'+str(worker)]
        cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker);assert cr['returncode']==0,cr
        for path,digest in e['modules'].items():assert sha(worker/Path(path).name)==digest,'private diagnostic changed public module'
        replacements[label]=obj;records.append(dict(source=str(src),source_sha256=sha(src),object=str(obj),object_sha256=sha(obj),compile=cr))
    assert sha(prior['object'])==prior['object_sha256']
    exe=worker/'diagnostic.exe';rsp=worker/'link.rsp';args=[*flags,*[replacements.get(e['source'],e['object']) for e in entries[:-1]],prior['object'],'-o',exe]
    rsp.write_text('\n'.join('"'+str(a).replace('\\','/')+'"' for a in args)+'\n');link=command([COMPILER,'@'+str(rsp)],worker);assert link['returncode']==0,link
    r=dict(prior=prior,replacements=records,link=link,link_response=str(rsp),link_response_sha256=sha(rsp),executable=str(exe),executable_sha256=sha(exe),folder=str(dest),public_module_bytes_exact=True)
    args=prior['trial']['argv'].copy();args[0]=str(exe);args[4]=str(dest)
    os.environ['SWAP5_YOUNG14_CAPTURE']=str(dest/'captured');os.environ['SWAP5_DIAG_MATERIAL_EVENTS']='1';os.environ['SWAP5_DIAG_YOUNG_BOUND']='1'
    trial=command(args,dest);r['trial']=trial
    (dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n')
    assert trial['returncode']==0 and trial['stdout']==prior['trial']['stdout'],trial
    for p in Path(prior['folder']).glob('*.bin'):assert p.read_bytes()==(dest/p.name).read_bytes(),p.name
    r['all_prior_stdout_and_native_bytes_exact']=True
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,'\n'.join(l for l in trial['stderr'].splitlines() if l.lstrip().startswith(('YOUNG_BOX_PHYSICAL','YOUNG_BOX_ACTUAL'))),flush=True)

if __name__=='__main__':run(sys.argv[1])
