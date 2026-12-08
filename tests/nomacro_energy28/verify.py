"""Current composed complete-day G0 Snow/soil energy source and science owner."""
import argparse,contextlib,copy,hashlib,io,json,pathlib,re,sys,tempfile,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy28.source import check,tree,git,BASE
from tests.nomacro_energy28.predecessor import verify as predecessor
from tests.nomacro_energy28.read_http import read_http
H=lambda b:hashlib.sha256(b).hexdigest()
SCI='771dc381e723cc31e624d9874d841bfbadefff68'
DATA='2424c5549db618f978b095538d37c5c85784a3c1'
RAW='integration/nomacro-energy28/RAW/ENERGY28_CURRENT_RAW_V1.zip.parts.json'
SHA='23b0c08e6087d200cd55a13f07db78d9af54d92bec788fd77023717de07ff111'
SEAL='0000000000000000000000000000000000000000'
META={'integration/nomacro-energy28/'+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
def blob(ref,path):return git('cat-file','blob',ref+':'+path)
def publication_dependencies_unchanged():check();return True
def normalize_report(report):
    r=copy.deepcopy(report);r['source_reuse'].pop('actual_current_source')
    return r
def verify(work_root):
    scope=check();assert SEAL!='0'*40;git('merge-base','--is-ancestor',SEAL,'HEAD')
    sealed,current=tree(SEAL),tree('HEAD');ex={p.encode() for p in META};assert set(sealed)-ex==set(current)-ex
    for name,row in current.items():
        p=name.decode()
        if p in META:continue
        if p=='tests/nomacro_energy28/verify.py':
            norm=lambda b:re.sub(br"(?m)^SEAL='[0-9a-f]{40}'$",b"SEAL='ACTUAL_ANCHOR'",b)
            assert norm(blob('HEAD',p))==norm(blob(SEAL,p))
        else:assert row==sealed[name],('Sealed source changed',p)
    prior=predecessor();index=json.loads(blob(DATA,RAW));pieces=[]
    assert index['bytes']==50628800 and index['sha256']==SHA
    for p in index['parts']:
        b=blob(DATA,p['path']);assert len(b)==p['bytes'] and H(b)==p['sha256'];pieces.append(b)
    body=b''.join(pieces);assert len(body)==index['bytes'] and H(body)==SHA
    raw=zipfile.ZipFile(io.BytesIO(body));assert raw.testzip() is None;manifest=json.loads(raw.read('MANIFEST.json'))
    assert manifest['scientific_source']==SCI and manifest['scientific_run']==48163233231
    for name,p in manifest['files'].items():b=raw.read(name);assert len(b)==p['bytes'] and H(b)==p['sha256']
    critical=['application.py','prepare.py','render.py','read_application.py','qualify.py','reuse.py','build.py','read_http.py']
    for name in critical:
        p='tests/nomacro_energy28/'+name
        assert raw.read('method/'+name).replace(b'\r\n',b'\n')==blob(SCI,p)==blob('HEAD',p),p
    p='app/soil_energy28/runtime.f90'
    assert raw.read('application/runtime.f90').replace(b'\r\n',b'\n')==blob(SCI,p)==blob('HEAD',p)
    api=json.loads(raw.read('API.json'));assert api['source']==SCI and api['run']==48163233231
    assert len(api['jobs'])==len(api['artifacts'])==4 and all(j['conclusion']=='success' for j in api['jobs'])
    reports=[];work_root=work_root.resolve();work_root.mkdir(exist_ok=True,parents=True)
    # Exact-derived read copies only. Required raw stays once in retained Git.
    with tempfile.TemporaryDirectory(prefix='energy28-read-',dir=work_root) as tmp:
        folder=pathlib.Path(tmp).resolve();assert folder.is_relative_to(work_root)
        for item in api['artifacts']:
            ident=str(item['id']);b=raw.read('native/'+ident+'.zip');assert len(b)==item['size_in_bytes'] and H(b)==item['digest'].split(':')[1]
            path=folder/(ident+'.zip');path.write_bytes(b)
            with contextlib.redirect_stdout(io.StringIO()):r=read_http(path,item['id'],H(b),SCI,folder/ident)
            assert r['source_reuse']['actual_current_source']==git('rev-parse','HEAD').decode().strip()
            original=json.loads(raw.read('read/'+ident+'/READ_HTTP_RESULT.json'))
            assert normalize_report(r)==normalize_report(original)
            reports.append(normalize_report(r))
    assert {(r['compiler_host'],r['optimization']) for r in reports}=={(h,o) for h in ('Windows','Ubuntu') for o in ('O0','O2')}
    maximum=max(float(r['maximum_full_period_J_cm2']) for r in reports);assert maximum<=1e-9
    return dict(status='CURRENT_COMPOSED_COMPLETE_DAY_G0_SNOW_SOIL_ENERGY_NATIVE_AND_REAL_REFUSAL_RETRY_SOURCE_PASS',
      actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),baseline=BASE,scope=scope,
      closed_E27=prior,original_scientific_source=SCI,original_scientific_run=48163233231,raw_data=DATA,raw_parts_index=RAW,raw_sha256=SHA,
      original_native_reports=reports,maximum_absolute_period_residual_J_cm2=maximum,fixed_energy_gate_J_cm2='1e-9',
      bounded_complete_day_positive_ice_bare_warm_G0_application_qualified=True,
      explicit_existing_TIME_EVENT_CLOSURE_01_selected=True,new_B1_heat_equation_numeric_correction_justified=False,
      full_result_end_macro_bin_hot_cold_and_clean_worker_retry_exact=True,owned_accepted_semantic_bytes_preserved_on_actual_late_refusal=True,
      whole_original_snow_application_qualified=False,nonzero_contact_application_qualified=False,phase_equilibrium_qualified=False,
      universal_original_private_water_crop_rollback_qualified=False,whole_SWAP_energy_qualified=False,
      historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,compiler_executions=0,model_executions=0,
      old_qualified_model_periods_repeated=0,excluded_pair_actual_selections=0)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();r=verify(a.output.resolve().parent)
    a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k not in ('closed_E27','original_native_reports')}))
