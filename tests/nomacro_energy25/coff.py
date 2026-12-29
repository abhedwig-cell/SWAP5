"""Test-only exact-invertible COFF local-symbol visibility; numerical bytes stay literal."""
import argparse,hashlib,json,re,struct
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
TARGETS={'tmpold','thoma','thomb','thomc','thomf','thomx','theave','heacnd','fair','tsoiltb'}
def expose(body):
 assert len(body)>=20
 machine,nsections,timestamp,symbol_offset,nsymbols,optional,flags=struct.unpack_from('<HHIIIHH',body)
 assert machine==0x8664 and optional==0 and 0<nsections<100 and nsymbols>0
 strings=symbol_offset+18*nsymbols;string_size=struct.unpack_from('<I',body,strings)[0];assert strings+string_size<=len(body)
 sections=[]
 for k in range(nsections):
  offset=20+40*k;name=body[offset:offset+8].rstrip(b'\0').decode('ascii');raw_size,raw_offset,reloc_offset=struct.unpack_from('<III',body,offset+16);relocs=struct.unpack_from('<H',body,offset+32)[0]
  characteristics=struct.unpack_from('<I',body,offset+36)[0]
  if raw_size and raw_offset==0:assert characteristics&0x80;raw=b''
  else:assert raw_offset+raw_size<=len(body);raw=body[raw_offset:raw_offset+raw_size]
  assert reloc_offset+10*relocs<=len(body)
  sections.append(dict(name=name,allocated_bytes=raw_size,stored_bytes=len(raw),sha256=H(raw),relocations=relocs,relocations_sha256=H(body[reloc_offset:reloc_offset+10*relocs])))
 modified=bytearray(body);changed=[];found=set();index=0
 while index<nsymbols:
  offset=symbol_offset+18*index;name=body[offset:offset+8]
  if name[:4]==b'\0'*4:
   start=strings+struct.unpack_from('<I',name,4)[0];end=body.index(b'\0',start);assert strings+4<=start<end<strings+string_size;name=body[start:end]
  else:name=name.rstrip(b'\0')
  name=name.decode('ascii');value,section,kind,storage,aux=struct.unpack_from('<IhHBB',body,offset+8);match=re.fullmatch(r'([a-z]+)\.[0-9]+',name)
  if match and match[1] in TARGETS:
   prefix=match[1];assert prefix not in found and storage==3 and aux==0 and 1<=section<=nsections and sections[section-1]['name'] in ('.bss','.data');found.add(prefix);modified[offset+16]=2
   changed.append(dict(symbol=name,prefix=prefix,value=value,section=section,storage_byte_offset=offset+16,old=3,new=2))
  index+=1+aux
 assert found==TARGETS and len(changed)==10 and index==nsymbols
 actual=bytes(modified);reverse=bytearray(actual)
 for q in reversed(changed):assert reverse[q['storage_byte_offset']]==q['new'];reverse[q['storage_byte_offset']]=q['old']
 assert bytes(reverse)==body and sum(a!=b for a,b in zip(body,actual))==10
 return actual,dict(role='Test-only local workspace symbol visibility; not a new original production object or source identity',machine='AMD64_COFF',original_object_sha256=H(body),exposed_object_sha256=H(actual),changed_bytes=10,changes=changed,complete_exact_byte_inverse=True,all_numerical_sections_and_relocation_bytes_literal=True,sections=sections,compiler_executions=0,model_executions=0)
def run(original,output):
 assert original.is_file() and not output.exists();before=original.read_bytes();body,record=expose(before);output.mkdir();(output/'original-temperature.o').write_bytes(before);(output/'visible-temperature.o').write_bytes(body);(output/'VISIBILITY.json').write_text(json.dumps(record,indent=2)+'\n');assert original.read_bytes()==before;print(json.dumps({k:v for k,v in record.items() if k not in ('sections','changes')}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--object',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();run(a.object.resolve(),a.output.resolve())
