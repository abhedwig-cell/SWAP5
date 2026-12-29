"""Independent original HTTP six-profile public/private/energy read, no models."""
import argparse,io,itertools,json,pathlib,struct,sys,traceback,zipfile
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import RetainedArchive,H,git
from tests.nomacro_science102.evidence import LogicalPath
from tests.nomacro_science108.inspect import binding,public,rollback,witness,logical_native,same
from app.soil_energy08.protocol import frames
SOURCE='294f7c65b6ef715adb150a1ea446574736018347'

def binary_image(v):
 if type(v) is float:return b'd'+struct.pack('!d',v)
 if type(v) is bool:return b't' if v else b'f'
 if type(v) is int:return b'i'+struct.pack('!q',v)
 if isinstance(v,str):b=v.encode();return b's'+struct.pack('!I',len(b))+b
 if isinstance(v,(list,tuple)):return b'l'+struct.pack('!I',len(v))+b''.join(binary_image(x) for x in v)
 if isinstance(v,dict):return b'm'+binary_image(sorted(v.items()))
 if v is None:return b'n'
 raise TypeError(type(v))

def images(reader,prefix,binding):
 native=logical_native(reader,prefix+'/selected/full',3,binding);assert native==logical_native(reader,prefix+'/selected/cold',3,binding)
 def blocks(kind):
  raw=reader(prefix+'/selected/'+kind+'/original/energy08-trace.txt');parts=raw.split(b'ENERGY08_STEP');assert parts[0]==b'';return [(tuple(map(float,p.splitlines()[0].split())),b'ENERGY08_STEP'+p) for p in parts[1:]]
 full,cold=blocks('full'),blocks('cold');assert cold;selected=b''.join(b for (t,dt),b in full if t>=cold[0][0][0]);assert selected==b''.join(b for _,b in cold),'Own raw soil cold suffix differs'
 path=LogicalPath(reader,prefix+'/selected/full/original');soil=list(frames(path/'energy08-trace.txt'));rows=(path/'energy24-surface.txt').read_text().splitlines();assert len(rows)==len(soil)*4;result={}
 for i,frame in enumerate(soil):
  h=rows[4*i].split();assert len(h)==5;surface=tuple(tuple(map(float,rows[4*i+j].split())) for j in [1,2,3]);key=struct.pack('!dd',frame[0],frame[1]);assert key not in result;result[key]=binary_image((frame,surface))
 return native,result

