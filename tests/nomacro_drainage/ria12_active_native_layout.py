"""Independent exact active-RIA stream tail layout, without payload normalization."""
import hashlib,struct

CODECS={'water':b'S5RAPW01','cde':b'S5RAPC01','cde_aquifer':b'S5RAQC01'}
LEGACY_CODECS={'water':b'S5RAVW01','cde':b'S5RAVC01'}
SHA=lambda b:hashlib.sha256(b).hexdigest()


def finite_quad(raw):
    assert len(raw)%16==0
    return all((int.from_bytes(raw[i:i+16],'little')>>112)&0x7fff!=0x7fff for i in range(0,len(raw),16))


def layout(raw,item,nodes):
    assert item['active_constitutive'] and (item['HeatOn'] or item['VaporCond'])
    version=item.get('native_semantic_version',1)
    assert version in (1,2)
    codecs=CODECS if version==2 else LEGACY_CODECS
    assert raw[:8]==codecs[item['kind']] and item['models']==[12,12]
    fields=[version,nodes,2,int(item['kind'] in ('cde','cde_aquifer')),item['bottom'],item['drainage'],item['heat'],item['heat_method'],item['snow'],16,item['implicit'],item['mean'],int(item['HeatOn']),int(item['VaporCond']),12,12]
    header=struct.pack('<16i',*fields);parameter_size=23*16
    fixed_size=4*16 if item['VaporCond'] and not item['HeatOn'] else 0
    found=[]
    for present in [0,1]:
        if present and not (item['VaporCond'] and item['HeatOn']):continue
        dynamic_size=present*4*16;present_offset=len(raw)-2*dynamic_size-8
        fixed_offset=present_offset-2*fixed_size;header_offset=fixed_offset-2*len(header)
        parameters=header_offset-2*parameter_size
        if parameters<=8:continue
        if raw[present_offset:present_offset+8]!=struct.pack('<2i',present,present):continue
        if raw[header_offset:fixed_offset]!=header*2:continue
        if raw[parameters:parameters+parameter_size]!=raw[parameters+parameter_size:header_offset]:continue
        if raw[fixed_offset:fixed_offset+fixed_size]!=raw[fixed_offset+fixed_size:present_offset]:continue
        dynamic=raw[present_offset+8:present_offset+8+dynamic_size]
        if dynamic!=raw[present_offset+8+dynamic_size:]:continue
        input_bits=raw[parameters:parameters+parameter_size];fixed=raw[fixed_offset:fixed_offset+fixed_size]
        assert finite_quad(input_bits) and finite_quad(fixed) and finite_quad(dynamic)
        found.append(dict(parameter_offset=parameters,parameter_bytes=parameter_size,parameter_bits=input_bits,
                          header_offset=header_offset,header_bytes=len(header),header=header,
                          fixed_cache_offset=fixed_offset,fixed_cache_bytes=fixed_size,fixed_cache=fixed,
                          cache_present_offset=present_offset,cache_present=present,
                          dynamic_cache_offset=present_offset+8,dynamic_cache_bytes=dynamic_size,dynamic_cache=dynamic))
    assert len(found)==1,'No unique actual active RIA immutable/cache stream layout'
    return found[0]


def summary(value):
    return {key:(dict(bytes=len(raw),sha256=SHA(raw)) if isinstance(raw,bytes) else raw) for key,raw in value.items()}


def original_reader(raw,item):
    layers,precision,heat,vapor,cache_words=struct.unpack_from('<5i',raw)
    assert (layers,precision,heat,vapor)==(2,16,int(item['HeatOn']),int(item['VaporCond']))
    assert cache_words==(4 if item['VaporCond'] and not item['HeatOn'] else 0)
    assert len(raw)==20+(23+cache_words)*16
    words=[raw[pos:pos+16] for pos in range(20,len(raw),16)]
    # Original arrays are column-major(nLayer,nParameter), whereas the new
    # native witness explicitly groups each layer's parameters within each array.
    mapped=[words[column*layers+layer] for layer in range(layers) for column in range(5)]
    mapped+=[words[10+column*layers+layer] for layer in range(layers) for column in range(6)]
    mapped.append(words[22])
    return b''.join(mapped),b''.join(words[23:])
