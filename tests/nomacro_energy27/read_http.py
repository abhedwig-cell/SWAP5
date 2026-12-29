"""Independent original native artifact full-inventory/source/object readback."""
import argparse,hashlib,importlib.util,io,json,pathlib,subprocess,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
COMPILERS={
 '863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6':'GNU Fortran (x86_64-posix-seh-rev1, Built by MinGW-Builds project) 15.2.0',
 '3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e':'GNU Fortran (Ubuntu 15.2.0-16ubuntu1) 15.2.0'}
def blob(ref,path):return subprocess.check_output(['git','cat-file','blob',ref+':'+path],cwd=ROOT)
def read(body,science):
    spec=importlib.util.spec_from_file_location('energy27_independent_run_reader',pathlib.Path(__file__).with_name('run.py'))
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    with zipfile.ZipFile(io.BytesIO(body)) as z:
        assert z.testzip() is None
        source=json.loads(z.read('SOURCE.json'));r=json.loads(z.read('qualification/RESULT.json'))
        assert source['actual_head']==r['actual_source']==science and source['baseline']==m.BASE
        assert source['status']=='PROSPECTIVE_COUPLING_ONLY_WHOLE_PREDECESSOR_LITERAL_SOURCE_PASS'
        assert r['status']=='LOCAL_COUPLED_INTERFACE_FULL_INVENTORY_AND_RETRY_PASS'
        assert r['compiler_sha256'] in COMPILERS and r['compiler_version']==COMPILERS[r['compiler_sha256']]
        assert r['optimization'] in ('O0','O2')
        for p,pin in r['sources'].items():
            raw=blob(science,p);assert pin in (H(raw),H(raw.replace(b'\n',b'\r\n'))),p
        for p in m.OLD:assert blob(science,p)==blob(m.BASE,p)
        for p in ['tests/nomacro_energy27/'+n for n in ('driver.f90','run.py')]:
            assert (ROOT/p).read_bytes().replace(b'\r\n',b'\n')==blob(science,p)
        for n,pin in r['objects'].items():assert H(z.read('qualification/'+n))==pin
        assert set(r['objects'])=={pathlib.Path(p).stem+'.o' for p in m.OLD+m.NEW}
        binary='driver.exe' if '863582' in r['compiler_sha256'] else 'driver'
        assert H(z.read('qualification/'+binary))==r['binary_sha256']
        assert z.read('qualification/run.stderr')==b''
        observations=m.read(z.read('qualification/run.stdout'));assert observations==r['observations']
        assert r['positive_component_cases']==5 and r['refusal_cases']==32
        assert r['full_input_semantic_byte_and_shape_checks']==r['exact_same_process_valid_retries']==37
        assert r['old_model_periods_repeated']==r['excluded_pair_actual_selections']==0
        assert not r['whole_SWAP_energy_qualified'] and not r['whole_snow_application_qualified'] and not r['canonical_admitted']
        for command,p in zip(r['commands'][:8],m.OLD+m.NEW):
            assert '-'+r['optimization'] in command and '-fcheck=all' in command and '-ffp-contract=off' in command
            assert command[-1].replace('\\','/').endswith('/'+p)
        return dict(status='INDEPENDENT_NATIVE_COUPLED_SOIL_SNOW_COMPLETE_INVENTORY_AND_RETRY_HTTP_PASS',
            actual_scientific_source=science,original_HTTP_sha256=H(body),original_HTTP_bytes=len(body),
            optimization=r['optimization'],compiler_sha256=r['compiler_sha256'],observations=observations,
            positive_component_cases=5,refusal_cases=32,full_input_and_exact_retry_controls=37,
            compiler_executions=0,model_executions=0,closed_qualified_model_periods_repeated=0,
            whole_SWAP_energy_qualified=False,whole_snow_application_qualified=False,
            historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--artifact',type=pathlib.Path,required=True);p.add_argument('--science',required=True)
    p.add_argument('--sha',required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args()
    b=a.artifact.read_bytes();assert H(b)==a.sha;r=read(b,a.science)
    a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='observations'}))
