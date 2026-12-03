"""Read-only exact-body cost attribution at the sixth original memo-enabled proposal."""
import json,re,shutil,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
RAW=PREVIOUS.parent/'current-reference-integrated20'
def run(opt):
    b=json.loads((RAW/(opt+'-build.json')).read_text());old=json.loads((RAW/(opt+'-result.json')).read_text())
    folder=Path(RES[opt]['path'])/'worker-science03-current-reference-final20';folder.mkdir(exist_ok=True)
    for e in b['objects']:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
        for path,digest in e['modules'].items():assert sha(path)==digest;shutil.copyfile(path,folder/Path(path).name)
    replacements={};records=[]
    labels=('src/process/macropore/mod_macropore_growing_history_exchange.f90','src/runtime/mod_macropore_pooled_material_provider.f90')
    for label in labels:
        e=next(e for e in b['objects'] if e['source']==label);text=(REPO/label).read_text()
        if 'growing_history' in label:
            text=re.sub(r"^(\s*)result%failure_stage=('[-a-z0-9]+')\s*$",lambda m:m[1]+"write(error_unit,*)'ORDINARY_STAGE ',node,now,matrix_head_cm,result%work_used,"+m[2]+'\n'+m[0],text,flags=re.M)
            marker='                result%work_used=result%work_used+birth_clock%work_used'
            assert text.count(marker)==1
            text=text.replace(marker,marker+"\n              write(error_unit,*)'ORDINARY_PAST_BEGIN ',node,now,h%frames(i)%begin_day, &\n                birth_clock%work_used,birth_clock%valid,birth_clock%reference,birth_clock%error_allowance")
            marker='      if(.not.clock%valid)then'
            assert marker in text
            text=text.replace(marker,"      write(error_unit,*)'CURRENT_SOURCE_REFERENCE ',node,now,matrix_head_cm,current_supplied, &\n        clock%work_used,receipt_work,result%work_used,clock%reference,clock%error_allowance\n"+marker,1)
            marker='                result%work_used=result%work_used+past_batch%work_used';assert text.count(marker)==1
            text=text.replace(marker,marker+"\n                write(error_unit,*)'ORDINARY_PAST_BATCH ',node,now,matrix_head_cm,past_batch%work_used, &\n                  past_batch%valid,past_batch%status,past_batch%hits,past_batch%misses")
        else:
            marker='      workspace%work_used=workspace%work_used+built%work_used';assert text.count(marker)==1
            text=text.replace(marker,marker+"\n      write(0,*)'ORDINARY_PREFIX ',accepted%material_history%accepted_day,node,built%work_used, &\n        workspace%work_used,built%valid")
            marker='    self%work%work_used=self%work%work_used+built%work_used';assert text.count(marker)==1
            text=text.replace(marker,marker+"\n    write(0,*)'ORDINARY_CANDIDATE ',self%end_day,built%work_used,self%work%work_used,built%valid")
            marker='      self%work%work_used=self%work%work_used+exchange%work_used';assert text.count(marker)==1
            text=text.replace(marker,marker+"\n      write(0,*)'ORDINARY_SOURCE ',self%end_day,i,h(i),theta(i),exchange%work_used,self%work%work_used, &\n        exchange%valid,exchange%status,trim(exchange%failure_stage),exchange%birth_queries,exchange%cut_iterations, &\n        self%work%rate_calls,self%work%jacobian_calls,self%work%source_evaluations")
            marker='    self%work%work_used=self%work%work_used+built%work_used'
            assert text.count(marker)==1
            text=text.replace(marker,marker+"\n    write(0,*)'CURRENT_CANDIDATE_BINDING ',self%end_day,built%work_used,built%reference_work, &\n      built%maximum_reference_error,current_receipt%ready()")
            marker='        native_flux=workspace%last_flux';assert text.count(marker)==1
            text=text.replace(marker,marker+"\n        if(allocated(result%matrix%integrated_compartment_residual_cm))then\n          write(0,*)'CURRENT_FINAL_SOURCE_GATE ',accepted%material_history%accepted_day, &\n            accepted%material_history%accepted_day+request%step_duration,workspace%work_used,workspace%limit, &\n            result%matrix%status,SW_SOLVE_CONVERGED,maxval(abs(result%matrix%integrated_compartment_residual_cm)), &\n            result%matrix%integrated_mass_balance_residual_cm\n        endif")
        source=folder/Path(label).name;source.write_text(text);obj=folder/(source.stem+'.o')
        flags=[f for f in e['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(folder),'-J'+str(folder)]
        cr=command([COMPILER,*flags,'-c',source,'-o',obj],folder);assert cr['returncode']==0,cr
        for path,digest in e['modules'].items():assert sha(folder/Path(path).name)==digest
        records.append(dict(original=label,original_sha256=e['source_sha256'],source=str(source),source_sha256=sha(source),object=str(obj),object_sha256=sha(obj),compile=cr,public_module_exact=True));replacements[label]=obj
    exe=folder/'ordinary-cost.exe';link=command([COMPILER,'-'+opt,*[replacements.get(e['source'],e['object']) for e in b['objects']],'-o',exe],folder);assert link['returncode']==0,link
    dest=RAW/(opt+'-current-final-cost');dest.mkdir();runs=[]
    for mode in ('write','read'):
        out=dest/mode;out.mkdir();native=command([exe,RAW/(opt+'-input.txt'),mode,dest/'checkpoint.bin',out],out)
        original=old['runs'][len(runs)];assert native['returncode']==original['returncode']!=0 and native['stdout']==original['stdout']
        for p in (Path(old['folder'])/mode).glob('*.bin'):assert p.read_bytes()==(out/p.name).read_bytes()
        runs.append(native)
    result=dict(replacements=records,link=link,executable=str(exe),executable_sha256=sha(exe),runs=runs,folder=str(dest),public_modules_exact=True,diagnostics_only=True,full_macro_goal_achieved=False)
    (RAW/(opt+'-current-final-cost.json')).write_text(json.dumps(result,indent=2)+'\n');print(opt,'ORDINARY_COST_EXACT',len(runs[0]['stderr'].splitlines()))
if __name__=='__main__':run(sys.argv[1])
