"""Measured sixth-proposal cost and the one predeclared smaller retry refusal."""
import json,struct,math
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;RAW=ROOT/'current-reference-integrated20'
def load(p):return json.loads(Path(p).read_text())
def real(word):return struct.unpack('<d',struct.pack('<q',int(word)))[0]
def bits(value):return struct.unpack('<q',struct.pack('<d',value))[0]
def pair(v):
    if not v:return 0.
    if len(v)==1:return v[0]
    k=(len(v)+1)//2;return pair(v[:k])+pair(v[k:])
def old_blocks(first,last,nold):
    if last<=nold:return [(first,last)]
    if first>nold:return []
    middle=first+(last-first)//2;return old_blocks(first,middle,nold)+old_blocks(middle+1,last,nold)
def combine(values,prepared,first,last):
    if (first,last) in prepared:return prepared[(first,last)]
    if first==last:return values[first-1]
    middle=first+(last-first)//2
    return combine(values,prepared,first,middle)+combine(values,prepared,middle+1,last)
def run():
    profiles={}
    for opt in ('O0','O2'):
        r=load(RAW/(opt+'-prefix-terms.json'));base=load(RAW/(opt+'-result.json'));groups=[];slopes=[];partial=[]
        for new,old in zip(r['runs'],base['runs']):assert new['stdout']==old['stdout'] and new['returncode']==old['returncode']!=0 and new['seconds']<20
        for l in r['runs'][0]['stderr'].splitlines():
            t=l.split()
            if not t:continue
            if t[0]=='PREFIX20_PARTS':groups.append(dict(header=t,leaves=[]))
            if t[0]=='PREFIX20_LEAF':groups[-1]['leaves'].append(tuple(map(int,t[2:4])))
            if t[0]=='PREFIX20_OLD_BOUND':slopes.append(t)
            if t[0]=='PREFIX20_SLOPE_PART':partial.append(t)
        assert len(groups)==len(slopes)==14 and len(partial)==1120
        assert all(g['header'][3:6]==['12','89','101'] and g['header'][-1]=='T' and len(g['leaves'])==89 for g in groups)
        prefix=groups[0]['leaves'][:81];assert all(g['leaves'][:81]==prefix for g in groups)
        assert len(set(tuple(g['leaves'][81:]) for g in groups))==8
        assert all(t[4:7]==slopes[0][4:7] and t[7]=='112' for t in slopes)
        assert all([t[4:7] for t in partial[k*80:(k+1)*80]]==[t[4:7] for t in partial[:80]] for k in range(14))
        blocks=old_blocks(1,89,81);assert blocks==[(1,45),(46,67),(68,78),(79,81)]
        prepared=[{block:pair([real(w[column]) for w in prefix[block[0]-1:block[1]]]) for block in blocks} for column in (0,1)]
        cases=[];naive_mismatches=0
        for g in groups:
            vals=[[real(w[c]) for w in g['leaves']] for c in (0,1)]
            assert all(bits(32*math.ulp(1.)*abs(v))==word[1] for v,word in zip(vals[0],g['leaves']))
            original=[pair(v) for v in vals];fused=[combine(v,p,1,89) for v,p in zip(vals,prepared)]
            assert all(bits(a)==bits(b) for a,b in zip(original,fused))
            assert original==list(map(float,g['header'][6:8]))
            naive=pair(vals[0][:81])+pair(vals[0][81:]);naive_mismatches+=bits(naive)!=bits(original[0])
            cases.append(dict(original_words=list(map(bits,original)),fused_words=list(map(bits,fused)),naive_words=bits(naive),tail=g['leaves'][81:]))
        assert naive_mismatches>0
        # Independent literal raw-source equations, using exact binary input values.
        B=lambda x:D.from_float(float(x))
        frame_table={}
        for line in base['runs'][0]['stdout'].splitlines():
            t=line.split()
            if t and t[0]=='ARRIVAL_FMR_FRAME' and t[2]=='1':frame_table[int(t[1])]=list(map(B,t[4:]))
        frames=[f for _,f in sorted(frame_table.items())];assert len(frames)==11
        inp=(RAW/(opt+'-input.txt')).read_text().splitlines();nq=int(inp[1]);assert nq==8
        rule=[list(map(B,l.split())) for l in inp[2:10]]
        with localcontext() as ctx:
            ctx.prec=100;ts=B(.405);tr=B(.055);alpha=B(.7873493975544719);smax=B(2.129973435840454)
            gamma=D(4)/B(10)*(1-B(.05)/B(1)).sqrt();M=B(.95);begin=B(1+5*2**-20);end=B(1+6*2**-20)
            power=lambda z:(z.ln()*alpha).exp() if z else D(0)
            seed=smax*power((ts-frames[0][2])/(ts-tr));independent=[gamma*seed*frames[0][6]/M*end.sqrt()]
            slope=gamma*seed*frames[0][6]/(2*M*begin.sqrt())
            for f in frames:
                t0,t1,theta0,theta1,C0,C1,left,right=f
                assert C0==C1==B(.05)
                width=right-left;duration=t1-t0
                if not width:continue
                for x,w in rule:
                    u=(x+1)/2;deficit=ts-theta0+(theta0-theta1)*(1-u*u)
                    seed=smax*power(deficit/(ts-tr));coefficient=gamma*seed*width*w*u/M
                    independent.append(coefficient*((end-t1)+duration*u*u).sqrt())
                    slope+=coefficient/(2*((begin-t1)+duration*u*u).sqrt())
            assert len(independent)==81
            independent_rows=[]
            for words,value in zip(prefix,independent):
                delta=abs(B(real(words[0]))-value);allowance=B(real(words[1]));assert delta<=allowance
                independent_rows.append(dict(native_words=words[0],decimal=str(value),difference=str(delta),native_piece_error=str(allowance)))
            slope_delta=abs(B(slopes[0][4])-slope)
        profiles[opt]=dict(old_prefix=prefix,immutable_atoms=81,mutable_atoms=8,old_blocks=blocks,cases=cases,
            naive_mismatches=naive_mismatches,slope=slopes[0][4:7],slope_partials=[t[4:7] for t in partial[:80]],
            independent=independent_rows,independent_slope=str(slope),slope_difference=str(slope_delta),
            model_seconds=[x['seconds'] for x in r['runs']])
    for k in profiles['O0']:
        if k!='model_seconds':assert profiles['O0'][k]==profiles['O2'][k],k
    result=dict(status='IMMUTABLE_81_END_ATOMS_AND_81_UNIT_OLD_SLOPE_EXACT_ORIGINAL_SOURCE_TREE_CONTRACT_QUALIFIED',profiles=profiles,
        observation='Same original sixthfullattempt/fifthacceptedprefix,14actualdifferentFD/progresscandidatequeries. All81old endpointamount/errorleafwordpairs identical;8different currenttailwordsets. All80partial old-grown slope accumulation words and completeLold1.3168788634917122e-5identical, including original inheritedcontact contribution. Currentquery has89positivepieces and101paidunits:12framechecks+1inheritedsource+80oldgrown+8currentborn. GPoldslope pays81units eachcall. No currentflux/point/error/result/statecaching or changedsourcework.',
        contract='At fixed proposal end with valid unchanged accepted constantgeometry/chronological source history, all inherited and acceptedborn endpointpieces use only original oldframes/config/node/M and fixedqueryday. GPoldslopeterms use only original oldframes/config/C and fixedbegin; youngestoldsuport uses fixedoldends. They are independent of newtheta/head/currentwater. Keep rawsource arithmetic grouping: elapsed=min(query,end)-begin,width=deltaWet*elapsed/duration,deficitinterpolation,seed,coefficient/age and32epspieceerror exactly asoriginal. Do not substitute mathematically equal agecacheweights or derivativebounds; their arithmetic/errorcontracts differ. All validcandidate/config/epoch/lineage/revision/geometry/indices/currenttailchecks remain.',
        tree='Original positive_pair_sum over89pieces splits at45,67,78,81. Exact old-only maximal subtrees are[1:45],[46:67],[68:78],[79:81]. Preparing those sums and error-sums then evaluating unchanged mixed tree with8freshcurrentleaves is bitexact in all14actualqueries. Simply adding independently summed81oldpieces plus8currentpieces changes nativewords in measurednegativecontrols and is not admitted. No guessed tolerance or extra error allowance. Zero-currentwidth/zero-seed/differentpiececount/dynamicgeometry/wetdry/epoch branches are not qualified by these14positive-growthqueries and must retain originalfreshfallback until explicitcontrols.',
        independent='Decimal100literal frozenquadrature/rawgeometrysourceformula reconstructs81oldpieces independently; everydifference lies within the corresponding originalnative32epspieceallowance. Independent old derivative is recorded as finite diagnostic, not a formal IEEE/conservative-bound certificate. No native tolerance/budget/rounding allowance changed. Native source/root/modelroutes retain20k/64/256/20seconds and original stdout/owners exact.',
        opportunity='Measured oldendpoint81 plus oldslopestage81 repeat14times=2268paidunits; one prepared pair would require162source/slopeunits before binding/tree/preparation/lookups. Grossrepeatedwork2106is not a measuredcoupledsaving, finaladmission or promiseof32stepcompletion. Integrate with existing acceptedprefixworkspace, not another unrelated state/flux cache; charge actual preparation/binding/lookups and keep both mandatory freshsame-state gates.',
        next='Implement a single opaque immutable-prefix source context in the existing source/prefix architecture, with exact original end-atom reduction stencil and old-slope accumulation, full context/currenttail binding, originalunsupportedfallback and budget atomicity. Qualify wrongbindings, originalfreshreference/error/slopethreewaybits, zero/differentpiececounts, source/cell/mass/rollback/ownnative/directretry O0/O2 before coupledadmission. Preserve full uniform32 endpoint/time/history and broader scientific/application goals as open.',
        original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'prefix-terms-audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status']);print('naive mismatches',profiles['O0']['naive_mismatches'])
if __name__=='__main__':run()
