"""Preserve the continuous-rate prescribed-path diagnostic and next contract."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from audit_science03_active_reference_path_defect import OUT
from run_science03 import RECORD,sha


def run():
    rows=[];routes=[]
    for n in (2,64):
        for suffix in ('','-t16'):
            a,b=[json.loads((OUT/(opt+'-'+str(n)+suffix+'-result.json')).read_text()) for opt in ('O0','O2')]
            assert a['rows']==b['rows']
            for opt in ('O0','O2'):
                route=json.loads((OUT/(opt+'-'+str(n)+suffix+'-route.json')).read_text())
                assert route['returncode']==0 and route['seconds']<20
                routes.append(route)
            rows.append(dict(n=n,work=a['queries'],rows=a['rows']))
    fine8,fine16=[r for r in rows if r['n']==64]
    fine=fine16['rows'][1]
    time_change=max(abs(fine16['rows'][i][key]-fine8['rows'][i][key]) for i in (0,1) for key in ('matrix_defect','macro_defect','external_defect'))
    wall_change=max(abs(fine16['rows'][0][key]-fine16['rows'][1][key]) for key in ('matrix_defect','macro_defect','external_defect'))
    assert max(r['work'] for r in rows)<=20000
    assert time_change<2e-10 and wall_change<3e-10
    q=dict(status='SELECTED_PRESCRIBED_PATH_CONTINUOUS_RATE_DEFECT_REPRODUCED_NOT_TRAJECTORY_REFERENCE',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        o0_o2_exact=True,cases=8,max_work=max(r['work'] for r in rows),work_cap=20000,
        max_route_seconds=max(r['seconds'] for r in routes),route_cap=20,
        paths='The two retained first-step theta/water paths from the exact own.5prefix:dt.25 anddt.0078125. Both have static capacity and growing support; no field periods or128step route.',
        independent_theory='For every existing wet strip integrate its fixed S0*Gamma/(2sqrt(age)) exactly in time:Gamma*S0*(sqrt(t-b)-sqrt(t0-b)); for newly born strips Gamma*S0*sqrt(t-b). Sum over material and divide by native F. Future Tbirth is the common T evaluated at that material birth, not linear endpoint interpolation.',
        instantaneous_operator='At each prescribed theta(t), obtain actual native head and K; evaluate old/new pointwise max(Phi,Darcy) with actual birth ages, common T(t) and Tbirth. Newborn wall quadrature uses sqrt(age) substitution. Integrate both lateral and external boundary rates in time.',
        fine_path=dict(matrix_defect=fine['matrix_defect'],macro_defect=fine['macro_defect'],external_defect=fine['external_defect'],
            observed_time8_to16_change=time_change,observed_wall8_to16_change=wall_change),
        interpretation='The declared linear within-step physical path does not satisfy the continuous rate equations even when endpoint stock residuals are near1e-15. Defects around1e-6 at the finer first step are numerically resolved by the tested wall/time controls. The much larger coarse-path defect demonstrates path/time approximation error; it is not lost water in an accepted ledger.',
        limitations=['Prescribed-path defect evaluation does not solve the continuous-time initial-value problem.',
            'Quadrature comparisons are observed stability checks, not rigorous interval error bounds.',
            'Intermediate theta-to-head native inverse uses existing2e-14theta tolerance; no full-profile equivalence claimed.',
            'Past prefix material history is held exactly as supplied; its own earlier discretization is not requalified.'],
        next_contract=dict(scope='Same unit static-capacity active.5prefix and same forcing, common reference and material ownership.',
            action='Derive a single conservative time-integrated candidate using the same physical path, integrated native boundary flux, analytic theoretical age accumulation and its own common birth reference. Assess a complete selected event/root domain before native admission; retain the old end-rate controls as explicit reference law.',
            budget='Actual native and material work<=20000 per proposal, numerical iteration64, interval boxes256, each selected process<=20seconds. No hidden oracle, external uncounted path query or relaxed mass/acceptance criterion.',
            root_structure='On a static growing path, theta at normalized time is duration-independent. Native h/K samples can be frozen once per candidate endpoint. Old theory increments are sqrt(age+tau*s)-sqrt(age); new theory depends on birth support and sqrt(tau). Use fixed material/time nodes or an explicitly qualified singularity transform, and prove/exclude shrinking-support roots separately.',
            qualification='Compare full separate ledgers, active/closed theory, original retained births, true refusal/rollback/direct retry and native continuation under O0/O2; compare path defects and time/wall refinement with preserved end-rate negatives. No full-field period until broader required physics/topology gates.'),
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',
        canonical_admission=False,full_macro_goal_achieved=False)
    output=RECORD/'SCIENCE03_ACTIVE_REFERENCE_PATH_DEFECT.json'
    output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,path):
        value=path.read_bytes();digest=hashlib.sha256(value).hexdigest();member='blobs/'+digest
        blobs[member]=value;files.append(dict(path=label,member=member,sha256=digest,bytes=len(value)))
    for p in sorted(OUT.rglob('*')):
        if p.is_file():add('raw/'+p.relative_to(OUT).as_posix(),p)
    for name in ('audit_science03_active_reference_path_defect.py','seal_science03_active_reference_path_defect.py','audit_science03_active_reference_error.py'):
        add('source/'+name,Path(__file__).with_name(name))
    add('records/'+output.name,output)
    priors=[]
    for stem in ('SCIENCE03_ACTIVE_REFERENCE_CYCLE','SCIENCE03_ACTIVE_REFERENCE_ERROR'):
        receipt=json.loads((RECORD/(stem+'_PRESERVATION.json')).read_text())
        assert sha(RECORD/receipt['archive'])==receipt['sha256'];priors.append(receipt)
    archive=RECORD/'SCIENCE03_ACTIVE_REFERENCE_PATH_DEFECT_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=priors),indent=2))
        for name,value in blobs.items():z.writestr(name,value)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            value=z.read(row['member']);assert len(value)==row['bytes'] and hashlib.sha256(value).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),
        blobs=len(blobs),all_members_read_and_hash_verified=True,required_prior_archives=[r['archive'] for r in priors])
    (RECORD/'SCIENCE03_ACTIVE_REFERENCE_PATH_DEFECT_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=json.loads((RECORD/'STATUS.json').read_text())
    status['science03']['active_reference_path_defect']=output.name
    status['science03']['active_reference_path_defect_preservation']='SCIENCE03_ACTIVE_REFERENCE_PATH_DEFECT_PRESERVATION.json'
    status['next_action']=q['next_contract']['action']+' Preserve all stated budgets and selected-scope gates; no128route, original model period or canonical admission.'
    (RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps(q['fine_path']));print(json.dumps(receipt))


if __name__=='__main__':run()
