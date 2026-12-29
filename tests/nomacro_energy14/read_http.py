"""Independent original thermal rollback HTTP reader; no compiler/model calls."""
import argparse,hashlib,importlib.util,io,json,struct,subprocess,sys,zipfile
from decimal import Decimal as D
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from app.soil_energy08.protocol import read_request,read_result
spec=importlib.util.spec_from_file_location('energy14_raw_physical_observer',ROOT/'reference/soil-energy08/oracle.py')
oracle=importlib.util.module_from_spec(spec);spec.loader.exec_module(oracle)
H=lambda b:hashlib.sha256(b).hexdigest()
BASE='fba8b98a8e087e61bacd9a4a8609f323e37b7367'
OLD_DATA='f8fbe82c8df0cee9f5de513f69e6e169a108428a'
OLD_RAW='integration/nomacro-energy12/RAW/ENERGY12_RAW_V1.zip'
OLD_SHA='d79b88efdbed3910a9bd204058560704381d965b5a2fbebe4af52c943912b963'
def blob(ref,path):return subprocess.check_output(['git','cat-file','blob',ref+':'+path],cwd=ROOT)
def framed(body):
    lines=iter(body.decode().splitlines());values=[]
    for line in lines:
        h=line.split();assert len(h)==3 and h[0]=='ENERGY08_STEP'
        c=read_request(lines);q=read_result(lines,len(c['dz']));values.append((float(h[1]),float(h[2]),c,q))
    return values
