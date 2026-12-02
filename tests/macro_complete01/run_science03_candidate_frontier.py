"""Read-only private-body diagnostics of the next actual FMR refusal.

No working source mutation, extra physics query or accepted-state admission.
Reused objects are byte-pinned; both replacement .mod files must be identical.
"""
import json
import os
import shutil
import sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_young_bound import RAW as PREVIOUS

RAW=PREVIOUS.parent/'candidate-frontier';RAW.mkdir(exist_ok=True)

PROVIDER='''      write(0,*)'CANDIDATE_BOUNDARY_REFUSAL ',n,built%status,self%work%work_used, &
        self%accepted%material_history%accepted_day,self%end_day,h,theta, &
        self%request%base_state%water_content,self%accepted%water_domain_cp,water
      do i=1,size(self%accepted%material_history%frames)
        associate(f=>self%accepted%material_history%frames(i))
          write(0,*)'CANDIDATE_BOUNDARY_PREFIX ',f%node,f%frame_id,f%activation_epoch,f%begin_day,f%end_day, &
            f%theta_begin,f%theta_end,f%wet_upper_begin_cm,f%wet_upper_end_cm
        end associate
      enddo
'''
PREFLIGHT='''            write(0,*)'ARRIVAL_PREFLIGHT_DIAGNOSTIC ',arrival_report%status,arrival_report%work_used, &
              trim(arrival_report%stage),' / ',trim(arrival_report%location%stage), &
              accepted%material_history%accepted_day,request%step_duration
'''


def run(opt):
    b=json.loads((PREVIOUS/'after'/(opt+'-build.json')).read_text())
    folder=Path(RES[opt]['path'])/'worker-science03-candidate-frontier';folder.mkdir(exist_ok=True)
    replacements={};compiled=[]
    for e in b['objects']:
        assert sha(REPO/e['source'])==e['source_sha256'],e['source']
        assert sha(e['object'])==e['object_sha256']
        for path,digest in e['modules'].items():
            assert sha(path)==digest;shutil.copyfile(path,folder/Path(path).name)
    for label,marker,extra in (
        ('src/runtime/mod_macropore_pooled_material_provider.f90',"      call fail(self,built%status,'active-candidate-builder');return",PROVIDER),
        ('src/runtime/mod_macropore_single_column_runtime.f90','            preflight_work=arrival_report%work_used',PREFLIGHT)):
        e=next(x for x in b['objects'] if x['source']==label)
        text=(REPO/label).read_text();assert text.count(marker)==1
        source=folder/Path(label).name;source.write_text(text.replace(marker,extra+marker))
        obj=folder/(source.stem+'.o')
        flags=[f for f in e['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(folder),'-J'+str(folder)]
        recipe=command([COMPILER,*flags,'-c',source,'-o',obj],folder)
        assert recipe['returncode']==0,recipe
        for path,digest in e['modules'].items():assert sha(folder/Path(path).name)==digest,'private diagnostic changed public module bytes'
        compiled.append(dict(original=label,original_sha256=e['source_sha256'],source=str(source),source_sha256=sha(source),
            object=str(obj),object_sha256=sha(obj),compile=recipe,public_modules_exact=True))
        replacements[label]=obj
    exe=folder/'diagnostic.exe'
    link=command([COMPILER,'-'+opt,*[replacements.get(e['source'],e['object']) for e in b['objects']],'-o',exe],folder)
    assert link['returncode']==0,link
    os.environ['SWAP5_DIAG_MATERIAL_EVENTS']='1';os.environ['SWAP5_DIAG_YOUNG_BOUND']='1'
    path=PREVIOUS/'after'/(opt+'-input.txt')
    index=1
    while (RAW/f'{opt}-run{index:03d}').exists():index+=1
    dest=RAW/f'{opt}-run{index:03d}';dest.mkdir()
    native=command([exe,path,'write',dest/'checkpoint.bin',dest],dest)
    result=dict(source_parent='bf5ccd4fe2',replacements=compiled,link=link,native=native,
        reused_objects=b['objects'],executable=str(exe),executable_sha256=sha(exe),input_sha256=sha(path),folder=str(dest),
        public_modules_exact=True,diagnostics_only=True,full_macro_goal_achieved=False)
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    assert native['returncode']==0,native
    normal=json.loads((PREVIOUS/'after'/(opt+'-result.json')).read_text())
    assert native['stdout']==normal['runs'][0]['stdout']
    assert sha(dest/'checkpoint.bin')==normal['checkpoint_sha256']
    print(opt,'READ_ONLY_PRIVATE_DIAGNOSTIC_EXACT')


if __name__=='__main__':run(sys.argv[1])
