"""Independent actual Richards-law operands and inner native rollback audit."""
from decimal import Decimal,localcontext
from pathlib import Path
import argparse,hashlib,json,sys
D=Decimal;H=lambda b:hashlib.sha256(b).hexdigest()
# ES26.17E3 round-trips the measured binary64 operands. Reconstruct those
# exact represented values before high-precision algebra, rather than treating
# the shortened decimal printout as a different physical measurement.
B=lambda token:D.from_float(float(token))

def richards(body):
 lines=iter(body.decode().splitlines());maximum=D(0);integrated=D(0);agreement=D(0);count=steps=0;cursor=origin=None
 with localcontext() as context:
  context.prec=100;epsilon=D(2)**-52
  for line in lines:
   header=line.split();assert len(header)==18 and header[0]=='RICHARDS_STEP'
   t0,dt=D(header[1]),D(header[2]);n,bot=int(header[3]),int(header[4]);top,low,both=[v=='T' for v in header[5:8]]
   qtop,qbot,cp,total,crit1,crit2,hsurf,hbot,gwlinp,last_spacing=map(B,header[8:]);dt=B(header[2]);assert dt>0 and n>=2
   if cursor is None:cursor=origin=t0
   assert abs(t0-cursor)<=D('1e-8'),'Gap or duplicate converged interval';cursor=t0+dt
   nodes=[]
   for i in range(n):
    row=next(lines).split();assert len(row)==18 and row[:2]==['RICHARDS_NODE',str(i+1)];v=list(map(B,row[2:]));assert all(x.is_finite() for x in v);nodes.append(v)
   column=D(0)
   for i,v in enumerate(nodes):
    dz,fraction,w0,w1,sink,source,root,kup,kdown,up,down,reported,hold,head,spacing,z=v
    stored=(w1-w0)*fraction*dz/dt;terms=[stored,sink,-source,root]
    terms+=[-kup*up if i>0 or top else qtop]
    terms+=[kdown*down if i<n-1 or bot in (1,5,9) or (bot==8 and both) else -qbot]
    residual=sum(terms,D(0));column+=residual;roundoff=D(128)*epsilon*sum(map(abs,terms),D(0))+D('1e-25')
    assert abs(residual-reported)<=roundoff,('Exported F disagrees with independently reconstructed operands',str(t0),i+1,str(residual),str(reported),str(roundoff),list(map(str,terms)))
    assert abs(residual)<=cp,'Original local Richards criterion exceeded'
    change=abs(head-hold) if abs(hold)<1 else abs(head-hold)/abs(hold)
    assert change<=(crit2 if abs(hold)<1 else crit1),'Original head convergence criterion exceeded'
    if i>0:
     expected=(nodes[i-1][13]-head)/spacing+1
     bound=D(128)*epsilon*((abs(nodes[i-1][13])+abs(head))/spacing+1)
     assert abs(expected-up)<=bound,'Interior Darcy gradient disagrees with actual heads'
    if i==0 and top:
     expected=(hsurf-head)/spacing+1;assert abs(expected-up)<=D(128)*epsilon*((abs(hsurf)+abs(head))/spacing+1)
    if i==n-1 and bot==1 and not low:
     expected=head/(z-gwlinp)+1;assert abs(expected-down)<=D(128)*epsilon*(abs(head/(z-gwlinp))+1)
    maximum=max(maximum,abs(residual));integrated=max(integrated,abs(residual)*dt);agreement=max(agreement,abs(residual-reported));count+=1
   assert abs(column)<=total,'Original whole-column Richards criterion exceeded';steps+=1
 assert steps and cursor is not None
 return dict(steps=steps,node_equations=count,covered_days=str(cursor-origin),maximum_local_residual_cm_d=str(maximum),maximum_integrated_local_residual_cm=str(integrated),maximum_reconstruction_vs_F_difference_cm_d=str(agreement),all_original_node_head_and_column_criteria_pass=True,interior_Darcy_gradients_independently_reconstructed=True)

