"""Exercise the real input boundary on twelve original native records, no models."""
import argparse,copy,dataclasses,hashlib,io,json,pickle,struct,subprocess,sys,zipfile
from decimal import Decimal,localcontext
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from app.soil_energy64.input_receipt import BoundaryProvenance64,BoundaryRefused64,bind_warm_boundary64
from app.soil_energy08.protocol import read_request
from tests.nomacro_energy52.native_words import native

BASE='347b451b6a4c14ece5ad341e80a1d0c209211180'
DATA='bbad2b6a9faa629100659407421f292c31e3dadb'
INDEX='integration/nomacro-energy52/RAW/ENERGY52_APPLICATION_NATIVE_RAW_V1.zip.parts.json'
SCI='5a6cca5101a367dc150415be4cdf028b88e595eb'
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def blob(ref,path):return git('show',ref+':'+path)
def tree(ref):return{n.decode():h.decode()for r in git('ls-tree','-r','-z',ref).split(b'\0')if r for h,n in[r.split(b'\t',1)]}
def records(body):
 rows=[];at=0
 while at<len(body):
  assert at+8<=len(body);size=struct.unpack_from('<I',body,at)[0];assert at+size+8<=len(body)
  row=body[at+4:at+size+4];assert len(row)==size and struct.unpack_from('<I',body,at+size+4)[0]==size;rows.append(row);at+=size+8
 assert at==len(body);return rows

