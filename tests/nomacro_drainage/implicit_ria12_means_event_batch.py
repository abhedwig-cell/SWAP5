"""Discriminate the refused original Snow/CDE mean6 with explicit event closure."""
from pathlib import Path
from decimal import localcontext
import argparse,hashlib,json,subprocess,sys,time
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'tests/nomacro_scheduled_subsurface'),str(R/'app/hybrid_water')]
from implicit_ria12_science import observe
from implicit_ria12_noheat_transaction_science import observe as endpoints
POLICY='original-adaptive-event-closure-v1'
SHA=lambda b:hashlib.sha256(b).hexdigest()
p=argparse.ArgumentParser()
for name in ['reference-work','input-root','build-root','output']:p.add_argument('--'+name,type=Path,required=True)
p.add_argument('--optimization',choices=['O0','O2'],required=True);a=p.parse_args()
a.output.mkdir();a.build_root.mkdir(exist_ok=True);assert not list(a.build_root.iterdir())
head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()
manifest=json.loads((a.input_root/'SOURCE.json').read_bytes());item=next(v for v in manifest['records'] if v['case']=='cde-snow1-mean6')
case=item['case'];inputs=a.input_root/case;profile=a.output/'current'/case;profile.parent.mkdir();native=a.output/('native-'+case);tx=a.output/('transactions-'+case)
for name,value in item['files'].items():assert SHA((inputs/name).read_bytes())==value['actual_sha256']
q=dict(status='RUNNING_EXPLICIT_EVENT_CLOSURE_DISCRIMINATOR_NOT_QUALIFIED',actual_source=head,optimization=a.optimization,case=case,explicit_time_step_policy=POLICY,input_manifest_sha256=SHA((a.input_root/'SOURCE.json').read_bytes()),default_failure_role_preserved=True,automatic_fallback=False,canonical_admission=False)
save=lambda:(a.output/'BATCH.json').write_bytes((json.dumps(q,indent=2)+'\n').encode());save();started=time.perf_counter()
def run(name,args):subprocess.run([sys.executable,'-B',str(R/'tests/nomacro_drainage'/name),*map(str,args)],cwd=R,check=True)
try:
    run('implicit_ria12_runtime.py',['--input',inputs,'--reference-work',a.reference_work,'--build-root',a.build_root/case,'--output',profile,'--optimization',a.optimization,'--days',35,'--time-step-policy',POLICY])
    run('implicit_ria12_native_controls.py',['--profile',profile,'--reference-work',a.reference_work,'--output',native])
    run('implicit_ria12_transactions.py',['--profile',profile,'--reference-work',a.reference_work,'--output',tx])
    build=a.build_root/case/'bundle';rows,report=observe(profile,build,inputs,expected_mean=6)
    original=json.loads((profile/'RESULT.json').read_bytes());meta=json.loads((build/'BUILD.json').read_bytes())
    assert original['time_step_policy']==meta['identity']['time_step_policy']==POLICY
    assert meta['identity']['time_event_closure']['audit_id']=='TIME-EVENT-CLOSURE-01'
    time_source=(build/'timecontrol.f90').read_bytes().replace(b'\r\n',b'\n')
    assert time_source.count(b'      if (dt+dtCrit > dtevent) then')==1 and b'      if (dt > dtevent) then' not in time_source
    assert (build/'terminal_water_receipt.f90').read_bytes()==(R/'app/hybrid_water/terminal_water_receipt.f90').read_bytes()
    with localcontext() as context:
        context.prec=80;flow=[sum(row['external_flux_cm'][i] for row in rows) for i in range(16)]
        total=sum(rows[0]['stock_start_cm'])-sum(rows[-1]['stock_end_cm'])+sum(flow[:7])-sum(flow[7:])
    report['budgets'].update(full_period_water_residual_cm_measured=str(total),new_global_water_acceptance_limit_invented=False)
    report['complete_transaction_native']=endpoints(profile,tx)
    (a.output/'INDEPENDENT.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    q.update(status='EXPLICIT_ORIGINAL_EVENT_CLOSURE_SNOW_CDE_MEAN6_FULL35_COLD_NATIVE_PUBLIC_AND_DAILY_BUDGET_PASS_NOT_ADMITTED',primary_days=35,exact_cold_windows=3,native_own_positives=1,compiled_native_refusals=20,public_transactions=1,global_water_below_1e10_claimed=False)
except Exception as error:q.update(status='FAILED_EXPLICIT_RIA12_EVENT_CLOSURE_DISCRIMINATOR_NOT_QUALIFIED',error=repr(error));raise
finally:q['seconds']=time.perf_counter()-started;save()
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()==head
print(q['status'],a.optimization,q['seconds'],flush=True)
