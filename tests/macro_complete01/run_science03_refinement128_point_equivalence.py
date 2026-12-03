"""Same8literal candidates, same constructed prefix, original/private rates."""
import json,shutil,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
ROOT=PREVIOUS.parent;RAW=ROOT/'refinement128-point-equivalence';RAW.mkdir(exist_ok=True)
LABEL='src/process/macropore/mod_macropore_growing_history_exchange.f90'

def program():
    x=(REPO/'tests/macro_complete01/science03_young14_source_unit.f90').read_text()
    x=x.replace('  use mod_macropore_material_age_cache\n','  use mod_macropore_material_age_cache\n  use mod_macropore_history_prefix_cache,only:build_history_prefix_age_cache\n')
    marker='  real(real64)::point_parameters(5)';assert x.count(marker)==1
    x=x.replace(marker,marker+'\n  type(material_age_cache_t)::actual_prefix\n  type(material_age_cache_build_t)::prefix_build\n  integer::used')
    marker='  call evaluate_growing_history_exchange(closed_macro,ref,1,1,point_parameters(1),point_parameters(2), &';assert x.count(marker)==1
    x=x.replace(marker,'''  call get_command_argument(5,path)
  call read_fmr_macropore_material_restart(trim(path),column,template,p%parameter_set_id,p%macropore,cold_owner,status)
  call require(status==MACRO_FILE_OK,'literal accepted17prefix')
  call get_state(cold_owner,after)
  call build_history_prefix_age_cache(after%macropore,ref,1,closed_macro%material_history%accepted_day,.5d0,2d-15, &
    actual_prefix,prefix_build,20000)
  call require(prefix_build%valid,'actual prefix construction')
  used=prefix_build%work_used
  write(*,*)'REFINE128_STANDALONE_PREFIX_WORK ',used
'''+marker)
    marker='    point_parameters(3),point_parameters(4),point_parameters(5),xn,wn,refused_source,20000)';assert x.count(marker)==1
    return x.replace(marker,'    point_parameters(3),point_parameters(4),point_parameters(5),xn,wn,refused_source,20000-used,prefix_cache=actual_prefix)')

def run(opt):
    private=json.loads((ROOT/'refinement128-private'/(opt+'-result.json')).read_text());entries=private['build']['objects'];ch=sha(COMPILER)
    dest=RAW/(opt+'-001');dest.mkdir();worker=Path(RES[opt]['path'])/'worker-science03-refinement128-point-equivalence';worker.mkdir()
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
        for p,h in e['modules'].items():assert sha(p)==h;shutil.copyfile(p,worker/Path(p).name)
    src=worker/'point.f90';src.write_text(program());obj=worker/'point.o'
    flags=[f for f in entries[-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-J'+str(worker)]
    cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker)
    r=dict(build=private['build'],private_source=private,folder=str(dest),source=str(src),source_sha256=sha(src),compile=cr,programs={},cases={})
    (dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n');assert cr['returncode']==0,cr
    r.update(object=str(obj),object_sha256=sha(obj))
    for kind in ('original','private'):
        exe=worker/(kind+'.exe');rsp=worker/(kind+'.rsp')
        args=[*flags,*[private['object'] if kind=='private' and e['source']==LABEL else e['object'] for e in entries[:-1]],obj,'-o',exe]
        rsp.write_text('\n'.join('"'+str(a).replace('\\','/')+'"' for a in args)+'\n');link=command([COMPILER,'@'+str(rsp)],worker);assert link['returncode']==0,link
        r['programs'][kind]=dict(link=link,link_response=str(rsp),link_response_sha256=sha(rsp),executable=str(exe),executable_sha256=sha(exe))
    original=json.loads((ROOT/'refinement128'/(opt+'-result.json')).read_text());accepted=Path(original['folder'])/'write/step017.bin'
    diagnostic=json.loads((ROOT/'refinement128-diagnostic'/(opt+'-result.json')).read_text())
    inp=ROOT/'incremental-integrated20'/(opt+'-input.txt')
    for capture in sorted(Path(diagnostic['folder']).glob('point-*.macro.bin')):
        label=capture.name.removesuffix('.macro.bin');folder=dest/label;folder.mkdir()
        component=folder/'candidate.bin';component.write_bytes(capture.read_bytes())
        values=capture.with_name(label+'.parameters.txt').read_text().split();parameters=[values[i] for i in (0,1,24,25,26)]
        component.with_name(component.name+'.parameters.txt').write_text(' '.join(parameters)+'\n')
        case={}
        for kind in ('original','private'):
            out=folder/kind;out.mkdir();trial=command([r['programs'][kind]['executable'],inp,'source',component,out,accepted],out)
            case[kind]=trial;r['cases'][label]=case
            (dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n');assert trial['returncode']==0,trial
            assert (out/'source-owner.bin').read_bytes()==capture.read_bytes()
        v=lambda t:next(l.split()[1:7] for l in t['stdout'].splitlines() if l.startswith('STATIC_SEED_SOURCE_VALUES'))
        assert v(case['original'])==v(case['private']),'rate/young/error/reference changed'
        r['cases'][label]['physical_values_exact']=v(case['original'])
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,'EIGHT_FIXED_SOURCE_RATE_YOUNG_ERROR_REFERENCE_AND_NATIVE_OWNERS_EXACT',flush=True)

if __name__=='__main__':run(sys.argv[1])
