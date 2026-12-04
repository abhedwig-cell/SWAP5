"""Exact reversal/source guards, birth-S0 and zero-duration endpoint controls."""
import json,time,struct,math,hashlib
from pathlib import Path
import mpmath as mp
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
from science03_current_group_recurrence import CurrentGroupRecurrence
from science03_prefix_reversal import evaluate_prefix_reversal,closed_pair_kernel
from derive_science03_pooled_outer_enclosure import Disc
from audit_science03_pooled_stock_native import parse
RAW=PREVIOUS.parent/'prefix-reversal'
def run():
    mp.mp.dps=75;started=time.monotonic();native=json.loads((PREVIOUS.parent/'cached-positive-profile/O0-result.json').read_text());input=Path(native['input']);original=input.read_bytes();data=parse(original)
    record=PREVIOUS.parent/'pooled-reference/O0-result.json';text=json.loads(record.read_text())['runs']['calibrated-8']['stdout'];s=CurrentGroupRecurrence(original,text);prefix=evaluate_prefix_reversal(s,original)
    coeff=[]
    for r in prefix['kernel_coefficients']:
        s.o.pay();c=mp.mpf(r['coefficient']);coeff.append(Disc(c,mp.mpf(r['coefficient_error'])+abs(c)*mp.mpf('1e-60')))
    growth=s.o.groups[1][0];s.o.pay();G2=1-sum(growth['c1'])/s.cfg[4];s.o.pay();beta=(sum(growth['c0'])-sum(growth['c1']))/s.cfg[4]
    zero=closed_pair_kernel(coeff,G2,beta,mp.mpf(0),s.o);assert zero.c==zero.r==0
    R=mp.mpf('1e-200');tiny=closed_pair_kernel(coeff,G2,beta,R,s.o)
    assert 0<tiny.r<tiny.c and 2-R*R==2
    limit=mp.sqrt(2*G2);assert abs(tiny.c/R-limit)<=tiny.r/R
    s.o.pay();s.o.pay();ts,tr,sm,alpha=s.cfg[:4];rr=mp.mpf('.75');birth=2-rr*rr;stop=2+rr*rr
    theta_birth=growth['th0']+(birth-1)*(growth['th1']-growth['th0']);recede=s.o.groups[2][0];theta_stop=recede['th0']+(stop-2)*(recede['th1']-recede['th0'])
    goodS=sm*((ts-theta_birth)/(ts-tr))**alpha;wrongS=sm*((ts-theta_stop)/(ts-tr))**alpha
    assert abs(goodS-wrongS)>mp.mpf('1e-3')
    original_work=s.o.work
    # A manufactured minimal identity-negative: one-subnormal water change
    # at the receding endpoint and next beginning, with valid upper bounds.
    # The source record matches the altered bytes, so only exact geometry
    # reversal rejects it. It is not a claimed original hydrological context.
    nd,nn=data['domains'],data['nodes'];prefix_words=7+nd+5*nd*nn+nn+5+1+nn+3*nn+2+nd+nn;stride=7+8*nd
    words=list(struct.unpack('<'+'q'*(len(original)//8),original));changes=[];small=math.nextafter(0.0,math.inf)
    def readreal(i):return struct.unpack('<d',struct.pack('<q',words[i]))[0]
    def writereal(i,v):words[i]=struct.unpack('<q',struct.pack('<d',v))[0];changes.append(dict(word=i,value=repr(v)))
    for fi,ep in ((4,1),(6,0)):
        base=prefix_words+fi*stride;capidx=base+7+ep*nd+1;widx=base+7+(6+ep)*nd+1;uidx=base+7+(4+ep)*nd+1
        writereal(widx,small);writereal(uidx,small/readreal(capidx))
    altered=struct.pack('<'+'q'*len(words),*words);parse(altered)
    lines=[]
    for line in text.splitlines():
        t=line.split()
        if t and t[0]=='REFERENCE_FRAME' and int(t[2])==1:
            if int(t[1])==5:t[14]=repr(small)
            if int(t[1])==7:t[12]=repr(small)
            line=' '.join(t)
        lines.append(line)
    changed_text='\n'.join(lines)+'\n';negative=CurrentGroupRecurrence(altered,changed_text);rejected=None
    try:evaluate_prefix_reversal(negative,altered)
    except AssertionError as exc:rejected=str(exc)
    assert rejected=='original geometry not reversed' and input.read_bytes()==original
    (RAW/'identity-negative-input.bin').write_bytes(altered);(RAW/'identity-negative-record.txt').write_text(changed_text)
    result=dict(status='EXACT_REVERSAL_BIRTH_S0_AND_ZERO_DURATION_CONTROLS_PASS',input_sha256=sha(input),record_sha256=sha(record),source_sha256=sha(__file__),component_sha256=sha(Path(__file__).with_name('science03_prefix_reversal.py')),
        valid_work=original_work,negative_work=negative.o.work,combined_control_work=original_work+negative.o.work,seconds=time.monotonic()-started,
        zero_centre=str(zero.c),zero_radius=str(zero.r),tiny_root=str(R),tiny_kernel=str(tiny.c),tiny_kernel_error=str(tiny.r),tiny_limit=str(limit),
        correct_birth_sorptivity=str(goodS),wrong_stop_sorptivity=str(wrongS),sorptivity_difference=str(abs(goodS-wrongS)),
        identity_negative_sha256=hashlib.sha256(altered).hexdigest(),identity_negative_changes=changes,identity_negative_rejection=rejected,
        identity_negative_role='Manufactured valid-word identity negative only; not an original physical rejection/trajectory.',native_implementation=False,full_macro_goal_achieved=False)
    assert result['combined_control_work']<=20000 and result['seconds']<20
    i=1
    while (RAW/f'controls-{i:03d}.json').exists():i+=1
    (RAW/f'controls-{i:03d}.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'],result['combined_control_work'])
if __name__=='__main__':run()
