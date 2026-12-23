"""Read immutable Git archive bytes, native inventories and linked field history.

No model execution, mutable working-path substitution or automatic admission.
"""
import argparse,hashlib,io,json,math,re,struct,subprocess,zipfile,zlib
from pathlib import Path
from run import ROOT

def sha(b):return hashlib.sha256(b).hexdigest()
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
def check_call(c):
 assert c['returncode']==0 and math.isfinite(c['seconds'])and 0<=c['seconds']<=20
def observations(text):
 return [list(map(float,x.split()[1:]))for x in text.splitlines()if x.strip().startswith('ANDELST_BOOTSTRAP_PERIOD ')]
def budget(stock,initial,inputs,outputs):
 value=math.fsum([stock,-initial,-inputs,outputs]);assert math.isfinite(value)and abs(value)<=1e-9;return value
def check_days(days):assert [x['day']for x in days]==list(range(1,481))

class Archives:
 def __init__(self,spec):
  self.parts=[];self.index={};self.checked=[]
  commit=spec['evidence_commit'];assert re.fullmatch('[0-9a-f]{40}',commit)
  for item in spec['archives']:
   path='integration/macro-complete01/'+item['archive'];assert item['archive'].startswith('PRIORITY04_')and '/'not in item['archive']
   blob=git('show',commit+':'+path);assert sha(blob)==item['sha256']
   z=zipfile.ZipFile(io.BytesIO(blob));assert z.testzip()is None;self.parts.append(z)
   manifest=json.loads(z.read('manifest.json'));seen=set()
   for row in manifest['files']:
    assert row['member']=='bodies/'+row['sha256']
    if row['member']not in seen:
     body=z.read(row['member']);assert len(body)==row['bytes']and sha(body)==row['sha256'];seen.add(row['member'])
    if row['path'].startswith('raw/'):
     if row['path']in self.index:assert self.index[row['path']][1]['sha256']==row['sha256']
     self.index[row['path']]=(z,row)
   self.checked.append(dict(archive=item['archive'],sha256=sha(blob),all_unique_bodies_verified=len(seen)))
 def body(self,name):
  z,row=self.index['raw/'+name];b=z.read(row['member']);assert len(b)==row['bytes']and sha(b)==row['sha256'];return b
 def receipt(self,name):return json.loads(self.body(name+'/result.json'))
 def receipt_sha(self,name):return sha(self.body(name+'/result.json'))

