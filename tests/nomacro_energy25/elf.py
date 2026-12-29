"""Exact-invertible ELF64 test visibility with preserved relocation targets."""
import hashlib,re,struct
from tests.nomacro_energy25.coff import TARGETS
H=lambda b:hashlib.sha256(b).hexdigest()
def parse(body):
 assert body[:6]==b'\x7fELF\x02\x01' and struct.unpack_from('<HH',body,16)==(1,62)
 offset=struct.unpack_from('<Q',body,40)[0];size,count,names=struct.unpack_from('<HHH',body,58);assert size==64 and 0<count<1000 and names<count and offset+size*count<=len(body)
 sections=[]
 for k in range(count):
  values=struct.unpack_from('<IIQQQQIIQQ',body,offset+size*k);sections.append(dict(index=k,header=offset+size*k,name_offset=values[0],type=values[1],flags=values[2],address=values[3],offset=values[4],size=values[5],link=values[6],info=values[7],align=values[8],entry=values[9]))
 strings=sections[names];names_body=body[strings['offset']:strings['offset']+strings['size']]
 for s in sections:
  n=s['name_offset'];end=names_body.index(b'\0',n);s['name']=names_body[n:end].decode('ascii')
  if s['type']!=8:assert s['offset']+s['size']<=len(body)
 tables=[s for s in sections if s['type']==2];assert len(tables)==1;table=tables[0];assert table['entry']==24 and table['size']%24==0 and table['link']<count
 string_table=sections[table['link']];text=body[string_table['offset']:string_table['offset']+string_table['size']];symbols=[]
 for k in range(table['size']//24):
  entry=table['offset']+24*k;name,info,other,section,value,length=struct.unpack_from('<IBBHQQ',body,entry);end=text.index(b'\0',name);symbols.append(dict(index=k,name=text[name:end].decode('ascii'),binding=info>>4,type=info&15,other=other,section=section,value=value,size=length,bytes=body[entry:entry+24]))
 assert all(s['binding']==0 for s in symbols[:table['info']]) and all(s['binding']!=0 for s in symbols[table['info']:])
 return sections,table,symbols
def relocations(body,sections,table,symbols):
 records=[]
 for s in sections:
  if s['link']!=table['index'] or s['index']==table['index']:continue
  if s['type']==17:continue
  assert s['type'] in (4,9),('Unsupported symbol-index metadata',s['name'],s['type'])
  entry=24 if s['type']==4 else 16;assert s['entry']==entry and s['size']%entry==0
  for k in range(s['size']//entry):
   p=s['offset']+entry*k;offset,info=struct.unpack_from('<QQ',body,p);index=info>>32;kind=info&0xffffffff;assert index<len(symbols);sym=symbols[index];addend=struct.unpack_from('<q',body,p+16)[0] if s['type']==4 else 0
   if 0<sym['section']<len(sections):target=(sections[sym['section']]['name'],sym['value']+addend)
   else:target=(sym['section'],sym['name'],sym['value']+addend)
   records.append((s['name'],offset,kind,target))
 return records
def expose(body):
 sections,table,symbols=parse(body);selected=[];found=set()
 for sym in symbols:
  match=re.fullmatch(r'([a-z]+)\.[0-9]+',sym['name'])
  if match and match[1] in TARGETS:
   prefix=match[1];assert prefix not in found and sym['binding']==0 and sym['type']==1 and 0<sym['section']<len(sections)
   s=sections[sym['section']];assert s['flags']&1 and s['flags']&2 and not s['flags']&4;found.add(prefix);selected.append(dict(symbol=sym['name'],prefix=prefix,index=sym['index'],value=sym['value'],section=sym['section']))
 assert found==TARGETS and len(selected)==10;indices={q['index'] for q in selected};local=[s['index'] for s in symbols if s['binding']==0 and s['index'] not in indices];global_indices=[s['index'] for s in symbols if s['binding']!=0 or s['index'] in indices];order=local+global_indices;assert len(order)==len(symbols) and order[0]==0
 permutation={old:new for new,old in enumerate(order)};modified=bytearray(body)
 for new,old in enumerate(order):
  entry=bytearray(symbols[old]['bytes'])
  if old in indices:entry[4]=(1<<4)|(entry[4]&15)
  modified[table['offset']+24*new:table['offset']+24*(new+1)]=entry
 struct.pack_into('<I',modified,table['header']+44,len(local))
 for s in sections:
  if s['link']!=table['index'] or s['index']==table['index']:continue
  if s['type']==17:
   assert s['info'] in permutation;struct.pack_into('<I',modified,s['header']+44,permutation[s['info']]);continue
  assert s['type'] in (4,9);entry=24 if s['type']==4 else 16
  for k in range(s['size']//entry):
   p=s['offset']+entry*k+8;info=struct.unpack_from('<Q',body,p)[0];struct.pack_into('<Q',modified,p,(permutation[info>>32]<<32)|(info&0xffffffff))
 actual=bytes(modified);new_sections,new_table,new_symbols=parse(actual);assert relocations(body,sections,table,symbols)==relocations(actual,new_sections,new_table,new_symbols)
 for s,t in zip(sections,new_sections):
  assert (s['name'],s['type'],s['size'],s['offset'],s['flags'])==(t['name'],t['type'],t['size'],t['offset'],t['flags'])
  if s['index']==table['index'] or (s['link']==table['index'] and s['type'] in (4,9)):continue
  if s['type']!=8:assert body[s['offset']:s['offset']+s['size']]==actual[t['offset']:t['offset']+t['size']]
 for old,new in permutation.items():
  a,b=symbols[old],new_symbols[new];assert all(a[k]==b[k] for k in ('name','type','other','section','value','size'));assert b['binding']==(1 if old in indices else a['binding'])
 edits=[dict(offset=k,old=a,new=b) for k,(a,b) in enumerate(zip(body,actual)) if a!=b];reverse=bytearray(actual)
 for q in reversed(edits):assert reverse[q['offset']]==q['new'];reverse[q['offset']]=q['old']
 assert bytes(reverse)==body
 return actual,dict(role='Test-only ELF local workspace visibility; original production object remains unchanged',machine='AMD64_ELF64',original_object_sha256=H(body),exposed_object_sha256=H(actual),changed_bytes=len(edits),changed_symbol_bindings=10,changes=selected,inverse_byte_edits=edits,complete_exact_byte_inverse=True,all_numerical_sections_and_relocation_semantics_literal=True,relocation_bytes_literal=all(body[s['offset']:s['offset']+s['size']]==actual[s['offset']:s['offset']+s['size']] for s in sections if s['type'] in (4,9)),original_local_symbols=table['info'],new_local_symbols=new_table['info'],compiler_executions=0,model_executions=0)
