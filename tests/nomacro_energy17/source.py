"""Current source inverses and actual accepted parent custody, without owner replay."""
import argparse,difflib,hashlib,importlib.util,io,json,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];BASE='4881f3a5eb56626963c5e108d02fd968b4c7e4df';PREFIX='integration/nomacro-energy17/'
H=lambda b:hashlib.sha256(b).hexdigest()
CHANGED=['src/process/mod_pmdirect_swetr0_process.f90','src/process/mod_reference_et_demand_process.f90','docs/status-a/CURRENT_STATUS.md','docs/status-a/CURRENT_ARCHITECTURE.md','docs/status-a/TRACEABILITY.md']
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def prepare():
    files={}
    for path in CHANGED:
        old=git('cat-file','blob',BASE+':'+path);new=(ROOT/path).read_bytes().replace(b'\r\n',b'\n');a=old.decode().splitlines(keepends=True);b=new.decode().splitlines(keepends=True)
        edits=[]
        for tag,i,j,k,l in difflib.SequenceMatcher(a=a,b=b,autojunk=False).get_opcodes():
            if tag!='equal':edits.append(dict(old_start=i,old_end=j,new_start=k,new_end=l,old=''.join(a[i:j]),new=''.join(b[k:l])))
        files[path]=dict(original_sha256=H(old),target_sha256=H(new),edits=edits)
    (ROOT/PREFIX/'SOURCE_INVERSES_V1.json').write_text(json.dumps(dict(baseline=BASE,files=files),indent=2)+'\n',encoding='utf8')

def parent_custody():
    data='b15c2e3ee589b7137a8676d6edcdbbfd29bb0d5d';prefix='integration/nomacro-energy16/'
    pins=[('AUDIT/ENERGY16_METADATA_SCOPE_V1.zip','be6fb265dbec4c9314562fa4fb2a70620050d0a281856a4deb917e613d8087a3'),('AUDIT/ENERGY16_ADMISSION_RAW_V1.zip','6bfb9938e07389c47a6cd8f98c72724f77ef3a83808334a2a1ac2c08ed825ce1')]
    actors={'C':'4b018eee9cd12cb6a3fd7f437881b318b2855b9b','S':'ad7c8cbc086fd0bdca48763f66c9c0b28aca08ec','M':'38bc813f147943a162a2ab226ba72be306f4ac3e'}
    for path,sha in pins:
        body=git('cat-file','blob',data+':'+prefix+path);assert H(body)==sha
        with zipfile.ZipFile(io.BytesIO(body)) as z:
            assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
            for name,pin in mf['files'].items():
                b=z.read(name);assert H(b)==pin['sha256'] and len(b)==pin['bytes']
            if 'METADATA_SCOPE' in path:
                m=json.loads(z.read('audit/METADATA_M_SCOPE.json'));assert m['actual_head']==BASE and m['actual_final_code']==actors['M']
                assert m['status']=='ACTUAL_METADATA_FOUR_FILE_SCOPE_AND_REAL_GIT_CUSTODY_PASS' and len(m['files'])==4
            else:
                for actor,head in actors.items():
                    q=json.loads(z.read('audit/'+actor+'_SOURCE.json'));assert q['actual_head']==head and q['compiler_executions']==q['model_executions']==0
                    assert q['raw_sha256']=='414f71979cf316ffe84e4ba027a935f20210204239ac15fde6b76b9c1f31f63b' and len(q['reports'])==4
                for label,head in [('PR',actors['S']),('CANONICAL',actors['M'])]:
                    receipt=json.loads(z.read('audit/'+label+'_SOURCE_HTTP_CUSTODY.json'));assert receipt['actual_head']==head
                    raw=z.read('audit/'+str(receipt['artifact_id'])+'.zip');assert H(raw)==receipt['sha256']
                    with zipfile.ZipFile(io.BytesIO(raw)) as zz:
                        payload=zz.read(receipt['member']);assert H(payload)==receipt['member_sha256']
                        assert json.loads(payload)['actual_head']==head
    return dict(data=data,actual_parent_metadata=BASE,actual_parent_code=actors['M'],actual_original_source_HTTP_actors=actors,original_closed_owner_replays=0)

def check(output):
    assert not git('status','--porcelain=v1','--untracked-files=all')
    assert not git('for-each-ref','--format=%(refname)','refs/replace')
    q=json.loads(git('cat-file','blob','HEAD:'+PREFIX+'SOURCE_INVERSES_V1.json'));assert q['baseline']==BASE and set(q['files'])==set(CHANGED)
    for path,pin in q['files'].items():
        old=git('cat-file','blob',BASE+':'+path);new=git('cat-file','blob','HEAD:'+path)
        assert H(old)==pin['original_sha256'] and H(new)==pin['target_sha256'] and (ROOT/path).read_bytes().replace(b'\r\n',b'\n')==new
        restored=new.decode().splitlines(keepends=True)
        for edit in reversed(pin['edits']):
            i,j=edit['new_start'],edit['new_end'];assert ''.join(restored[i:j])==edit['new'];restored[i:j]=edit['old'].splitlines(keepends=True)
        assert ''.join(restored).encode()==old
        if path.startswith('docs/'):
            first,tail=old.decode().split('\n\n',1);assert new.decode().startswith(first+'\n\n') and new.decode().endswith(tail)
    spec=importlib.util.spec_from_file_location('pond17_current_PM_inverse',Path(__file__).with_name('meteo.py'));m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    for i,path in enumerate(CHANGED[:2]):assert m.inverse((ROOT/path).read_bytes(),i)==git('cat-file','blob',BASE+':'+path)
    allowed={'.github/workflows/nomacro-energy17.yml','src/process/mod_pond_surface_energy17.f90','src/process/mod_pond_heat_state17.f90','src/solver/mod_energy17_water_acceptance.f90'}
    for row in git('diff','--name-status','--no-renames',BASE,'HEAD').decode().splitlines():
        kind,name=row.split('\t')
        if kind=='M':assert name in CHANGED,name
        else:assert kind=='A' and (name in allowed or name.startswith(('app/soil_energy17/','tests/nomacro_energy17/',PREFIX))),name
    sys.path.insert(0,str(ROOT));from app.soil_energy17.render import adapter
    generated,identity=adapter();assert identity['complete_inverse']
    custody=parent_custody()
    result=dict(status='CURRENT_FINITE_POND_SOURCE_INVERSES_AND_ACCEPTED_PREDECESSOR_CUSTODY_PASS',actual_head=git('rev-parse','HEAD').decode().strip(),baseline=BASE,source_inverses=len(q['files']),actual_parent_custody=custody,thermal_adapter_inverse=True,generated_adapter_sha256=H(generated),original_B1_E08_E15_kernels_default_release_old_native_schemas_and_closed_owners_literal=True,numerical_policy_separate_from_physical_model=True,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0)
    output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(result['status']);return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--prepare',action='store_true');p.add_argument('--output',type=Path);a=p.parse_args()
    if a.prepare:prepare()
    else:assert a.output;check(a.output.resolve())
