"""Independent Decimal read of strict-prefix and paired-boundary diagnostics."""
import argparse,copy,json,re
from decimal import Decimal as D, localcontext
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H


def rows(text, prefix):
    return [line.split()[1:] for line in text.splitlines() if line.startswith(prefix)]


def refusal(q):
    last=q['commands'][-1]
    assert last['censored'] and last['returncode'] is None
    assert q['day_return_count']==8 and not q['normal_completion']
    assert not q['science_qualified'] and not q['whole_SWAP_energy_qualified']


def decomposition(bottom, rejects):
    assert len(bottom)==len(rejects)==12
    result=[]
    for fields, rejection in zip(bottom,rejects):
        x=list(map(D,fields));r=rejection
        assert len(x)==9 and r[2]=='33' and r[3:5]==['F','F']
        time,step,rsum,last_storage,interface,external,residual,theta,head=x
        assert (time,step,residual)==tuple(D(r[i]) for i in [5,6,8])
        assert last_storage==external==0 and head==D('-1005') and theta>0
        assert interface<0 and abs(rsum)<D('2e-16')
        delta=residual-(rsum+last_storage+interface-external)
        # A separate reading tolerance for the printed telescoping identity,
        # not a change to any scientific balance/solver acceptance threshold.
        assert abs(delta)<D('1e-18')
        assert D(r[7])+residual < -D('1e-10')*(time-D(37264)+step)
        assert D(r[10])==D(r[11])==0  # actual initial/final pond
        result.append(dict(time=str(time),step_days=str(step),
            summed_Richards_residual_cm=str(rsum),last_node_storage_change_cm=str(last_storage),
            original_internal_bottom_outflow_signed_cm=str(interface),
            prescribed_external_bottom_amount_cm=str(external),actual_all_node_residual_cm=str(residual),
            telescoping_difference_cm=str(delta),
            current_fractional_day_mass_guard_rejects=True))
    return result


def run(work,out):
    assert not git('status','--porcelain');actor=git('rev-parse','HEAD').decode().strip()
    root=work/'science115-current-strict-candidate-raw-v5'
    q=json.loads((root/'CURRENT_OBSERVATION115.json').read_bytes());refusal(q)
    reports={};stdout={}
    for label,folder,filename in [('strict',root,'CURRENT_OBSERVATION115.json'),
      ('day9',work/'science115-current-day9-observer-raw-v6','DAY9_OBSERVATION115.json'),
      ('bottom',work/'science115-current-bottom-observer-raw-v7','DAY9_OBSERVATION115.json')]:
        z=json.loads((folder/filename).read_bytes());reports[label]=z
        for cmd in z['commands']:
            for key in ['stdout','stderr']:
                p=folder/cmd[key]['path'];assert len(p.read_bytes())==cmd[key]['bytes'] and H(p.read_bytes())==cmd[key]['sha256']
        stdout[label]=(folder/z['commands'][-1]['stdout']['path']).read_text()
    assert reports['bottom']['commands'][-1]['returncode']==1
    assert not reports['bottom']['commands'][-1]['censored']
    assert reports['bottom']['commands'][-1]['stderr']['bytes']>0
    assert rows(stdout['day9'],'CURRENT115_REJECT')==rows(stdout['bottom'],'CURRENT115_REJECT')
    assert rows(stdout['day9'],'CURRENT115_ENTRY')==rows(stdout['bottom'],'CURRENT115_ENTRY')
    before=rows(stdout['strict'],'HYBRID_SNOW_SOIL_RECEIPT')
    assert len(before)==8 and all(abs(D(x[-1]))<=D('1e-10') for x in before)
    budget=rows(stdout['strict'],'HYBRID_BUDGET_RETRIES')
    assert len(budget)==8 and all(abs(D(x[-1]))<=D('1e-10') for x in budget)
    with localcontext() as c:
        c.prec=80
        bottom=rows(stdout['bottom'],'CURRENT115_BOTTOM');rejects=rows(stdout['bottom'],'CURRENT115_REJECT')
        findings=decomposition(bottom,rejects)
    # Complete inverses are read directly, without calling the candidate emitters.
    body=(work/'science115-current-strict-seed-O2-v5/headcalc.f90').read_bytes()
    inv=q['complete_numerical_inverse'];assert H(body)==inv['generated_sha256']
    for edit in reversed(inv['edits']):
        a,b=[edit[k].encode('cp1252') for k in ['before','after']]
        assert body.count(b)==1;body=body.replace(b,a,1)
    assert H(body)==inv['strict_parent_sha256']
    assert body.count(b'projected_water_residual()')==2
    assert body.count(b'.NOT.fldtmin.or.(swmacro==0.and.swkimpl==0)')==1
    controls=[]
    bad=copy.deepcopy(q);bad['commands'][-1]['censored']=False
    try:refusal(bad)
    except AssertionError:controls.append('censored_period_cannot_be_completion')
    else:raise AssertionError('Censor role erased')
    bad=copy.deepcopy(bottom);bad[0][4]='0'
    try:decomposition(bad,rejects)
    except AssertionError:controls.append('omitted_internal_bottom_flux_refused')
    else:raise AssertionError('Internal flux omitted')
    bad=copy.deepcopy(bottom);bad[0][5]=bad[0][4]
    try:decomposition(bad,rejects)
    except AssertionError:controls.append('replacement_of_prescribed_external_flux_refused')
    else:raise AssertionError('External flux substituted')
    r=dict(status='INDEPENDENT_CURRENT_STRICT_CENSOR_AND_ORIGINAL_PAIRED_BOUNDARY_MISMATCH_READ',
      actual_reader_source=actor,report_hashes={label:H(json.dumps(z,sort_keys=True).encode()) for label,z in reports.items()},
      strict_completed_day_prefix=8,full_period_censored=True,
      eight_original_daily_soil_pond_receipts_within_existing_1e_10_cm=True,
      observer_before_new_bottom_telemetry_rejects_and_entries_exact=True,
      complete_current_parent_inverse_exact=True,existing_current_reset_and_two_mass_guards_literal=True,
      independent_decimal_bottom_decompositions=findings,semantic_negative_controls=controls,
      interpretation='At the observed day9 refusals the original fixed last-node head drives internal flow into a fixed last-node water store, while prescribed external QBOT9 remains zero. The internal/external mismatch, not failure to solve the 33-node Newton system, accounts for the current all-node residual. The exact negative input therefore cannot be promoted merely by removing exponential overflow. No general Gardner rejection, original field equivalence or whole-period pond finding is inferred.',
      original_reference_negative_role_preserved=True,original_pressure_and_flux_tables_changed=False,
      default_production_selected=False,scientific_equivalence='NOT_QUALIFIED',whole_SWAP_energy_qualified=False,
      model_executions=0,compiler_executions=0,excluded_pair_actual_selections=0)
    out.write_text(json.dumps(r,indent=2,allow_nan=False)+'\n')
    print(json.dumps({k:r[k] for k in ['status','strict_completed_day_prefix','semantic_negative_controls','scientific_equivalence']}))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();run(a.work,a.output)
