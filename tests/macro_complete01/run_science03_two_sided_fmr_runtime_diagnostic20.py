"""Read-only runtime-body work/error and actual transaction temporal values."""
import json,shutil,os,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
RAW=PREVIOUS.parent/'two-sided-fmr20'

def run(opt):
    original=json.loads((RAW/(opt+'-result.json')).read_text());b=original['build'];entries=b['objects']
    number=1
    while (RAW/f'{opt}-runtime-diagnostic{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-runtime-diagnostic{number:03d}';dest.mkdir()
    worker=Path(RES[opt]['path'])/f'worker-science03-two-sided-fmr-runtime-diagnostic20-{number:03d}';worker.mkdir()
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
        for path,digest in e['modules'].items():assert sha(path)==digest;shutil.copyfile(path,worker/Path(path).name)
    replacements={};records=[]
    for label in ('src/transaction/mod_transaction_reference.f90','src/runtime/mod_macropore_single_column_runtime.f90'):
        e=next(e for e in entries if e['source']==label);text=(REPO/label).read_text()
        if label.endswith('mod_transaction_reference.f90'):
            marker='      result%temporal_error = terr';assert text.count(marker)==1
            text=text.replace(marker,marker+"\n      write(0,*)'TWO_SIDED_ACTUAL_TEMPORAL ',t0,attempt_dt,terr,policy%temporal_tolerance")
        else:
            a=text.index('  subroutine execute_owned_material(');z=text.index('  end subroutine execute_owned_material',a)
            head,body,tail=text[:a],text[a:z],text[z:]
            for marker,flag in (("              result%material_failure_stage='arrival-composition';result%status=MACRO_RUNTIME_CONVERGED",1),
                                ('    result%final_relative_exchange_change=0;result%status=MACRO_RUNTIME_CONVERGED',0)):
                assert body.count(marker)==1
                log="\n      write(0,*)'TWO_SIDED_PHYSICAL_WORK_ERROR ',accepted%material_history%accepted_day, &\n        accepted%material_history%accepted_day+dt,"+str(flag)+",result%material_work_used, &\n        result%material_arrival_report%work_used,result%material_arrival_report%whole_source_error_cm, &\n        result%material_rate_error_cm_per_day"
                body=body.replace(marker,marker+log)
            text=head+body+tail
        src=worker/Path(label).name;src.write_text(text);obj=worker/(src.stem+'.o')
        flags=[f for f in e['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-J'+str(worker)]
        cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker,timeout=e['compiler_preparation_timeout_seconds'])
        assert cr['returncode']==0,cr
        for path,digest in e['modules'].items():assert sha(worker/Path(path).name)==digest,'private diagnostic changed public ABI'
        records.append(dict(original=label,source=str(src),source_sha256=sha(src),object=str(obj),object_sha256=sha(obj),compile=cr,public_module_bytes_exact=True))
        replacements[label]=obj
    exe=worker/'diagnostic.exe';link=command([COMPILER,'-'+opt,*[replacements.get(e['source'],e['object']) for e in entries],'-o',exe],worker)
    assert link['returncode']==0,link
    os.environ['SWAP5_DIAG_MATERIAL_EVENTS']='1';runs={}
    for mode in ('original','write','read'):
        old=original['runs'][mode];out=dest/mode;out.mkdir()
        capsule=dest/'write/checkpoint.bin' if mode=='read' else old['argv'][3]
        native=command([exe,old['argv'][1],mode,capsule,out],out);runs[mode]=native
        (dest/'partial-result.json').write_text(json.dumps(dict(runs=runs),indent=2)+'\n')
        assert native['returncode']==old['returncode']==0 and native['stdout']==old['stdout'],native
        for p in Path(old['argv'][-1]).glob('*.bin'):assert p.read_bytes()==(out/p.name).read_bytes(),p.name
    r=dict(original=original,replacements=records,link=link,executable=str(exe),executable_sha256=sha(exe),runs=runs,
        folder=str(dest),public_module_bytes_exact=True,all_original_native_stdout_exact=True,full_macro_goal_achieved=False)
    for p in (dest/'result.json',RAW/(opt+'-runtime-diagnostic.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    for mode,n in runs.items():
        print(opt,mode,'\n'.join(l for l in n['stderr'].splitlines() if l.lstrip().startswith(('TWO_SIDED_PHYSICAL_WORK_ERROR','TWO_SIDED_ACTUAL_TEMPORAL'))),flush=True)

if __name__=='__main__':run(sys.argv[1])
