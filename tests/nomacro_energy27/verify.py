"""Current composed original snow / warm soil interface source and science owner."""
import argparse,hashlib,io,json,re,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy27.source import check,tree,blob,git,BASE
from tests.nomacro_energy27.predecessor import verify as predecessor
from tests.nomacro_energy27.read_http import read
H=lambda b:hashlib.sha256(b).hexdigest()
SCI='d00302d77358a5455b49e32e70b1cabac5c85284'
DATA='020e09abdb0001b8551c6158767683e30bd06ce5'
RAW='integration/nomacro-energy27/RAW/ENERGY27_RAW_V1.zip'
SHA='43b255a9ece8243eecb7e46d0b26006411514cb04a46fb9b5252f5b45e9a4b2d'
SEAL='8edcffe359c7ee8661c238a87f47b9698299a42b'
METADATA={'integration/nomacro-energy27/'+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
def publication_dependencies_unchanged():check();return True
def verify():
    scope=check();assert SEAL!='0'*40;git('merge-base','--is-ancestor',SEAL,'HEAD')
    sealed,current=tree(SEAL),tree('HEAD');ex={p.encode() for p in METADATA};assert set(sealed)-ex==set(current)-ex
    for name,row in current.items():
        p=name.decode()
        if p in METADATA:continue
        if p=='tests/nomacro_energy27/verify.py':
            norm=lambda b:re.sub(br"(?m)^SEAL='[0-9a-f]{40}'$",b"SEAL='ACTUAL_ANCHOR'",b)
            assert norm(blob('HEAD',p))==norm(blob(SEAL,p))
        else:assert row==sealed[name],('Sealed source changed',p)
    prior=predecessor();body=blob(DATA,RAW);assert H(body)==SHA
    z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None;m=json.loads(z.read('MANIFEST.json'))
    assert m['scientific_source']==SCI and m['scientific_run']==48137931250
    for n,p in m['files'].items():b=z.read(n);assert len(b)==p['bytes'] and H(b)==p['sha256']
    # Original numerical drivers/parsers and the entire new production body remain literal.
    for p in ('run.py','driver.f90','read_http.py'):
        assert z.read('method/'+p).replace(b'\r\n',b'\n')==blob(SCI,'tests/nomacro_energy27/'+p)==blob('HEAD','tests/nomacro_energy27/'+p)
    assert z.read('component/mod_soil_snow_energy27.f90').replace(b'\r\n',b'\n')==blob(SCI,'src/process/mod_soil_snow_energy27.f90')==blob('HEAD','src/process/mod_soil_snow_energy27.f90')
    api=json.loads(z.read('audit/SCI_NATIVE_API.json'))
    assert len(api['jobs'])==len(api['artifacts'])==4 and all(j['conclusion']=='success' for j in api['jobs'])
    reports=[]
    for a in api['artifacts']:
        native=z.read('audit/native/'+str(a['id'])+'.zip');assert len(native)==a['size_in_bytes'] and H(native)==a['digest'].split(':')[1]
        r=read(native,SCI);assert r==json.loads(z.read('audit/native/read-'+str(a['id'])+'.json'));reports.append(r)
    maximum=max(abs(float(o['independent_whole_residual_J_cm2'])) for r in reports for o in r['observations'] if o['candidate_available'])
    assert maximum<=1e-9
    return dict(status='CURRENT_COMPOSED_COMPLETE_SOIL_SNOW_COMPONENT_ENERGY_AND_RETRY_SOURCE_PASS',
        actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),
        baseline=BASE,scope=scope,closed_E26=prior,original_scientific_source=SCI,original_scientific_run=48137931250,
        raw_data=DATA,raw_path=RAW,raw_sha256=SHA,independent_native_reports=reports,
        maximum_absolute_combined_residual_J_cm2=maximum,fixed_energy_gate_J_cm2='1e-9',
        bounded_original_isothermal_snow_warm_soil_component_qualified=True,
        old_closed_model_periods_repeated=0,compiler_executions=0,model_executions=0,
        original_B1_numerical_correction_justified=False,whole_snow_application_qualified=False,
        universal_private_water_crop_rollback_qualified=False,whole_SWAP_energy_qualified=False,
        phase_equilibrium_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,
        excluded_pair_actual_selections=0)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=verify()
    a.output.parent.mkdir(exist_ok=True,parents=True);a.output.write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps({k:v for k,v in r.items() if k not in ('closed_E26','independent_native_reports')}))
