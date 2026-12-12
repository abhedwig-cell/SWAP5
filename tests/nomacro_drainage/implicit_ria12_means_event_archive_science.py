"""Read the two actual explicit-event trajectories and unchanged original inputs."""
from contextlib import ExitStack
from pathlib import Path
from decimal import localcontext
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
RAW_SOURCE='6e6db80ef4cae48b14ae61ac197173bed7e62705'
PRODUCER='793ef14415ffbb7d9ff9bed6a148702c0d14ec33'
POLICY='original-adaptive-event-closure-v1'
SHA=lambda b:hashlib.sha256(b).hexdigest()

def audit(proof):
    reports=[];paired=None;case='cde-snow1-mean6'
    with ExitStack() as stack:
        original=Archive(GitArchiveSource(R,BASE),'IMPLICIT_RIA12_STATE20_WINDOWS_RAW_V1',stack)
        assert original.record['sha256']=='65ce8a454e5355c4ebeadc0f9f6376fa901092876b79dfc11f1d9e0c5aaf550b'
        inputs=Archive(GitArchiveSource(R,RAW_SOURCE),'IMPLICIT_RIA12_MEANS22_THERMAL_WINDOWS_RAW_V1',stack)
        sdk=Archive(GitArchiveSource(R,BASE),'CLOSED_DEFAULT_CALENDAR_STATE14_ORIGINAL_MIXED_J_SDK_RAW_V5',stack)
        assert sdk.record['sha256']=='0fb81e6854395c858153dd9efd33e34b5c48b79a7c9f1d964ecf909ab967271e'
        store=Archive(proof,'IMPLICIT_RIA12_MEANS22_EVENT_WINDOWS_RAW_V3',stack)
        assert store.record['actual_scientific_producer']==PRODUCER and store.record['default_original_day7_failures_preserved'] is True
        capture=source_capture(store,stack,PRODUCER,'observations/implicit-ria12-means22-event-current-source-v3')
        capture.update(controller(store,stack,PRODUCER,'observations/implicit-ria12-means22-event-controller-v3'))
        folder='observations/implicit-ria12-means22-thermal-inputs-v1/'+case
        for opt in ['O0','O2']:
            root='observations/implicit-ria12-means22-event-Windows-'+opt+'-v3'
            profile=root+'/current/'+case;compiled='compiled/closure22-implicit-ria12-event-'+opt+'-v3/'+case+'/bundle'
            batch=json.loads(store.get(root+'/BATCH.json'))
            assert batch['status']=='EXPLICIT_ORIGINAL_EVENT_CLOSURE_SNOW_CDE_MEAN6_FULL35_COLD_NATIVE_PUBLIC_AND_DAILY_BUDGET_PASS_NOT_ADMITTED'
            assert batch['actual_source']==PRODUCER and batch['explicit_time_step_policy']==POLICY and batch['automatic_fallback'] is False
            rows,report=observe(ReadView(store,profile),ReadView(store,compiled),ReadView(inputs,folder),expected_mean=6)
            assert report['actual_binary_producer']==report['actual_trajectory_observer']==PRODUCER and report['optimization']==opt
            build=json.loads(store.get(compiled+'/BUILD.json'));q=json.loads(store.get(profile+'/RESULT.json'))
            assert q['time_step_policy']==build['identity']['time_step_policy']==POLICY
            assert build['identity']['time_event_closure']['audit_id']=='TIME-EVENT-CLOSURE-01'
            verify_sdk(sdk,build['identity'])
            for role,digest in build['executable_sha256'].items():assert SHA(store.get(compiled+'/day_'+role+'.exe'))==digest
            source=store.get(compiled+'/timecontrol.f90').replace(b'\r\n',b'\n')
            assert source.count(b'      if (dt+dtCrit > dtevent) then')==1 and b'      if (dt > dtevent) then' not in source
            source=store.get(compiled+'/headcalc.f90').replace(b'\r\n',b'\n')
            assert source.count(b'if(abs(terminal_water_residual())>1d-10)flnonconv=.true.')==1
            for name,digest in report['original_input_inventory'].items():
                before=original.get('observations/implicit-ria12-state20-inputs-v1/cde-snow1/'+name);after=inputs.get(folder+'/'+name);value=before
                if name=='swap.swp':
                    matches=list(re.finditer(rb'(?mi)^\s*SWKMEAN\s*=\s*1\b',before));assert len(matches)==1
                    pos=matches[0].end()-1;value=before[:pos]+b'6'+before[pos+1:]
                assert after==value and SHA(after)==digest
            with localcontext() as context:
                context.prec=80;flow=[sum(row['external_flux_cm'][i] for row in rows) for i in range(16)]
                total=sum(rows[0]['stock_start_cm'])-sum(rows[-1]['stock_end_cm'])+sum(flow[:7])-sum(flow[7:])
            report['budgets'].update(full_period_water_residual_cm_measured=str(total),new_global_water_acceptance_limit_invented=False)
            native=controls(store,root+'/native-'+case,SHA(store.get(compiled+'/BUILD.json')))
            tx=transactions(store,root+'/transactions-'+case,store,profile)
            complete=endpoints(ReadView(store,profile),ReadView(store,root+'/transactions-'+case))
            raw=store.get(profile+'/trajectory/daily.jsonl');states={}
            for day in [1,2,3,14,15,16,17,32,33,34,35]:
                with zipfile.ZipFile(io.BytesIO(store.get(profile+f'/trajectory/accepted-column-1-day-{day}.zip'))) as z:states[day]={name:z.read(name) for name in ['macro.bin','result.end']}
            if paired is not None:assert paired==(raw,states)
            else:paired=(raw,states)
            reports.append(dict(science=report,native=native,transactions=tx,complete_endpoints=complete))
    return dict(status='TWO_ORIGINAL_EXPLICIT_EVENT_FULL35_ARCHIVE_CONTEXTS_PASS_DEFAULT_FAILURES_PRESERVED_NOT_ADMITTED',contexts=reports,actual_source_capture=capture,primary_days=70,exact_cold_windows=6,native_own_positives=2,compiled_native_refusals=40,public_transactions=2,original_O0_O2_ledgers_and_eleven_native_pairs_exact=True,thermal_global_water_below_1e10_claimed=False,compiler_executions=0,model_executions=0,canonical_admission=False)

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--proof',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();q=audit(a.proof);a.output.write_bytes((json.dumps(q,indent=2)+'\n').encode());print(q['status'],flush=True)