def main(cache,out):
 assert out.is_dir() and not any(out.iterdir());actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');selection=json.loads((R/'tests/nomacro_science108/SELECT_NATIVE108.json').read_bytes());local=RetainedArchive(selection['local108']);role=json.loads((R/'integration/nomacro-science108/INPUT_ROLE_CUSTODY_V1.json').read_bytes());assert role['field_measurement_or_historical_equivalence_claimed'] is False and role['new_values_invented_in108'] is False
 r=dict(status='BEFORE_INDEPENDENT_NATIVE108_SIX_PROFILE_READ',actual_reader_source=actor,actual_native_source=SOURCE,contexts={},actual_controlled_input_role=role,model_executions=0,compiler_executions=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0);native_images={};trace_images={}
 def save():(out/'FRESH_NATIVE108.json').write_text(json.dumps(r,indent=2)+'\n')
 save()
 try:
  def context(name,reader,build,prefix,shape,gap,case_reader):
   b=binding(reader,build,case_reader);p=public(reader,prefix);d=rollback(reader,shape);w=witness(reader,gap,shape);report=dict(binding=b,public=p,rollback=d,witness=w);native_images[name],trace_images[name]=images(reader,prefix,json.loads(reader(prefix+'/CURRENT108.json'))['routes']['selected']['binding']);r['contexts'][name]=report;save();return report
  for opt in ['O0','O2']:
   read=local.read;b='local-'+opt+'/build';prefix='audit/public-'+opt+'-v1';shape='audit/rollback-'+opt+'-v1';gap='audit/witness-'+opt+'-v1';context('local-'+opt,read,b,prefix,shape,gap,lambda n:read('qualified-inputs/case/'+n))
  cut=json.loads((cache.parent/'science108-public-finite-canopy-audit-v1/ORIGINAL_NATIVE108_HTTP_CUSTODY_V1.json').read_bytes());assert cut['actual_source']==SOURCE and cut['original_run_conclusion']=='success';members=0
  for ar in cut['artifacts']:
   body=(cache/(str(ar['id'])+'.zip')).read_bytes();assert H(body)==ar['sha256'] and len(body)==ar['bytes'];z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None;index=json.loads((cache/(str(ar['id'])+'-MEMBERS.json')).read_bytes())
   for n,pin in index.items():raw=z.read(n);assert len(raw)==pin['bytes'] and H(raw)==pin['sha256'];members+=1
   q=json.loads(z.read('NATIVE108.json'));assert q['actual_source']==SOURCE and q['status']=='NATIVE108_CURRENT_HOST_O0_O2_PUBLIC_FULL_COLD_ENERGY_LITERAL_PRESERVATION_AND_N34_PRIVATE_GAP_RESTORE_PASS' and q['actual_public_model_child_processes']==16 and q['actual_thermal_shape_driver_processes']==24;host='Windows' if 'windows' in ar['name'] else 'Ubuntu'
   for n,sha in role['all_actual_controlled_input_hashes_exact'].items():assert H(z.read('inputs/case/'+n))==sha
   assert H(z.read('inputs/energy24.dat'))==role['forcing_sha256']
   for opt in ['O0','O2']:
    report=context(host+'-'+opt,z.read,opt+'/build',opt+'/public',opt+'/rollback',opt+'/witness',lambda n:z.read('inputs/case/'+n));expected=json.loads(z.read(opt+'/FRESH_NATIVE108.json'));assert same(report,expected) and same(expected,q['contexts'][opt])
  pairs=[];tracepairs=[]
  for left,right in itertools.combinations(r['contexts'],2):
   for name,a in native_images[left].items():b=native_images[right][name];pairs.append(dict(left=left,right=right,part=name,exact=a==b,left_bytes=len(a),right_bytes=len(b),left_sha256=H(a),right_sha256=H(b)))
   a,b=trace_images[left],trace_images[right];shared=set(a)&set(b);tracepairs.append(dict(left=left,right=right,exact_time_step_pairs=len(shared),exact=sum(a[k]==b[k] for k in shared),unequal=sum(a[k]!=b[k] for k in shared),unpaired_left=len(set(a)-set(b)),unpaired_right=len(set(b)-set(a))))
  r.update(status='INDEPENDENT_SIX_PROFILE108_PUBLIC_FULL_COLD_ENERGY_LITERAL_PRESERVATION_N34_ORIGINAL_GAP_AND_PRIVATE_RESTORE_PASS',original_native_regular_members_read=members,native_pairs=pairs,native_selected_pairs=len(pairs),native_exact_pairs=sum(q['exact'] for q in pairs),native_unequal_pairs=sum(not q['exact'] for q in pairs),trace_image_pairs=tracepairs,accepted_trace_image_definition='Exact binary64 request/result and surface/root/wet vectors, including reported diagnostics; frames paired only by exact binary64 time and step; surface input_trial_sequence identifier excluded',accepted_trace_exact_pairs=sum(q['exact'] for q in tracepairs),accepted_trace_unequal_pairs=sum(q['unequal'] for q in tracepairs),unpaired_accepted_frames=sum(q['unpaired_left']+q['unpaired_right'] for q in tracepairs),unequal_source_level_cause='NOT_ESTABLISHED',universal_cross_host_bitwise_qualified=False,current_public_runtime_and_own_cold_for_controlled_case_qualified=True,current_public_bundle_n34_private_restore_qualified=True,field_measurement_or_historical_equivalence_claimed=False)
  assert len(r['contexts'])==6 and members==4494 and git('rev-parse','HEAD').decode().strip()==actor and not git('status','--porcelain');save();print(json.dumps({k:r[k] for k in ['status','original_native_regular_members_read','native_selected_pairs','native_exact_pairs','native_unequal_pairs','accepted_trace_exact_pairs','accepted_trace_unequal_pairs','unpaired_accepted_frames']}))
 except BaseException as e:r.update(status='INDEPENDENT_NATIVE108_ORIGINAL_READER_FAILURE_PRESERVED_NOT_QUALIFIED',exception=type(e).__name__,reason=str(e));(out/'ORIGINAL_EXCEPTION108.txt').write_text(traceback.format_exc());save();raise

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--cache',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();main(a.cache,a.output)
