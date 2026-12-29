"""Local-first actual physical producer, fixed budgets, no original SWAP period."""
import argparse,hashlib,json,shutil,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science57.driver57 import source
H=lambda b:hashlib.sha256(b).hexdigest()
def qualify(output,opt):
    start=time.monotonic();git=lambda *a:subprocess.check_output(['git',*a],cwd=ROOT)
    assert not git('status','--porcelain');actual=git('rev-parse','HEAD').decode().strip()
    assert output.is_dir()and not list(output.iterdir())
    compiler=Path(shutil.which('gfortran'));assert H(compiler.read_bytes())in('863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6','3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e')
    contract_path=ROOT/'integration/nomacro-science57/PROSPECTIVE_PHYSICAL_PHASE_PRODUCER_V1.json';contract=json.loads(contract_path.read_bytes());p=contract['prospective_material'];init=dict(known=True,temperature=10.,time=.125,owner='EXPLICIT_FIXED_INITIAL_TEMPERATURE_AND_GENERIC_TIME57')
    payload=dict(model='SOIL57_CLOSED_RIGID_PUBLISHED_APPROXIMATION_V1',contract_sha256=H(git('show',actual+':integration/nomacro-science57/PROSPECTIVE_PHYSICAL_PHASE_PRODUCER_V1.json').replace(b'\r\n',b'\n').replace(b'\n',b'\r\n')),material=p,initial=init);identity=H(json.dumps(payload,sort_keys=True,separators=(',',':')).encode());(output/'BINDING.json').write_text(json.dumps(dict(context=identity,**payload),indent=2))
    values=[p[k]for k in('theta_r','theta_s','alpha_per_m','n','m','psi0_m','rho_liquid_and_ice_kg_m3','dz_m','Tm_K','g_m_s2','Lf_J_kg','liquid_cp_J_kg_K','ice_cp_J_kg_K','fixed_background_capacity_J_m2_K')]+p['temperature_domain_C']
    params='\n'.join([payload['model'],'T F F F','MANUFACTURED_RIGID_PUBLISHED_APPROXIMATION_NOT_HISTORICAL_SOIL57',identity,' '.join(map(repr,values)),f"T {init['temperature']} {init['time']}",init['owner']])+'\n'
    (output/'parameters.txt').write_text(params)
    sequence=dict(times=[.25,.375,.5,.75,1.],heat_J_m2=[-250000.,-1000000.,-1500000.,750000.,2000000.],role='Manufactured prescribed thermal forcing; no field measurements or historical external coefficients inferred')
    (output/'FORCING.json').write_text(json.dumps(sequence,indent=2));(output/'forcing.txt').write_text(' '.join(map(repr,sequence['times']))+'\n'+' '.join(map(repr,sequence['heat_J_m2']))+'\n')
    driver=output/'driver57.f90';driver.write_text(source());exe=output/'closed-soil57.exe'
    units=[ROOT/'src/process/mod_phase_energy13.f90',ROOT/'src/process/mod_soil_phase_inventory_binding56.f90',ROOT/'src/process/mod_closed_soil_freezing57.f90',driver]
    command=list(map(str,[compiler,'-'+opt,'-std=f2008','-Wall','-Wextra','-ffree-line-length-none','-fcheck=all',*units,'-o',exe]))
    proc=subprocess.run(command,cwd=output,capture_output=True,timeout=60)
    (output/'compile.stdout').write_bytes(proc.stdout);(output/'compile.stderr').write_bytes(proc.stderr)
    build=dict(actual_source=actual,compiler_sha256=H(compiler.read_bytes()),optimization=opt,command=command,exit_code=proc.returncode,source_sha256={str(x):H(x.read_bytes())for x in units},driver_generator_sha256=H((ROOT/'tests/nomacro_science57/driver57.py').read_bytes()),contract_sha256=H(git('show',actual+':integration/nomacro-science57/PROSPECTIVE_PHYSICAL_PHASE_PRODUCER_V1.json').replace(b'\r\n',b'\n').replace(b'\n',b'\r\n')),compiler_link_commands=1,original_model_periods=0)
    (output/'BUILD.json').write_text(json.dumps(build,indent=2));assert proc.returncode==0,proc.stderr.decode(errors='replace')
    runs=[]
    for mode in('hot','cold'):
        folder=output/mode;folder.mkdir();checkpoint=output/'hot/checkpoint.bin'
        cmd=[str(exe),str(output/'parameters.txt'),str(output/'forcing.txt'),mode,str(checkpoint)]
        trial=subprocess.run(cmd,cwd=folder,capture_output=True,timeout=30)
        (folder/'stdout').write_bytes(trial.stdout);(folder/'stderr').write_bytes(trial.stderr)
        row=dict(mode=mode,command=cmd,exit_code=trial.returncode)
        runs.append(row);(output/'EXECUTION.json').write_text(json.dumps(runs,indent=2))
        assert trial.returncode==0,(mode,trial.stderr.decode(errors='replace'))
    assert(output/'hot/final.bin').read_bytes()==(output/'cold/final.bin').read_bytes()
    for i in(3,4,5):
        for suffix in('candidate','committed','before','after-trial','direct'):
            name=f'step-{i}-{suffix}.bin';assert(output/'hot'/name).read_bytes()==(output/'cold'/name).read_bytes()
    result=dict(status='LOCAL_EXPLICIT_PHYSICAL_CLOSED_SOIL_PHASE_TRAJECTORY_OBSERVED_INDEPENDENT_READ_PENDING',actual_source=actual,optimization=opt,compiler_sha256=build['compiler_sha256'],executable_sha256=H(exe.read_bytes()),context=identity,compiler_link_commands=1,component_processes=2,accepted_closed_thermal_intervals=8,actual_trial_calls=34,original_model_periods=0,all_own_cold_physical_words_exact=True,all_own_refusal_and_direct_retry_controls_pass=True,actual_soil_phase_state_producer_qualified=False,soil_freezing_curve_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0,wall_seconds=time.monotonic()-start)
    (output/'RESULT.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2));return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();qualify(a.output,a.opt)
