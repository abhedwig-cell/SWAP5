"""Exact current snow-query inverse and genuine accepted predecessor custody."""
import argparse,hashlib,importlib.util,io,json,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];BASE='39ce2fde07fe21b2bc2a6110566eb9ab06d5b29d';DATA='78a2373978a2a0a7232ba965d77626a2aaf5aded';H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def blob(ref,path):return git('cat-file','blob',ref+':'+path)
def predecessor():
    prefix='integration/nomacro-energy17/';actors={'C':'9d9799a0daeabb3d8506d2871bc4de98cfff59c8','S':'9001db5fe71998a69c80d10a33108d5e88c47c26','M':'fa393e1b42699ae861aa3ca30719ede992eb3fef'}
    for path,sha in [('AUDIT/ENERGY17_ADMISSION_RAW_V1.zip','2c53a991c1b12249199ebf7c228479afe745b05ab330d17dd171313fa2179fd2'),('AUDIT/ENERGY17_METADATA_SCOPE_V1.zip','0ec435f96438fd2c163075fe108b88332e58d76098eac75e047babf05bb78dfa')]:
        raw=blob(DATA,prefix+path);assert H(raw)==sha
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
            for name,pin in mf['files'].items():
                b=z.read(name);assert H(b)==pin['sha256'] and len(b)==pin['bytes']
            if 'METADATA_SCOPE' in path:
                q=json.loads(z.read('audit/METADATA_M_SCOPE.json'));assert q['actual_head']==BASE and q['actual_final_code']==actors['M'] and len(q['files'])==4
                assert q['compiler_executions']==q['model_executions']==0
            else:
                for actor,head in actors.items():
                    q=json.loads(z.read('audit/'+actor+'_SOURCE.json'));assert q['actual_head']==head and q['compiler_executions']==q['model_executions']==0
                    assert q['raw_sha256']=='2a383bfb569aff3e0189d34b20a1430a10093404d07f1539c1030fc76bf8bd4b' and len(q['reports'])==6 and q['original_two_Ubuntu_failures_preserved']
                for label,head in [('PR',actors['S']),('CANONICAL',actors['M'])]:
                    r=json.loads(z.read('audit/'+label+'_SOURCE_HTTP_CUSTODY.json'));assert r['actual_head']==head
                    raw_HTTP=z.read('audit/'+str(r['artifact_id'])+'.zip');assert H(raw_HTTP)==r['sha256']
                    with zipfile.ZipFile(io.BytesIO(raw_HTTP)) as zz:
                        payload=zz.read(r['member']);assert H(payload)==r['member_sha256'] and json.loads(payload)['actual_head']==head
    resource=blob(DATA,prefix+'AUDIT/ENERGY17_FINAL_RESOURCE_RECEIPT_V1.json');assert H(resource)=='3df9c60ff0611d45a7548be91b47a2862ce28f8910897f9a4b93b73396f91e0c'
    q=json.loads(resource);assert q['actual_canonical']==BASE and q['task_remains_active']
    return dict(data=DATA,actual_code=actors['M'],actual_metadata=BASE,actual_C_S_M=actors,original_failed_and_unselected_roles_preserved=True,closed_owner_replays=0,old_qualified_model_periods_repeated=0)
def check(output):
    assert not git('status','--porcelain=v1','--untracked-files=all') and not git('for-each-ref','--format=%(refname)','refs/replace')
    spec=importlib.util.spec_from_file_location('snow18_source_render',Path(__file__).with_name('render_snow.py'));m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    expected,proof=m.generate();assert blob('HEAD',m.TARGET)==expected and (ROOT/m.TARGET).read_bytes().replace(b'\r\n',b'\n')==expected
    stored=json.loads(blob('HEAD','integration/nomacro-energy18/SNOW_SOURCE_INVERSE_V1.json'));assert stored==proof and proof['complete_inverse']
    allowed={'.github/workflows/nomacro-energy18.yml','src/process/mod_snow_phase_energy18.f90'}
    for row in git('diff','--name-status','--no-renames',BASE,'HEAD').decode().splitlines():
        kind,name=row.split('\t')
        if kind=='M':assert name==m.TARGET,name
        else:assert kind=='A' and (name in allowed or name.startswith(('tests/nomacro_energy18/','integration/nomacro-energy18/'))),name
    assert blob('HEAD','src/process/mod_phase_energy13.f90')==blob(BASE,'src/process/mod_phase_energy13.f90')
    sys.path.insert(0,str(ROOT));from app.soil_energy17.original_project import SOURCE_PATHS
    for path in SOURCE_PATHS:assert blob('HEAD',path)==blob(BASE,path),path
    result=dict(status='CURRENT_ACTUAL_SNOW_PHASE_CALORIC_SOURCE_ABI_AND_PARENT_CUSTODY_PASS',actual_head=git('rev-parse','HEAD').decode().strip(),baseline=BASE,snow_source_inverse=proof['target_sha256'],old_entry_ABI_and_type_layouts_literal=True,one_original_numerical_body=True,actual_parent_custody=predecessor(),E13_and_actual_E17_thermal_sources_literal=True,compiler_executions=0,model_executions=0,whole_snow_application_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0)
    output.parent.mkdir(exist_ok=True,parents=True);output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(result['status']);return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();check(a.output.resolve())
