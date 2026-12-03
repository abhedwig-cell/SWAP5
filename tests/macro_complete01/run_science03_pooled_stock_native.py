"""Fresh native stock-schema/codec closure and exact old-word controls, no field periods."""
import hashlib,json,sys,zipfile
from pathlib import Path
from run_science03 import REPO,RECORD,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
from run_science03_pooled_contact_path import selected_inputs
RAW=PREVIOUS.parent/'pooled-stock-native';RAW.mkdir(exist_ok=True)

def archive_bytes(name,label):
    receipt=json.loads((RECORD/name.replace('_EVIDENCE.zip','_PRESERVATION.json')).read_text());assert sha(RECORD/name)==receipt['sha256']
    with zipfile.ZipFile(RECORD/name) as z:
        row=next(r for r in json.loads(z.read('MANIFEST.json'))['files'] if r['path']==label)
        if row.get('archive',name)==name:data=z.read(row['member'])
        else:
            owner=row['archive'];p=RECORD/owner
            assert sha(p)==json.loads((RECORD/owner.replace('_EVIDENCE.zip','_PRESERVATION.json')).read_text())['sha256']
            with zipfile.ZipFile(p) as other:data=other.read(row['member'])
    assert hashlib.sha256(data).hexdigest()==row['sha256'];return data,row

def run(opt):
    number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir();worker=Path(RES[opt]['path'])/f'worker-science03-pooled-stock-native-{number:03d}';worker.mkdir()
    old=worker/'legacy';old.mkdir();new=worker/'current';new.mkdir()
    baseflags=['-'+opt,'-std=f2008','-ffree-line-length-none']
    if opt=='O0':baseflags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    r=dict(folder=str(dest),compiler_sha256=sha(COMPILER),objects=[],programs={},runs={},input_records=[])
    def persist():(dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n')
    def build(label,folder,sources):
        flags=[*baseflags,'-I'+str(folder),'-J'+str(folder)];objects=[]
        for src in sources:
            snapshot=folder/src.name;snapshot.write_bytes(src.read_bytes());obj=folder/(src.stem+'.o')
            cr=command([COMPILER,*flags,'-c',snapshot,'-o',obj],folder)
            entry=dict(source=str(snapshot),source_sha256=sha(snapshot),original_source=str(src),compile=cr)
            r['objects'].append(entry);persist();assert cr['returncode']==0,cr
            entry.update(object=str(obj),object_sha256=sha(obj),modules={str(p):sha(p) for p in folder.glob('*.mod')});objects.append(obj)
        exe=folder/'native.exe';lr=command([COMPILER,*baseflags,*objects,'-o',exe],folder)
        r['programs'][label]=dict(executable=str(exe),executable_sha256=sha(exe) if lr['returncode']==0 else None,link=lr);persist();assert lr['returncode']==0,lr
        return exe
    legacy_source=REPO/'tests/macro_complete01/science03_pooled_stock_legacy_fixture.f90'
    oldexe=build('prechange_schema1',old,[RAW/'before-mod_macropore_continuation_state.f90',RAW/'before-mod_macropore_material_codec.f90',legacy_source])
    r['runs']['prechange_schema1']=command([oldexe],dest);persist();assert r['runs']['prechange_schema1']['returncode']==0,r['runs']['prechange_schema1']
    sources=[REPO/p for p in ('src/runtime/mod_macropore_continuation_state.f90','src/adapter/mod_macropore_material_codec.f90',
        'src/process/macropore/mod_macropore_material_reference.f90','src/process/macropore/mod_macropore_history_reference.f90',
        'src/process/macropore/mod_macropore_pooled_contact_path.f90','tests/macro_complete01/science03_pooled_stock_native_probe.f90')]
    exe=build('schema3',new,sources);fixtures=[dest/'legacy1.bin']
    for variant in ('O0','O2'):
        for n in (16,32,64,128):
            label=f'raw/history-prefix-capture/{variant}-002/{n}/component.bin'
            data,record=archive_bytes('SCIENCE03_HISTORY_PREFIX_FUNCTIONAL_EVIDENCE.zip',label)
            path=dest/f'original-{variant}-{n}.bin';path.write_bytes(data);fixtures.append(path);r['input_records'].append(dict(archive='SCIENCE03_HISTORY_PREFIX_FUNCTIONAL_EVIDENCE.zip',label=label,record=record,local=str(path)))
    _,identities,endpoint,_,_=selected_inputs();p=dest/'original-geometry.bin';p.write_bytes(endpoint)
    manifest=dest/'inputs.txt';manifest.write_text(str(len(fixtures))+'\n'+'\n'.join(str(p) for p in fixtures)+'\n'+str(p)+'\n')
    r.update(input=str(manifest),input_sha256=sha(manifest),geometry_input_identity=identities)
    r['runs']['warm']=command([exe,'warm',manifest,dest],dest);persist();assert r['runs']['warm']['returncode']==0,r['runs']['warm']
    r['runs']['cold']=command([exe,'cold',dest/'schema3.bin',dest/'schema3-cold.bin'],dest);persist();assert r['runs']['cold']['returncode']==0,r['runs']['cold']
    assert (dest/'schema3.bin').read_bytes()==(dest/'schema3-cold.bin').read_bytes()
    r.update(schema3_sha256=sha(dest/'schema3.bin'),legacy1_sha256=sha(dest/'legacy1.bin'),all_original_schema2_component_words_exact=True,
        old_affine_reference_refuses_schema3=True,full198_host_rebuild_qualification=False,production_default_changed=False,model_period_invocations=0,full_macro_goal_achieved=False)
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,'FRESH_SCHEMA3_AND_PRECHANGE_SCHEMA1_ORIGINAL_SCHEMA2_WORD_PRESERVATION_PASS',r['runs']['warm']['seconds'],r['runs']['cold']['seconds'])

if __name__=='__main__':run(sys.argv[1])
