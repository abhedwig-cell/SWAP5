"""Read-only exact-body cost attribution at the sixth original memo-enabled proposal."""
import json,re,shutil,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
RAW=PREVIOUS.parent/'current-reference-integrated20'
def run(opt):
    b=json.loads((RAW/(opt+'-build.json')).read_text());old=json.loads((RAW/(opt+'-result.json')).read_text())
    folder=Path(RES[opt]['path'])/'worker-science03-native-progress20';folder.mkdir(exist_ok=True)
    for e in b['objects']:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
        for path,digest in e['modules'].items():assert sha(path)==digest;shutil.copyfile(path,folder/Path(path).name)
    previous=json.loads((RAW/(opt+'-current-final-cost.json')).read_text())
    replacements={};records=[]
    for e in previous['replacements']:
        assert sha(e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
        replacements[e['original']]=e['object'];records.append(e)
    label='src/legacy/b1_10_port/headcalc.f90';e=next(e for e in b['objects'] if e['source']==label)
    text=(REPO/label).read_text()
    marker='         call vector_F(2)';assert text.count(marker)==1
    text=text.replace(marker,marker+"\n         write(0,*)'NATIVE20_TRIAL ',dt,state%hm1(1:NN),state%numbit,itry,factor, &\n           state%h(1:NN),state%theta(1:NN),fsi_ws%residual(1:NN),typed_bottom_invalid")
    marker='      call check_candidate_convergence()\n\n!     implemented';assert text.count(marker)==1
    text=text.replace(marker,"      call check_candidate_convergence()\n      write(0,*)'NATIVE20_PROVISIONAL ',dt,state%hm1(1:NN),state%numbit,flnonconv, &\n        sum1,Fmax,CritDevBalCp,CritDevBalTot,CritDevh2Cp,CritDevh1Cp, &\n        state%h(1:NN),fsi_ws%old_head(1:NN),fsi_ws%residual(1:NN)\n\n!     implemented")
    marker='            fsi_ws%unsaturated_flags(1:3) = .false.\n            call vector_F(1)';assert text.count(marker)==1
    text=text.replace(marker,"            write(0,*)'NATIVE20_RECHECK_BEFORE ',dt,state%hm1(1:NN),state%numbit, &\n              state%h(1:NN),state%theta(1:NN),fsi_ws%residual(1:NN)\n"+marker+"\n            write(0,*)'NATIVE20_RECHECK_AFTER ',dt,state%hm1(1:NN),state%numbit, &\n              state%h(1:NN),state%theta(1:NN),typed_bottom_invalid")
    marker='   ! The constitutive provider owns the storage increment for every explicit';assert text.count(marker)==1
    text=text.replace(marker,"   write(0,*)'NATIVE20_VECTOR_ENTER ',dt,state%hm1(1:NN),state%numbit,iTask,state%h(1:NN)\n"+marker)
    source=folder/'headcalc.f90';source.write_text(text);obj=folder/'headcalc.o'
    flags=[f for f in e['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(folder),'-J'+str(folder)]
    cr=command([COMPILER,*flags,'-c',source,'-o',obj],folder)
    (RAW/(opt+'-native20-compile.json')).write_text(json.dumps(cr,indent=2)+'\n');assert cr['returncode']==0,cr
    records.append(dict(original=label,original_sha256=e['source_sha256'],source=str(source),source_sha256=sha(source),object=str(obj),object_sha256=sha(obj),compile=cr,public_module_exact=True));replacements[label]=obj
    exe=folder/'ordinary-cost.exe';link=command([COMPILER,'-'+opt,*[replacements.get(e['source'],e['object']) for e in b['objects']],'-o',exe],folder);assert link['returncode']==0,link
    dest=RAW/(opt+'-native-progress');dest.mkdir();runs=[]
    for mode in ('write','read'):
        out=dest/mode;out.mkdir();native=command([exe,RAW/(opt+'-input.txt'),mode,dest/'checkpoint.bin',out],out)
        original=old['runs'][len(runs)];assert native['returncode']==original['returncode']!=0 and native['stdout']==original['stdout']
        for p in (Path(old['folder'])/mode).glob('*.bin'):assert p.read_bytes()==(out/p.name).read_bytes()
        runs.append(native)
    result=dict(replacements=records,link=link,executable=str(exe),executable_sha256=sha(exe),runs=runs,folder=str(dest),public_modules_exact=True,diagnostics_only=True,full_macro_goal_achieved=False)
    (RAW/(opt+'-native-progress.json')).write_text(json.dumps(result,indent=2)+'\n');print(opt,'ORDINARY_COST_EXACT',len(runs[0]['stderr'].splitlines()))
if __name__=='__main__':run(sys.argv[1])
