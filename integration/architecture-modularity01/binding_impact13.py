"""Exact narrow source/compiled-image proof for the validator-list extension."""
import hashlib,json,struct,subprocess,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'app/hybrid_water'))
import macro_season13 as season
SCI='f14b8818da7dd86a4e4bf4cc286aeac08c52ee27'
OLD=b"('macro_season13.py','macro_season13_build.py')"
NEW=b"('macro_season13.py','macro_season13_build.py','native_inventory.py')"
H=lambda b:hashlib.sha256(b).hexdigest()
def canonical(body):return body.replace(b'\r\n',b'\n')

def verify_previous(bundle):
 bundle=Path(bundle);meta=json.loads((bundle/'APPLICATION.json').read_text());assert meta['schema']==season.SCHEMA and meta['native_limit_seconds']==20;assert set(meta['host_sources'])==set(season.HOST)-{'app/hybrid_water/native_inventory.py'}
 old_code=subprocess.check_output(['git','show',SCI+':app/hybrid_water/macro_season13.py'],cwd=R);current=(R/'app/hybrid_water/macro_season13.py').read_bytes();assert canonical(current).count(NEW)==1 and old_code.count(OLD)==1;assert canonical(current).replace(NEW,OLD,1)==old_code,'Only one added validator filename is eligible for inherited physics'
 for name,digest in meta['host_sources'].items():
  body=(R/name).read_bytes()
  if name=='app/hybrid_water/macro_season13.py':assert digest in(H(old_code),H(old_code.replace(b'\n',b'\r\n')))
  else:assert H(body)==digest,name
 validator='app/hybrid_water/native_inventory.py';old_validator=subprocess.check_output(['git','show',SCI+':'+validator],cwd=R);assert canonical((R/validator).read_bytes())==old_validator
 for row in meta['build']['compile']:assert H((R/row['source']).read_bytes())==row['source_sha256'],row['source']
 data=season.prepare(bundle/'source'/meta['manifest_name']);assert meta['sources']=={n:H(v)for n,v in data['sources'].items()}and meta['material']==data['material']
 assert meta['project']==dict(schema=season.SCHEMA,material_id=data['material']['material_id'],complete_days=data['complete_days'],calendar=data['calendar'],native_input_files={n:H(v)for n,v in data['packets'].items()})
 for name,body in data['packets'].items():assert(bundle/'input/native-input'/name).read_bytes()==body
 exe=bundle/'native-build'/Path(meta['build']['executable']).name;assert H(exe.read_bytes())==meta['build']['executable_sha256']
 expected=H(json.dumps(dict(project=meta['project'],sources=meta['sources'],executable=meta['build']['executable_sha256'],host=meta['host_sources']),sort_keys=True).encode());assert meta['binding']==expected
 return meta,dict(scientific_actor=SCI,old_host_fields=len(meta['host_sources']),new_host_fields=len(season.HOST),exact_only_one_added_validator_filename=True,validator_body_unchanged_since_actual_full_science=True,all_compiled_source_bodies_unchanged=True,old_binding=meta['binding'],old_build_source=meta['build']['source_head'],old_host_source=meta['host_source_head'],old_macro_host_git_sha256=H(old_code),current_macro_host_sha256=H(current),new_validator_sha256=H((R/validator).read_bytes()))

def runtime_sections(body):
 result={}
 if body[:2]==b'MZ':
  pe=struct.unpack_from('<I',body,0x3c)[0];assert body[pe:pe+4]==b'PE\0\0';count=struct.unpack_from('<H',body,pe+6)[0];optional=struct.unpack_from('<H',body,pe+20)[0];start=pe+24+optional;symbols,symbol_count=struct.unpack_from('<2I',body,pe+12);strings=symbols+18*symbol_count
  for i in range(count):
   at=start+40*i;name=body[at:at+8].split(b'\0')[0].decode();size,addr,raw_size,raw_start=struct.unpack_from('<4I',body,at+8)
   if name.startswith('/'):
    position=strings+int(name[1:]);name=body[position:].split(b'\0')[0].decode()
   if name.startswith(('.debug','.zdebug','.stab'))or name=='.buildid':continue
   result[name]=(size,addr,struct.unpack_from('<I',body,at+36)[0],H(body[raw_start:raw_start+raw_size]))
 elif body[:4]==b'\x7fELF':
  assert body[4:6]==b'\x02\x01';start=struct.unpack_from('<Q',body,40)[0];width,count,strings=struct.unpack_from('<3H',body,58);entries=[struct.unpack_from('<IIQQQQIIQQ',body,start+i*width)for i in range(count)];s=entries[strings];table=body[s[4]:s[4]+s[5]]
  for row in entries:
   if not row[2]&2:continue
   name=table[row[0]:].split(b'\0')[0].decode()
   if name=='.note.gnu.build-id':continue
   payload=b''if row[1]==8 else body[row[4]:row[4]+row[5]];result[name]=(row[5],row[3],H(payload))
 else:raise AssertionError('Unknown executable image')
 assert '.text'in result
 return result

def verify_compiled_identity(old_bundle,new_bundle):
 old=json.loads((Path(old_bundle)/'APPLICATION.json').read_text());new,_=season.verify_bundle(new_bundle);a,b=old['build'],new['build'];assert a['compiler_sha256']==b['compiler_sha256']and a['optimization']==b['optimization'];plain=lambda f:[x for x in f if not x.startswith(('-I','-J'))];assert plain(a['flags'])==plain(b['flags']);assert len(a['compile'])==len(b['compile'])
 for x,y in zip(a['compile'],b['compile']):assert(x['source'],x['source_sha256'],x['object_sha256'])==(y['source'],y['source_sha256'],y['object_sha256'])and y['reused_verified']
 for name in old['project']['native_input_files']:assert(Path(old_bundle)/'input/native-input'/name).read_bytes()==(Path(new_bundle)/'input/native-input'/name).read_bytes()
 old_exe=Path(old_bundle)/'native-build'/Path(a['executable']).name;new_exe=Path(new_bundle)/'native-build'/Path(b['executable']).name;sections_a=runtime_sections(old_exe.read_bytes());sections_b=runtime_sections(new_exe.read_bytes());assert sections_a==sections_b,'Runtime machine-code/data sections differ; do not inherit scientific trajectories'
 return dict(all_linked_object_payloads_and_order_exact=True,all_compiler_options_and_source_bodies_exact=True,all_native_input_packets_exact=True,runtime_executable_sections_exact=sections_a,excluded_nonruntime_metadata='PE timestamp/checksum/header and nonruntime debug/symbol tables, ELF build-id note only. Actual original and new complete executable bytes and hashes remain retained.',old_executable_sha256=H(old_exe.read_bytes()),new_executable_sha256=H(new_exe.read_bytes()),native_model_replay_claim=False)
