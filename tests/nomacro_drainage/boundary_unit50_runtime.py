"""Focused actual boundary-unit trajectories; no frozen predecessor admission."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,time
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'tests/nomacro_scheduled_subsurface'),str(R/'app/hybrid_water')]
from explicit_bottom9_runtime import m
from active_tillage48_runtime import own
from historical_tspack_archive_science import ledger
from prescribed_head_flux_boundary import selection
H=lambda raw:hashlib.sha256(raw).hexdigest()


def main():
 p=argparse.ArgumentParser()
 for name in ('input','reference-work','bundle','output'):p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--binary-producer',required=True);p.add_argument('--optimization',choices=('O0','O2'),required=True)
 a=p.parse_args();git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=git('rev-parse','HEAD').decode().strip();assert head==a.binary_producer
 assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
 project=m.e.load(a.input,original_output=True,time_step_policy='original-adaptive-day-seed-v1')
 selected=selection(a.input,True);assert selected
 meta,case=m.validate_bundle(a.bundle,a.reference_work,project);build=(a.bundle/'BUILD.json').read_bytes()
 assert all('-'+a.optimization in meta['identity'][key] for key in ('kernel_flags','donor_flags'))
 a.output.mkdir();q=dict(status='RUNNING_BOUNDARY_UNIT50_PREFIX_NOT_QUALIFIED',actual_observer_source=head,actual_binary_producer_source=head,actual_BUILD_sha256=H(build),controller_sha256=H(Path(__file__).read_bytes()),case=a.input.name,optimization=a.optimization,days=3,input_root=str(a.input),input_inventory=m.e.inventory(a.input),build_root=str(a.bundle),selected=selected,BUILD_SOURCE_or_native_rewritten=False,canonical_admission=False,old_qualified_full_periods_reexecuted=0)
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n');started=time.perf_counter();save()
 try:
  full=a.output/'trajectory';q['trajectory'],data=m.trajectory(a.bundle,a.reference_work,project,full,3,{1,2,3},120)
  chemical=selected['kind']!='water'
  _,q['independent_primary_budget']=ledger((full/'daily.jsonl').read_bytes(),0,3,chemical)
  q['cold']=[own(a.bundle,a.reference_work,project,full,data,1,3,a.output/'own-1')]
  _,q['independent_cold_budget']=ledger((a.output/'own-1/daily.jsonl').read_bytes(),1,3,chemical)
  q['status']='BOUNDARY_UNIT50_THREE_DAY_PHYSICAL_DECIMAL_BUDGET_EXACT_NATIVE_OWN_COLD_AND_USER_OUTPUT_PASS_NOT_ADMITTED'
 except Exception as error:q.update(status='FAILED_BOUNDARY_UNIT50_PREFIX_NOT_QUALIFIED',error=repr(error));raise
 finally:q['seconds']=time.perf_counter()-started;save()
 assert git('rev-parse','HEAD').decode().strip()==head and (a.bundle/'BUILD.json').read_bytes()==build
 print(q['status'],a.input.name,a.optimization,q['seconds'],flush=True)


if __name__=='__main__':main()