class NativeInventory:
 def __init__(self,description,payload):
  assert sha(payload)==description['payload_sha256']
  self.data={x['name']:struct.unpack('<'+str(x['bytes']//8)+('q'if x['type']=='i8'else'd'),payload[x['offset']:x['offset']+x['bytes']])for x in description['schema']}
  self.initial=math.fsum(t*d*a for t,d,a in zip(self.data['theta'],self.data['dz'],self.data['matrix_area']))+math.fsum(self.data['water'])
 def read(self,b):
  assert len(b)%8==4 and zlib.crc32(b[:-4])==struct.unpack('<I',b[-4:])[0]
  q=struct.unpack('<'+'q'*((len(b)-4)//8),b[:-4]);r=struct.unpack('<'+'d'*len(q),b[:-4])
  n=q[13];start=26+2*n;nd=q[start+2];assert(q[1],q[3],n,nd)==(4,509801,112,5)
  footer=len(q)-4-2*n;assert q[footer:footer+4]==(1,509801,n,0)
  assert r[footer+4:footer+4+n]==self.data['z']and r[footer+4+n:footer+4+2*n]==self.data['dz']
  water=start+7+nd+4*nd*n;surface=footer-18;assert surface==start+7+nd+5*nd*n+n
  assert all(math.isfinite(x)for x in r[26:26+2*n])
  stock=math.fsum([*(r[26+n+i]*self.data['dz'][i]*self.data['matrix_area'][i]for i in range(n)),*r[water:water+nd*n],r[24],r[surface+3]])
  assert math.isfinite(stock)and math.isfinite(r[11]);return stock,r[11],q[10]

def verify(spec,controls=False):
 assert spec['source_tree']=='9e246577a1246a7d97f18cefd06d4b7f48cea169'
 assert git('rev-parse','HEAD:src').decode().strip()==spec['source_tree']
 a=Archives(spec);initial=json.loads(a.body('original-initialization-003/result.json'));inv=NativeInventory(initial,a.body('original-initialization-003/initial-context.bin'))
 variants=[];all_native=[];source_images={};source_units=set()
 for opt in ('O0','O2'):
  prefix='hydraulic-wall-own-initial-'+opt+'-289';p=a.receipt(prefix)
  assert p['complete']and p['macro_hydraulic_profile']['parameter_id']==509801 and not p['macro_hydraulic_profile']['source_state_transfer']
  for row in p['objects']:
   if row['source'].startswith('src/'):
    name=row['source']
    if name not in source_images:
     body=git('show','HEAD:'+name);source_images[name]={sha(body),sha(body.replace(b'\r\n',b'\n').replace(b'\n',b'\r\n'))}
    assert row['source_sha256']in source_images[name],name
    source_units.add(name)
  for key in ('core_residual_budget','interval_mass_budget_allocated','harvest_endpoints','perched_jacobian_enabled','source_window_step_proposal','origin_aware_rain_clock'):assert p[key]is True
  assert p['original_maximum_outer_step_days']==.002 and not p['surface_verification_perturbation']and not p['canopy_endpoint_control']
  for c in p['runs'].values():check_call(c)
  first=observations(p['runs']['forcing-window-day']['stdout']);boundary=next(x for x in first if x[0]==1)
  previous=a.body(prefix+'/day-boundary-checkpoint.bin');assert sha(previous)==p['files']['day-boundary-checkpoint.bin']['sha256']
  assert inv.read(previous)[1]==1;maximum=max(abs(budget(x[2],inv.initial,x[3],x[4]))for x in first)
  maximum=max(maximum,abs(budget(inv.read(previous)[0],inv.initial,boundary[3],boundary[4])))
  total_in=boundary[3];total_out=boundary[4];images=[sha(previous)];max_seconds=p['runs']['forcing-window-day']['seconds'];events=[]
  head='hydraulic-wall-own-prefix-'+opt+'-294';tail='hydraulic-wall-original-period-'+opt+'-300';h=a.receipt(head);t=a.receipt(tail)
  assert h['complete']and t['complete']and t['full_inclusive_period_pass']and t['final_endpoint_days']==481
  assert h['prefix_receipt_sha256']==a.receipt_sha(prefix)==t['prefix_receipt_sha256']and t['continued_prefix_receipt_sha256']==a.receipt_sha(head)
  days=h['days']+t['days'];check_days(days)
  day_bodies={}
  for record in days:
   day=record['day'];label=(head if day<67 else tail)+f'/day-{day:03d}';d=a.receipt(label)
   assert record['receipt_sha256']==a.receipt_sha(label)and d['complete']and d['outcome']=='COMPLETED'
   check_call(d['run']);max_seconds=max(max_seconds,d['run']['seconds'])
   current={name:a.body(label+'/'+name)for name in d['files']}
   for name,b in current.items():assert len(b)==d['files'][name]['bytes']and sha(b)==d['files'][name]['sha256']
   assert current['day-final.bin-restored-initial.bin']==previous
   rr=observations(d['run']['stdout']);assert rr and rr[-1][0]==min(day+1+.002,481)
   for x in rr:maximum=max(maximum,abs(budget(x[2],inv.initial,math.fsum([total_in,x[3]]),math.fsum([total_out,x[4]]))))
   boundary=next(x for x in rr if x[0]==day+1);previous=current['day-final.bin'if day==480 else'day-final.bin-day-'+str(day+1)+'.bin']
   stock,clock,revision=inv.read(previous);assert clock==day+1
   total_in=math.fsum([total_in,boundary[3]]);total_out=math.fsum([total_out,boundary[4]])
   maximum=max(maximum,abs(budget(stock,inv.initial,total_in,total_out)))
   found=[list(map(float,x.split()[1:]))for x in d['run']['stdout'].splitlines()if x.strip().startswith('ANDELST_CANOPY_ENDPOINT_MASS ')]
   assert [x[0]for x in found]==([day+1]if day+1 in(232,481)else[])
   assert all(abs(x[2])<=1e-9/16 and x[4]==x[3]+1 for x in found);events.extend(found)
   images.append({name:sha(b)for name,b in current.items()});day_bodies[day]=current
  final='hydraulic-wall-final-cold-'+opt+'-318';d=a.receipt(final);assert d['complete']and d['final_hot_cold_native_exact']and d['own480boundary_exact']
  check_call(d['prepare_run']);check_call(d['run'])
  assert a.body(final+'/hot.bin-day-480.bin')==day_bodies[479]['day-final.bin-day-480.bin']
  assert a.body(final+'/hot.bin')==previous and a.body(final+'/hot.bin-restored-initial.bin')==a.body(final+'/prepare.bin')
  actual_target=max(x[0]for x in observations(a.receipt(tail+'/day-479')['run']['stdout'])if x[0]<480)
  assert inv.read(a.body(final+'/prepare.bin'))[1]==actual_target==d['hot_start_days']
  variants.append(dict(optimization=opt,initial_inventory_cm=inv.initial,final_inventory_cm=stock,total_input_cm=total_in,total_output_cm=total_out,maximum_independent_inventory_residual_cm=maximum,maximum_daily_native_seconds=max_seconds,final_hot_native_seconds=d['run']['seconds'],actual_final_lookback_clock_days=actual_target,harvest_events=events));all_native.append(images)
 assert all_native[0]==all_native[1]
 result=dict(scope='Independent read of immutable Git bytes: original-initial inclusive481day selected v5water/calendar application, complete exact daily native chaining and final exact original-clock hot/cold. No model replay, whole historical equivalence or automatic canonical admission.',source_tree=spec['source_tree'],evidence_commit=spec['evidence_commit'],archives=a.checked,variants=variants,actual_compiled_production_units_matched_current_source=len(source_units),all_480_daily_native_sets_O0_O2_exact=True,complete=True,model_calls=0,compiler_calls=0,canonical_admitted=False,full_macro_goal_achieved=False)
 if controls:
  baseline=a.body('hydraulic-wall-own-initial-O0-289/day-boundary-checkpoint.bin');stock=inv.read(baseline)[0];refusals=[]
  def refused(label,fn):
   try:fn()
   except(AssertionError,KeyError,ValueError):refusals.append(label)
   else:raise AssertionError('Validator accepted '+label)
  def altered(index,value,kind='d'):
   b=bytearray(baseline);struct.pack_into('<'+kind,b,index*8,value);struct.pack_into('<I',b,len(b)-4,zlib.crc32(b[:-4]));return bytes(b)
  theta=struct.unpack_from('<d',baseline,(26+112)*8)[0]
  refused('CRC_correct_unbooked_matrix_water',lambda:budget(inv.read(altered(26+112,theta+1e-4))[0],stock,0,0))
  wrong=bytearray(altered(3,509802,'q'));footer=(len(wrong)-4)//8-4-224;struct.pack_into('<q',wrong,(footer+1)*8,509802);struct.pack_into('<I',wrong,len(wrong)-4,zlib.crc32(wrong[:-4]))
  refused('CRC_correct_foreign_parameter_identity',lambda:inv.read(bytes(wrong)))
  refused('CRC_correct_nonfinite_matrix_head',lambda:inv.read(altered(26,float('nan'))))
  bad=bytearray(baseline);bad[250]^=1;refused('corrupted_native_CRC',lambda:inv.read(bytes(bad)))
  refused('missing_native_seconds_is_not_zero',lambda:check_call({'returncode':0}))
  refused('successful_but_over_twenty_seconds',lambda:check_call({'returncode':0,'seconds':20.0001}))
  refused('nonfinite_native_seconds',lambda:check_call({'returncode':0,'seconds':float('nan')}))
  refused('missing_final_day_is_not_full481',lambda:check_days([{'day':i}for i in range(1,480)]))
  refused('foreign_source_tree',lambda:verify(dict(spec,source_tree='0'*40)))
  result['data_validator_refusals']=refusals
  result['negative_control_role']='Data-validator controls only; zero Fortran trials. Actual model rejection/rollback evidence remains separately preserved.'
 return result

def main():
 p=argparse.ArgumentParser();p.add_argument('--spec',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--controls',action='store_true');a=p.parse_args()
 out=a.output.resolve();assert ROOT not in out.parents;out.mkdir(parents=True,exist_ok=False)
 result=verify(json.loads(a.spec.read_text()),a.controls);(out/'result.json').write_text(json.dumps(result,indent=2)+'\n');print('IMMUTABLE_GIT_MACRO_FULL_SCIENCE_BYTES_VERIFIED',result['variants'],result.get('data_validator_refusals',[]))

if __name__=='__main__':main()
