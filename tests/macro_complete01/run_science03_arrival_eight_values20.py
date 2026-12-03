"""Read-only exact-body cost attribution at the seventh original shared-prefix proposal."""
import json,re,shutil,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
RAW=PREVIOUS.parent/'incremental-integrated20'
def run(opt):
    b=json.loads((RAW/(opt+'-build.json')).read_text());old=json.loads((RAW/(opt+'-result.json')).read_text())
    folder=Path(RES[opt]['path'])/'worker-science03-arrival-eight-values20';folder.mkdir(exist_ok=True)
    for e in b['objects']:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
        for path,digest in e['modules'].items():assert sha(path)==digest;shutil.copyfile(path,folder/Path(path).name)
    replacements={};records=[]
    labels=('src/process/macropore/mod_macropore_arrival_source.f90','src/runtime/mod_macropore_arrival_location.f90')
    for label in labels:
        e=next(e for e in b['objects'] if e['source']==label);text=(REPO/label).read_text()
        if label.endswith('mod_macropore_arrival_source.f90'):
            a=text.index('  subroutine evaluate_grown_arrival_front_source(');z=text.index('  end subroutine evaluate_grown_arrival_front_source',a)
            head,body,tail=text[:a],text[a:z],text[z:]
            body=re.sub(r"^(\s*)result%stage=('[-a-z0-9]+')\s*$",lambda m:m[1]+"write(0,*)'ARRIVAL8_STAGE ',end_day,result%work_used,"+m[2]+'\n'+m[0],body,flags=re.M)
            input_marker='      begin=h%accepted_day;dt=end_day-begin;age=end_day-h%activation_begin_day(node)'
            assert body.count(input_marker)==1
            body=body.replace(input_marker,input_marker+"\n      write(0,*)'ARRIVAL8_INPUT ',node,begin,end_day,new_wet,kh,shape")
            markers=[('          past_base=new_wet-past_wet_end',"          write(0,*)'ARRIVAL8_FRAME ',end_day,idx,past_begin,past_end,width,result%work_used"),
              ('              call strict_past_darcy_bound(idx,dominated,domination_ratio)',"              write(0,*)'ARRIVAL8_DOMINANCE ',end_day,idx,result%work_used,dominated,domination_ratio"),
              ('          result%past_crossing_margin=min(result%past_crossing_margin,crossing_margin)',"          write(0,*)'ARRIVAL8_CROSSING ',end_day,idx,result%work_used,crossing_margin,past_clock_upper,clock_min"),
              ('\n      result%work_used=result%work_used+birth_value%work_used',"      write(0,*)'ARRIVAL8_OLD_REFERENCE ',end_day,past_begin,past_end,birth,root_age, &\n        birth_value%work_used,result%work_used,birth_value%valid,birth_value%status, &\n        birth_value%reference,birth_value%error_allowance"),
              ('        m=a0+(a1-a0)/2;vm=cut_function(m,past)',"        write(0,*)'ARRIVAL8_CUT ',end_day,past,iteration,a0,a1,vm,result%work_used,alive")]
            for marker,log in markers:
                assert body.count(marker)==1,(marker,body.count(marker))
                body=body.replace(marker,marker+'\n'+log)
            text=head+body+tail
        else:
            marker='\n      used=used+s%work_used;report%work_used=used'
            assert text.count(marker)==1
            text=text.replace(marker,marker+"\n      write(0,*)'ARRIVAL8_SOURCE ',begin,day,s%work_used,used,s%valid,s%status,trim(s%stage), &\n        s%reference,s%rate,s%rate_error,s%past_excess,s%old_excess,s%young_excess")
            marker='\n        used=used+s%work_used;report%work_used=used';assert text.count(marker)==1
            text=text.replace(marker,marker+"\n        write(0,*)'ARRIVAL8_GROWN_SOURCE ',begin,day,s%work_used,used,s%valid,s%status,trim(s%stage), &\n        s%reference,s%rate,s%rate_error,s%past_excess,s%old_excess,s%young_excess")
            marker='          used=used+context_report%work_used;report%work_used=used';assert text.count(marker)==1
            text=text.replace(marker,marker+"\n          write(0,*)'ARRIVAL8_COMPLETE ',begin,day,context_report%work_used,used,context_report%valid")
        source=folder/Path(label).name;source.write_text(text);obj=folder/(source.stem+'.o')
        flags=[f for f in e['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(folder),'-J'+str(folder)]
        cr=command([COMPILER,*flags,'-c',source,'-o',obj],folder);assert cr['returncode']==0,cr
        for path,digest in e['modules'].items():assert sha(folder/Path(path).name)==digest
        records.append(dict(original=label,original_sha256=e['source_sha256'],source=str(source),source_sha256=sha(source),object=str(obj),object_sha256=sha(obj),compile=cr,public_module_exact=True));replacements[label]=obj
    exe=folder/'ordinary-cost.exe';link=command([COMPILER,'-'+opt,*[replacements.get(e['source'],e['object']) for e in b['objects']],'-o',exe],folder);assert link['returncode']==0,link
    dest=RAW/(opt+'-arrival-eight-values');dest.mkdir();runs=[]
    for mode in ('write','read'):
        out=dest/mode;out.mkdir();native=command([exe,RAW/(opt+'-input.txt'),mode,dest/'checkpoint.bin',out],out)
        original=old['runs'][len(runs)];assert native['returncode']==original['returncode']!=0 and native['stdout']==original['stdout']
        for p in (Path(old['folder'])/mode).glob('*.bin'):assert p.read_bytes()==(out/p.name).read_bytes()
        runs.append(native)
    retry=load_retry=json.loads((RAW/'eighth-retry'/(opt+'-build.json')).read_text())
    original_retry=json.loads((RAW/'eighth-retry'/(opt+'-result.json')).read_text())
    retry_exe=folder/'retry-cost.exe'
    retry_link=command([COMPILER,'-'+opt,*[replacements.get(e['source'],e['object']) for e in retry['objects']],'-o',retry_exe],folder)
    assert retry_link['returncode']==0,retry_link
    retry_dest=RAW/(opt+'-arrival-eight-retry-values');retry_dest.mkdir();retry_runs=[]
    for mode in ('reject-retry','direct'):
        out=retry_dest/mode;out.mkdir();base=original_retry['runs'][len(retry_runs)]
        native=command([retry_exe,*base['argv'][1:-1],out],out)
        assert native['returncode']==base['returncode']==0 and native['stdout']==base['stdout']
        for p in Path(base['argv'][-1]).glob('*.bin'):assert p.read_bytes()==(out/p.name).read_bytes()
        retry_runs.append(native)
    result=dict(replacements=records,link=link,executable=str(exe),executable_sha256=sha(exe),runs=runs,folder=str(dest),public_modules_exact=True,diagnostics_only=True,retry_link=retry_link,retry_executable=str(retry_exe),retry_executable_sha256=sha(retry_exe),retry_runs=retry_runs,retry_folder=str(retry_dest),full_macro_goal_achieved=False)
    (RAW/(opt+'-arrival-eight-values.json')).write_text(json.dumps(result,indent=2)+'\n');print(opt,'ORDINARY_COST_EXACT',len(runs[0]['stderr'].splitlines()))
if __name__=='__main__':run(sys.argv[1])
