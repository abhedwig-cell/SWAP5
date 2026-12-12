"""One actual host cohort; preserve genuine first-context producer and streams."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,time
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from active_tillage43 import POLICY
from experimental_project import inventory
SHA=lambda b:hashlib.sha256(b).hexdigest()

def main():
    p=argparse.ArgumentParser()
    for n in ['reference-work','input-root','build-root','output']:p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--completed-profile',type=Path);a=p.parse_args()
    git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
    head=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
    source=json.loads((a.input_root/'SOURCE.json').read_bytes());assert len(source['rows'])==21
    assert a.build_root.is_dir() and not list(a.build_root.iterdir());a.output.mkdir()
    q=dict(status='RUNNING_ACTUAL_TILLAGE_HOST_COHORT_NOT_ADMITTED',actual_source=head,optimization=a.optimization,contexts=[],failures=[],canonical_admission=False)
    save=lambda:(a.output/'BATCH.json').write_text(json.dumps(q,indent=2)+'\n');save();start=time.perf_counter()
    def run(command,label):
        with (a.output/(label+'.stdout')).open('xb') as out,(a.output/(label+'.stderr')).open('xb') as err:
            child=subprocess.run(list(map(str,command)),cwd=R,stdout=out,stderr=err,timeout=420)
        child.check_returncode()
    for item in source['rows']:
        case=item['case'];inputs=a.input_root/case;profile=a.output/(case+'-runtime')
        try:
            assert dict(inventory(inputs))==item['inventory']
            reuse=None
            if a.completed_profile and case=='model1-redist2-calendar-depths3':
                profile=a.completed_profile;raw=(profile/'RESULT.json').read_bytes();prior=json.loads(raw)
                assert prior['status']=='ACTUAL_GENERAL_CALENDAR_TILLAGE_HOST_PHYSICAL_NATIVE_EXACT_COLD_AND_ORIGINAL_OUTPUT_PASS_NOT_ADMITTED' and prior['optimization']==a.optimization
                assert dict(prior['input_inventory'])==dict(inventory(inputs))
                assert not git('diff','--name-only',prior['actual_binary_producer_source'],head,'--','app','src','tools','reference')
                producer=prior['actual_binary_producer_source'];bundle=Path(prior['build_root'])
                reuse=dict(actual_profile=str(profile),original_RESULT_sha256=SHA(raw),actual_observer=prior['actual_observer_source'],actual_binary_producer=producer,qualified_periods_reexecuted=0,original_BUILD_native_SOURCE_or_receipts_rewritten=False)
            else:
                bundle=a.build_root/case/'bundle';bundle.parent.mkdir()
                run([sys.executable,'-B',R/'tools/solute/run_water.py','--model','HYBRID_NOMACRO_WATER','--experimental-project',inputs,'--original-output','--experimental-tillage-reference',POLICY,'--experimental-time-step-policy','configured-dtmax-physical-growth-v2','--reference-work',a.reference_work,'--build-only','--donor-opt',a.optimization,'--kernel-opt',a.optimization,'--output',bundle],case+'-build')
                producer=head
                run([sys.executable,'-B',R/'tests/nomacro_drainage/active_tillage47_runtime.py','--input',inputs,'--reference-work',a.reference_work,'--bundle',bundle,'--binary-producer',producer,'--optimization',a.optimization,'--days','35','--output',profile],case+'-runtime')
            result=json.loads((profile/'RESULT.json').read_bytes());assert result['status']=='ACTUAL_GENERAL_CALENDAR_TILLAGE_HOST_PHYSICAL_NATIVE_EXACT_COLD_AND_ORIGINAL_OUTPUT_PASS_NOT_ADMITTED'
            assert result['trajectory']['days']==35 and all(v['exact_physical'] and v['exact_complete_native'] for v in result['cold'])
            q['contexts'].append(dict(case=case,runtime=str(profile),bundle=str(bundle),actual_binary_producer=producer,original_RESULT_sha256=SHA((profile/'RESULT.json').read_bytes()),actual_BUILD_sha256=SHA((bundle/'BUILD.json').read_bytes()),exact_cold_windows=len(result['cold']),completed_context_reuse=reuse))
            print('ACTUAL_GENERAL_CALENDAR_TILLAGE_HOST_FULL35_COLD_NATIVE_OUTPUT_PASS',a.optimization,case,len(q['contexts']),flush=True)
        except Exception as error:
            q['failures'].append(dict(case=case,error=repr(error),actual_source=head));print('ACTUAL_TILLAGE_HOST_CONTEXT_FAILURE_PRESERVED',a.optimization,case,repr(error),flush=True)
        finally:
            save();assert git('rev-parse','HEAD').decode().strip()==head and not git('status','--porcelain=v1','--untracked-files=all','--ignored')
    q.update(status=('TWENTY_ONE_ACTUAL_GENERAL_CALENDAR_TILLAGE_HOST_FULL35_COLD_NATIVE_AND_OUTPUT_CONTEXTS_PASS_NOT_ADMITTED' if not q['failures'] else 'PARTIAL_ACTUAL_TILLAGE_HOST_COHORT_WITH_PRESERVED_FAILURES'),primary_days=35*len(q['contexts']),exact_cold_windows=sum(v['exact_cold_windows'] for v in q['contexts']),seconds=time.perf_counter()-start)
    save();print(q['status'],a.optimization,q['seconds'],flush=True)
    if q['failures']:raise SystemExit(1)

if __name__=='__main__':main()
