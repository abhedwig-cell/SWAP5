"""Read-only exact-body cost attribution at the seventh original shared-prefix proposal."""
import json,re,shutil,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
RAW=PREVIOUS.parent/'prefix-fast20'
def run(opt):
    b=json.loads((RAW/(opt+'-build.json')).read_text());old=json.loads((RAW/(opt+'-result.json')).read_text())
    folder=Path(RES[opt]['path'])/'worker-science03-prefix-fast-preflight20';folder.mkdir(exist_ok=True)
    for e in b['objects']:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
        for path,digest in e['modules'].items():assert sha(path)==digest;shutil.copyfile(path,folder/Path(path).name)
    replacements={};records=[]
    labels=('src/process/macropore/mod_macropore_arrival_source.f90','src/runtime/mod_macropore_arrival_location.f90','src/process/macropore/mod_macropore_growing_history_exchange.f90')
    for label in labels:
        e=next(e for e in b['objects'] if e['source']==label);text=(REPO/label).read_text()
        if label.endswith('mod_macropore_arrival_source.f90'):
            markers=[('    if(.not.report%valid)return\n    local%origin=accepted;',"    write(0,*)'PREFIX20_AGE_BUILD ',accepted%material_history%accepted_day,end_day,report%work_used, &\n      report%valid,report%degree,report%recent_count,report%approximate_count,report%analytic_remainder,report%roundoff_allowance\n"),
              ('    call prepare_birth_reference_plan(local,report,limit)',"    write(0,*)'PREFIX20_BIRTH_PLAN ',accepted%material_history%accepted_day,end_day,report%work_used,report%valid"),
              ('    call prepare_birth_derivative_plan(local,report,limit)',"    write(0,*)'PREFIX20_SLOPE_PLAN ',accepted%material_history%accepted_day,end_day,report%work_used,report%valid")]
            for i,(marker,log) in enumerate(markers):
                assert text.count(marker)==1
                text=text.replace(marker,log+marker if i==0 else marker+'\n'+log)
        elif label.endswith('mod_macropore_arrival_location.f90'):
            marker='      used=used+lower_source_bound%work_used;report%work_used=used';assert text.count(marker)==1
            text=text.replace(marker,marker+"\n      write(0,*)'PREFIX20_SIGN_BOUND ',begin,day,lower_source_bound%work_used,used, &\n        lower_source_bound%valid,lower_source_bound%rate_upper")
            marker='      certified=ieee_is_finite(res).and.res>0';assert text.count(marker)==1
            text=text.replace(marker,marker+"\n      write(0,*)'PREFIX20_SIGN_RESULT ',begin,day,res,certified,used")
        else:
            marker='          Tbirth=cached%value+current_partial_reference(birth)';assert text.count(marker)==1
            text=text.replace(marker,marker+"\n          write(error_unit,*)'PREFIX20_YOUNG_QUERY ',begin,now,birth,cached%work_used,result%work_used,cached%value")
        source=folder/Path(label).name;source.write_text(text);obj=folder/(source.stem+'.o')
        flags=[f for f in e['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(folder),'-J'+str(folder)]
        cr=command([COMPILER,*flags,'-c',source,'-o',obj],folder);assert cr['returncode']==0,cr
        for path,digest in e['modules'].items():assert sha(folder/Path(path).name)==digest
        records.append(dict(original=label,original_sha256=e['source_sha256'],source=str(source),source_sha256=sha(source),object=str(obj),object_sha256=sha(obj),compile=cr,public_module_exact=True));replacements[label]=obj
    exe=folder/'ordinary-cost.exe';link=command([COMPILER,'-'+opt,*[replacements.get(e['source'],e['object']) for e in b['objects']],'-o',exe],folder);assert link['returncode']==0,link
    dest=RAW/(opt+'-prefix-preflight');dest.mkdir();runs=[]
    for mode in ('write','read'):
        out=dest/mode;out.mkdir();native=command([exe,RAW/(opt+'-input.txt'),mode,dest/'checkpoint.bin',out],out)
        original=old['runs'][len(runs)];assert native['returncode']==original['returncode']!=0 and native['stdout']==original['stdout']
        for p in (Path(old['folder'])/mode).glob('*.bin'):assert p.read_bytes()==(out/p.name).read_bytes()
        runs.append(native)
    result=dict(replacements=records,link=link,executable=str(exe),executable_sha256=sha(exe),runs=runs,folder=str(dest),public_modules_exact=True,diagnostics_only=True,full_macro_goal_achieved=False)
    (RAW/(opt+'-prefix-preflight.json')).write_text(json.dumps(result,indent=2)+'\n');print(opt,'ORDINARY_COST_EXACT',len(runs[0]['stderr'].splitlines()))
if __name__=='__main__':run(sys.argv[1])
