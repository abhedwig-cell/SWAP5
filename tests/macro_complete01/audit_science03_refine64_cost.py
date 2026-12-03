"""Read-only work decomposition and exact repeated SAT-column evidence."""
import json
from pathlib import Path
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'refine64-cost'

def run():
    profiles={}
    for opt in ('O0','O2'):
        r=json.loads((RAW/(opt+'-result.json')).read_text())
        assert r['public_module_bytes_exact'] and r['refusal_bytes_exact']
        assert r['trial']['returncode']==0 and r['trial']['seconds']<20
        rows=[l.split() for l in r['trial']['stderr'].splitlines() if l.lstrip().startswith('COST_')]
        queries=[v for v in rows if v[0]=='COST_QUERY'];current=[v for v in rows if v[0]=='COST_CURRENT'];exchange=[v for v in rows if v[0]=='COST_EXCHANGE']
        preflight=next(v for v in rows if v[0]=='COST_PREFLIGHT');final=next(v for v in rows if v[0]=='COST_FINAL')
        assert list(map(int,preflight[1:3]))==[2,1725] and preflight[3:]==['F','boundary-root-not-bracketed']
        assert list(map(int,final[1:7]))==[2,1725,18274,7,14,4]
        assert len(queries)==len(current)==len(exchange)==15
        assert all(int(v[1])==225 and v[3]=='T' for v in current)
        assert all(v[4:6]==['1','T'] for v in exchange[:-1]) and exchange[-1][4:6]==['2','F']
        sat_columns=[]
        for normal in (0,3,6,9):
            base=queries[normal];perturbed=queries[normal+2]
            assert base[3]==perturbed[3] and base[5:]==perturbed[5:] and base[4]!=perturbed[4]
            assert exchange[normal][7:]==exchange[normal+2][7:]
            sat_columns.append(dict(base=base,perturbed=perturbed,base_source=exchange[normal],perturbed_source=exchange[normal+2]))
        assert queries[12][3:]==queries[13][3:]==queries[14][3:]
        setup=sum(int(v[2]) for v in rows if v[0].startswith('COST_SETUP_'))
        current_cost=sum(int(v[1]) for v in current);exchange_cost=sum(int(v[2]) for v in exchange)
        assert setup==1651 and current_cost==3375 and exchange_cost==12988
        # Provider setup has94other frame/index/shape charges before the three logs.
        overhead=18274-1745-current_cost-exchange_cost;assert overhead==166
        profiles[opt]=dict(rows=rows,setup_total=1745,current_reference_cost=current_cost,growing_exchange_cost=exchange_cost,
            remaining_provider_cost=overhead,preflight_cost=1725,pre_geometry_cost=2,physical_reported_work=20001,
            candidate_queries=15,completed_sources=14,rate_calls=7,jacobian_calls=4,saturated_fd_columns=sat_columns,
            repeated_final_pressure_water=queries[12][3:],native_owner_sha256=r['native_owner_sha256'])
    assert profiles['O0']==profiles['O2']
    result=dict(status='REFINE64_STEP12_READ_ONLY_COST_AND_SAT_FD_DEPENDENCIES_QUALIFIED',profiles=profiles,
        result='True work refusal, not iteration divergence or an active saturation root failure. Physical accounting2+1725+18274=20001 includes preflight and all native source calls. Ordinary mixed provider ran four Jacobians,14completed source evaluations and failed on the15th; mandatory fresh final source was not waived. Independent native refusal bytes and public diagnostic module bytes exact.',
        contract_scope='Four lower SAT finite-difference columns preserve both theta values, upper head and measured active upper source/reference exactly. Existing active candidate builder depends on geometry, end time, theta and stock inventory, not directly on the perturbed lower SAT head. This motivates a restricted same-proposal reuse contract; does not yet prove all eligibility guards, identical reconstructed storage view or unchanged native trajectory under an implementation.',
        limitations='No numerical optimization implemented in this block. No complete64trajectory, global convergence, general boundary/source/GWL/geometry equivalence or originalday66admission.',
        original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])

if __name__=='__main__':run()
