"""Read original mean-family ledgers, inputs, cold native and public transactions."""
from contextlib import ExitStack
from pathlib import Path
import hashlib,io,json,re,subprocess,sys,zipfile
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from explicit_bottom9_archive_science import ReadView
from implicit_ria12_noheat_period_science import observe
from implicit_ria12_archive_science import controls,transactions
from implicit_ria12_noheat_transaction_science import observe as endpoints
from implicit_ria12_noheat_capture import source as source_capture
from implicit_ria12_means_inputs import BASE,RAW,CASES
from implicit_hydraulic_state_portable_source import sdk as verify_sdk
from implicit_ria12_means_capture import controller
SHA=lambda b:hashlib.sha256(b).hexdigest()
PRODUCER='f30df293a4e20a8ddbb358a5517b28011048b373'

def audit(proof):
    reports=[];pairs={}
    with ExitStack() as stack:
        original=Archive(GitArchiveSource(R,BASE),'RIA12_CORRECTED_KSAT_INPUTS_V1',stack)
        assert original.record['sha256']==RAW
        sdk=Archive(GitArchiveSource(R,BASE),'CLOSED_DEFAULT_CALENDAR_STATE14_ORIGINAL_MIXED_J_SDK_RAW_V5',stack)
        assert sdk.record['sha256']=='0fb81e6854395c858153dd9efd33e34b5c48b79a7c9f1d964ecf909ab967271e' and sdk.record['all_O0_provider_claimed'] is False
        store=Archive(proof,'IMPLICIT_RIA12_MEANS22_NOHEAT_WINDOWS_RAW_V1',stack)
        assert store.record['actual_scientific_producer']==PRODUCER
        capture=source_capture(store,stack,PRODUCER,'observations/implicit-ria12-means22-current-source-v1')
        capture.update(controller(store,stack,PRODUCER,'observations/implicit-ria12-means22-controller-source-v1'))
        manifest=json.loads(store.get('observations/implicit-ria12-means22-inputs-v1/SOURCE.json'))
        assert manifest['actual_observer']==BASE and manifest['accepted_input_archive']=='RIA12_CORRECTED_KSAT_INPUTS_V1' and manifest['accepted_input_archive_sha256']==RAW
        selected={v['case']:v for v in manifest['records']}
        assert len(selected)==40 and {(v['original_case'],v['mean']) for v in selected.values()}=={(case,m) for case in CASES for m in range(2,7)}
        for opt in ['O0','O2']:
            root='observations/implicit-ria12-means22-Windows-'+opt+'-v1'
            batch=json.loads(store.get(root+'/BATCH.json'))
            assert batch['status']=='FORTY_ORIGINAL_MEANS2_TO6_FULL35_COLD_NATIVE_PUBLIC_AND_INDEPENDENT_CONTEXTS_PASS_NOT_ADMITTED'
            assert batch['actual_source']==PRODUCER and {v['case'] for v in batch['contexts']}==set(selected)
            for case,item in sorted(selected.items()):
                mean=item['mean'];precision=item['explicit_precision'];base=item['original_case']
                assert precision==base.endswith('wet-primary-top') and case==base+'-mean'+str(mean)
                profile=root+'/current/'+case;compiled='compiled/closure22-implicit-ria12-means-'+opt+'-v1/'+case+'/bundle'
                inputs='observations/implicit-ria12-means22-inputs-v1/'+case
                rows,report=observe(ReadView(store,profile),ReadView(store,compiled),ReadView(store,inputs),precision=precision,expected_mean=mean)
                assert report['actual_binary_producer']==report['actual_trajectory_observer']==PRODUCER
                assert report['case']==case and report['optimization']==opt
                build=json.loads(store.get(compiled+'/BUILD.json'));report['original_mixed_SDK_binding']=verify_sdk(sdk,build['identity'])
                for role,digest in build['executable_sha256'].items():assert SHA(store.get(compiled+'/day_'+role+'.exe'))==digest
                original_names={n[len(base)+1:] for n in original.names if n.startswith(base+'/')}
                assert set(report['original_input_inventory'])==original_names
                for name,digest in report['original_input_inventory'].items():
                    before=original.get(base+'/'+name);after=store.get(inputs+'/'+name);expected=before
                    if name=='swap.swp':
                        for key,old,new in [('SWKIMPL',b'0',b'1'),('SWKMEAN',b'1',str(mean).encode())]:
                            matches=list(re.finditer(rb'(?mi)^\s*'+key.encode()+rb'\s*=\s*'+old+rb'\b',expected));assert len(matches)==1
                            pos=matches[0].end()-1;expected=expected[:pos]+new+expected[pos+1:]
                        assert len(before)==len(after) and sum(a!=b for a,b in zip(before,after))==2
                    assert after==expected and SHA(after)==digest
                native=controls(store,root+'/native-'+case,SHA(store.get(compiled+'/BUILD.json')))
                transaction=transactions(store,root+'/transactions-'+case,store,profile)
                complete=endpoints(ReadView(store,profile),ReadView(store,root+'/transactions-'+case))
                raw=store.get(profile+'/trajectory/daily.jsonl');states={}
                for day in [1,2,3,14,15,16,17,32,33,34,35]:
                    with zipfile.ZipFile(io.BytesIO(store.get(profile+f'/trajectory/accepted-column-1-day-{day}.zip'))) as z:
                        states[day]={name:z.read(name) for name in ['macro.bin','result.end']}
                if case in pairs:assert pairs[case]==(raw,states),'Original O0/O2 bytes differ: '+case
                else:pairs[case]=(raw,states)
                reports.append(dict(science=report,native=native,transactions=transaction,complete_endpoints=complete))
                print('ARCHIVE_CONTEXT_PASS',opt,case,flush=True)
    assert len(reports)==80 and len(pairs)==40
    return dict(status='EIGHTY_ORIGINAL_NOHEAT_MEAN_CONTEXTS_ARCHIVE_SCIENCE_PASS_NOT_ADMITTED',contexts=reports,actual_source_capture=capture,primary_days=2800,exact_cold_windows=240,native_own_positives=80,compiled_native_refusals=1600,public_transactions=80,original_O0_O2_ledgers_and_eleven_native_pairs_exact=True,compiler_executions=0,model_executions=0,canonical_admission=False)

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--proof',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    q=audit(a.proof);a.output.write_bytes((json.dumps(q,indent=2)+'\n').encode());print(q['status'],flush=True)
