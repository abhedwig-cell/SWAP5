"""Locate real retained original hydraulic native records without executing a model."""
import hashlib,io,json,subprocess,zipfile
from pathlib import Path
R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');W=Path(__file__).parent
DATA='bbad2b6a9faa629100659407421f292c31e3dadb';INDEX='integration/nomacro-energy52/RAW/ENERGY52_APPLICATION_NATIVE_RAW_V1.zip.parts.json'
H=lambda b:hashlib.sha256(b).hexdigest()
def blob(ref,path):return subprocess.check_output(['git','show',ref+':'+path],cwd=R)
index_body=blob(DATA,INDEX);ix=json.loads(index_body);parts=[]
for row in ix['parts']:
 b=blob(DATA,row['path']);assert len(b)==row['bytes'] and H(b)==row['sha256'];parts.append(b)
raw=b''.join(parts);assert len(raw)==ix['bytes'] and H(raw)==ix['sha256'];z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
mf=json.loads(z.read('MANIFEST.json'));assert mf['scientific_actor']=='5a6cca5101a367dc150415be4cdf028b88e595eb'
rows=[]
for n,pin in mf['original_HTTP'].items():
 b=z.read(n);assert len(b)==pin['bytes'] and H(b)==pin['sha256'];zz=zipfile.ZipFile(io.BytesIO(b));assert zz.testzip() is None
 names=[name for name in zz.namelist()if not name.endswith('/') and (name.endswith('result.end') or name.endswith('checkpoint.zip') or name.endswith('swapoutput.f90') or name.endswith('swap.swp') or ('checkpoint' in name and name.endswith('.zip')))]
 rows.append(dict(original_HTTP_member=n,bytes=len(b),sha256=H(b),candidate_native_and_source_members=names))
report=dict(status='ACTUAL_ORIGINAL_PRESSURE_WRITER_AND_NATIVE_LOCATORS_PENDING_DECODE',data=DATA,index_path=INDEX,index_sha256=H(index_body),actual_full_archive_bytes=len(raw),actual_full_archive_sha256=H(raw),all_parts_whole_archive_and_original_HTTP_crc_sha_verified=True,original_actor=mf['scientific_actor'],original_HTTP=rows,compiler_executions=0,model_executions=0,old_closed_owner_executed=False,new_scientific_qualification=False,excluded_pair_actual_selections=0)
(W/'ORIGINAL_PRESSURE_NATIVE_LOCATORS_V1.json').write_text(json.dumps(report,indent=2));print(json.dumps(rows,indent=2))
