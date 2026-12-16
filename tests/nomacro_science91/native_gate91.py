"""Fresh native compiler, bounded neutral checkpoint calls, no physical periods."""
import argparse,json,platform,sys
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,RetainedArchive
from tests.nomacro_science91.build_gate91 import build,GATE
R=Path(__file__).resolve().parents[2]
def main(output,opt):
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
 selection=json.loads(git('show','HEAD:tests/nomacro_science91/SELECT_NATIVE91.json'));ar=RetainedArchive(selection['local_gate_custody'])
 assert selection['actual_physical_model_steps_per_context']==0 and selection['neutral_gate_programs_per_context']==8 and opt in selection['optimizations']
 assert ar.manifest['current_N1_early_refusals']==4 and ar.manifest['N2_complete_payload_exact_in_both_profiles'] and ar.manifest['original_module_filename_refusal_preserved']
 for name in ['build_gate91.py','read_gate91.py','checkpoint_gate91.f90']:
  p='tests/nomacro_science91/'+name;assert git('show','HEAD:'+p)==ar.read('actual-reader-source/'+p),'Changed locally qualified checkpoint source'
 assert git('show','HEAD:'+GATE)==ar.read('local-O0/current_gate91.f90')
 assert not output.exists();output.mkdir(parents=True);build(output,opt)
 p=output/'GATE_BUILD91.json';r=json.loads(p.read_bytes());assert r['actual_source']==actor
 r.update(native_actor=True,actual_native_system=platform.system(),actual_native_machine=platform.machine(),actual_native_python=sys.version,selected_local_gate_custody=selection['local_gate_custody'])
 p.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(dict(status='ACTUAL_NATIVE91_NEUTRAL_CHECKPOINT_SOURCE_BOUND',actual_source=actor,system=r['actual_native_system'],optimization=opt,actual_gate_programs=8,original_physical_model_steps=0,original_project_periods=0,excluded_pair_actual_selections=0)))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();main(a.output,a.opt)
