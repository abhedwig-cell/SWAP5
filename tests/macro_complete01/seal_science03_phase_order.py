"""Preserve unchanged-callback phase evidence and its minimal classification contract."""
import hashlib
import json
from decimal import Decimal as D,localcontext
from pathlib import Path
import zipfile
from run_science03 import REPO,RECORD,COMPILER,sha
from run_science03_phase_order import RAW


def load(p):return json.loads(Path(p).read_text())


def run():
    results={o:load(RAW/(o+'-result.json')) for o in ('O0','O2')}
    assert results['O0']['native']['stdout']==results['O2']['native']['stdout']
    rows={l.split()[0]:l.split()[1:] for l in results['O0']['native']['stdout'].splitlines()}
    assert rows['PHASE_NATIVE_WORK']==['75','55']
    assert rows['PHASE_INDEPENDENT_CONTROLS_AND_TOTAL_WORK']==['3','78']
    assert rows['PHASE_CLASSIFIER_LEFT'][:2]==['2','1']
    with localcontext() as ctx:
        ctx.prec=80;B=lambda v:D.from_float(float(v))
        a,ab,ts,theta0,_=map(B,rows['PHASE_NATIVE_TUPLES']);d0=ts-theta0
        inverse0=-d0/(ab+a*d0)
        hmin=min(D('-.5'),inverse0)
        lower_min=(B(.95)*(hmin+1)+D('.12')*(B(.8)+D('.5')))/(B(.95)+D('.12'))
        assert lower_min>0
    contract=dict(status='NATIVE_PHASE_CLASSIFICATION_QUALIFIED_DECLARED_HISTORY_COMPOSITION_PENDING',
        source_checkpoint='4cd01a8877',
        authority=['Unchanged mod_b110_default_mvg_provider.b110_watcon and b110_watcon_increment',
            'SCIENCE03_NATIVE_ARRIVAL_CONTRACT.json, SCIENCE03_ARRIVAL_OWNERSHIP_CONTRACT.json and SCIENCE03_ARRIVAL_LOCATION_QUALIFICATION.json'],
        discriminator='Actual O0/O2 callback theta already rounds to theta_s at negative head about-1.836406974757596e-11cm. The unrounded rational deficit remains about2.775557561562892e-17. At h=-1e-20cm native theta also equals theta_s while its rational deficit is1.51140656712254e-26. Therefore stored-theta equality cannot certify a saturation event or justify closing sorption memory.',
        intended_phase='For the explicitly identified original default rational wet branch theta=theta_s+ab*h/(1+a*h), ab>0 and1+a*h>0, the physical deficit -ab*h/(1+a*h) is positive for h<0 and the derivative ab/(1+a*h)^2 is positive. Pressure0 is the boundary; positive pressure is SAT when the actual callback returns theta_s. Use this evidence to preserve an active left epoch through rounded-theta equality. Do not shift the event to the plateau edge or invent a theta/h epsilon, clipping or source smoothing.',
        minimal_implementation='New trial-only evaluate_constitutive_phase validates the actual default provider identity/flags, exact fresh callback tuple and rational branch before classifying. It returns a positive analytic deficit separately from the stored deficit; it never replaces the source-law theta or physical water increment. Unsupported branches/options, underflowed/unproven deficit, wrong stored tuple and budget failure refuse without phase arrays. Negative plateau, exact0 and positive pressure are distinct. No ordinary provider/builder/runtime/codec guard is silently relaxed.',
        declared_history_argument='For the selected material frame theta(r)=theta0+(theta_s-theta0)*r with0<=r<=1 and theta0<theta_s, its frozen-real deficit is strictly positive for r<1. The rational inverse h=-d/(ab+a*d) remains negative until r=1 whenever the verified branch/denominator persists. This proves ordering for the DECLARED interpolation, not the exact continuous-time Richards trajectory. Binary callback theta may equal theta_s inside the interval; retain the sign/branch evidence and explicit rounding envelope instead of treating that equality as a physical event.',
        rounding_endpoint='The stored theta0 and its unrounded rational value at the actual starting head differ by ordinary arithmetic error. Their inferred initial pressures need not be bit-identical. Bind the real-interpolation argument to native endpoint tuples using explicit rounding enclosures; do not claim an exact all-IEEE inverse trajectory from a rounded scalar theta.',
        inverse_of_stored_initial_theta_cm=str(inverse0),
        lower_sat_phase_bound='For the selected uniform native K/grid and fully wet lower cell, hL=(G*(hU+dz)+E*(wetU+dz/2))/(G+E). Both hU and wetU increase under the declared interpolation, so the minimum is at their lower bounds. The selected independent lower bound below is positive, keeping the already closed lower cell SAT. This is a phase bound, not a second water ledger or a proof of the time-discrete full trajectory.',
        lower_sat_pressure_bound_cm=str(lower_min),
        initial_forcing_switch='The actual accepted fixture h[-.5,+.5] under the selected new zero matrix boundaries has a lower instantaneous row+.096cm/day. Its zero-storage algebraic adjustment gives hL=.5897196261682244cm, with native residual about-1.67e-16cm/day, while upper pressure/theta and all stocks stay fixed. Account this pressure adjustment inside the positive-duration interval composition and expose its diagnostics. Do not claim that the old pressure already satisfies the new forcing, average a jump into a right derivative, or hide a linear solve in the solve-free generic endpoint API.',
        increment_contract='The unchanged default callback uses a stable rational difference for two negative wet heads and a stored-theta difference when a head is nonnegative. At h=-1e-20 versus0 the increments differ by2.47222447523929e-17 in theta, consistent with the previously measured rational-versus-discrete corner. This is retained and independently recorded, not silently repaired by enabling the conductivity-changing continuous option. Each interval must use its ACTUAL callback branch and fresh mass gates.',
        required_integration='Bind this fresh phase evidence and declared-history/initial-pressure receipt to the private native locator/preparation, then consume them in the existing runtime/FMR interval composition. Preserve genuine per-subinterval residuals, closed memory, source identity and all integrated ledgers. Past-grown prefix and full/two-half event ordering, genuine commit/rollback/native restart and original/full/independent applications remain unqualified.',
        qualification='O0 checked/trapped and plain O2 have identical stdout. Adjacent negative native heads bracket the first theta_s plateau; Decimal80 bounds the rational deficit and separately reproduces literal binary operation order. The exact rational tie need not lie between those adjacent heads because the multiply/add/divide itself rounds; a16epsilon half-ULP allowance covers those normal operations and is recorded explicitly. No formal global IEEE/libm certificate is claimed. Native total78charged/attempted work including3independent negative-control units;55boundary iterations; each invocation below20seconds.',
        point_classifier_implemented=True,declared_history_composition_implemented=False,host_event_admitted=False,
        original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    out=RECORD/'SCIENCE03_PHASE_ORDER_CONTRACT.json';out.write_text(json.dumps(contract,indent=2)+'\n')
    artifacts={}
    for opt,r in results.items():
        assert r['status']=='NATIVE_PHASE_ROUNDING_AND_INITIAL_SAT_PRESSURE_DISCRIMINATORS_PASS'
        assert r['native']['seconds']<20
        b=load(RAW/(opt+'-build.json'));assert b['compiler_sha256']==sha(COMPILER) and len(b['objects'])==5
        for e in b['objects']:
            assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
            artifacts['source/'+e['source']]=REPO/e['source'];artifacts[f'objects/{opt}/'+Path(e['object']).name]=Path(e['object'])
        assert sha(b['executable'])==b['executable_sha256']
        artifacts[f'native/{opt}.exe']=Path(b['executable'])
        for name,digest in b['modules'].items():
            p=Path(b['executable']).parent/name;assert sha(p)==digest;artifacts[f'modules/{opt}/'+name]=p
    for p in RAW.iterdir():
        if p.is_file():artifacts['raw/'+p.name]=p
    for name in ('run_science03_phase_order.py',Path(__file__).name):artifacts['source/tests/macro_complete01/'+name]=REPO/'tests/macro_complete01'/name
    artifacts['records/'+out.name]=out
    parent=load(RECORD/'SCIENCE03_ARRIVAL_LOCATION_PRESERVATION.json');assert sha(RECORD/parent['archive'])==parent['sha256']
    with zipfile.ZipFile(RECORD/parent['archive']) as z:
        old={r['path']:r['sha256'] for r in json.loads(z.read('MANIFEST.json'))['files']}
        for label,p in artifacts.items():
            if label.startswith('source/src/') and not label.endswith('mod_macropore_constitutive_phase.f90'):assert old[label]==sha(p)
    files=[];blobs={}
    for label,p in sorted(artifacts.items()):
        data=p.read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
        files.append(dict(path=label,bytes=len(data),sha256=digest,member=member));blobs[member]=data
    archive=RECORD/'SCIENCE03_PHASE_ORDER_EVIDENCE.zip'
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[parent]),indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for row in files:
            data=z.read(row['member']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    p=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),
        all_logical_members_read_and_hash_verified=True,required_prior_archives=[parent['archive']])
    (RECORD/'SCIENCE03_PHASE_ORDER_PRESERVATION.json').write_text(json.dumps(p,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status.update(stage=contract['status'],
        current_hypothesis=contract['intended_phase'],next_action=contract['required_integration'])
    status['science03'].update(phase_order_contract=out.name,phase_order_preservation='SCIENCE03_PHASE_ORDER_PRESERVATION.json')
    (RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps(p))


if __name__=='__main__':run()
