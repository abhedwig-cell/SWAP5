"""One fixed inclusive original application, actual certified daily native owners.

No tuning/retry of failed routes. Each native process has the same hard20s cap.
The linked cumulative receipt is necessary: native4alone has no output history.
"""
import argparse,json,math,struct,subprocess,zlib
from pathlib import Path
from run import ROOT,command,sha

def rows(text):
 return [list(map(float,l.split()[1:]))for l in text.splitlines()if l.strip().startswith('ANDELST_BOOTSTRAP_PERIOD ')]

class Inventory:
 def __init__(self,receipt,parameter_id=509601):
  self.parameter_id=parameter_id
  d=json.loads(receipt.read_text());p=receipt.parent/'initial-context.bin';assert sha(p)==d['payload_sha256'];b=p.read_bytes()
  self.a={x['name']:struct.unpack('<'+str(x['bytes']//8)+('q'if x['type']=='i8'else'd'),b[x['offset']:x['offset']+x['bytes']])for x in d['schema']}
  self.initial=math.fsum(t*z*m for t,z,m in zip(self.a['theta'],self.a['dz'],self.a['matrix_area']))+math.fsum(self.a['water'])
 def __call__(self,path):
  b=path.read_bytes();assert zlib.crc32(b[:-4])==struct.unpack('<I',b[-4:])[0]
  w=struct.unpack('<'+'q'*((len(b)-4)//8),b[:-4]);real=lambda i:struct.unpack('<d',struct.pack('<q',w[i]))[0]
  n=w[13];start=26+2*n;nd=w[start+2];assert(w[1],n,nd,w[3])==(4,112,5,self.parameter_id)
  footer=len(w)-(4+2*n);assert w[footer:footer+4]==(1,self.parameter_id,n,0)
  assert tuple(real(footer+4+i)for i in range(n))==self.a['z']
  assert tuple(real(footer+4+n+i)for i in range(n))==self.a['dz']
  water=start+7+nd+4*nd*n;surface=footer-18
  assert surface==start+7+nd+5*nd*n+n
  return math.fsum([*(self.a['dz'][i]*self.a['matrix_area'][i]*real(26+n+i)for i in range(n)),*(real(i)for i in range(water,water+nd*n)),real(24),real(surface+3)])

def main():
 p=argparse.ArgumentParser()
 for k in ('prefix','initial','result-dir'):p.add_argument('--'+k,type=Path,required=True)
 p.add_argument('--resume',type=Path,help='Exact completed prefix of stopped fixed trajectory; never use rejected owner')
 p.add_argument('--continue-prefix',type=Path,help='Continue the exact completed own67prefix from its accepted67boundary; retain linked original cumulative history')
 p.add_argument('--build',type=Path,help='Coherent build with a diagnosed fixture-binding repair, unchanged production/inputs')
 p.add_argument('--stop-day',type=int,choices=(67,481),default=481,help='Predeclared own65/66prefix or full inclusive original period')
 a=p.parse_args();d=json.loads(a.prefix.read_text());assert d['complete']and d['harvest_endpoints']and not d['canopy_endpoint_control']
 parameter_id=d['macro_hydraulic_profile']['parameter_id'];assert parameter_id in(509601,509701,509801)and d['core_residual_budget']and d['perched_jacobian_enabled']
 assert sha(d['executable'])==d['executable_sha256']
 for x in d['objects']:assert sha(x['object'])==x['object_sha256']
 executable=d['executable'];build=None
 if a.build:
  assert a.resume
  build=json.loads(a.build.read_text());assert build['build_complete']and build['optimization']==d['optimization']and build['compiler_sha256']==d['compiler_sha256']
  production=lambda source:{x['source']:x['source_sha256']for x in source['objects']if x['source'].startswith('src/')}
  assert production(build)==production(d),'No production change may inherit this prefix'
  for x in build['objects']:assert sha(x['object'])==x['object_sha256']
  executable=build['executable'];assert sha(executable)==build['executable_sha256']
 out=a.result_dir.resolve();out.mkdir(parents=True,exist_ok=False);inv=Inventory(a.initial,parameter_id)
 origin=a.prefix.parent/'day-boundary-checkpoint.bin';assert sha(origin)==d['files'][origin.name]['sha256']
 first=next(x for x in rows(d['runs']['forcing-window-day']['stdout'])if x[0]==1)
 inputs=[first[3]];outputs=[first[4]];seed=math.fsum([inv(origin),-inv.initial,-first[3],first[4]]);assert abs(seed)<=1e-9
 start_day=1;resume=None
 if a.continue_prefix:
  assert not a.resume and not a.build and a.stop_day==481
  parent=json.loads(a.continue_prefix.read_text())
  assert parent['complete']and parent['selected_stop_day']==67 and parent['final_endpoint_days']==67.002
  assert parent['prefix_receipt_sha256']==sha(a.prefix)and parent['initial_receipt_sha256']==sha(a.initial)
  assert parent['parameter_id']==parameter_id and parent['optimization']==d['optimization']
  assert len(parent['days'])==66 and all(x['complete']for x in parent['days'])
  previous=parent['days'][-1];assert previous['day']==66
  child=Path(previous['receipt_path']);assert sha(child)==previous['receipt_sha256']
  origin=child.parent/'day-final.bin-day-67.bin';assert sha(origin)==previous['boundary_sha256']
  inputs=[previous['total_in_to_boundary_cm']];outputs=[previous['total_out_to_boundary_cm']];start_day=67
  seed=math.fsum([inv(origin),-inv.initial,-math.fsum(inputs),math.fsum(outputs)]);assert abs(seed)<=1e-9
 if a.resume:
  assert parameter_id==509601 and a.stop_day==481,'Legacy bare-soil binding repair has its original narrow scope'
  resume=json.loads(a.resume.read_text());assert not resume['complete']and resume['prefix_receipt_sha256']==sha(a.prefix)
  assert resume['outcome']=='MODEL_REFUSAL'and resume['failed_day']in(231,232)
  accepted=[x for x in resume['days']if x['complete']and x['day']<=230];assert len(accepted)==230 and accepted[-1]['day']==230
  previous=accepted[-1];origin=Path(previous['receipt_path']).parent/'day-final.bin-day-231.bin';assert sha(origin)==previous['boundary_sha256']
  inputs=[previous['total_in_to_boundary_cm']];outputs=[previous['total_out_to_boundary_cm']];start_day=231
  seed=math.fsum([inv(origin),-inv.initial,-math.fsum(inputs),math.fsum(outputs)]);assert abs(seed)<=1e-9
 result=dict(scope='Single fixed original water/calendar application from its own original initial owner. Daily own certified native chaining, not one uninterrupted process. Native4plus linked cumulative receipt; no standalone output-history claim.',optimization=d['optimization'],parameter_id=parameter_id,prefix_receipt_sha256=sha(a.prefix),initial_receipt_sha256=sha(a.initial),source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),initial_inventory_cm=inv.initial,seed_residual_cm=seed,native_route_limit_seconds=20,days=[],complete=False,canonical_admitted=False,full_macro_goal_achieved=False,selected_stop_day=a.stop_day,full_inclusive_period_pass=False)
 def persist():(out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
 result['source_window_step_proposal']=d.get('source_window_step_proposal',False)
 if a.continue_prefix:result.update(continued_prefix_receipt_sha256=sha(a.continue_prefix),start_day=start_day,continuation_scope='Exact unchanged executable, parameter/input identity and linked original-initial cumulative history. Continue accepted67boundary; previous67.002lookahead is not counted twice.')
 if resume:result.update(resume_receipt_sha256=sha(a.resume),start_day=start_day,build_receipt_sha256=sha(a.build),resume_scope='Unchanged production/forcing prefix; repair only absent bare-soil root-array binding. Original failure retained, restart at accepted231origin.')
 persist()
 for day in range(start_day,a.stop_day):
  assert struct.unpack_from('<d',origin.read_bytes(),88)[0]==day
  child=out/f'day-{day:03d}';child.mkdir();argv=list(d['runs']['forcing-window-day']['argv']);assert len(argv)in(32,34)and argv[31]=='harvest-endpoints'
  if parameter_id in(509701,509801):
   mode='wall'if parameter_id==509801 else'phase'
   assert len(argv)==34 and argv[33]==mode+'-initial';argv[33]=mode+'-native'
  argv[0]=executable
  argv[3]='forcing-window-day-cold-next'if day==1 else'forcing-window-day-cold-next2'
  argv[4]=str(child/'day-final.bin');argv[5]=str(origin);argv[21]='next-day';argv[22]=str(child/'unused-day2.bin')
  end=min(day+1+.002,481);argv[25]=format(end,'.17g');argv[26]=''if day==1 else str(day);argv[27]='continuous-head-native'
  record=dict(day=day,origin_sha256=sha(origin),complete=False);result['days'].append(record)
  try:
   c=command(argv,child,20);record['run']=c;record['outcome']='COMPLETED'if c['returncode']==0 else'MODEL_REFUSAL'
  except subprocess.TimeoutExpired as e:
   record.update(run=dict(argv=argv,returncode=None,censored=True,limit_seconds=20),outcome='CENSORED_WALL_20')
   for stream,content in [('stdout',e.stdout),('stderr',e.stderr)]:
    data=content if isinstance(content,bytes)else(content or '').encode();(child/(stream+'.bin')).write_bytes(data)
  record['files']={f.name:dict(bytes=f.stat().st_size,sha256=sha(f))for f in child.glob('*.bin')}
  def save_child():
   path=child/'result.json';path.write_text(json.dumps(record,indent=2)+'\n');record['receipt_path']=str(path);record['receipt_sha256']=sha(path);persist()
  if record['outcome']!='COMPLETED':result.update(outcome=record['outcome'],failed_day=day);save_child();print(d['optimization'],day,record['outcome'],flush=True);break
  rr=rows(c['stdout']);boundary=next(x for x in rr if x[0]==day+1);last=rr[-1];assert last[0]==end
  next_origin=child/('day-final.bin'if day==480 else f'day-final.bin-day-{day+1}.bin');endpoint=child/'day-final.bin'
  total_in=math.fsum(inputs);total_out=math.fsum(outputs)
  residual=lambda stock,ri,ro:math.fsum([stock,-inv.initial,-total_in,-ri,total_out,ro])
  rb=residual(inv(next_origin),boundary[3],boundary[4]);re=residual(inv(endpoint),last[3],last[4]);maximum=max(abs(residual(x[2],x[3],x[4]))for x in rr)
  events=[list(map(float,l.split()[1:]))for l in c['stdout'].splitlines()if l.strip().startswith('ANDELST_CANOPY_ENDPOINT_MASS ')]
  assert [x[0]for x in events]==([day+1]if day+1 in(232,481)else[])
  assert all(abs(x[2])<=1e-9/16 and x[4]==x[3]+1 for x in events)
  record.update(boundary_sha256=sha(next_origin),endpoint_sha256=sha(endpoint),original_initial_boundary_inventory_residual_cm=rb,original_initial_endpoint_inventory_residual_cm=re,maximum_original_initial_observed_interval_residual_cm=maximum,endpoint_events=events,total_in_to_boundary_cm=math.fsum([*inputs,boundary[3]]),total_out_to_boundary_cm=math.fsum([*outputs,boundary[4]]))
  if max(abs(rb),abs(re),maximum)>1e-9:result.update(outcome='ORIGINAL_INITIAL_PERIOD_BUDGET_REFUSAL',failed_day=day);record['outcome']=result['outcome'];save_child();print(d['optimization'],day,result['outcome'],re,flush=True);break
  record['complete']=True;inputs.append(boundary[3]);outputs.append(boundary[4]);origin=next_origin;save_child()
  if day%10==0 or day+1 in(65,66,67,232,365,481):print(d['optimization'],'day',day+1,'completed',round(c['seconds'],3),'seconds','whole-residual',re,flush=True)
 else:
  final=481 if a.stop_day==481 else a.stop_day+.002
  result.update(complete=True,outcome='COMPLETED',final_endpoint_days=final,full_inclusive_period_pass=a.stop_day==481);persist()
  print(d['optimization'],'ORIGINAL_INCLUSIVE_PERIOD_COMPLETE'if a.stop_day==481 else'ORIGINAL_OWN_INITIAL_PREFIX_COMPLETE',final,flush=True)
if __name__=='__main__':main()
