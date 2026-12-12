"""Actual thermal-step restoration, admitted-success preservation and physics."""
import argparse,hashlib,importlib.util,json,os,struct,subprocess,sys,time
from pathlib import Path
from build import ROOT,SOURCES,H,build
sys.path.insert(0,str(ROOT))
from app.soil_energy08.protocol import frames
spec=importlib.util.spec_from_file_location('energy14_independent_E08',ROOT/'reference/soil-energy08/oracle.py')
oracle=importlib.util.module_from_spec(spec);spec.loader.exec_module(oracle)
from decimal import Decimal as D

def qualify(output,opt,reuse=False,resume=False,energy12=False):
    start=time.monotonic()
    if reuse:
        identity=json.loads((output/'BUILD.json').read_text())
        assert all(H((ROOT/p).read_bytes())==pin for p,pin in identity['sources'].items())
        objects=[p for p in sorted((output/'provider/swap-obj').glob('*.o')) if str(p) not in identity['original_main_excluded']]
        for path,pin in identity['recovered_objects_modules_libraries'].items():assert H((output/'provider'/path).read_bytes())==pin
    else:identity,objects=build(output,opt,energy12)
    compiler=identity['commands'][0][0];assert H(Path(compiler).read_bytes())==identity['compiler_sha256']
    flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all']
    exe=output/('thermal-rollback.exe' if os.name=='nt' else 'thermal-rollback')
    driver=ROOT/'tests/nomacro_energy14/driver.f90'
    command=[compiler,*flags,'-I',str(output),'-I',str(output/'provider/swap-obj'),str(driver),
      '-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature',*[str(p) for p in objects],
      *[str(output/(Path(s).stem+'.o')) for s in SOURCES],str(output/'parent-adapter.o'),
      str(output/'provider/ttutil-obj/libttutil.a'),'-o',str(exe)]
    original_link=None
    if resume:
        original_link=json.loads((output/'LINK.json').read_text())
        assert H(exe.read_bytes())==original_link['executable_sha256']
        (output/('thermal-rollback-original-'+original_link['executable_sha256'][:12]+'.exe')).write_bytes(exe.read_bytes())
        (output/('LINK_ORIGINAL_'+original_link['executable_sha256'][:12]+'.json')).write_text(json.dumps(original_link,indent=2)+'\n')
        if not (output/'LINK_V1_ORIGINAL.json').exists():
            (output/'thermal-rollback-v1-original.exe').write_bytes(exe.read_bytes())
            (output/'LINK_V1_ORIGINAL.json').write_text(json.dumps(original_link,indent=2)+'\n')
        old_driver=subprocess.check_output(['git','cat-file','blob',original_link['actual_source']+':tests/nomacro_energy14/driver.f90'],cwd=ROOT)
        (output/('DRIVER_ORIGINAL_'+original_link['executable_sha256'][:12]+'.f90')).write_bytes(old_driver)
    r=subprocess.run(command,cwd=output,capture_output=True,timeout=45)
    (output/'link.stdout').write_bytes(r.stdout);(output/'link.stderr').write_bytes(r.stderr)
    assert r.returncode==0,r.stderr.decode(errors='replace')
    link=dict(actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),
      prior_BUILD_sha256=H((output/'BUILD.json').read_bytes()),driver_sha256=H(driver.read_bytes()),
      command=command,executable_sha256=H(exe.read_bytes()))
    (output/'LINK.json').write_text(json.dumps(link,indent=2)+'\n')
    config=output/'donors.txt';config.write_text('ENERGY08_LOCAL_DISPLACEMENT_V1\n0\n15 12 10 8 7 9\n15 8\n')
    env=dict(os.environ,SWAP5_ENERGY08='1',SWAP5_ENERGY08_CONFIG=str(config),OMP_NUM_THREADS='1',OMP_DYNAMIC='false')
    def execute(name,mode,top,bottom,label='none'):
        d=output/name
        if resume and d.exists():
            if label=='cold-post-solve' and not (d/'REFUSAL_PHYSICAL_AFTER.bin').exists():
                d=output/(name+'-v2')
            if d.exists():
                assert original_link is not None
                if label not in ('none','advective'):assert b'ACTUAL_B1_MUTATION_MANAGED_REFUSAL_PHYSICAL_AND_INPUT_BYTES_EXACT_VALID_RETRY_PASS' in (d/'stdout').read_bytes()
                else:assert (d/'DIRECT_CONTROL_STATE.bin').exists()
                return d
        d.mkdir(exist_ok=False)
        command=[str(exe),mode,str(top),str(bottom),label]
        selected_env=dict(env,SWAP5_ENERGY08='0' if mode in ('original','disabled') else '1')
        (d/'INVOCATION.json').write_text(json.dumps(dict(command=command,model='LABELLED_THREE_NODE_CONTROL_NOT_HISTORICAL_PERIOD',forcing_sha256=H(config.read_bytes()),energy08_enabled=selected_env['SWAP5_ENERGY08'],executable_sha256=H(exe.read_bytes())),indent=2)+'\n')
        r=subprocess.run(command,cwd=d,env=selected_env,capture_output=True,timeout=15)
        (d/'stdout').write_bytes(r.stdout);(d/'stderr').write_bytes(r.stderr)
        assert r.returncode==0,(name,r.stdout.decode(errors='replace'),r.stderr.decode(errors='replace'))
        return d
    preservation={};reference_worst=D(0)
    def physical(d,count):
        nonlocal reference_worst
        values=list(frames(d/'energy08-trace.txt'));assert len(values)==count
        all_cells=[]
        for t,dt,c,q in values:
            assert q['status']==0 and q['produced']
            observed=oracle.solve(c,q['temperature'])
            residual=max(abs(D(x)) for x in observed['cell_residual']+[observed['column_residual']])
            assert residual<=D('1e-9');reference_worst=max(reference_worst,residual)
            all_cells.append(observed)
        (d/'INDEPENDENT_REFERENCE.json').write_text(json.dumps(all_cells,indent=2)+'\n')
        if count==2:assert values[0]==values[1],'Retry must repeat exact direct-control packet/result'
    for top in (1,2,3,4):
        for bottom in (1,2):
            parent=execute(f'parent-{top}-{bottom}','parent',top,bottom)
            current=execute(f'checked-{top}-{bottom}','checked',top,bottom)
            files=['DIRECT_CONTROL_STATE.bin','CONTROL_VALUES.txt','energy08-trace.txt']
            if top==3:files.append('energy10-boundary.txt')
            if top==4:files.append('energy12-constraint.txt')
            if bottom==2:files.append('energy11-bottom.txt')
            for name in files:assert (parent/name).read_bytes()==(current/name).read_bytes(),(top,bottom,name)
            physical(current,1)
            preservation[f'{top}-{bottom}']={name:H((current/name).read_bytes()) for name in files}
    for top in (3,4):
        parent=execute(f'parent-{top}-2-advective','parent',top,2,'advective')
        current=execute(f'checked-{top}-2-advective','checked',top,2,'advective')
        files=['DIRECT_CONTROL_STATE.bin','CONTROL_VALUES.txt','energy08-trace.txt','energy11-bottom.txt',
          'energy10-boundary.txt' if top==3 else 'energy12-constraint.txt']
        for name in files:assert (parent/name).read_bytes()==(current/name).read_bytes(),(top,name)
        physical(current,1)
        preservation[f'{top}-2-advective']={name:H((current/name).read_bytes()) for name in files}
    disabled={}
    for top in (1,2,3,4):
        for bottom in (1,2):
            original=execute(f'original-{top}-{bottom}','original',top,bottom)
            current=execute(f'disabled-{top}-{bottom}','disabled',top,bottom)
            for name in ('DIRECT_CONTROL_STATE.bin','CONTROL_VALUES.txt'):
                assert (original/name).read_bytes()==(current/name).read_bytes(),(top,bottom,name)
            assert not (current/'energy08-trace.txt').exists()
            disabled[f'{top}-{bottom}']=H((current/'DIRECT_CONTROL_STATE.bin').read_bytes())
    refusals={}
    selected=[(3,2,name) for name in ('water-imbalance','cold-post-solve','frost-domain','snow-domain','immobile-domain')]
    selected.extend([(2,2,'water-imbalance'),(4,2,'water-imbalance')])
    for top,bottom,label in selected:
        name=f'refuse-{top}-{bottom}-{label}';d=execute(name,'checked',top,bottom,label)
        before=(d/'REFUSAL_PHYSICAL_BEFORE.bin').read_bytes();after=(d/'REFUSAL_PHYSICAL_AFTER.bin').read_bytes()
        assert before==after and before!=(d/'UNWRAPPED_ORIGINAL_MUTATED.bin').read_bytes()
        assert (d/'REFUSAL_INPUT_BEFORE.bin').read_bytes()==(d/'REFUSAL_INPUT_AFTER.bin').read_bytes()
        assert (d/'DIRECT_CONTROL_STATE.bin').read_bytes()==(d/'RETRY_STATE.bin').read_bytes()
        status,n0,n1=map(int,(d/'REFUSAL.txt').read_text().split());assert n0==n1
        old_positions=struct.unpack('=3i',before[-12:]);new_positions=struct.unpack('=3i',(d/'UNWRAPPED_ORIGINAL_MUTATED.bin').read_bytes()[-12:])
        assert old_positions==(0,0,0)
        assert new_positions[2]!=0
        if top in (3,4):assert new_positions[0]!=0
        if top in (2,4):assert new_positions[1]!=0
        assert b'ACTUAL_B1_MUTATION_MANAGED_REFUSAL_PHYSICAL_AND_INPUT_BYTES_EXACT_VALID_RETRY_PASS' in (d/'stdout').read_bytes()
        physical(d,2)
        refusals[name]=dict(status=status,physical_bytes_restored=len(before),input_bytes_unchanged=len((d/'REFUSAL_INPUT_BEFORE.bin').read_bytes()),original_positions=list(new_positions),restored_positions=list(old_positions),accepted_trace_bytes_unchanged_on_refusal=n0)
    result=dict(status='ACTUAL_ORIGINAL_THERMAL_MUTATION_MANAGED_REFUSAL_EXACT_RESTORE_RETRY_AND_PARENT_PRESERVATION_PASS',
      build=identity,link=link,successful_parent_boundaries=preservation,disabled_original_B1_boundaries=disabled,actual_refusals=refusals,
      original_B1_units_recompiled=0,repeated_thermal_or_historical_periods=0,
      max_independent_energy_residual_J_cm2=str(reference_worst),universal_internal_rollback_qualified=False,
      whole_SWAP_energy_qualified=False,whole_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,
      reused_unaffected_original_observations=original_link,
      original_failed_cold_fixture_role='Original warm bottom kept all temperatures positive and E08 correctly accepted; failed expected-refusal assertion retained. Revised control explicitly supplies bottom-20C within original range; no equation/tolerance changed.',
      excluded_tillage_bottom9_model_and_negative_selections=0,wall_seconds=time.monotonic()-start)
    (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('status','max_independent_energy_residual_J_cm2','wall_seconds')}));return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--reuse-build',action='store_true');p.add_argument('--resume-observations',action='store_true');p.add_argument('--provider-energy12',action='store_true');a=p.parse_args();qualify(a.output.resolve(),a.opt,a.reuse_build,a.resume_observations,a.provider_energy12)
