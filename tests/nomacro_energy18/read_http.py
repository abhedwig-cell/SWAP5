"""Independent original native artifact source, phase, caloric and ABI readback."""
import argparse,hashlib,importlib.util,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
COMPILERS={
 '863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6':'GNU Fortran (x86_64-posix-seh-rev1, Built by MinGW-Builds project) 15.2.0',
 '3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e':'GNU Fortran (Ubuntu 15.2.0-16ubuntu1) 15.2.0'}
def load(name):
    s=importlib.util.spec_from_file_location('read_snow18_'+name,Path(__file__).with_name(name+'.py'));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def blob(ref,path):return subprocess.check_output(['git','cat-file','blob',ref+':'+path],cwd=ROOT)
def read(body,science):
    with zipfile.ZipFile(io.BytesIO(body)) as z:
        assert z.testzip() is None
        source=json.loads(z.read('SOURCE.json'));assert source['actual_head']==science and source['baseline']=='39ce2fde07fe21b2bc2a6110566eb9ab06d5b29d'
        assert source['status']=='CURRENT_ACTUAL_SNOW_PHASE_CALORIC_SOURCE_ABI_AND_PARENT_CUSTODY_PASS'
        parent=source['actual_parent_custody'];assert parent['actual_metadata']==source['baseline'] and parent['actual_code']=='fa393e1b42699ae861aa3ca30719ede992eb3fef' and parent['closed_owner_replays']==0
        whole=json.loads(z.read('qualification/RESULT.json'));feedback=json.loads(z.read('qualification/feedback/RESULT.json'));reference=json.loads(z.read('qualification/reference/RESULT.json'))
        assert whole['actual_source']==feedback['actual_source']==reference['actual_production_source']==reference['actual_reader_source']==science
        assert whole['optimization']==feedback['optimization']==reference['optimization']
        assert feedback['compiler_sha256']==reference['compiler_sha256'] and feedback['compiler_sha256'] in COMPILERS
        assert feedback['compiler_version']==COMPILERS[feedback['compiler_sha256']]
        for path,pin in feedback['sources'].items():
            raw=blob(science,path);assert pin in (H(raw),H(raw.replace(b'\n',b'\r\n'))),path
        for path in ('run.py','reference_abi.py','driver.f90','render_snow.py'):
            assert (ROOT/'tests/nomacro_energy18'/path).read_bytes().replace(b'\r\n',b'\n')==blob(science,'tests/nomacro_energy18/'+path)
        observations=load('run').observe(z.read('qualification/feedback/run.stdout'));assert len(observations)==18 and sum(q['admissible'] for q in observations)==7
        assert all(not q.get('whole_SWAP_energy_qualified',False) and not q.get('canonical_admitted',False) for q in (whole,feedback,reference))
        m=load('reference_abi');prefix='qualification/reference/'
        assert z.read(prefix+'baseline/mod_snow_process.f90')==blob(m.BASE,'src/process/mod_snow_process.f90')
        assert z.read(prefix+'baseline/driver.f90').decode().replace('\r\n','\n')==m.driver(False)
        assert z.read(prefix+'query_driver.f90').decode().replace('\r\n','\n')==m.driver(True)
        original,identity=m.original_probe();assert z.read(prefix+'original_snow_probe.f90').decode().replace('\r\n','\n')==original
        assert json.loads(z.read(prefix+'ORIGINAL_SOURCE_INVERSE.json'))==identity
        abi=z.read(prefix+'baseline/ABI_RESULTS.bin');assert abi==z.read(prefix+'replacement/ABI_RESULTS.bin')==z.read(prefix+'query/ABI_RESULTS.bin')
        assert H(abi)==reference['result_sha256'] and H(z.read(prefix+'baseline/driver.o'))==reference['old_caller_object_sha256']
        assert reference['actual_original_comparisons']==9 and reference['unchanged_old_caller_cases']==10 and reference['modern_production_recompiles']==0
        for label in ('baseline','replacement','query'):
            assert b'ACTUAL_ORIGINAL_AND_PUBLIC_SNOW_OUTPUTS_PASS' in z.read(prefix+label+'/'+('baseline-run' if label=='baseline' else label+'-run')+'.stdout')
        rows=[r.split() for r in z.read(prefix+'query/query-run.stdout').decode().splitlines() if r.startswith('ACTUAL_ORIGINAL_PHASE')];assert len(rows)==9
        assert [int(r[1]) for r in rows]==[1,4,5,6,7,8,9,10,11]
        # Source/body equality plus the executed native comparisons prove that
        # these are captured original operations, not a phase formula copied by
        # the Python reader or a melt/export interchange hidden in a PASS flag.
        return dict(status='INDEPENDENT_ORIGINAL_SNOW_PHASE_CALORIC_AND_OLD_ABI_HTTP_PASS',actual_scientific_source=science,optimization=whole['optimization'],compiler_sha256=feedback['compiler_sha256'],original_HTTP_sha256=H(body),original_HTTP_bytes=len(body),positive_controls=7,refusal_or_unbalanced_controls=11,input_and_full_result_retry_controls=18,actual_original_comparisons=9,unchanged_old_caller_cases=10,complete_legacy_result_bytes_exact=True,original_phase_probe_source_inverse=True,observations=observations,original_phase_operations=rows,compiler_executions=0,model_executions=0,whole_snow_application_qualified=False,phase_equilibrium_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--artifact',type=Path,required=True);p.add_argument('--science',required=True);p.add_argument('--sha',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();b=a.artifact.read_bytes();assert H(b)==a.sha
    result=read(b,a.science);a.output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps({k:v for k,v in result.items() if k not in ('observations','original_phase_operations')}))
