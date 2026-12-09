"""Read an actual small normalizer result; supplemental refusals reuse its verified executable."""
import argparse,hashlib,importlib.util,io,json,math,os,struct,subprocess,time,zipfile,zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
sys=__import__('sys');sys.path.insert(0,str(ROOT/'app/hybrid_water'))
from macro_material_general07 import verify_prepared_material
p=argparse.ArgumentParser();p.add_argument('--result',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();folder=a.result.resolve();r=json.loads((folder/'RESULT.json').read_text());assert r['complete']
a.output.mkdir(parents=True,exist_ok=False)
for row in r['objects']:
 assert H((ROOT/row['source']).read_bytes())==row['source_sha256'],'Changed normalization production dependency'
 c=row['command'];assert c['returncode']==0 and not c['censored']and c['seconds']<=20
for run in r['runs']:
 c=run['command'];assert c['returncode']==0 and not c['censored']and c['seconds']<=20
assert r['link']['returncode']==0 and not r['link']['censored']and r['link']['seconds']<=20
for name,digest in r['files'].items():assert H((folder/name).read_bytes())==digest
spec=importlib.util.spec_from_file_location('raw',ROOT/'tests/macro_release06/data.py');raw=importlib.util.module_from_spec(spec);spec.loader.exec_module(raw);e=raw.Evidence()
if os.name=='nt':native=e.read('evidence/O0-initial006/day-0001/native.bin-initial.bin')
else:
 with zipfile.ZipFile(io.BytesIO(e.read('evidence/ubuntu481-O0/artifact.zip')))as z:native=z.read('macro-release06-evidence/public-run/day-0001/native.bin-initial.bin')
normalized=(folder/'default-original.normalized').read_bytes();n,nd=struct.unpack_from('<2i',normalized);assert(n,nd)==(112,5)
assert normalized[8+2*n*8:8+3*n*8]==native[8*26:8*(26+n)],'Old actual original-initial pressure head changed'
assert normalized[8+3*n*8:8+4*n*8]==native[8*(26+n):8*(26+2*n)],'Old actual original-initial moisture changed'
count=7+nd+5*nd*n+n
assert normalized[-8*count:]==native[8*(26+2*n):8*(26+2*n+count)],'Old actual initial entire macro continuation changed'
assert normalized==(folder/'explicit-transfer.normalized').read_bytes()
case=(folder/'manufactured50702.bin').read_bytes();schema,n,nl,nd,identity,_=struct.unpack_from('<6q',case);assert(schema,n,nl,nd)==(50702,5,1,2)
# Independently calculate hydrostatic initial STATIC macro water from the
# explicit new input only. Dynamic/sorption history is not counted as water.
document=json.loads((folder/'manufactured50702.json').read_text());gwl=document['values']['initial_groundwater_cm'];top=0.;terms=[]
verify_prepared_material(case,document,r['manufactured'])
for dz,static in zip(document['dz_cm'],document['static_macropore_cm']):
 bottom=top-dz;terms.append(min(1.,max(0.,(gwl-bottom)/dz))*static);top=bottom
expected=math.fsum(terms)
ready=next(run['command']['stdout']for run in r['runs']if run['label']=='explicit-five-cell');reported=float(ready.split()[-1]);assert abs(reported-expected)<=1e-14
exe=Path(r['runs'][0]['command']['argv'][0]);assert H(exe.read_bytes())==r['executable_sha256']
records=[]
for label,offset,kind,value in [('zero-nodes',8,'q',0),('excessive-nodes',8,'q',20001),('zero-sorption-alpha',8*(22+2*n+19*nl),'d',0.),('negative-static-volume',8*(22+2*n+21*nl),'d',-1.)]:
 body=bytearray(case);struct.pack_into('<'+kind,body,offset,value);struct.pack_into('<I',body,len(body)-4,zlib.crc32(body[:-4]));path=a.output/(label+'.bin');path.write_bytes(body);target=a.output/(label+'.normalized');start=time.monotonic()
 q=subprocess.run([str(exe),str(path),str(identity),'allow',str(target)],capture_output=True,timeout=20,env={**os.environ,'PATH':str(exe.parent)+os.pathsep+'C:/msys64/ucrt64/bin'+os.pathsep+os.environ.get('PATH','')});elapsed=time.monotonic()-start
 assert q.returncode==0 and elapsed<=20 and b'MATERIAL_REFUSED'in q.stdout and not target.exists(),(label,q.stdout,q.stderr)
 assert path.read_bytes()==bytes(body)
 records.append(dict(label=label,returncode=q.returncode,seconds=elapsed,limit_seconds=20,stdout=q.stdout.decode(),stderr=q.stderr.decode(),crc_correct=True,refused=True,input_sha256=H(body)))
forged=dict(r['manufactured'],packet_sha256=H(body))
try:verify_prepared_material(bytes(body),document,forged)
except ValueError:source_bound_tamper_refused=True
else:raise AssertionError('CRC-correct modified material and forged claimed digest accepted')
report=dict(complete=True,scope='Actual same-host original native initial state and explicit normalized material; supplemental semantic refusals only. No hydraulic model trajectory.',producer_source=r['source_commit'],actual_original_native_sha256=H(native),actual_initial_heads_moisture_and_entire_macro_payload_exact=True,expected_manufactured_static_water_cm=expected,reported_manufactured_initial_water_cm=reported,supplemental_native_calls=len(records),supplemental_refusals=records,source_bound_crc_correct_tamper_and_forged_digest_refused=source_bound_tamper_refused,compiler_calls=0,field_qualified=False)
(a.output/'RESULT.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
