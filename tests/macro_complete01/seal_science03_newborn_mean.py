"""Preserve causal newborn histories, proofs and independent native controls."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_newborn_mean import RAW
from run_science03 import RECORD,COMPILER,command,sha


def run():
    q=[json.loads((RECORD/('SCIENCE03_NEWBORN_N'+str(n)+'_'+tag+'.json')).read_text())
       for tag in ('VARIABLE','CONSTANT') for n in (16,32,64)]
    refs=json.loads((RECORD/'SCIENCE03_NEWBORN_REFERENCE_QUALIFICATION.json').read_text())
    before=RAW.parent/'newborn-before-interval-potential-audit.zip'
    unchanged=0
    with zipfile.ZipFile(before) as z:
        for name in z.namelist():
            if name.startswith('raw/') and name.endswith('.bin'):
                assert z.read(name)==(RAW/name[4:]).read_bytes();unchanged+=1
    birth_bias=[]
    for n in (16,32,64):
        doc=json.loads((RAW/('O2-N'+str(n)+'-variable.bin')).read_bytes()[40:])
        identity=doc['identity'];s=doc['state'];t=s['time'];wrong=0.
        for c in s['cohorts']:
            theta_end=identity['theta0']+c['reference_end']
            S=identity['calibration']['smax']*((.405-theta_end)/(.405-.055))**identity['calibration']['alpha']
            kernel=(2/3)*((t-c['begin'])**1.5-(t-c['end'])**1.5)
            wrong+=identity['gamma']/identity['fraction']*c['speed']*S*kernel
        assert wrong<s['reference']
        birth_bias.append(dict(n=n,actual_common_counter=s['reference'],wrong_endpoint_only_counter=wrong,
                               relative_underestimate=1-wrong/s['reference']))
    compiler=command([COMPILER,'--version'],RAW)
    assert compiler['returncode']==0
    followup=dict(status='CAUSAL_NEWBORN_COMMON_MEAN_REFERENCE_QUALIFIED_SELECTED',
                  contract='SCIENCE03_NEWBORN_MEAN_CONTRACT.json',implementation='tests/macro_complete01/science03_newborn_mean.py',
                  result='Birth-time theta and the same common counter profile determine a continuous S0/age distribution. Each selected step has a full-bracket outward sign certificate and an analytic strict monotonicity proof. Same-state theoretical/actual water and native history are qualified in the pure-absorption rising limit.',
                  qualification=['SCIENCE03_NEWBORN_N'+str(n)+'_'+tag+'.json' for tag in ('VARIABLE','CONSTANT') for n in (16,32,64)],
                  reference='SCIENCE03_NEWBORN_REFERENCE_QUALIFICATION.json',
                  exact_o0_o2_state_native_and_own_cold_followup=True,
                  actual_fixed_work_refusal_immutable_and_smaller_retry_exact=True,
                  rejection_scope='Declared one-evaluation history/quadrature-budget refusal and explicit rejected-proposal replay, not an original naturally occurring full-profile nonlinear rejection.',
                  max_separate_stock_potential_residual=max(x['max_separate_stock_potential_residual'] for x in q),
                  max_step_work=max(x['max_step_work'] for x in q),step_work_cap=20000,
                  max_route_seconds=max(s for x in q for s in x['seconds']),route_cap=20,
                  constant_SP_analytic_errors=[x['analytic']['error'] for x in q if x['constant']],
                  variable_SP_errors_to_fine_discrete_reference=refs['python_16_32_64_errors_to_fine_discrete_reference'],
                  independent_fortran_comparison=refs,
                  endpoint_only_birth_counterfactual=birth_bias,
                  potential_audit='Initial diagnostics used the current cumulative potential residual. The final owner independently evaluates the two cumulative physical Philip potentials, uses their difference as one interval exchange on both water balances, and checks both step residuals. Every selected grid/variant was requalified; all saved native payloads are byte-identical.',
                  before_after_audit_native_payloads_identical=unchanged,
                  compiler_observed_at_qualification=dict(path=str(COMPILER),sha256=sha(COMPILER),version=compiler['stdout'].splitlines()[0]),
                  optimization_scope='Python owner common across variants with original native hydraulic initial theta observed under O0/O2; independent complete Fortran discretizations compiled O0/O2. No whole SWAP optimization/admission claim.',
                  history_cost='One continuous birth profile per accepted interval, O(N) stored history and O(N^2) prefix query work. Format4096 and fixed work refusal are explicit; no long-profile bounded-memory/throughput claim.',
                  production_changed=False,original_model_periods_launched=0,original_day66_root='UNKNOWN',
                  whole_scientific_route='C',canonical_admission=False,full_macro_goal_achieved=False,
                  next_required_work=[
                      'Unify qualified newborn and receding limits in one unsaturated owner with native hydraulic/Darcy feedback and dynamic geometry; do not build a permanent parallel SWAP runtime.',
                      'For mixed feedback retain birth theta and common-counter profiles separately, or an equivalent native-head/compensation-defect profile. Pure-limit theta0+T is insufficient after external or Darcy water changes.',
                      'Define the actual within-step common mass/contact path, split genuine capacity/contact turning events and integrate only real wet support. Keep the same physical flux on both balances.',
                      'Compose saturation/desaturation, empty storage, perched/attached topology and bounded-cohort cost; then reconcile canonical and qualify original day65/66 and the required full/independent applications.'
                  ])
    (RECORD/'SCIENCE03_NEWBORN_MEAN_FOLLOWUP.json').write_text(json.dumps(followup,indent=2)+'\n')
    entries=[];blobs={}
    def add(label,path):
        data=path.read_bytes();h=hashlib.sha256(data).hexdigest();member='blobs/'+h
        blobs[member]=data;entries.append(dict(path=label,member=member,sha256=h,bytes=len(data)))
    for path in sorted(RAW.rglob('*')):
        if path.is_file():add('raw/'+path.relative_to(RAW).as_posix(),path)
    add('audit/newborn-before-interval-potential-audit.zip',before)
    resources=json.loads((RECORD/'RESOURCE_PATHS.json').read_text())
    for opt in ('O0','O2'):
        folder=Path(resources[opt]['path'])/'worker-science03-newborn-reference'
        for path in sorted(folder.rglob('*')):
            if path.is_file():add('build/'+opt+'/'+path.relative_to(folder).as_posix(),path)
    for name in ('science03_newborn_mean.py','run_science03_newborn_mean.py','science03_newborn_reference.f90',
                 'run_science03_newborn_reference.py','seal_science03_newborn_mean.py','science03_common_contact.py',
                 'science03_native_interval.py','science03_coupled_path.py','science03_contact_memory.py','science03_original_soil.py'):
        add('source/'+name,Path(__file__).with_name(name))
    for path in sorted(RECORD.glob('SCIENCE03_NEWBORN*.json')):
        if not path.name.endswith('PRESERVATION.json'):add('records/'+path.name,path)
    priors=[]
    for stem in ('SCIENCE03_NATIVE_ROOT','SCIENCE03_REFERENCE_BASIS','SCIENCE03_COMMON_CONTACT'):
        prior=json.loads((RECORD/(stem+'_PRESERVATION.json')).read_text())
        assert sha(RECORD/prior['archive'])==prior['sha256'];priors.append(prior)
    manifest=dict(format='CONTENT_ADDRESSED_SCIENTIFIC_EVIDENCE_V1',files=entries,required_prior_archives=priors,
                  source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],cwd=RECORD,text=True).strip(),
                  compiler_observed_at_qualification=followup['compiler_observed_at_qualification'])
    archive=RECORD/'SCIENCE03_NEWBORN_MEAN_EVIDENCE.zip'
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(manifest,indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for item in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(item['member']);assert len(data)==item['bytes'] and hashlib.sha256(data).hexdigest()==item['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(entries),
                 blobs=len(blobs),all_members_read_and_hash_verified=True,required_prior_archives=[x['archive'] for x in priors])
    (RECORD/'SCIENCE03_NEWBORN_MEAN_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps({k:v for k,v in followup.items() if k not in ('qualification','independent_fortran_comparison','next_required_work','result')}));print(json.dumps(receipt))


if __name__=='__main__':run()
