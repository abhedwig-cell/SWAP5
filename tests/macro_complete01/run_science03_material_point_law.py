"""Small real-core ABI and exact-output preservation for the extracted leaf."""
import json,re,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
from run_science03_water_supported_geometry import RAW as GEOMETRY
ROOT=PREVIOUS.parent;RAW=ROOT/'material-point-law';RAW.mkdir(exist_ok=True)
def run(opt):
    number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir();worker=Path(RES[opt]['path'])/f'worker-science03-material-point-law-{number:03d}';worker.mkdir()
    base=worker/'baseline';base.mkdir();new=worker/'postimage';new.mkdir()
    source=REPO/'src/process/macropore/mod_macropore_material_exchange.f90';before=RAW/'before-material-exchange.f90'
    oldtext=before.read_text();newtext=source.read_text()
    blocks=lambda text:{name:body for name,body in re.findall(r'  type,public::(macropore_material_(?:point|exchange_request|exchange_result)_t)(.*?)  end type',text,re.S)}
    assert len(blocks(oldtext))==3 and blocks(oldtext)==blocks(newtext)
    host=json.loads((ROOT/'pooled-stock-host'/f'{opt}-dependency-build.json').read_text())
    assert not any(e['source']=='src/process/macropore/mod_macropore_material_exchange.f90' for e in host['objects'])
    for e in host['objects']:assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
    r=dict(folder=str(dest),source_base='f60040894795a02e71efde19565890995d9a8c1d',fresh_objects=[],runs={},compiler_sha256=sha(COMPILER),
        existing_public_type_bodies_exact=True,all198_sources_objects_unchanged=True,leaf_module_outside198=True)
    def persist():(dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n')
    def compile(source,folder,includes):
        source=Path(source);snapshot=folder/source.name;snapshot.write_bytes(source.read_bytes());obj=folder/(source.stem+'.o')
        flags=['-'+opt,'-std=f2008','-ffree-line-length-none',*['-I'+str(p) for p in includes],'-J'+str(folder)]
        if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
        cr=command([COMPILER,*flags,'-c',snapshot,'-o',obj],folder)
        row=dict(source=str(snapshot),source_sha256=sha(snapshot),compile=cr);r['fresh_objects'].append(row);persist();assert cr['returncode']==0,cr
        row.update(object=str(obj),object_sha256=sha(obj),modules={str(p):sha(p) for p in folder.glob('*.mod')});persist();return obj,flags
    state,flags=compile(REPO/'src/runtime/mod_macropore_continuation_state.f90',base,[base])
    oldcore,_=compile(before,base,[base])
    probe=REPO/'tests/macro_complete01/science03_material_exchange_probe.f90';oldconsumer,_=compile(probe,base,[base])
    newcore,newflags=compile(source,new,[new,base]);newconsumer,_=compile(probe,new,[new,base])
    checkpoint=GEOMETRY/(opt+'-geometry-state.bin');assert checkpoint.exists(),checkpoint
    r.update(input=str(checkpoint),input_sha256=sha(checkpoint))
    for label,objects in (('baseline',[state,oldcore,oldconsumer]),('old-consumer-new-core',[state,newcore,oldconsumer]),('new-consumer-new-core',[state,newcore,newconsumer])):
        exe=worker/(label+'.exe');lr=command([COMPILER,*newflags,*objects,'-o',exe],worker)
        row=dict(executable=str(exe),link=lr);r['runs'][label]=row;persist();assert lr['returncode']==0,lr
        row['executable_sha256']=sha(exe);out=dest/label;out.mkdir();row['trial']=command([exe,checkpoint,out],worker);persist()
        assert row['trial']['returncode']==0 and row['trial']['seconds']<20,row['trial']
    outputs=[x['trial']['stdout'] for x in r['runs'].values()];assert outputs[0]==outputs[1]==outputs[2]
    assert outputs[0].splitlines()[-1].split()==['MATERIAL_EXCHANGE_CONTROLS','9']
    r.update(old_consumer_linked_new_core_exact=True,new_consumer_exact=True,production_dispatch_changed=False,original_periods_launched=0,full_macro_goal_achieved=False)
    for p in (dest/'result.json',RAW/f'{opt}-result.json'):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,'MATERIAL_POINT_LAW_OLD_CONSUMER_NEW_CORE_EXACT_PASS')
if __name__=='__main__':run(sys.argv[1])