def read(body,science,old_raw):
    z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
    b=lambda name:z.read('qualification/'+name)
    obj=lambda name:json.loads(b(name))
    report=obj('RESULT.json');build=obj('BUILD.json');link=obj('LINK.json')
    assert build['actual_source']==link['actual_source']==science
    assert report['status']=='ACTUAL_ORIGINAL_THERMAL_MUTATION_MANAGED_REFUSAL_EXACT_RESTORE_RETRY_AND_PARENT_PRESERVATION_PASS'
    assert build['recompiled_legacy_units']==report['original_B1_units_recompiled']==0
    assert build['repeated_thermal_or_historical_periods']==report['repeated_thermal_or_historical_periods']==0
    assert len(report['successful_parent_boundaries'])==10 and len(report['disabled_original_B1_boundaries'])==8 and len(report['actual_refusals'])==7
    source=json.loads(z.read('SOURCE.json'));assert source['actual_source']==science and source['baseline']==BASE
    for path,pin in build['sources'].items():
        current=blob(science,path);assert pin in (H(current),H(current.replace(b'\n',b'\r\n')))
        assert (ROOT/path).read_bytes().replace(b'\r\n',b'\n')==current
    driver=blob(science,'tests/nomacro_energy14/driver.f90')
    assert link['driver_sha256'] in (H(driver),H(driver.replace(b'\n',b'\r\n')))
    exe='thermal-rollback.exe' if 'qualification/thermal-rollback.exe' in z.namelist() else 'thermal-rollback'
    assert H(b(exe))==link['executable_sha256']
    parent=blob(BASE,'app/soil_energy08/original_temperature.f90')
    assert H(parent)==build['parent_adapter_original_sha256']
    marker=b"bind(C,name='__wrap___mod_soiltemperature_MOD_soiltemperature')";assert parent.count(marker)==1
    adapted=parent.replace(marker,b"bind(C,name='energy14_parent_entry')",1)
    assert b('parent-adapter.f90')==adapted and H(adapted)==build['parent_adapter_binding_rename_sha256']
    assert H(old_raw)==OLD_SHA and build['recovered_data']==OLD_DATA and build['recovered_RAW_sha256']==OLD_SHA
    oldzip=zipfile.ZipFile(io.BytesIO(old_raw));http=build['recovered_original_HTTP']
    oldbody=oldzip.read('audit/'+http['id']+'.zip');assert H(oldbody)==http['sha256']
    original=zipfile.ZipFile(io.BytesIO(oldbody));assert original.testzip() is None
    old_parent=json.loads(original.read('qualification/parent/BUILD.json'))
    assert old_parent['identity']['compiler_sha256']==build['compiler_sha256']
    assert old_parent['identity']['donor_flags'][0]=='-'+build['optimization']
    for path,pin in build['recovered_objects_modules_libraries'].items():
        actual=b('provider/'+path);assert H(actual)==pin and actual==original.read('qualification/provider/build/'+path)
    assert H(b('provider/swap-obj/temperature.o'))==build['original_temperature_object_sha256']
    assert b('ORIGINAL_TEMPERATURE_COMPILED_SOURCE.f90')==original.read('qualification/provider/build/swap-selected/temperature.f90')
    worst=D(0);physical_frames=0
    def observe(prefix,count):
        nonlocal worst,physical_frames
        values=framed(b(prefix+'/energy08-trace.txt'));assert len(values)==count
        for t,dt,c,q in values:
            assert len(c['dz'])==3 and q['status']==0 and q['produced']
            observed=oracle.solve(c,q['temperature'])
            limit=max(abs(D(x)) for x in observed['cell_residual']+[observed['column_residual']]);assert limit<=D('1e-9')
            worst=max(worst,limit);physical_frames+=1
        if count==2:assert values[0]==values[1]
    contexts=[(top,bottom,'') for top in (1,2,3,4) for bottom in (1,2)]
    contexts.extend([(3,2,'-advective'),(4,2,'-advective')])
    for top,bottom,suffix in contexts:
        old=f'parent-{top}-{bottom}{suffix}';current=f'checked-{top}-{bottom}{suffix}'
        names=['DIRECT_CONTROL_STATE.bin','CONTROL_VALUES.txt','energy08-trace.txt']
        if top==3:names.append('energy10-boundary.txt')
        if top==4:names.append('energy12-constraint.txt')
        if bottom==2:names.append('energy11-bottom.txt')
        for name in names:assert b(old+'/'+name)==b(current+'/'+name),(current,name)
        assert not b(current+'/stderr') and not b(old+'/stderr')
        observe(current,1)
        if suffix:
            _,_,c,q=framed(b(current+'/energy08-trace.txt'))[0]
            assert c['water0']!=c['water1'] and any(c['water_in']) and any(c['water_out']) and any(c['gas_out'])
    for top in (1,2,3,4):
        for bottom in (1,2):
            old=f'original-{top}-{bottom}';current=f'disabled-{top}-{bottom}'
            for name in ('DIRECT_CONTROL_STATE.bin','CONTROL_VALUES.txt'):assert b(old+'/'+name)==b(current+'/'+name)
            assert 'qualification/'+current+'/energy08-trace.txt' not in z.namelist()
            assert not b(current+'/stderr') and not b(old+'/stderr')
    cases=[(3,2,label) for label in ('water-imbalance','cold-post-solve','frost-domain','snow-domain','immobile-domain')]
    cases.extend([(2,2,'water-imbalance'),(4,2,'water-imbalance')])
    proofs={}
    for top,bottom,label in cases:
        prefix=f'refuse-{top}-{bottom}-{label}'
        before=b(prefix+'/REFUSAL_PHYSICAL_BEFORE.bin');after=b(prefix+'/REFUSAL_PHYSICAL_AFTER.bin')
        changed=b(prefix+'/UNWRAPPED_ORIGINAL_MUTATED.bin')
        assert before==after and before!=changed and (len(before)-28)%24==0
        assert b(prefix+'/REFUSAL_INPUT_BEFORE.bin')==b(prefix+'/REFUSAL_INPUT_AFTER.bin')
        assert b(prefix+'/DIRECT_CONTROL_STATE.bin')==b(prefix+'/RETRY_STATE.bin')
        status,n0,n1=map(int,b(prefix+'/REFUSAL.txt').split());expected=2 if label=='water-imbalance' else 6 if label=='cold-post-solve' else 101
        assert status==expected and n0==n1
        positions=struct.unpack('=3i',changed[-12:]);assert struct.unpack('=3i',before[-12:])==(0,0,0)
        assert positions[2]!=0
        if top in (3,4):assert positions[0]!=0
        if top in (2,4):assert positions[1]!=0
        assert b'ACTUAL_B1_MUTATION_MANAGED_REFUSAL_PHYSICAL_AND_INPUT_BYTES_EXACT_VALID_RETRY_PASS' in b(prefix+'/stdout')
        assert not b(prefix+'/stderr')
        if label=='cold-post-solve':
            assert min(struct.unpack('=3d',changed[:24]))<0
            assert min(struct.unpack('=3d',before[:24]))>0
        observe(prefix,2)
        proofs[prefix]=dict(status=status,physical_bytes_exact=len(before),input_bytes_exact=len(b(prefix+'/REFUSAL_INPUT_BEFORE.bin')),original_changed_lookup_positions=list(positions),same_process_retry_exact=True,accepted_trace_size_unchanged_on_refusal=n0)
    assert physical_frames==24
    return dict(status='ORIGINAL_HTTP_REAL_B1_MUTATION_THERMAL_ROLLBACK_RETRY_PARENT_AND_PHYSICS_PASS',
      scientific_source=science,original_HTTP_sha256=H(body),compiler_sha256=build['compiler_sha256'],optimization=build['optimization'],
      accepted_parent_contexts=10,disabled_exact_original_contexts=8,actual_managed_refusals=proofs,independent_energy_frames=physical_frames,
      max_independent_energy_residual_J_cm2=str(worst),all_actual_original_provider_bytes_reused=True,original_B1_units_recompiled=0,
      repeated_thermal_or_historical_periods=0,universal_private_inner_rollback_qualified=False,whole_SWAP_energy_qualified=False,
      whole_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_tillage_bottom9_model_and_negative_selections=0)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--artifact',type=Path,required=True);p.add_argument('--science',required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--old-raw',type=Path)
    a=p.parse_args();raw=a.old_raw.read_bytes() if a.old_raw else blob(OLD_DATA,OLD_RAW)
    q=read(a.artifact.read_bytes(),a.science,raw);a.output.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q))
