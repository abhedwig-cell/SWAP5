"""Pin native ownership sites and demonstrate failure of age-moment closure."""
from decimal import Decimal as D,localcontext
import hashlib
import json
from pathlib import Path
import subprocess
import time
import zipfile
import run_science03_material_reference as kernel
from run_science03 import REPO,RECORD,sha


def run():
    begin=time.monotonic()
    output_root=kernel.RAW.parent/'material-owner-contract';output_root.mkdir(exist_ok=True)
    build_root=kernel.RAW;kernel.RAW=output_root
    all_results={}
    for opt in ('O0','O2'):
        start=time.monotonic()
        build=kernel.load(build_root/(opt+'-build.json'))
        executables={kind:row['executable'] for kind,row in build['outputs'].items()}
        for kind,row in build['outputs'].items():assert sha(executables[kind])==row['executable_sha256']
        answers={}
        # These two positive measures have identical length, length-weighted
        # age, initial S0 and accumulated constant-wall reference at day20.
        # They do not have the same age distribution or future reference.
        for label,weights in (('A',(3,7,1,5)),('B',(5,1,7,3))):
            native=[D(0),D(0)];exact=[D(0),D(0)];allowance=[D(0),D(0)];work=0;rows=[]
            for age,weight in zip((1,4,9,16),weights):
                for j,(first,last) in enumerate(((20.-age,20.),(20.,21.))):
                    args=(20.-age,.01,weight/16,first,last,1e-16,20000)
                    epoch=(0.,21.,.1,.1,1.,10.,.5,.98)
                    tag=f'{opt}-{label}-{age}-{j}'
                    n=kernel.invoke(executables['native'],epoch,args,tag)
                    assert list(map(int,n[:2]))==[1,1]
                    r=kernel.invoke(executables['oracle'],epoch,args,tag+'-oracle')
                    value,lo,hi,remainder,roundoff=map(D,n[4:9]);oracle=D(r[0])
                    assert lo<=oracle<=hi
                    native[j]+=value;exact[j]+=oracle;allowance[j]+=remainder+roundoff
                    work+=int(n[2]);rows.append(dict(age=age,length=weight/16,interval=[first,last],
                        value=str(value),exact=str(oracle),native_work=int(n[2]),oracle_work=int(D(r[-1]))))
            answers[label]=dict(weights=weights,total_length=1,mean_age='7.5',initial_S0='.01',
                accumulated_reference=str(exact[0]),future_reference=str(exact[1]),
                native_accumulated_reference=str(native[0]),native_future_reference=str(native[1]),
                native_work=work,rows=rows)
        current_gap=abs(D(answers['A']['accumulated_reference'])-D(answers['B']['accumulated_reference']))
        future_gap=abs(D(answers['A']['future_reference'])-D(answers['B']['future_reference']))
        assert current_gap<D('1e-30') and future_gap>D('1e-6')
        assert time.monotonic()-start<20
        all_results[opt]=dict(histories=answers,current_reference_difference=str(current_gap),future_reference_difference=str(future_gap),
            seconds=time.monotonic()-start,source_executables=build['outputs'])
    for key in ('histories','current_reference_difference','future_reference_difference'):
        assert all_results['O0'][key]==all_results['O2'][key]
    paths=['src/runtime/mod_macropore_continuation_state.f90',
        'src/runtime/mod_macropore_standard_rate_adapter.f90',
        'src/process/macropore/mod_ppa_wu05a6_sorptivity_history.f90',
        'src/runtime/mod_macropore_single_column_runtime.f90',
        'src/runtime/mod_fmr_serialized_reference_backend.f90',
        'src/runtime/mod_fmr_committed_restart.f90','src/runtime/mod_fmr_restart_state_contract.f90']
    q=dict(status='NATIVE_MATERIAL_OWNER_CONTRACT_AND_SELECTED_AGE_MOMENT_NONCLOSURE_ESTABLISHED',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        runner_sha256=sha(Path(__file__)),source_sha256={p:sha(REPO/p) for p in paths},results=all_results,
        witness_scope='Uniform prescribed-S0 material reference under constant wall geometry only; positive four-age measures. Equal natural scalar moments do not determine their future root-age increment. This is not a pair of qualified complete hydraulic trajectories or a claimed automatic mapping of the legacy scalar law to these moments.',
        native_architecture=dict(state='macropore_continuation_state_t owns per-domain/per-cell scalar sorptivity, theta_sorption_ref, absorption_time, actual capacities and water; no common per-cell T or distributed material births.',
            adapter='prepare_standard_macropore_rate_request copies accepted scalar history into the legacy rate request.',
            update='apply_sorptivity_history_update uses endpoint wall/wet fraction and one sqrt-age increment; cannot stand in for the new geometry-weighted distributed history.',
            copy='copy_macropore_continuation_state, initialize, clear, ready, same_values and payload_bytes must all cover a new optional typed history member.',
            acceptance='macropore_single_column_runtime builds a candidate; serialized reference backend publishes physical%macropore only after its coupled acceptance gates.',
            restart='fmr_committed_restart_record_t is serialization-neutral, carrying polymorphic committed physical state with template, parameter, forcing, lineage/revision and time identity. It is not the old S5MAC006 wire or a file codec.'),
        required_state=dict(per_cell=['common active reference T','closed reference/activation epoch identity','fixed reference matrix volume'],
            per_material_patch=['stable domain/cell/material support identity','physical wet birth distinct from absorption activation time',
                'activation S0','accepted actual common T at activation/birth','surviving support interval and death/closure disposition'],
            geometry=['actual accepted hysteretic capacities','declared chronological geometry epochs or independently qualified sufficient memory for every required past-time query'],
            source_rule=['explicit immutable source quadrature identity and nodes/weights for accepted frames',
                'current partial-frame rescaled quadrature may ask new past birth times; retain evaluable actual nonlinear past T until a different source discretization is independently qualified'],
            identity=['physics and geometry/source discretization identity','accepted physical time','transaction lineage/revision']),
        implementation_contract=['Use an optional typed member of macropore_continuation_state_t; legacy-only state stays explicit and must not silently activate the new law.',
            'New-law request refuses a missing or mismatched history. Never convert theta_sorption_ref or mean absorption_time into an invented material distribution.',
            'Construct candidate common reference, material events and geometry together with candidate water; same-state root and independent mass gates precede atomic publication.',
            'Rejected proposals preserve the complete accepted typed state bitwise. Charge all source/history queries to the same actual-work budget; never reset counters inside material loops.',
            'Copy/equality/payload/restart validation must include all history. Extend the actual adapter codec with explicit schema/identity only after state ownership is implemented; no fixture restart substitutes for production qualification.',
            'Do not merge old contacts solely by equal scalar moments; require an error-controlled future-kernel approximation before bounded compression. History capacity exhaustion refuses.'],
        next='Implement the optional native typed material history and its complete ownership/copy/validation contract before wiring its new rate request; qualify true partial-work refusal, exact rollback/retry and own native continuation with original data identities.',
        runtime_default_behavior_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    q['prior_negative_control']='larger-S0-roundoff-refusal.zip retains the initial S0=.1 witness source and actual roundoff refusal (status4, no increment). Selected S0=.01 keeps the same 1e-16 tolerance and all budgets, reducing the entire reference scale; no root or mass admission test is involved.'
    contract=RECORD/'SCIENCE03_MATERIAL_OWNER_CONTRACT.json'
    contract.write_text(json.dumps(q,indent=2)+'\n')
    archive=RECORD/'SCIENCE03_MATERIAL_OWNER_CONTRACT_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    files=[];blobs={}
    def add(label,path):
        data=Path(path).read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
        files.append(dict(path=label,member=member,sha256=digest,bytes=len(data)));blobs[member]=data
    for path in sorted(output_root.iterdir()):
        if path.is_file():add('raw/'+path.name,path)
    add('source/'+Path(__file__).name,__file__);add('records/'+contract.name,contract)
    for p in paths:add('native-source/'+p,REPO/p)
    prior=kernel.load(RECORD/'SCIENCE03_MATERIAL_REFERENCE_PRESERVATION.json')
    assert sha(RECORD/prior['archive'])==prior['sha256']
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(row['member']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),blobs=len(blobs),
        all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    preservation=RECORD/'SCIENCE03_MATERIAL_OWNER_CONTRACT_PRESERVATION.json'
    preservation.write_text(json.dumps(receipt,indent=2)+'\n')
    status=kernel.load(RECORD/'STATUS.json');status['science03']['native_material_owner_contract']='SCIENCE03_MATERIAL_OWNER_CONTRACT.json'
    status['science03']['native_material_owner_contract_preservation']=preservation.name
    status['next_action']=q['next'];(RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps(dict(status=q['status'],future_reference_difference=all_results['O2']['future_reference_difference'],
        maximum_route_seconds=max(v['seconds'] for v in all_results.values()),seconds=time.monotonic()-begin)))


if __name__=='__main__':
    with localcontext() as ctx:ctx.prec=70;run()
