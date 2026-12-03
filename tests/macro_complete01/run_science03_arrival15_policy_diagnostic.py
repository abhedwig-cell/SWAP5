"""Read-only full/half work, signed-root/receipt and per-cell ledger trace."""
import json,shutil,os,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
ROOT=PREVIOUS.parent;RAW=ROOT/'arrival15-policy-diagnostic';RAW.mkdir(exist_ok=True)

def diagnostic(label,text):
    if label.endswith('mod_transaction_reference.f90'):
        marker='      result%temporal_error = terr';assert text.count(marker)==1
        return text.replace(marker,marker+"\n      write(0,*)'ARRIVAL15_TEMPORAL ',t0,attempt_dt,terr,policy%temporal_tolerance")
    if label.endswith('mod_macropore_arrival_location.f90'):
        marker='\n        sign_error=residual_error(dt,lower_rate,lower_head,s)';assert text.count(marker)==1
        text=text.replace(marker,marker+"\n        write(0,'(A,*(ES27.17,1X))')'ARRIVAL15_SIGN ',day,z,dmass,lower_head,lower_rate,s%rate,s%rate_error,res,sign_error")
        marker='\n          sign_error=residual_error(dt,lower_rate,lower_head,s)';assert text.count(marker)==1
        return text.replace(marker,marker+"\n          write(0,'(A,*(ES27.17,1X))')'ARRIVAL15_SIGN_FALLBACK ',day,z,dmass,lower_head,lower_rate,s%rate,s%rate_error,res,sign_error")
    if label.endswith('mod_macropore_arrival_interval.f90'):
        marker='    local%rows=mass-[faces,-faces]-dt*local%rate';assert text.count(marker)==1
        return text.replace(marker,marker+"\n    write(0,'(A,*(ES27.17,1X))')'ARRIVAL15_LEDGER ',begin,last,report%location%end_day, &\n      lm%pressure_head,local%matrix%pressure_head,local%rate,report%whole_source_error_cm")
    marker="              result%material_failure_stage='arrival-composition';result%status=MACRO_RUNTIME_CONVERGED";assert text.count(marker)==1
    text=text.replace(marker,marker+"\n              write(0,*)'ARRIVAL15_PHYSICAL ',accepted%material_history%accepted_day,dt,result%material_work_used, &\n                result%material_rate_error_cm_per_day,result%material_maximum_compartment_residual_cm,result%material_inventory_residual_cm\n              write(0,'(A,*(ES27.17,1X))')'ARRIVAL15_ROOT ',arrival_report%location%previous_day,arrival_report%location%end_day, &\n                arrival_report%location%previous_residual,arrival_report%location%residual, &\n                arrival_report%location%maximum_sign_error,arrival_report%location%water_margin\n              write(0,*)'ARRIVAL15_ROOT_WORK ',arrival_report%location%root_work,arrival_report%location%work_used, &\n                arrival_report%location%uncertain_sign_fallbacks")
    marker='    result%final_relative_exchange_change=0;result%status=MACRO_RUNTIME_CONVERGED';assert text.count(marker)==1
    return text.replace(marker,marker+"\n    write(0,*)'ARRIVAL15_PHYSICAL ',accepted%material_history%accepted_day,dt,result%material_work_used, &\n      result%material_rate_error_cm_per_day,result%material_maximum_compartment_residual_cm,result%material_inventory_residual_cm")

def run(opt):
    prior=json.loads((ROOT/'arrival15-policy'/(opt+'-result.json')).read_text());b=prior['build'];entries=b['objects'];ch=sha(COMPILER)
    number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir()
    worker=Path(RES[opt]['path'])/('worker-science03-arrival15-policy-diagnostic'+('' if number==1 else f'-{number:03d}'));worker.mkdir()
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
        for path,h in e['modules'].items():assert sha(path)==h;shutil.copyfile(path,worker/Path(path).name)
    replacements={};records=[]
    for label in ('src/runtime/mod_macropore_arrival_location.f90','src/runtime/mod_macropore_arrival_interval.f90',
                  'src/runtime/mod_macropore_single_column_runtime.f90','src/transaction/mod_transaction_reference.f90'):
        e=next(e for e in entries if e['original_source']==label);src=worker/Path(label).name
        src.write_text(diagnostic(label,(REPO/e['source']).read_text(encoding='utf-8')),encoding='utf-8');obj=worker/(src.stem+'.o')
        flags=[f for f in e['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-J'+str(worker)]
        cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker)
        assert cr['returncode']==0,cr
        for p,h in e['modules'].items():assert sha(worker/Path(p).name)==h,'Diagnostic changed private public ABI'
        replacements[label]=obj;records.append(dict(source=str(src),source_sha256=sha(src),object=str(obj),object_sha256=sha(obj),compile=cr))
    program=prior['programs']['policy15'];assert sha(program['object'])==program['object_sha256']
    exe=worker/'diagnostic.exe';rsp=worker/'link.rsp'
    args=[*flags,*[replacements.get(e['original_source'],e['object']) for e in entries[:-1]],program['object'],'-o',exe]
    rsp.write_text('\n'.join('"'+str(a).replace('\\','/')+'"' for a in args)+'\n');link=command([COMPILER,'@'+str(rsp)],worker);assert link['returncode']==0,link
    r=dict(prior=prior,replacements=records,folder=str(dest),link=link,link_response=str(rsp),link_response_sha256=sha(rsp),executable=str(exe),executable_sha256=sha(exe),public_module_bytes_exact=True)
    args=prior['runs']['own15']['argv'].copy();args[0]=str(exe);args[4]=str(dest)
    os.environ['SWAP5_DIAG_MATERIAL_EVENTS']='1';os.environ['SWAP5_DIAG_YOUNG_BOUND']='1'
    trial=command(args,dest);r['trial']=trial
    (dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n');assert trial['returncode']==0 and trial['stdout']==prior['runs']['own15']['stdout'],trial
    for p in (Path(prior['folder'])/'own15').glob('*.bin'):assert p.read_bytes()==(dest/p.name).read_bytes(),p.name
    r['all_prior_stdout_and_native_bytes_exact']=True
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,'\n'.join(l for l in trial['stderr'].splitlines() if l.lstrip().startswith(('ARRIVAL15_PHYSICAL','ARRIVAL15_TEMPORAL','ARRIVAL15_ROOT '))),flush=True)

if __name__=='__main__':run(sys.argv[1])
