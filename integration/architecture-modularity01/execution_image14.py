"""Exact loaded native code/data identity; debug provenance stays separately retained."""
import hashlib,struct
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
def execution_image(path):
 b=Path(path).read_bytes();sections={};ignored=[]
 if b[:2]==b'MZ':
  pe=struct.unpack_from('<I',b,60)[0];assert b[pe:pe+4]==b'PE\0\0';machine,n,stamp,symbols,nsymbols,optional,flags=struct.unpack_from('<HHIIIHH',b,pe+4);at=pe+24;assert struct.unpack_from('<H',b,at)[0]==0x20b;strings=symbols+18*nsymbols
  for i in range(n):
   q=at+optional+40*i;name=b[q:q+8].split(b'\0')[0]
   if name.startswith(b'/'):
    begin=strings+int(name[1:]);name=b[begin:b.index(b'\0',begin)]
   name=name.decode();size,address,raw_size,raw_at=struct.unpack_from('<4I',b,q+8);attributes=struct.unpack_from('<I',b,q+36)[0]
   if name.startswith('.debug'):
    ignored.append(name);continue
   sections[name]=dict(address=address,virtual_size=size,raw_size=raw_size,attributes=attributes,sha256=H(b[raw_at:raw_at+raw_size]))
  directories=[struct.unpack_from('<II',b,at+112+8*i)for i in range(struct.unpack_from('<I',b,at+108)[0])if i!=6]
  loader=dict(data_directories_except_debug=directories,machine=machine,flags=flags,entry=struct.unpack_from('<I',b,at+16)[0],image_base=struct.unpack_from('<Q',b,at+24)[0],alignment=struct.unpack_from('<2I',b,at+32),subsystem=struct.unpack_from('<2H',b,at+68),stack_heap=struct.unpack_from('<4Q',b,at+72))
  kind='PE64';metadata='COFF timestamp/checksum/symbol/debug metadata excluded; every non-debug section, RVA, size, attributes, entry, stack/heap and loader flags literal. Original files retained.'
 elif b[:4]==b'\x7fELF':
  assert b[4:6]==b'\x02\x01';typ,machine,version,entry,phoff,shoff,flags,ehsize,phsize,phnum,shsize,shnum,shstrings=struct.unpack_from('<HHIQQQIHHHHHH',b,16)
  headers=[struct.unpack_from('<IIQQQQIIQQ',b,shoff+i*shsize)for i in range(shnum)];table=headers[shstrings];names=b[table[4]:table[4]+table[5]]
  for name,st,attr,address,offset,size,link,info,align,entsize in headers:
   name=names[name:names.index(b'\0',name)].decode()
   if not attr&2:continue
   if name=='.note.gnu.build-id':ignored.append(name);continue
   sections[name]=dict(address=address,virtual_size=size,attributes=attr,type=st,alignment=align,entry_size=entsize,sha256=H(b''if st==8 else b[offset:offset+size]))
  assert typ in(2,3),'Executable ELF image required'
  programs=[struct.unpack_from('<IIQQQQQQ',b,phoff+i*phsize)for i in range(phnum)]
  loader=dict(program_headers=programs,type=typ,machine=machine,version=version,entry=entry,flags=flags);kind='ELF64';metadata='Nonallocated debug and GNU build identifier excluded; every allocated code/data/import/relocation section and virtual address literal. Original files retained.'
 else:raise ValueError('Unsupported native image for identity proof')
 return dict(format=kind,loader=loader,sections=sections,excluded_metadata=ignored,scope=metadata)
def compare_images(previous,current):
 old=execution_image(previous);new=execution_image(current)
 assert old['format']==new['format']and old['loader']==new['loader'],'Changed native loader/code configuration'
 assert old['sections']==new['sections'],('Changed loaded native code/data',[(k,old['sections'].get(k),new['sections'].get(k))for k in sorted(set(old['sections'])|set(new['sections']))if old['sections'].get(k)!=new['sections'].get(k)])
 return dict(role='EXACT_NATIVE_EXECUTION_IMAGE_IDENTITY_NOT_NEW_MODEL_RUN',previous_executable_sha256=H(Path(previous).read_bytes()),current_executable_sha256=H(Path(current).read_bytes()),execution_image_sha256=H(repr((old['loader'],old['sections'])).encode()),format=old['format'],loaded_sections=len(old['sections']),scope=old['scope'],old_build_coherence_claim=False)