def validate(output):
 assert not git('status','--porcelain=v1','--untracked-files=all') and not git('for-each-ref','--format=%(refname)','refs/replace')
 old,current=tree(BASE),tree('HEAD');assert all(current.get(p)==v for p,v in old.items())
 assert all(p.startswith(('app/soil_energy64/','tests/nomacro_science64/','integration/nomacro-science64/'))or p=='.github/workflows/nomacro-science64.yml'for p in set(current)-set(old))
 ixraw=blob(DATA,INDEX);ix=json.loads(ixraw);parts=[]
 for row in ix['parts']:
  b=blob(DATA,row['path']);assert len(b)==row['bytes'] and H(b)==row['sha256'];parts.append(b)
 raw=b''.join(parts);assert len(raw)==ix['bytes'] and H(raw)==ix['sha256'];z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'));assert mf['scientific_actor']==SCI
 observed=[];refused=[];max_mass=Decimal(0)
 for outer,pin in mf['original_HTTP'].items():
  raw_http=z.read(outer);assert len(raw_http)==pin['bytes'] and H(raw_http)==pin['sha256'];zz=zipfile.ZipFile(io.BytesIO(raw_http));assert zz.testzip() is None
  result=json.loads(zz.read('RESULT.json'));hot=json.loads(zz.read('full/EXECUTION.json'));cold=json.loads(zz.read('cold/EXECUTION.json'))
  assert result['actual_source']==SCI and hot['accepted_days']==2 and cold['accepted_days']==cold['start_day']==1
  identity=hot['binding_sha256'];assert identity==cold['binding_sha256']
  lines=iter(zz.read('full/original/energy52-steps.txt').decode().splitlines());header=next(lines).split();assert header[0]=='STEP52' and int(header[1])==1
  for tag in ('ATMOS52','PORTS52','ORIGIN52','PRIMARY52','FULL52'):assert next(lines).split()[0]==tag
  q=read_request(lines);n=len(q['dz']);assert n==34
  physical=[]
  for prefix in ('cold/origin','full/original','cold/original'):
   end=zz.read(prefix+'/result.end');aux=zz.read(prefix+'/macro.bin');rs=records(end);assert len(rs)==18
   integer=lambda i:struct.unpack('<i',rs[i])[0]
   assert integer(2)==n and [integer(i)for i in [0,1,5,8,10,11,13,14,16,17]]==[1,0,1,1,0,1,0,1,0,0]
   assert len(rs[3])==len(rs[12])==8*n
   head=list(struct.unpack('<'+'d'*n,rs[3]));temperature=list(struct.unpack('<'+'d'*n,rs[12]));state=native(aux,identity)
   assert state['days']==(1 if prefix=='cold/origin' else 2)
   provenance=BoundaryProvenance64(SCI,H(end),H(aux),identity,outer+'!'+prefix+'/result.end:H-record3')
   args=dict(pressure_head_cm=head,pressure_known=[True]*n,theta=state['state']['water'],original_temperature_C=temperature,thermal_temperature_C=state['state']['temperature'],dz_cm=q['dz'],theta_sat=q['porosity'],time=state['state']['clock'],thermal_time=state['state']['clock'],provenance=provenance,expected_context=identity,freezing_active=False)
   before=pickle.dumps(args);receipt=bind_warm_boundary64(**args);assert pickle.dumps(args)==before and receipt.positive_pressure_nodes==tuple(range(23,35))
   assert receipt.pressure_head_cm==tuple(head) and receipt.model_reference_psi_m is None and not receipt.active_freezing_qualified and not receipt.whole_SWAP_energy_qualified
   with localcontext()as dc:
    dc.prec=100
    for h,m in zip(head,receipt.pressure_head_m):assert float(Decimal.from_float(h)/100)==m
    for dz,theta,mass in zip(q['dz'],args['theta'],receipt.liquid_mass_kg_m2):max_mass=max(max_mass,abs(Decimal.from_float(mass)-10*Decimal.from_float(dz)*Decimal.from_float(theta)))
   row=dataclasses.asdict(receipt);observed.append(dict(original_HTTP=outer,prefix=prefix,compiler_sha256=result['compiler_sha256'],optimization=result['optimization'],receipt=row))
   physical.append({k:v for k,v in row.items()if k!='provenance'})
   controls=[]
   def changed(label,key,value):
    bad=copy.deepcopy(args);bad[key]=value;controls.append((label,bad))
   changed('active-freezing-not-owned','freezing_active',True)
   changed('unknown-last-pressure','pressure_known',[True]*(n-1)+[False])
   changed('nonfinite-last-pressure','pressure_head_cm',head[:-1]+[float('nan')])
   changed('incomplete-pressure-vector','pressure_head_cm',head[:-1])
   changed('foreign-last-native-temperature','thermal_temperature_C',temperature[:-1]+[temperature[-1]+.125])
   changed('out-of-porosity-last-water','theta',list(args['theta'][:-1])+[q['porosity'][-1]+.01])
   ice=copy.deepcopy(args);ice['original_temperature_C']=[-.125]+temperature[1:];ice['thermal_temperature_C']=[-.125]+temperature[1:];controls.append(('unknown-ice-inventory',ice))
   changed('foreign-native-clock','thermal_time',args['time']+.125)
   changed('foreign-native-context','expected_context',('0' if identity[0]!='0' else '1')+identity[1:])
   changed('invalid-native-hash','provenance',dataclasses.replace(provenance,thermal_native_sha256='unknown'))
   expected_reasons=dict(zip(('active-freezing-not-owned','unknown-last-pressure','nonfinite-last-pressure','incomplete-pressure-vector','foreign-last-native-temperature','out-of-porosity-last-water','unknown-ice-inventory','foreign-native-clock','foreign-native-context','invalid-native-hash'),('ACTIVE_FREEZING_REQUIRES_A_SEPARATE_PRESSURE_PHASE_CONTRACT','UNKNOWN_ACTIVE_ORIGINAL_PRESSURE','NONFINITE_BOUNDARY','INCOMPLETE_WHOLE_VECTOR_SHAPE','ORIGINAL_AND_THERMAL_NATIVE_TEMPERATURES_DISAGREE','INVALID_GEOMETRY_OR_LIQUID_INVENTORY','SOIL_ICE_INVENTORY_NOT_OWNED_BY_WARM_BOUNDARY','FOREIGN_OR_NONFINITE_NATIVE_TIME','FOREIGN_NATIVE_CONTEXT','INVALID_SOURCE_OR_NATIVE_IDENTITY')))
   for label,bad in controls:
    image=pickle.dumps(bad)
    try:bind_warm_boundary64(**bad)
    except BoundaryRefused64 as error:
     assert str(error)==expected_reasons[label],(label,str(error));refused.append(dict(original_HTTP=outer,prefix=prefix,control=label,reason=str(error)))
    else:raise AssertionError(('Invalid original boundary accepted',label))
    assert pickle.dumps(bad)==image and bind_warm_boundary64(**args)==receipt
   saved=receipt.pressure_head_cm;head[0]+=1;assert receipt.pressure_head_cm==saved;head[0]-=1
  assert physical[1]==physical[2]
  assert zz.read('full/original/result.end')==zz.read('cold/original/result.end') and zz.read('full/original/macro.bin')==zz.read('cold/original/macro.bin')
 assert len(observed)==12 and len(refused)==120 and max_mass<Decimal('1e-12')
 report=dict(status='TWELVE_ORIGINAL_NATIVE_WARM_PRESSURE_PRESERVING_INPUT_RECEIPTS_AND_120_REFUSALS_PASS',actual_reader_source=git('rev-parse','HEAD').decode().strip(),baseline=BASE,source_inventory={p:H(blob('HEAD',p))for p in current if p.startswith(('app/soil_energy64/','tests/nomacro_science64/'))},all_old_canonical_entries_literal=True,original_data=DATA,original_index_path=INDEX,actual_original_full_archive_sha256=H(raw),original_scientific_actor=SCI,accepted_input_receipts=12,actual_input_refusals=120,max_mass_unit_rounding_kg_m2=str(max_mass),receipts=observed,refusals=refused,all_caller_inputs_unchanged_on_success_and_refusal=True,all_immediate_valid_retries_exact=True,all_positive_actual_pressure_preserved=True,no_retention_or_saturation_mass_pressure_inverse=True,all_four_own_cold_day2_complete_original_and_auxiliary_native_exact=True,bounded_input_boundary_qualified=True,active_freezing_qualified=False,whole_SWAP_energy_qualified=False,universal_private_water_crop_rollback_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',compiler_executions=0,model_executions=0,old_closed_owner_executed=False,old_owner_HEAD_projected=False,excluded_pair_actual_selections=0)
 output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(report,indent=2));print(report['status']);return report
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);validate(p.parse_args().output)