def control(body):
 lines=body.decode().splitlines();i=next(i for i,s in enumerate(lines) if s.startswith('RICHARDS_NODE 2 '));a,b=lines[i].split(),lines[i+1].split()
 a[6]=str(D(a[6])+D('.001'));b[6]=str(D(b[6])-D('.001'));lines[i]=' '.join(a);lines[i+1]=' '.join(b)
 try:richards(('\n'.join(lines)+'\n').encode())
 except AssertionError:return 'OPPOSITE_NODE_SINK_ERRORS_REFUSED'
 raise AssertionError('Changed local equations admitted')

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--work',type=Path,required=True);parser.add_argument('--opt',default='O0');parser.add_argument('--attempt',default='v3');parser.add_argument('--output',type=Path,required=True);a=parser.parse_args();reports={}
 for mode in ['control','forced']:
  folder=a.work/(a.opt+'-'+mode+'-'+a.attempt);path=folder/'original/science07-richards.txt';raw=path.read_bytes();reports[mode]=dict(observation_sha256=H(raw),**richards(raw),mutation_control=control(raw))
  sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'tools/solute'));from qualify_practical_release06 import audit
  rows,daily=audit(folder);reports[mode]['independent_daily_water_CDE']=daily
 forced=a.work/(a.opt+'-forced-'+a.attempt)/'original';line=(forced/'science07-inner-rollback.txt').read_text().split();assert line[0]=='INNER_ROLLBACK' and int(line[3])>=2
 assert line[4]==line[5] and line[6]=='0' and all(v=='T' for v in line[7:11]+line[12:16])
 before=list(forced.glob('science07-before-*.bin'));after=list(forced.glob('science07-after-*.bin'));assert len(after)==1
 original=forced/after[0].name.replace('after','before');assert original.read_bytes()==after[0].read_bytes()
 rollback=dict(status='REAL_INTERNAL_NEWTON_EXHAUSTION_ORIGINAL_RESET_NATIVE_AND_HYDRAULIC_STATE_EXACT',clock=line[1],rejected_step_days=line[2],native_bytes=int(line[4]),native_before_sha256=H(original.read_bytes()),native_after_sha256=H(after[0].read_bytes()),entire_active_original_macro_codec_exact=True,all_h_theta_groundwater_pond_exact=True,conductivity_cache_max_change=line[11],original_retry_then_two_accepted_days=True,scope='This exact Hupsel initial window and original codec; not every hidden state/process or parameter combination',codec_excludes_separate_result_end_water_state=True,water_state_checked_directly=True)
 rejected=[s.split() for s in (forced/'science07-rejected-trial.txt').read_text().splitlines()];witness=next(s for s in rejected if D(s[1])==D(line[1]) and D(s[2])==D(line[2]));assert D(witness[4])>0 or D(witness[5])>0,'Refusal did not dirty actual trial water state'
 rollback['actual_rejected_trial_pressure_head_change_cm']=witness[4];rollback['actual_rejected_trial_water_content_change']=witness[5]
 import subprocess
 execution=json.loads((a.work/('EXECUTION-'+a.opt+'-'+a.attempt+'.json')).read_text())
 q=dict(status='BOUNDED_INDEPENDENT_LOCAL_RICHARDS_AND_REAL_INNER_ROLLBACK_PASS',actual_reader_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=Path(__file__).resolve().parents[2]).decode().strip(),reader_sha256=H(Path(__file__).read_bytes()),actual_observation_build=execution['build'],optimization=a.opt,contexts=reports,inner_rollback=rollback,full_energy_balance_complete=False,universal_inner_rollback_qualified=False,excluded_tillage_bottom9_model_and_negative_selections=0)
 a.output.write_text(json.dumps(q,indent=2)+'\n',encoding='utf8',newline='\n');print(json.dumps(q))
if __name__=='__main__':main()
