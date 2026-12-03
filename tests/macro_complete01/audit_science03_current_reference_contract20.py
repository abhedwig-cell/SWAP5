"""Exact query-word equivalence; scope a fresh receipt without implementing it."""
import json
from pathlib import Path
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;RAW=ROOT/'current-reference-contract20'
def load(p):return json.loads(Path(p).read_text())
def run():
    profiles={}
    for opt in ('O0','O2'):
        r=load(RAW/(opt+'-result.json'));old=load(ROOT/'past-begin-integrated20'/(opt+'-result.json'))
        assert r['public_modules_exact'] and all(e['public_module_exact'] for e in r['replacements'])
        rows=[];target=[]
        for mode,(new,base) in enumerate(zip(r['runs'],old['runs'])):
            assert new['stdout']==base['stdout'] and new['returncode']==base['returncode']!=0 and new['seconds']<20
            latest={}
            for line in new['stderr'].splitlines():
                t=line.split()
                if not t:continue
                if t[0]=='CURRENT_BUILDER_WORDS':latest[(int(t[1]),float(t[2]))]=t
                if t[0]=='ORDINARY_CURRENT_REFERENCE':
                    key=int(t[1]),float(t[2]);b=latest.pop(key)
                    assert t[5]=='T' and t[6]==b[3]==t[8] and t[7]==b[4] and t[4]==b[5]
                    row=dict(mode=mode,node=int(t[1]),day=t[2],matrix_head=t[3],reference_words=int(t[6]),error_words=int(t[7]),
                        builder_work=int(b[5]),GP_repeat_work=int(t[4]),builder_report_ending_work=int(b[6]))
                    rows.append(row)
                    if mode==0 and key[1]==1+6*2**-20:target.append(row)
        assert len(target)==13 and all(x['GP_repeat_work']==101 for x in target)
        assert sum(x['GP_repeat_work'] for x in target)==1313
        profiles[opt]=dict(paired_queries=rows,sixth_full_repeat_work=1313,paired_query_count=len(rows),model_seconds=[x['seconds'] for x in r['runs']])
    for key in ('paired_queries','sixth_full_repeat_work','paired_query_count'):assert profiles['O0'][key]==profiles['O2'][key]
    source_files=['src/runtime/mod_macropore_material_candidate.f90','src/process/macropore/mod_macropore_history_reference.f90','src/process/macropore/mod_macropore_growing_history_exchange.f90','src/runtime/mod_macropore_pooled_material_provider.f90']
    result=dict(status='CURRENT_REFERENCE_BUILDER_GP_QUERY_WORDS_EXACT_RECEIPT_CONTRACT_SCOPED_NOT_IMPLEMENTED',profiles=profiles,
        source_sha256={s:sha(REPO/s) for s in source_files},
        source_contract='Active builder appends actual affine history frames, advances revision/day, then evaluates original reference per active node at end_day,tolerance2e-15,with its candidate frameindices. It writes the actual result into common_reference and finally verifies localready. Provider receives this local candidate and directly calls GP using the same config and candidateindices. GP re-evaluates the exact same raw query; its published-reference gate checks actual result against common_reference. Source equation reads epoch/config/node/referencevolume and chronological source/geometry frames; common_reference numeric values are not source integrand inputs. Global historyready is still a precondition. Candidate builder subsequently writing common_reference does not alter source pieces, positive summation order or error calculation. Observed result and error integerwords exact in every paired original full/fine/FD/progress query, with identical paid query work.',
        minimal_contract='An optional opaque fresh-reference receipt or batch must be minted only inside a successful original native source evaluation/build path, retaining the actual reference,error,constantgeometry and sourcework. Bind exact config arrays/rule/identities,tolerance,node,query_day,lineage/revision/epoch/activation/referencevolume,full relevant chronological frame values and exact frameindices. Retain the original history/candidate ready and every contact/head/stock/geometry/source gate. Require current candidate common_reference(node) words to equal the minted actual result; do not treat stored common_reference as proof. Bind to the current physical-proposal scratch and paid construction prefix, consume only once, charge mint/binding/lookups and keep original fresh evaluation on absent/mismatched receipt with alreadypaid work retained. Real budget exhaustion must refuse. No accepted/native fields, clock/flux cache, cross-proposal work sharing or source approximation. Multiple active nodes require a correctly paid batch lifecycle after all builder reference queries; a last-query-only token cannot silently qualify earlier nodes after intervening work.',
        required_controls='Before integration: original fresh versus receipt physical fields/errorwords exact; changed source identity/config/indices/frame/head-related contact/lineage/revision/day/epoch/M/common_reference and wrongowner/node reject or use fresh fallback as appropriate; missing/forged/stale/replayed/consumed receipt cannot supply values. Constructor/consumer exactbudget controls and failed-batch atomicity. Actual6thproposal and one32stepselectedroute, unchanged16stependpoint, active/macrofree/static/grown/phase/refusal/ownnative/directretry guards underO0/O2 and unchanged20k/64/256/20seconds. No assumption that this optimization will complete the route.',
        limitation='This is an exact-source duplicate-query and source-code contract proof, not an implemented receipt, a budget-saving admission or a new independent full-flux/ODE certificate. Source clock cannot be trusted simply because a candidate isready. Initial private diagnostic compile omitted a kind symbol; corrected diagnostic uses selected_int_kind without changing public modulebytes; no model ran from that failed compile. DefaultOFF, RouteC, originalday66UNKNOWN and fullmigration open.',
        original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status']);print('paired',profiles['O0']['paired_query_count'])
if __name__=='__main__':run()
