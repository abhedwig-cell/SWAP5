"""Independently read original NoHeat full-period, native and transaction bytes."""
from contextlib import ExitStack
from pathlib import Path
import hashlib,io,json,re,subprocess,zipfile
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from explicit_bottom9_archive_science import ReadView
from implicit_ria12_noheat_period_science import observe
from implicit_ria12_archive_science import controls,transactions
from implicit_ria12_noheat_capture import portable as portable_capture,source as source_capture
from implicit_ria12_noheat_reuse import verify as early_guard_reuse

R=Path(__file__).resolve().parents[2]
PARENT='ac6721b1c9b1303e2e7643352400415ff8489cc6'
INPUT='4a1ffad231cf2421ba13d57bbc3b99110f84af31cb166414d8636e537726db57'
PRODUCER='32d860d6da581011a8b2e80b98834b17eda369d6'
SHA=lambda raw:hashlib.sha256(raw).hexdigest()
git=lambda *args:subprocess.check_output(['git',*args],cwd=R)


def audit(proof,platform):
    assert platform in ['Windows','Ubuntu'];reports=[];pairs={};captures=[];negative=[]
    with ExitStack() as stack:
        original=Archive(GitArchiveSource(R,PARENT),'RIA12_CORRECTED_KSAT_INPUTS_V1',stack)
        assert original.record['sha256']==INPUT
        windows=Archive(proof,'IMPLICIT_RIA12_NOHEAT_STATE21_WINDOWS_RAW_V1',stack) if platform=='Windows' else None
        if windows:
            assert windows.record['primary_contexts']==32
            assert windows.record['default_failed_full_period_contexts']==2 and windows.record['default_clock_resolution_failures']==1
            selected={(v['case'],v['optimization']):v for v in windows.record['qualified_current_profiles']}
            assert len(selected)==32
            for prefix,producer in [('implicit-ria12-noheat-state21-current-source-v1','582a447e6e824a49aa365559c73b7bff6342d4d3'),('implicit-ria12-noheat-state21-precision-current-source-v1','82a75884aaf08bfe99c621afa779fe4a0f08b168')]:
                captures.append(source_capture(windows,stack,producer,'observations/'+prefix))
        for opt in ['O0','O2']:
            store=windows or Archive(proof,'IMPLICIT_RIA12_NOHEAT_STATE21_FIRST_UBUNTU_'+opt+'_ORIGINAL_V1',stack)
            if platform=='Ubuntu':
                assert store.record['actual_scientific_producer']==PRODUCER
                captures.append(portable_capture(store,stack,PRODUCER))
                batch=json.loads(store.get('application/BATCH.json'))
                assert batch['status']=='SIXTEEN_ACTUAL_NOHEAT_DEFAULT_OR_EXPLICIT_PRECISION_FULL35_COLD_NATIVE_EXTERNAL_AND_INDEPENDENT_PASS_NOT_ADMITTED'
                assert batch['actual_source']==PRODUCER and batch['full_primary_days']==560 and batch['exact_cold_windows']==48
            for case in sorted({n.split('/')[0] for n in original.names if n.endswith('/swap.swp')}):
                precision=case in ['water-wet-primary-top','cde-wet-primary-top'];kind=case.split('-')[0]
                if windows:
                    item=selected[(case,opt)];assert item['explicit_precision']==precision
                    profile='observations/'+item['profile'];q=json.loads(store.get(profile+'/RESULT.json'))
                    root=q['build_root'].replace('\\','/').rstrip('/').split('/')[-2:]
                    assert root[0].startswith('closure21-implicit-ria12-noheat-') and root[1]=='bundle'
                    compiled='compiled/'+'/'.join(root);inputs='observations/implicit-ria12-noheat-state21-inputs-v1/'+case
                    native='observations/implicit-ria12-noheat-state21-'+(f'precision-native-{kind}-{opt}-v1' if precision else f'native-{case}-{opt}-v2')
                    tx='observations/implicit-ria12-noheat-state21-'+(f'precision-transactions-{kind}-{opt}-v1' if precision else f'transactions-{case}-{opt}-v1')
                    assert SHA(store.get(profile+'/RESULT.json'))==item['profile_sha256']
                    if not precision:early_guard_reuse(q['actual_binary_producer_source'],'582a447e6e824a49aa365559c73b7bff6342d4d3')
                    else:
                        assert q['actual_binary_producer_source']=='82a75884aaf08bfe99c621afa779fe4a0f08b168'
                        captured=json.loads(store.get('observations/implicit-ria12-noheat-state21-precision-current-source-v1/RESULT.json'))
                        metadata=json.loads(store.get(compiled+'/BUILD.json'))
                        assert metadata['identity']['ria12_water_polish_source']==captured['members']['app/hybrid_water/ria12_water_polish.py']['sha256']
                else:
                    profile='application/current/'+case;compiled='compiled/'+case+'/bundle';inputs='application/inputs/'+case
                    native='application/native-'+case;tx='application/transactions-'+case
                rows,report=observe(ReadView(store,profile),ReadView(store,compiled),ReadView(store,inputs),precision=precision)
                assert report['case']==case and report['optimization']==opt
                if not windows:assert report['actual_binary_producer']==report['actual_trajectory_observer']==PRODUCER
                for name,digest in report['original_input_inventory'].items():
                    before=original.get(case+'/'+name);after=store.get(inputs+'/'+name);assert SHA(after)==digest
                    if name=='swap.swp':
                        matches=list(re.finditer(rb'(?m)^\s*SWKIMPL\s*=\s*0\b',before));assert len(matches)==1;pos=matches[0].end()-1
                        assert after==before[:pos]+b'1'+before[pos+1:]
                    else:assert before==after
                digest=SHA(store.get(compiled+'/BUILD.json'));native_report=controls(store,native,digest);tx_report=transactions(store,tx,store,profile)
                raw=store.get(profile+'/trajectory/daily.jsonl')
                with zipfile.ZipFile(io.BytesIO(store.get(profile+'/trajectory/accepted-column-1-day-35.zip'))) as z:state={n:z.read(n) for n in ['macro.bin','result.end']}
                if case in pairs:assert pairs[case]==(raw,state),'O0/O2 original ledger or complete native mismatch: '+case
                else:pairs[case]=(raw,state)
                reports.append(dict(science=report,native=native_report,transactions=tx_report))
        if windows:
            classification=json.loads(windows.get('observations/IMPLICIT_RIA12_NOHEAT_STATE21_DEFAULT_WINDOWS_GLOBAL_CLASSIFICATION_V1.json'))
            failed=[v for v in classification['full_periods'] if not v['full_period_water_PASS']];assert len(failed)==2
            for item in failed:
                profile='observations/'+item['actual_raw_profile'].replace('\\','/').rstrip('/').split('/')[-1]
                q=json.loads(windows.get(profile+'/RESULT.json'));compiled='compiled/'+'/'.join(q['build_root'].replace('\\','/').rstrip('/').split('/')[-2:])
                try:observe(ReadView(windows,profile),ReadView(windows,compiled),ReadView(windows,'observations/implicit-ria12-noheat-state21-inputs-v1/'+item['case']))
                except AssertionError as error:
                    assert 'Existing NoHeat full-period water limit exceeded:' in str(error)
                    negative.append(dict(case=item['case'],optimization=item['optimization'],original_period_water_refusal=str(error)))
                else:raise AssertionError('Retained default wet CDE period incorrectly accepted')
            clock='observations/implicit-ria12-noheat-state21-water-wet-primary-top-O0-v3'
            q=json.loads(windows.get(clock+'/RESULT.json'));assert q['status']=='FAILED_ACTUAL_IMPLICIT_RIA12_COMPOSITION_NOT_QUALIFIED'
            assert len(windows.get(clock+'/trajectory/daily.jsonl').splitlines())==6
            assert b'ERROR STOP Implicit original retry reached clock resolution' in windows.get(clock+'/trajectory/original/donor.stderr')
            negative.append(dict(case='water-wet-primary-top',optimization='O0',accepted_days_before_clock_failure=6,failed_default_role_preserved=True))
        assert len(reports)==32
    return dict(status='THIRTYTWO_ORIGINAL_NOHEAT_FULL35_INPUT_BUDGET_NATIVE_AND_TRANSACTION_CONTEXTS_PASS_NOT_ADMITTED',platform=platform,contexts=reports,actual_source_captures=captures,retained_original_default_failures=negative,primary_days=1120,exact_cold_windows=96,native_own_positives=32,compiled_native_refusals=640,public_transactions=32,O0_O2_original_raw_ledgers_and_complete_native_exact=True,default_wet_failures_not_relabelled=True,compiler_executions=0,model_executions=0,canonical_admission=False)


if __name__=='__main__':
    import argparse,sys
    sys.path.insert(0,str(R/'app/hybrid_water'))
    p=argparse.ArgumentParser();p.add_argument('--proof',type=Path,required=True);p.add_argument('--platform',choices=['Windows','Ubuntu'],required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    result=audit(a.proof,a.platform);a.output.write_bytes((json.dumps(result,indent=2)+'\n').encode());print(result['status'],a.platform,flush=True)
