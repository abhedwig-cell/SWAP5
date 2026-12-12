"""Read both original Ubuntu mean families and their actual source/SDK custody."""
from contextlib import ExitStack
from pathlib import Path
from decimal import localcontext
import hashlib,io,json,re,subprocess,sys,zipfile
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from explicit_bottom9_archive_science import ReadView
from implicit_ria12_noheat_period_science import observe as noheat
from implicit_ria12_science import observe as thermal
from implicit_ria12_archive_science import controls,transactions
from implicit_ria12_noheat_transaction_science import observe as endpoints
from implicit_ria12_noheat_capture import source as source_capture
from implicit_ria12_means_capture import controller
from implicit_ria12_means_inputs import BASE,RAW,CASES
PRODUCER='d2ff5f7e30ee40ef58ee0eeed99a4665ede0fc3d'
THERMAL_RAW='65ce8a454e5355c4ebeadc0f9f6376fa901092876b79dfc11f1d9e0c5aaf550b'
SHA=lambda b:hashlib.sha256(b).hexdigest()

def audit(proof,optimizations=('O0','O2')):
    assert optimizations in [('O0',),('O2',),('O0','O2')]
    reports=[];captures=[];pairs={}
    with ExitStack() as stack:
        original_noheat=Archive(GitArchiveSource(R,BASE),'RIA12_CORRECTED_KSAT_INPUTS_V1',stack)
        original_thermal=Archive(GitArchiveSource(R,BASE),'IMPLICIT_RIA12_STATE20_WINDOWS_RAW_V1',stack)
        assert original_noheat.record['sha256']==RAW and original_thermal.record['sha256']==THERMAL_RAW
        for opt in optimizations:
            store=Archive(proof,'IMPLICIT_RIA12_MEANS22_FIRST_UBUNTU_'+opt+'_ORIGINAL_V1',stack)
            assert store.record['actual_scientific_producer']==PRODUCER
            captured=source_capture(store,stack,PRODUCER)
            captured.update(controller(store,stack,PRODUCER,'controller-source'))
            workflow='.github/workflows/nomacro-implicit-ria12-means22-ubuntu.yml'
            expected=subprocess.check_output(['git','show',PRODUCER+':'+workflow],cwd=R)
            assert store.get('actual-workflow.yml')==expected
            assert store.get('actual-workflow-git-blob.txt').decode().strip()==hashlib.sha1(b'blob '+str(len(expected)).encode()+b'\0'+expected).hexdigest()
            prepared=json.loads(store.get('original-provider/PREPARED.json'))
            assert prepared['original_model_executions']==prepared['active_macro_executions']==0
            assert prepared['source_archives']['SWAP.ZIP']=='1a2d798994c2990b397f9349317e3a26f40662fbcff55c9ea484dd638af45151'
            for name,digest in prepared['provider_files'].items():assert SHA(store.get('original-provider/'+name))==digest
            assert store.get('actual-compiler.txt') and store.get('actual-compiler-sha256.txt')
            captures.append(captured)
            for family,count,original,authority,root,input_root,build_root,bases,status in [
                ('noheat',40,original_noheat,RAW,'noheat','noheat/inputs','compiled-noheat',CASES,'FORTY_ORIGINAL_MEANS2_TO6_FULL35_COLD_NATIVE_PUBLIC_AND_INDEPENDENT_CONTEXTS_PASS_NOT_ADMITTED'),
                ('thermal',20,original_thermal,THERMAL_RAW,'thermal','thermal-inputs','compiled-thermal',('water-snow0','water-snow1','cde-snow0','cde-snow1'),'TWENTY_ORIGINAL_THERMAL_SNOW_MEANS_FULL35_COLD_NATIVE_EXTERNAL_AND_DAILY_BUDGET_PASS_NOT_ADMITTED')]:
                manifest=json.loads(store.get(input_root+'/SOURCE.json'));assert manifest['accepted_input_archive_sha256']==authority
                selected={v['case']:v for v in manifest['records']}
                assert len(selected)==count and {(v['original_case'],v['mean']) for v in selected.values()}=={(case,m) for case in bases for m in range(2,7)}
                batch=json.loads(store.get(root+'/BATCH.json'));assert batch['status']==status and batch['actual_source']==PRODUCER
                if family=='thermal':assert batch['explicit_event_closure_cases']==['cde-snow1-mean6']
                assert {v['case'] for v in batch['contexts']}==set(selected)
                for case,item in sorted(selected.items()):
                    base=item['original_case'];mean=item['mean'];precision=family=='noheat' and base.endswith('wet-primary-top')
                    assert case==base+'-mean'+str(mean)
                    profile=root+'/current/'+case;compiled=build_root+'/'+case+'/bundle';inputs=input_root+'/'+case
                    args=dict(expected_mean=mean)
                    if family=='noheat':args['precision']=precision
                    rows,report=(noheat if family=='noheat' else thermal)(ReadView(store,profile),ReadView(store,compiled),ReadView(store,inputs),**args)
                    assert report['actual_binary_producer']==report['actual_trajectory_observer']==PRODUCER and report['optimization']==opt
                    if family=='thermal':
                        q=json.loads(store.get(profile+'/RESULT.json'));expected='original-adaptive-event-closure-v1' if case=='cde-snow1-mean6' else 'original-adaptive-day-seed-v1'
                        assert q['time_step_policy']==expected
                        metadata=json.loads(store.get(compiled+'/BUILD.json'));assert metadata['identity']['time_step_policy']==expected
                        if case=='cde-snow1-mean6':
                            assert metadata['identity']['time_event_closure']['audit_id']=='TIME-EVENT-CLOSURE-01'
                            source=store.get(compiled+'/timecontrol.f90').replace(b'\r\n',b'\n');assert source.count(b'      if (dt+dtCrit > dtevent) then')==1
                            source=store.get(compiled+'/headcalc.f90').replace(b'\r\n',b'\n');assert source.count(b'if(abs(terminal_water_residual())>1d-10)flnonconv=.true.')==1
                    prefix=base+'/' if family=='noheat' else 'observations/implicit-ria12-state20-inputs-v1/'+base+'/'
                    names={n[len(prefix):] for n in original.names if n.startswith(prefix)}
                    assert set(report['original_input_inventory'])==names
                    for name,digest in report['original_input_inventory'].items():
                        before=original.get(prefix+name);after=store.get(inputs+'/'+name);value=before
                        if name=='swap.swp':
                            edits=[('SWKIMPL',b'0',b'1')] if family=='noheat' else []
                            for key,old,new in edits+[('SWKMEAN',b'1',str(mean).encode())]:
                                matches=list(re.finditer(rb'(?mi)^\s*'+key.encode()+rb'\s*=\s*'+old+rb'\b',value));assert len(matches)==1
                                pos=matches[0].end()-1;value=value[:pos]+new+value[pos+1:]
                            assert len(before)==len(after) and sum(a!=b for a,b in zip(before,after))==(2 if family=='noheat' else 1)
                        assert after==value and SHA(after)==digest
                    build=json.loads(store.get(compiled+'/BUILD.json'));identity=build['identity']
                    for field,path in [('donor_objects','swap-obj'),('donor_modules','swap-obj'),('ttutil_modules','ttutil-obj')]:
                        assert identity[field]
                        for name,digest in identity[field].items():assert SHA(store.get('original-provider/build/'+path+'/'+name))==digest
                    assert SHA(store.get('original-provider/build/ttutil-obj/libttutil.a'))==identity['ttutil_library']
                    for role,digest in build['executable_sha256'].items():assert SHA(store.get(compiled+'/day_'+role))==digest
                    if family=='thermal':
                        with localcontext() as context:
                            context.prec=80;flow=[sum(row['external_flux_cm'][i] for row in rows) for i in range(16)]
                            total=sum(rows[0]['stock_start_cm'])-sum(rows[-1]['stock_end_cm'])+sum(flow[:7])-sum(flow[7:])
                        report['budgets'].update(full_period_water_residual_cm_measured=str(total),new_global_water_acceptance_limit_invented=False)
                    native=controls(store,root+'/native-'+case,SHA(store.get(compiled+'/BUILD.json')))
                    transaction=transactions(store,root+'/transactions-'+case,store,profile)
                    complete=endpoints(ReadView(store,profile),ReadView(store,root+'/transactions-'+case))
                    raw=store.get(profile+'/trajectory/daily.jsonl');states={}
                    for day in [1,2,3,14,15,16,17,32,33,34,35]:
                        with zipfile.ZipFile(io.BytesIO(store.get(profile+f'/trajectory/accepted-column-1-day-{day}.zip'))) as z:states[day]={name:z.read(name) for name in ['macro.bin','result.end']}
                    key=(family,case)
                    if key in pairs:assert pairs[key]==(raw,states),'Original Ubuntu O0/O2 bytes differ: '+str(key)
                    else:pairs[key]=(raw,states)
                    reports.append(dict(family=family,science=report,native=native,transactions=transaction,complete_endpoints=complete))
                    print('UBUNTU_ARCHIVE_CONTEXT_PASS',opt,family,case,flush=True)
    assert len(reports)==60*len(optimizations) and len(pairs)==60
    return dict(status='ONEHUNDREDTWENTY_ORIGINAL_UBUNTU_MEAN_CONTEXTS_ARCHIVE_SCIENCE_PASS_NOT_ADMITTED' if len(optimizations)==2 else 'SIXTY_ONE_OPTIMIZATION_UBUNTU_MEAN_CONTEXTS_ARCHIVE_SCIENCE_PASS_NOT_PLATFORM_ADMITTED',optimizations=list(optimizations),contexts=reports,actual_source_captures=captures,primary_days=2100*len(optimizations),exact_cold_windows=180*len(optimizations),native_own_positives=60*len(optimizations),compiled_native_refusals=1200*len(optimizations),public_transactions=60*len(optimizations),original_O0_O2_ledgers_and_eleven_native_pairs_exact=len(optimizations)==2,thermal_global_water_below_1e10_claimed=False,compiler_executions=0,model_executions=0,canonical_admission=False)

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--proof',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2']);a=p.parse_args()
    q=audit(a.proof,(a.optimization,) if a.optimization else ('O0','O2'));a.output.write_bytes((json.dumps(q,indent=2)+'\n').encode());print(q['status'],flush=True)
