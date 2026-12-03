"""Qualify genuine bounded-locator refusal; no accepted event is claimed."""
import json,struct
from pathlib import Path
from run_science03_cold_material import PREVIOUS
from run_science03 import sha
ROOT=PREVIOUS.parent;RAW=ROOT/'bounded-location20'

def load(p):return json.loads(Path(p).read_text())
def run():
    profiles={}
    for opt in ('O0','O2'):
        r=load(RAW/(opt+'-result.json'));clock=load(RAW/(opt+'-clock.json'))
        receipt=load(ROOT/'bounded-receipt20'/(opt+'-result.json'))
        anchor=r['anchor'];matrix=Path(anchor['folder'])/'prefix-matrix.bin'
        assert sha(matrix)==r['matrix_sha256'] and len(matrix.read_bytes())==40
        assert anchor['source_checkpoint_sha256']=='7cd473420b437d35a402bb39a531846f3f33566d095961634954e64ce886042d'
        assert r['macro_sha256']=='2e88dc1d276df39dfc0103bf48009f35db5b442b49a4b988942793411d76b310'
        assert len(r['build']['objects'])==42
        rows={}
        for mode,native in r['runs'].items():
            assert native['returncode']==0 and native['seconds']<20
            lines=[l.split() for l in native['stdout'].splitlines() if l.strip()]
            status=lines[0];value=lines[1]
            assert status[3:6]==['F','F','2'] and status[6:8]==['grown-past-zero-crossing','20001']
            assert lines[2]==['BOUNDED_LOCATION_NATIVE_OWNER_EXACT']
            if mode.startswith('bounded'):
                assert status[8:]==['3','1']
                assert float(value[4])==1.00000678358740247 and abs(float(value[5]))<float(value[6])
                diagnostic=clock['runs'][mode]
                assert diagnostic['stdout']==native['stdout'] and diagnostic['returncode']==0 and diagnostic['seconds']<20
            else:assert status[8:]==['0','0']
            rows[mode]=dict(status=status,values=value)
        assert clock['public_module_bytes_exact']
        native=receipt['native'];assert native['returncode']==0 and native['seconds']<20
        assert native['stdout'].split()==['BOUNDED_RECEIPT_POLICY_EXACT_ONESHOT_PASS','15133','1']
        profiles[opt]=dict(rows=rows,matrix_sha256=r['matrix_sha256'],matrix_projection=struct.unpack('<5d',matrix.read_bytes()),
            receipt_work=15133,source_state_owner_sha256=anchor['source_checkpoint_sha256'])
    assert profiles['O0']==profiles['O2']
    two=load(RAW/'two-sided-bound.json')
    result=dict(status='EXPLICIT_BOUNDED_LOCATOR_CORRECTLY_REFUSES_UNCERTAIN_SIGN_AND_SHARED_WORK',profiles=profiles,
        implementation='Explicit optional enclose_past_excess in original grown source, mint/consume/preparation and locator; default false. Receipt privately binds actual policy and full paid prefix. Locator uses source uncertainty plus separate128eps native fixed-input residual arithmetic allowance. Zero-overlapping sign gets at most one original same-day fallback charged to the same budget; no invented strict adjacent signs. Existing interval/runtime/FMR calls do not select this policy.',
        observed='Same native S7owner and original matrix projection. Fresh42source component closure O0O2exact. Original full/half still20001refuse. Bounded full/half each completes3enclosed source questions, then sees residual-4.981149299896324e-19cm with error5.1327507e-18cm atday1.00000678358740247. One original fallback genuinely exhausts shared20000work. No preparation/event/candidate published; full native macro owner unchanged.',
        receipt='15133whole native work includes full context, active bounded mint, wrong-policy refusal, fresh bounded mint/consume with exact rate/error/count, double-use refusal, original raw mint and inverse wrong-policy refusal. Original inputs/owner remain exact. O0checked/trapped and O2exact.',
        conditional_next=two,
        qualification_limits='This is a correct negative result and local receipt qualification, not a successful coupled event or full field qualification.128eps residual arithmetic is a conditional native fixed-input allowance, not a formal IEEE/libm certificate. Existing194source shared FMR dependency cache is now stale after public interface/type additions: do not use it until a complete current-source ABI rebuild. Default original full16/32 FMR endpoint/rollback controls are not requalified on this postimage. No new FMR/runtime selection or period launched.',
        next='Implement only the derived two-sided positive cut/node enclosure primitive, qualify actual native error and work against the original source and independent physical history, then retry the same explicit locator. Keep current refusal as a negative control and retain the original one-budget/sign/native gates.',
        automatic_integration_allowed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['status'],profiles['O0']['matrix_sha256'])

if __name__=='__main__':run()
