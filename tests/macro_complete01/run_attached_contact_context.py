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
 from macro_attached_contact import render_rate,render_top
 tm,case=validate_bundle(target,reference);pm,pcase=validate_parent(parent,reference,h.ANDELST)
 base=target.parent/'worker-coupled-perched-gradient-v36';bm,bcase=validate_parent(base,reference,h.ANDELST)
 for k in set(tm['binding'])|set(pm['binding']):
  if k not in ['build','macro_policy'] and tm['binding'].get(k)!=pm['binding'].get(k):raise ValueError('Input/physical binding differs:'+k)
 for k in ['project','inputs']:
  if tm[k]!=pm[k]:raise ValueError('Input differs:'+k)
 for k in ['donor_objects','ttutil_library']:
  if tm['identity'][k]!=pm['identity'][k]:raise ValueError('Reference provider differs:'+k)
 for k in ['physical_origin_fields','native_codec','owner_flags']:
  if tm['identity']['coupled_macro'][k]!=pm['identity']['coupled_macro'][k]:raise ValueError('State/compiler schema differs:'+k)
 ts,ps=tm['identity']['donor_generated'],pm['identity']['donor_generated'];assert set(ts)==set(ps)
 allowed={'macro_stock_rank2.f90','macrorate.f90','boundtop.f90'};diff=[]
 for n in ps:
  if h.sha(parent/n)!=ps[n] or h.sha(target/n)!=ts[n]:raise ValueError('Source identity differs:'+n)
  if ps[n]!=ts[n]:diff.append(n)
  if n not in allowed and ps[n]!=ts[n]:raise ValueError('Unexpected source delta:'+n)
 assert set(diff)==allowed
 for n in ['macrorate.f90','boundtop.f90']:
  if h.sha(base/n)!=bm['identity']['donor_generated'][n]:raise ValueError('V36 source changed')
 if (target/'macrorate.f90').read_text()!=render_rate((base/'macrorate.f90').read_text()):raise ValueError('Not reviewed contact-domain RATE selection')
 if (target/'boundtop.f90').read_text()!=render_top((base/'boundtop.f90').read_text()):raise ValueError('Not reviewed pond derivative getter')
 po,to=[m['identity']['coupled_macro']['owner_objects_sha256'] for m in [pm,tm]];assert set(po)==set(to)
 for n in po:
  if h.sha(parent/n)!=po[n] or h.sha(target/n)!=to[n]:raise ValueError('Owner hash differs:'+n)
  if n not in {'macro_stock_rank2.o','macrorate.o','boundtop.o'} and po[n]!=to[n]:raise ValueError('Unreviewed owner delta:'+n)
 if tm['executable_sha256']['kernel']!=pm['executable_sha256']['kernel']:raise ValueError('Typed kernel differs')
 proof=dict(kind='EXPLICIT_ATTACHED_CONTACT_DOMAIN_CORRECTION_FROZEN_CONTEXT',source_differences=diff,reviewed_existing_SATFLOW_domain_selection_exact=True,reviewed_pond_derivative_getter_exact=True,original_CALCGWL_and_critical_air_unchanged=True,physical_rate_coefficients_unchanged=True,physical_state_schema_exact=True,origin_package_modified=False,production_checkpoint_guard_modified=False,target_own_prefix_qualified=False,old_physical_prefix_not_requalified=True)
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
 if q['status'].startswith('OWN_RESTART_'):q['status']='ATTACHED_CONTACT_CONTEXT_WINDOW_COMPLETE'
 report.write_text(json.dumps(q,indent=2)+'\n');(a.output/'COMPATIBILITY_PROOF.json').write_text(json.dumps(proof,indent=2)+'\n')
 raise SystemExit(rc)
