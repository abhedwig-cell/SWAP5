"""Independently read original heat/Snow mean contexts without model execution."""
from contextlib import ExitStack
from pathlib import Path
from decimal import Decimal,localcontext
import hashlib,io,json,re,sys,zipfile
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from explicit_bottom9_archive_science import ReadView
from implicit_ria12_science import observe
from implicit_ria12_archive_science import controls,transactions
from implicit_ria12_noheat_transaction_science import observe as endpoints
from implicit_ria12_noheat_capture import source as source_capture
from implicit_hydraulic_state_portable_source import sdk as verify_sdk
from implicit_ria12_means_capture import controller
BASE='574d6fa2952fde87cec6157cd7bf401f3a1e1ab8'
RAW='65ce8a454e5355c4ebeadc0f9f6376fa901092876b79dfc11f1d9e0c5aaf550b'
PRODUCER='ba393f85a8f49306400bc659acb732907db7ecae'
CASES=('water-snow0','water-snow1','cde-snow0','cde-snow1')
SHA=lambda b:hashlib.sha256(b).hexdigest()

def audit(proof):
    reports=[];pairs={};negative=[]
    with ExitStack() as stack:
        original=Archive(GitArchiveSource(R,BASE),'IMPLICIT_RIA12_STATE20_WINDOWS_RAW_V1',stack)
        assert original.record['sha256']==RAW
        sdk=Archive(GitArchiveSource(R,BASE),'CLOSED_DEFAULT_CALENDAR_STATE14_ORIGINAL_MIXED_J_SDK_RAW_V5',stack)
        assert sdk.record['sha256']=='0fb81e6854395c858153dd9efd33e34b5c48b79a7c9f1d964ecf909ab967271e' and sdk.record['all_O0_provider_claimed'] is False
        store=Archive(proof,'IMPLICIT_RIA12_MEANS22_THERMAL_WINDOWS_RAW_V1',stack)
        assert store.record['actual_scientific_producer']==PRODUCER
        capture=source_capture(store,stack,PRODUCER,'observations/implicit-ria12-means22-thermal-current-source-v1')
        capture.update(controller(store,stack,PRODUCER,'observations/implicit-ria12-means22-thermal-controller-source-v1'))
        manifest=json.loads(store.get('observations/implicit-ria12-means22-thermal-inputs-v1/SOURCE.json'))
        assert manifest['accepted_input_source']==BASE and manifest['accepted_input_archive_sha256']==RAW
        selected={v['case']:v for v in manifest['records']}
        assert len(selected)==20 and {(v['original_case'],v['mean']) for v in selected.values()}=={(case,m) for case in CASES for m in range(2,7)}
        for opt in ['O0','O2']:
            root='observations/implicit-ria12-means22-thermal-Windows-'+opt+'-v1'
            batch=json.loads(store.get(root+'/BATCH.json'))
            assert batch['status']=='FAILED_ORIGINAL_THERMAL_MEANS_BATCH_NOT_QUALIFIED'
            assert batch['actual_source']==PRODUCER and {v['case'] for v in batch['contexts']}==set(selected)-{'cde-snow1-mean6'}
            for case,item in sorted(selected.items()):
                mean=item['mean'];base=item['original_case']
                assert case==base+'-mean'+str(mean)
                profile=root+'/current/'+case;compiled='compiled/closure22-implicit-ria12-thermal-means-'+opt+'-v1/'+case+'/bundle'
                inputs='observations/implicit-ria12-means22-thermal-inputs-v1/'+case
                if case=='cde-snow1-mean6':
                    failed=json.loads(store.get(profile+'/RESULT.json'));build=json.loads(store.get(compiled+'/BUILD.json'))
                    assert failed['status']=='FAILED_ACTUAL_IMPLICIT_RIA12_COMPOSITION_NOT_QUALIFIED' and failed['actual_binary_producer_source']==PRODUCER
                    assert SHA(store.get(compiled+'/BUILD.json'))==failed['actual_BUILD_sha256']
                    verify_sdk(sdk,build['identity'])
                    for role,digest in build['executable_sha256'].items():assert SHA(store.get(compiled+'/day_'+role+'.exe'))==digest
                    raw=store.get(profile+'/trajectory/daily.jsonl');assert SHA(raw)=='d7a8e0f8257461e5e467793918b7524aacf7fc5731460f214e13ee68a2302ff5'
                    rows=[json.loads(line,parse_float=Decimal) for line in raw.splitlines()]
                    assert len(rows)==7 and all(v['committed'] for v in rows[:6]) and rows[-1]['day']==7 and rows[-1]['committed'] is False
                    assert abs(rows[-1]['independent_residual_cm'])>Decimal('1e-10')
                    assert abs(rows[-1]['integrated_guard_residual_cm'])<Decimal('1e-10')
                    assert not store.get(profile+'/trajectory/original/donor.stderr')
                    prefix='observations/implicit-ria12-state20-inputs-v1/'+base+'/'
                    assert dict(failed['input_inventory'])==build['inputs']
                    for name,digest in build['inputs'].items():
                        before=original.get(prefix+name);after=store.get(inputs+'/'+name);value=before
                        if name=='swap.swp':
                            matches=list(re.finditer(rb'(?mi)^\s*SWKMEAN\s*=\s*1\b',before));assert len(matches)==1
                            pos=matches[0].end()-1;value=before[:pos]+b'6'+before[pos+1:]
                        assert after==value and SHA(after)==digest
                    negative.append(dict(case=case,optimization=opt,accepted_days=6,refused_day=7,original_independent_water_residual_cm=str(rows[-1]['independent_residual_cm']),actual_raw_ledger_sha256=SHA(raw),default_failure_role_preserved=True))
                    continue
                rows,report=observe(ReadView(store,profile),ReadView(store,compiled),ReadView(store,inputs),expected_mean=mean)
                assert report['actual_binary_producer']==report['actual_trajectory_observer']==PRODUCER
                assert report['case']==case and report['optimization']==opt
                build=json.loads(store.get(compiled+'/BUILD.json'));report['original_mixed_SDK_binding']=verify_sdk(sdk,build['identity'])
                for role,digest in build['executable_sha256'].items():assert SHA(store.get(compiled+'/day_'+role+'.exe'))==digest
                prefix='observations/implicit-ria12-state20-inputs-v1/'+base+'/'
                original_names={n[len(prefix):] for n in original.names if n.startswith(prefix)}
                assert set(report['original_input_inventory'])==original_names
                for name,digest in report['original_input_inventory'].items():
                    before=original.get(prefix+name);after=store.get(inputs+'/'+name);expected=before
                    if name=='swap.swp':
                        matches=list(re.finditer(rb'(?mi)^\s*SWKMEAN\s*=\s*1\b',expected));assert len(matches)==1
                        pos=matches[0].end()-1;expected=expected[:pos]+str(mean).encode()+expected[pos+1:]
                        assert len(before)==len(after) and sum(a!=b for a,b in zip(before,after))==1
                    assert after==expected and SHA(after)==digest
                with localcontext() as context:
                    context.prec=80;flow=[sum(row['external_flux_cm'][i] for row in rows) for i in range(16)]
                    total=sum(rows[0]['stock_start_cm'])-sum(rows[-1]['stock_end_cm'])+sum(flow[:7])-sum(flow[7:])
                report['budgets']['full_period_water_residual_cm_measured']=str(total)
                report['budgets']['new_global_water_acceptance_limit_invented']=False
                native=controls(store,root+'/native-'+case,SHA(store.get(compiled+'/BUILD.json')))
                transaction=transactions(store,root+'/transactions-'+case,store,profile)
                complete=endpoints(ReadView(store,profile),ReadView(store,root+'/transactions-'+case))
                raw=store.get(profile+'/trajectory/daily.jsonl');states={}
                for day in [1,2,3,14,15,16,17,32,33,34,35]:
                    with zipfile.ZipFile(io.BytesIO(store.get(profile+f'/trajectory/accepted-column-1-day-{day}.zip'))) as z:
                        states[day]={name:z.read(name) for name in ['macro.bin','result.end']}
                if case in pairs:assert pairs[case]==(raw,states),'Original heat/Snow O0/O2 bytes differ: '+case
                else:pairs[case]=(raw,states)
                reports.append(dict(science=report,native=native,transactions=transaction,complete_endpoints=complete))
                print('THERMAL_ARCHIVE_CONTEXT_PASS',opt,case,flush=True)
    assert len(reports)==38 and len(pairs)==19 and len(negative)==2
    return dict(status='THIRTYEIGHT_ORIGINAL_THERMAL_SNOW_MEAN_CONTEXTS_ARCHIVE_SCIENCE_PASS_TWO_DAY7_FAILURES_PRESERVED_NOT_ADMITTED',contexts=reports,actual_source_capture=capture,primary_days=1330,exact_cold_windows=114,native_own_positives=38,compiled_native_refusals=760,public_transactions=38,original_day7_refusals=negative,original_O0_O2_ledgers_and_eleven_native_pairs_exact=True,global_water_below_1e10_claimed=False,compiler_executions=0,model_executions=0,canonical_admission=False)

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--proof',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    q=audit(a.proof);a.output.write_bytes((json.dumps(q,indent=2)+'\n').encode());print(q['status'],flush=True)
