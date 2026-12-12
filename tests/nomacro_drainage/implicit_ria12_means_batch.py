"""Qualify five original means as one complete NoHeat dependency-surface batch."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,time
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'tests/nomacro_scheduled_subsurface'),str(R/'app/hybrid_water')]
from implicit_ria12_means_inputs import materialize,CASES,RAW
from implicit_ria12_noheat_period_science import observe as science
from implicit_ria12_noheat_transaction_science import observe as transaction_science
SHA=lambda raw:hashlib.sha256(raw).hexdigest()
p=argparse.ArgumentParser()
for name in ['reference-work','build-root','output']:p.add_argument('--'+name,type=Path,required=True)
p.add_argument('--input-root',type=Path);p.add_argument('--optimization',choices=['O0','O2'],required=True);a=p.parse_args()
a.output.mkdir();a.build_root.mkdir(exist_ok=True);assert not list(a.build_root.iterdir()),'Fresh allocated build root required'
head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()
inputs=a.input_root or a.output/'inputs'
manifest=json.loads((inputs/'SOURCE.json').read_bytes()) if a.input_root else materialize(inputs)
assert manifest['accepted_input_archive_sha256']==RAW
assert len(manifest['records'])==40 and {(v['original_case'],v['mean']) for v in manifest['records']}=={(case,mean) for case in CASES for mean in range(2,7)}
q=dict(status='RUNNING_FIVE_ORIGINAL_MEANS_NOT_QUALIFIED',actual_source=head,optimization=a.optimization,input_root=str(inputs),original_input_manifest_sha256=SHA((inputs/'SOURCE.json').read_bytes()),contexts=[],compiler_executions_reused_from_other_source=False,canonical_admission=False,original_period='2002-01-01 through2002-02-04 inclusive');started=time.perf_counter()
save=lambda:(a.output/'BATCH.json').write_bytes((json.dumps(q,indent=2)+'\n').encode());save()


def run(script,args):
    command=[sys.executable,'-B',str(R/'tests/nomacro_drainage'/script),*map(str,args)]
    subprocess.run(command,cwd=R,check=True)


try:
    for item in manifest['records']:
        case=item['case'];mean=item['mean'];precision=item['explicit_precision']
        assert case==item['original_case']+'-mean'+str(mean) and precision==item['original_case'].endswith('wet-primary-top')
        for name,value in item['files'].items():assert SHA((inputs/case/name).read_bytes())==value['actual_sha256']
        profile=a.output/'current'/case;profile.parent.mkdir(exist_ok=True);build=a.build_root/case;native=a.output/('native-'+case);tx=a.output/('transactions-'+case)
        run('implicit_ria12_noheat_precision_runtime.py' if precision else 'implicit_ria12_runtime.py',['--input',inputs/case,'--reference-work',a.reference_work,'--build-root',build,'--output',profile,'--optimization',a.optimization,'--days',35])
        run('implicit_ria12_noheat_precision_native_controls.py' if precision else 'implicit_ria12_noheat_native_controls.py',['--profile',profile,'--reference-work',a.reference_work,'--output',native])
        run('implicit_ria12_noheat_precision_transactions.py' if precision else 'implicit_ria12_transactions.py',['--profile',profile,'--reference-work',a.reference_work,'--output',tx])
        _,report=science(profile,build/'bundle',inputs/case,precision=precision,expected_mean=mean)
        report['complete_transaction_native']=transaction_science(profile,tx)
        report['original_case']=item['original_case'];report['original_mean']=mean
        (a.output/(case+'-INDEPENDENT.json')).write_bytes((json.dumps(report,indent=2)+'\n').encode())
        q['contexts'].append(dict(case=case,original_case=item['original_case'],mean=mean,explicit_precision=precision,actual_binary_producer=report['actual_binary_producer'],actual_trajectory_source=report['actual_trajectory_observer'],report=case+'-INDEPENDENT.json',full_primary_days=35,exact_cold_windows=3));save()
        assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()==head
    assert len(q['contexts'])==40 and sum(v['explicit_precision'] for v in q['contexts'])==10
    q.update(status='FORTY_ORIGINAL_MEANS2_TO6_FULL35_COLD_NATIVE_PUBLIC_AND_INDEPENDENT_CONTEXTS_PASS_NOT_ADMITTED',primary_days=1400,exact_cold_windows=120,native_own_positives=40,compiled_native_refusals=800,public_transactions=40)
except Exception as error:q.update(status='FAILED_ORIGINAL_MEANS_BATCH_NOT_QUALIFIED',error=repr(error));raise
finally:q['seconds']=time.perf_counter()-started;save()
print(q['status'],a.optimization,q['seconds'],flush=True)
