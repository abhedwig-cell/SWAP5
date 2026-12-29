"""Read actual original H native records through literal archived writer semantics."""
import hashlib,io,json,math,struct,subprocess,zipfile
from pathlib import Path
R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');W=Path(__file__).parent
BASE='347b451b6a4c14ece5ad341e80a1d0c209211180';DATA='bbad2b6a9faa629100659407421f292c31e3dadb';INDEX='integration/nomacro-energy52/RAW/ENERGY52_APPLICATION_NATIVE_RAW_V1.zip.parts.json'
H=lambda b:hashlib.sha256(b).hexdigest()
def blob(ref,path):return subprocess.check_output(['git','show',ref+':'+path],cwd=R)
def records(body):
 out=[];at=0
 while at<len(body):
  assert at+8<=len(body);size=struct.unpack_from('<I',body,at)[0];assert at+size+8<=len(body)
  row=body[at+4:at+size+4];assert len(row)==size and struct.unpack_from('<I',body,at+size+4)[0]==size;out.append(row);at+=size+8
 assert at==len(body);return out
sourcepath='reference/swap-4.3.1/source-archives/SWAP.ZIP';rawsource=blob(BASE,sourcepath);assert H(rawsource)=='1a2d798994c2990b397f9349317e3a26f40662fbcff55c9ea484dd638af45151'
sz=zipfile.ZipFile(io.BytesIO(rawsource));assert sz.testzip() is None;source=sz.read('SWAP/swapoutput.f90');text=source.decode('cp1252')
need=['call my_rwsint(unit_ini, rw, sw_end, "SWEND")','call my_rwsint(unit_ini, rw, sw_endfilter, "SWENDFILTER")','call my_rwsint(unit_ini, rw, sw_value, "NUMNOD")','call my_rwadou(unit_ini, rw, h, "H", size(h), numnod)','call my_rwsdou(unit_ini, rw, pond, "POND")','subroutine my_rwadou(iun, rw, var, txt, ildec, il)','write(iun) (var(i),i=1,il)','subroutine my_rwsint(iun, rw, var, txt)','write(iun) var']
for v in need:assert v in text,v
assert text.index(need[2])<text.index(need[3])<text.index(need[4])
ixraw=blob(DATA,INDEX);ix=json.loads(ixraw);parts=[]
for pin in ix['parts']:
 b=blob(DATA,pin['path']);assert len(b)==pin['bytes'] and H(b)==pin['sha256'];parts.append(b)
raw=b''.join(parts);assert len(raw)==ix['bytes'] and H(raw)==ix['sha256'];z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'));assert mf['scientific_actor']=='5a6cca5101a367dc150415be4cdf028b88e595eb'
variants=[]
for name,pin in mf['original_HTTP'].items():
 b=z.read(name);assert len(b)==pin['bytes'] and H(b)==pin['sha256'];zz=zipfile.ZipFile(io.BytesIO(b));assert zz.testzip() is None
 build=json.loads(zz.read('application-build/BUILD.json'));result=json.loads(zz.read('RESULT.json'));assert result['actual_source']==mf['scientific_actor'] and result['excluded_pair_actual_selections']==0
 rows=[]
 for member in ('cold/origin/result.end','full/original/result.end','cold/original/result.end'):
  body=zz.read(member);rs=records(body);assert len(rs)==18
  integer=lambda i:struct.unpack('<i',rs[i])[0]
  n=integer(2);assert n==34 and [integer(i)for i in [0,1,5,8,10,11,13,14,16,17]]==[1,0,1,1,0,1,0,1,0,0]
  assert len(rs[3])==len(rs[12])==8*n
  head=list(struct.unpack('<'+'d'*n,rs[3]));temp=list(struct.unpack('<'+'d'*n,rs[12]));assert all(map(math.isfinite,head+temp)) and min(temp)>=0
  rows.append(dict(member=member,bytes=len(body),sha256=H(body),original_sequential_records=len(rs),H_record_zero_based=3,H_record_payload_sha256=H(rs[3]),head_cm=head,temperature_C=temp,positive_pressure_nodes=[i+1 for i,h in enumerate(head)if h>0],pressure_was_read_not_inverted_from_water_mass=True))
 assert zz.read('full/original/result.end')==zz.read('cold/original/result.end')
 variants.append(dict(original_HTTP_member=name,original_HTTP_sha256=H(b),compiler_sha256=result['compiler_sha256'],optimization=result['optimization'],actual_source=result['actual_source'],records=rows,hot_and_own_cold_day2_complete_original_native_equal=True))
report=dict(status='ACTUAL_ORIGINAL_PRESSURE_NATIVE_BYTES_LOCATED_AND_DECODED_NO_NEW_PHYSICS_QUALIFICATION',actual_reader_source=BASE,original_scientific_actor=mf['scientific_actor'],original_data=DATA,original_index_path=INDEX,original_index_sha256=H(ixraw),actual_whole_raw_sha256=H(raw),original_writer=dict(data=BASE,path=sourcepath,archive_sha256=H(rawsource),member='SWAP/swapoutput.f90',member_sha256=H(source),actual_statements=need),variants=variants,decoded_native_records=12,read_original_native_pressure_not_saturated_mass_inverse=True,original_pressure_at_internal_E52_intervals='UNKNOWN_NOT_CAPTURED_BY_THIS_BOUNDARY_READ',freezing_feedback_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',compiler_executions=0,model_executions=0,original_periods_reexecuted=0,old_closed_owner_executed=False,excluded_pair_actual_selections=0)
(W/'ORIGINAL_PRESSURE_NATIVE_READ_V1.json').write_text(json.dumps(report,indent=2));print(json.dumps(dict(status=report['status'],native_records=12,contexts=[dict(compiler=v['compiler_sha256'],opt=v['optimization'],positive_nodes=[len(r['positive_pressure_nodes'])for r in v['records']])for v in variants]),indent=2))
