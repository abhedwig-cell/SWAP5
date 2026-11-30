"""Qualification-only replay from a verified Jacobian-compatible frozen native context.
Never modifies/relabels an origin package and never weakens production verify_checkpoint.
The inherited prefix is explicitly not a fixed-target own trajectory qualification.
"""
from pathlib import Path
import sys,json,os,copy,hashlib,traceback
os.environ['PATH']=r'C:\msys64\ucrt64\bin;C:\Program Files\Git\cmd;'+os.environ.get('PATH','')
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT/'app/hybrid_water'),str(Path(__file__).resolve().parent)]
import daily_host as h
from coupled_macro_policy import validate_bundle
from daily_coupling import validate_bundle as validate_parent
import run_worker_window as runner

def compatible(target,parent,reference):
 from macro_regime_predictor import render
 tm,case=validate_bundle(target,reference);pm,pcase=validate_parent(parent,reference,h.ANDELST)
 base=target.parent/'worker-coupled-perched-gradient-v36';bm,bcase=validate_parent(base,reference,h.ANDELST)
 for k in set(tm['binding'])|set(pm['binding']):
  if k not in ['build','macro_policy'] and tm['binding'].get(k)!=pm['binding'].get(k):raise ValueError('Physical binding differs:'+k)
 for k in ['project','inputs']:
  if tm[k]!=pm[k]:raise ValueError('Original input differs:'+k)
 for k in ['donor_objects','ttutil_library']:
  if tm['identity'][k]!=pm['identity'][k]:raise ValueError('Original provider differs:'+k)
 for k in ['native_codec','physical_origin_fields','owner_flags']:
  if tm['identity']['coupled_macro'][k]!=pm['identity']['coupled_macro'][k]:raise ValueError('Physical state/compiler differs:'+k)
 ts,ps=tm['identity']['donor_generated'],pm['identity']['donor_generated'];assert set(ts)==set(ps)
 diff=[]
 for n in ps:
  if h.sha(parent/n)!=ps[n] or h.sha(target/n)!=ts[n]:raise ValueError('Source hash differs:'+n)
  if ts[n]!=ps[n]:diff.append(n)
 if set(diff)!={'headcalc.f90','macro_stock_rank2.f90'}:raise ValueError('Unexpected source delta:'+str(diff))
 if (target/'headcalc.f90').read_text()!=render((parent/'headcalc.f90').read_text()):raise ValueError('Not the reviewed bounded saturation predictor')
 if h.sha(target/'macro_stock_rank2.f90')!=bm['identity']['donor_generated']['macro_stock_rank2.f90']:raise ValueError('Perched gradient changed')
 po,to=[m['identity']['coupled_macro']['owner_objects_sha256'] for m in [pm,tm]];assert set(po)==set(to)
 for n in po:
  if h.sha(parent/n)!=po[n] or h.sha(target/n)!=to[n]:raise ValueError('Owner identity differs:'+n)
  if n not in ['headcalc.o','macro_stock_rank2.o'] and po[n]!=to[n]:raise ValueError('Physical owner differs:'+n)
 if tm['executable_sha256']['kernel']!=pm['executable_sha256']['kernel']:raise ValueError('Typed kernel differs')
 proof=dict(kind='EXPLICIT_PERCHED_GRADIENT_AND_ONE_SATURATION_PREDICTOR_CONTEXT',source_differences=diff,reviewed_predictor_source_exact=True,perched_gradient_source_exact_to_V36=True,all_other_physical_sources_objects_forcing_codec_exact=True,origin_package_modified=False,production_checkpoint_guard_modified=False,target_own_prefix_qualified=False)
 return tm,case,pm,proof

if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--parent',type=Path,required=True);p.add_argument('--bundle',type=Path,required=True);p.add_argument('--reference',type=Path,required=True);p.add_argument('--checkpoint',type=Path,required=True);p.add_argument('--cut',type=int,required=True);p.add_argument('--end',type=int,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--cap-seconds',default='20');a=p.parse_args()
 tm,case,pm,proof=compatible(a.bundle,a.parent,a.reference);origin_sha=h.sha(a.checkpoint)
 normal_verify=h.verify_checkpoint
 def verify_inherited(origin,cut,binding,unpacked):
  if binding!=tm['binding'] or cut!=a.cut or Path(origin)!=a.checkpoint:raise ValueError('Unexpected compatibility path')
  return normal_verify(origin,cut,pm['binding'],unpacked)
 h.verify_checkpoint=verify_inherited
 sys.argv=[sys.argv[0],'--bundle',str(a.bundle),'--reference',str(a.reference),'--checkpoint',str(a.checkpoint),'--cut',str(a.cut),'--end',str(a.end),'--output',str(a.output),'--cap-seconds',a.cap_seconds]
 rc=runner.main()
 assert h.sha(a.checkpoint)==origin_sha
 report=a.output/'RESULT.json';q=json.loads(report.read_text());proof['origin_sha256']=origin_sha;q['qualification_context']=proof;q['initial_state_exact']=True;q['fixed_target_own_prefix_qualified']=False
 if q['status'].startswith('OWN_RESTART_'):q['status']='PERCHED_PREDICTOR_CONTEXT_WINDOW_COMPLETE'
 report.write_text(json.dumps(q,indent=2)+'\n');(a.output/'COMPATIBILITY_PROOF.json').write_text(json.dumps(proof,indent=2)+'\n')
 raise SystemExit(rc)
