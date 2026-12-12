"""Independent original HTTP artifact reader; no native execution or compilation."""
import hashlib,io,json,subprocess,zipfile
from pathlib import Path
from run import BASE,SOURCES,cases,oracle
ROOT=Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()
def blob(ref,path):return subprocess.check_output(['git','cat-file','blob',ref+':'+path],cwd=ROOT)
def read(body,science):
    with zipfile.ZipFile(io.BytesIO(body)) as z:
        assert z.testzip() is None
        source=json.loads(z.read('SOURCE.json'));assert source['actual_head']==science and source['baseline']==BASE
        assert source['status']=='ACTUAL_AFFINE_OPT_IN_SOURCE_INVERSE_AND_ALL_OTHER_PREDECESSOR_SOURCE_PASS'
        q=json.loads(z.read('qualification/RESULT.json'))
        assert q['status']=='PASS_LOCAL_COUPLED_BARE_SOIL_CONTROL_NOT_GLOBAL_QUALIFICATION'
        assert q['actual_source']==science and q['working_tree_status']==''
        assert q['production_and_parent_optimization']==q['optimization'] and q['observation_driver_optimization']=='O0'
        assert q['legacy_compiles']==q['historical_model_periods']==q['excluded_pair_actual_selections']==0
        assert q['compiled_production_units']==4 and not q['full_swap_energy_complete']
        assert q['compiler_sha256'] in {
          '529504042a6630c71ba022c55258f6ee99af068800eb5bfb69979b247e43a5b4',
          '3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e'}
        for path in SOURCES:
            b=blob(science,path)
            assert q['source_sha256'][path] in {H(b),H(b.replace(b'\n',b'\r\n'))},path
        parent=blob(BASE,'src/process/mod_soil_energy08.f90')
        assert q['parent_sha256']==H(parent)
        assert z.read('qualification/parent.f90').replace(b'module mod_energy15_parent',b'module mod_soil_energy08',1).replace(b'\r\n',b'\n')==parent
        pos,neg=cases();scenarios=list(pos.items())+[(n,c) for n,(c,s) in neg.items()]+[('retry-'+n,c) for n,c in pos.items()]
        packet=json.loads(z.read('qualification/CASES.json'))
        # NaN negative is explicitly retained and compared through its role.
        assert [x[0] for x in packet['scenarios']]==[x[0] for x in scenarios]
        lines=z.read('qualification/run.stdout').decode().splitlines();at=0;direct={};observations={}
        for index,(name,c) in enumerate(scenarios):
            row=lines[at].split();at+=1;assert row[:2]==['CASE',str(index)]
            expected=neg[name][1] if name in neg else 0;assert int(row[2])==expected
            assert (row[3]=='T')==(expected==0)
            if expected==0:
                ts,skin,combined=map(float,lines[at].split());at+=1;t=list(map(float,lines[at].split()));at+=1
                observations[name]=oracle(c,t,ts)
                assert abs(skin)<=1e-9 and abs(combined)<=1e-9
                assert q['observations'][name]['surface_temperature_c']==ts and q['observations'][name]['temperature_c']==t
                if name.startswith('retry-'):assert lines[at-2:at]==direct[name.removeprefix('retry-')]
                else:direct[name]=lines[at-2:at]
            row=lines[at].split();at+=1;assert row[0]=='PRESERVE' and row[1]==row[2] and row[3]==row[4]
            if row[3]=='T':assert lines[at:at+8]==lines[at+8:at+16];at+=16
            assert q['observations'][name]['input_bytes_unchanged'] and q['observations'][name]['absent_option_exact_parent']
        assert at==len(lines)
        for field in ('positive_controls','negative_controls','same_process_retries'):
            assert q[field]=={'positive_controls':10,'negative_controls':11,'same_process_retries':10}[field]
        assert not z.read('qualification/run.stderr')
        return dict(status='ORIGINAL_HTTP_BINARY_SOURCE_SCOPE_INDEPENDENT_FULL_MATRIX_AND_ENERGY_PASS',
          original_source=science,original_HTTP_sha256=H(body),original_HTTP_bytes=len(body),members=len(z.namelist()),
          optimization=q['optimization'],compiler_sha256=q['compiler_sha256'],compiler_version=q['compiler_version'],
          observations=observations,positive_controls=10,negative_controls=11,same_process_exact_retries=10,
          model_executions=0,compiler_executions=0,whole_SWAP_energy_qualified=False,whole_scientific_equivalence='NOT_QUALIFIED')
