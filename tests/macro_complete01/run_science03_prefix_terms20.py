"""Read-only exact-body cost attribution at the sixth original memo-enabled proposal."""
import json,re,shutil,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
RAW=PREVIOUS.parent/'current-reference-integrated20'
def run(opt):
    b=json.loads((RAW/(opt+'-build.json')).read_text());old=json.loads((RAW/(opt+'-result.json')).read_text())
    folder=Path(RES[opt]['path'])/'worker-science03-prefix-terms20';folder.mkdir(exist_ok=True)
    for e in b['objects']:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
        for path,digest in e['modules'].items():assert sha(path)==digest;shutil.copyfile(path,folder/Path(path).name)
    previous=json.loads((RAW/(opt+'-current-final-cost.json')).read_text())
    replacements={};records=[]
    for e in previous['replacements']:
        assert sha(e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
        replacements[e['original']]=e['object'];records.append(e)
    for label in ('src/process/macropore/mod_macropore_history_reference.f90','src/process/macropore/mod_macropore_growing_history_exchange.f90'):
        e=next(e for e in b['objects'] if e['source']==label)
        if 'growing_history' in label:
            old_entry=next(x for x in records if x['original']==label)
            text=Path(old_entry['source']).read_text()
            marker='                Lold=Lold+coefficient/(2*sqrt(age))';assert text.count(marker)==1
            text=text.replace(marker,marker+"\n                if(now==1d0+6*2d0**(-20).and.begin==1d0+5*2d0**(-20)) &\n                  write(0,*)'PREFIX20_SLOPE_PART ',node,now,begin,i,j, &\n                    transfer(Lold,int(0,kind=selected_int_kind(18))),result%work_used")
            marker='        old_age=now-old_youngest';assert text.count(marker)==1
            text=text.replace(marker,marker+"\n        if(now==1d0+6*2d0**(-20).and.begin==1d0+5*2d0**(-20)) &\n          write(0,*)'PREFIX20_OLD_BOUND ',node,now,begin,Lold,old_youngest, &\n            transfer(Lold,int(0,kind=selected_int_kind(18))),result%work_used")
        else:
            text=(REPO/label).read_text()
            marker='    accumulated=positive_pair_sum(parts,1,npieces);errors=positive_pair_sum(part_errors,1,npieces)';assert text.count(marker)==1
            text=text.replace(marker,marker+"\n    if(node==1.and.query_day==1d0+6*2d0**(-20).and. &\n       history%frames(frames(nf))%begin_day==1d0+5*2d0**(-20))then\n      write(0,*)'PREFIX20_PARTS ',node,query_day,nf,npieces,result%work_used, &\n        accumulated,errors,constant\n      do scan=1,npieces\n        write(0,*)'PREFIX20_LEAF ',scan,transfer(parts(scan),0_int64),transfer(part_errors(scan),0_int64)\n      enddo\n    endif")
        source=folder/Path(label).name;source.write_text(text);obj=folder/(source.stem+'.o')
        flags=[f for f in e['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(folder),'-J'+str(folder)]
        cr=command([COMPILER,*flags,'-c',source,'-o',obj],folder);assert cr['returncode']==0,cr
        for path,digest in e['modules'].items():assert sha(folder/Path(path).name)==digest
        records=[x for x in records if x['original']!=label]
        records.append(dict(original=label,original_sha256=e['source_sha256'],source=str(source),source_sha256=sha(source),object=str(obj),object_sha256=sha(obj),compile=cr,public_module_exact=True));replacements[label]=obj
    exe=folder/'ordinary-cost.exe';link=command([COMPILER,'-'+opt,*[replacements.get(e['source'],e['object']) for e in b['objects']],'-o',exe],folder);assert link['returncode']==0,link
    dest=RAW/(opt+'-prefix-terms');dest.mkdir();runs=[]
    for mode in ('write','read'):
        out=dest/mode;out.mkdir();native=command([exe,RAW/(opt+'-input.txt'),mode,dest/'checkpoint.bin',out],out)
        original=old['runs'][len(runs)];assert native['returncode']==original['returncode']!=0 and native['stdout']==original['stdout']
        for p in (Path(old['folder'])/mode).glob('*.bin'):assert p.read_bytes()==(out/p.name).read_bytes()
        runs.append(native)
    result=dict(replacements=records,link=link,executable=str(exe),executable_sha256=sha(exe),runs=runs,folder=str(dest),public_modules_exact=True,diagnostics_only=True,full_macro_goal_achieved=False)
    (RAW/(opt+'-prefix-terms.json')).write_text(json.dumps(result,indent=2)+'\n');print(opt,'ORDINARY_COST_EXACT',len(runs[0]['stderr'].splitlines()))
if __name__=='__main__':run(sys.argv[1])
