"""Focused current thermal/tillage51 trajectory and exact own cold window; science pending."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,time
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'tests/nomacro_scheduled_subsurface'),str(R/'app/hybrid_water')]
from explicit_bottom9_runtime import m
from active_tillage48_runtime import own
from active_tillage43 import SATURATED_POLICY as POLICY,metadata
H=lambda b:hashlib.sha256(b).hexdigest()

def main():
 p=argparse.ArgumentParser()
 for name in ('input','reference-work','bundle','output'):p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--binary-producer',required=True);p.add_argument('--optimization',choices=('O0','O2'),required=True)
 a=p.parse_args();git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=git('rev-parse','HEAD').decode().strip();assert head==a.binary_producer
 assert not git('status','--porcelain=v1','--untracked-files=all','--','app','src','tools','tests','reference')
 project=m.e.load(a.input,original_output=True,time_step_policy='configured-dtmax-physical-growth-v2',tillage_reference=POLICY,water_polish_policy='strict-water-always-polish-v1')
 meta,case=m.validate_bundle(a.bundle,a.reference_work,project);build=(a.bundle/'BUILD.json').read_bytes()
 assert all('-'+a.optimization in meta['identity'][key] for key in ('kernel_flags','donor_flags'))
 a.output.mkdir();q=dict(status='RUNNING_FOCUSED_ORIGINAL_DEPTH49_PREFIX_NOT_QUALIFIED',actual_observer_source=head,actual_binary_producer_source=head,actual_BUILD_sha256=H(build),controller_sha256=H(Path(__file__).read_bytes()),case=a.input.name,optimization=a.optimization,days=3,input_root=str(a.input),input_inventory=m.e.inventory(a.input),build_root=str(a.bundle),selected=metadata(project),unchanged_production_source_bridge=True,BUILD_SOURCE_or_native_rewritten=False,canonical_admission=False,old_qualified_full_periods_reexecuted=0)
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n');started=time.perf_counter();save()
 try:
  full=a.output/'trajectory';q['trajectory'],data=m.trajectory(a.bundle,a.reference_work,project,full,3,{1,2,3},120)
  q['cold']=[own(a.bundle,a.reference_work,project,full,data,1,3,a.output/'own-1')]
  q['status']='ACTUAL_GENERAL_CALENDAR_TILLAGE_HOST_PHYSICAL_NATIVE_EXACT_COLD_AND_ORIGINAL_OUTPUT_PASS_NOT_ADMITTED'
 except Exception as error:q.update(status='FAILED_FOCUSED_ORIGINAL_DEPTH49_PREFIX_NOT_QUALIFIED',error=repr(error));raise
 finally:q['seconds']=time.perf_counter()-started;save()
 assert git('rev-parse','HEAD').decode().strip()==head and (a.bundle/'BUILD.json').read_bytes()==build
 print('FOCUSED_THREE_DAY_ORIGINAL_DEPTH49_OWN_COLD_PROFILE_PASS_NOT_ADMITTED',a.input.name,a.optimization,q['seconds'],flush=True)

if __name__=='__main__':main()
