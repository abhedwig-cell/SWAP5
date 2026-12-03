"""Read-only private-body accounting of the single exact64trajectory step12."""
import json,shutil,os,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'refine64-cost';RAW.mkdir(exist_ok=True)

def run(opt):
    b=json.loads((PREVIOUS.parent/'two-sided-fmr20'/(opt+'-dependency-build.json')).read_text());entries=b['objects']
    number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir()
    worker=Path(RES[opt]['path'])/f'worker-science03-refine64-cost-{number:03d}';worker.mkdir()
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
        assert sha(COMPILER)==e['compiler_sha256']
        for path,digest in e['modules'].items():assert sha(path)==digest;shutil.copyfile(path,worker/Path(path).name)
    replacements={};records=[]
    for label in ('src/runtime/mod_macropore_pooled_material_provider.f90','src/runtime/mod_macropore_single_column_runtime.f90'):
        e=next(e for e in entries if e['source']==label);text=(REPO/label).read_text()
        def append(marker,log):
            nonlocal text
            assert text.count(marker)==1,(label,marker,text.count(marker));text=text.replace(marker,marker+'\n'+log)
        if label.endswith('mod_macropore_pooled_material_provider.f90'):
            for name in ('built','past_built','immutable_built'):
                append(f'      workspace%work_used=workspace%work_used+{name}%work_used',
                    f"      write(0,*)'COST_SETUP_{name} ',node,{name}%work_used,workspace%work_used")
            append('    ok=.false.;flux=0;error=0;external_matrix_rate=0',
                "    write(0,*)'COST_QUERY ',self%work%rate_calls,self%work%work_used,h,theta")
            append('    self%work%work_used=self%work%work_used+built%work_used',
                "    write(0,*)'COST_CURRENT ',built%work_used,self%work%work_used,built%valid")
            append('      self%work%work_used=self%work%work_used+exchange%work_used',
                "      write(0,*)'COST_EXCHANGE ',i,exchange%work_used,self%work%work_used,exchange%status, &\n        exchange%valid,exchange%failure_stage,exchange%reference,exchange%rate_cm_per_day, &\n        exchange%past_excess_cm_per_day,exchange%young_excess_cm_per_day")
        else:
            append('            preflight_work=arrival_report%work_used',
                "            write(0,*)'COST_PREFLIGHT ',pre_work,preflight_work,arrival_report%valid,arrival_report%stage")
            append('    result%material_work_used=pre_work+preflight_work+step%work_used',
                "    write(0,*)'COST_FINAL ',pre_work,preflight_work,step%work_used,step%rate_calls, &\n      step%source_evaluations,step%jacobian_calls,step%failure_stage")
        src=worker/Path(label).name;src.write_text(text);obj=worker/(src.stem+'.o')
        flags=[f for f in e['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-J'+str(worker)]
        cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker)
        assert cr['returncode']==0,cr
        for path,digest in e['modules'].items():assert sha(worker/Path(path).name)==digest,'private diagnostic changed public ABI'
        records.append(dict(source=str(src),source_sha256=sha(src),object=str(obj),object_sha256=sha(obj),compile=cr,public_module_bytes_exact=True))
        replacements[label]=obj
    src=REPO/'tests/macro_complete01/science03_refine64_cost.f90';obj=worker/'probe.o'
    cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker);assert cr['returncode']==0,cr
    exe=worker/'diagnostic.exe';rsp=worker/'link.rsp'
    arguments=[*flags,*[replacements.get(e['source'],e['object']) for e in entries[:-1]],obj,'-o',exe]
    rsp.write_text('\n'.join('"'+str(a).replace('\\','/')+'"' for a in arguments)+'\n')
    link=command([COMPILER,'@'+str(rsp)],worker);assert link['returncode']==0,link
    r=dict(build=b,replacements=records,source=str(src),source_sha256=sha(src),object=str(obj),object_sha256=sha(obj),compile=cr,
        link=link,link_response=str(rsp),link_response_sha256=sha(rsp),executable=str(exe),executable_sha256=sha(exe),folder=str(dest))
    (dest/'build.json').write_text(json.dumps(r,indent=2)+'\n')
    old=PREVIOUS.parent/'two-sided-refine64'/f'{opt}-native001/64-policy2/write';native=old/'step011.bin'
    inp=PREVIOUS.parent/'incremental-integrated20'/(opt+'-input.txt');os.environ['SWAP5_DIAG_MATERIAL_EVENTS']='1'
    trial=command([exe,inp,'diagnose',native,dest],dest);r['trial']=trial
    (dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n')
    assert trial['returncode']==0,trial
    for label in ('step012-before.bin','step012-after.bin','refusal-owner.bin'):assert (dest/label).read_bytes()==(old/label).read_bytes()
    r['input_sha256']=sha(inp);r['native_owner_sha256']=sha(native);r['public_module_bytes_exact']=True;r['refusal_bytes_exact']=True
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,'REFINE64_COST_EXACT', '\n'.join(l for l in trial['stderr'].splitlines() if l.lstrip().startswith(('COST_SETUP','COST_PREFLIGHT','COST_FINAL'))),flush=True)

if __name__=='__main__':run(sys.argv[1])
