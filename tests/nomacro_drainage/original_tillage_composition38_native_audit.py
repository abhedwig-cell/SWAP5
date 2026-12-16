"""Independent explicit composition38 native layout and nested private inventory."""
import hashlib,math,struct
PHYSICAL='b7798e9a377756835da18f8c2958794983c7b4f70237082053b315c539939190'
SHA=lambda b:hashlib.sha256(b).hexdigest()


def crc64(raw):
    # Independent serial bit-input form; production uses bounded32bit halves.
    value=0
    for byte in raw:
        for bit in range(7,-1,-1):
            carry=((value>>63)^((byte>>bit)&1))&1
            value=(value<<1)&0xffffffffffffffff
            if carry:value^=0x42f0e1eba9ea3693
    return value


def private_native(raw,phase,model,binding):
    assert raw[:8]==(b'SW5TXI01' if phase==1 else b'SW5TXP01')
    assert raw[8:72]==PHYSICAL.encode() and raw[72:136]==binding
    assert struct.unpack_from('<8i',raw,136)==(1,2,phase,2,model,1,2,2)
    assert struct.unpack_from('<d',raw,168)==(2.0,)
    at=176
    for _ in range(4):assert struct.unpack_from('<2i',raw,at)==(1,2);at+=8
    # Explicit declared field order, independently of the generator dictionaries.
    names=['Date_tillage','Z_tillage','I_tillage','TAB_Rho_tillage','TAB_Rho_cons','TAB_K_R_cons']
    if phase==2:names+=['Rho_tillage','Rho_cons','K_R_cons']
    if model==3:
        names+=['TAB_Rho_match','TAB_N_match']
        if phase==2:names+=['Rho_match','N_match','Slope_match']
    for name in names:
        n=3 if name=='Date_tillage' else 2
        assert struct.unpack_from('<'+str(n)+'d',raw,at)==tuple(float(v) for v in range(1,n+1));at+=n*8
    assert at==len(raw)
    return dict(bytes=len(raw),phase=phase,model=model,defined_arrays=names)


def native(raw,phase,model):
    binding=(b'abcdef'[(phase-1)*3+model-1:(phase-1)*3+model])*64
    assert raw[:8]==b'S5TXJ001' and raw[8:72]==PHYSICAL.encode() and raw[72:136]==binding
    assert struct.unpack_from('<5i',raw,136)==(1,phase,5,113,42)
    nl,nn,nc=5,113,42
    at=156;pond=struct.unpack_from('<d',raw,at)[0];at+=8
    inventory=[('layer','i',nn),('bottom','i',nl),('dz','d',nn),('disnod','d',nn),('zbot','d',nn),('density','d',nl),('parameters','d',nc*nl),('hydraulics','d',nc*nn),('water','d',nn),('pressure','d',nn),('residual','d',nn),('saturated','d',nn),('layer_saturated','d',nl),('layer_conductivity','d',nl)]
    fields={}
    for name,kind,size in inventory:
        fields[name]=struct.unpack_from('<'+str(size)+kind,raw,at);at+=size*(4 if kind=='i' else 8)
        assert all(math.isfinite(x) for x in fields[name])
    assert pond==0 and fields['density']==(1000.0,1300.0,1300.0,1300.0,1300.0)
    assert all(v>0 for v in fields['dz']) and list(fields['layer'])==sorted(fields['layer'])
    assert set(fields['layer'])==set(range(1,nl+1))
    assert fields['bottom']==tuple(max(i+1 for i,v in enumerate(fields['layer']) if v==layer) for layer in range(1,nl+1))
    p=fields['parameters'];h=fields['hydraulics']
    assert tuple(p[i*nc] for i in range(nl))==(.02*(1000.0/1300.0),.02,.02,.01,.01)
    # Original TTUTIL decimal conversion differs from Python float(decimal).
    # Preserve its actual bits; whole streams are compared to genuine prior O0.
    assert fields['layer_saturated']==tuple(p[i*nc+1] for i in range(nl))
    assert fields['layer_conductivity']==tuple(p[i*nc+2] for i in range(nl))
    for node,layer in enumerate(fields['layer']):
        assert h[node*nc:node*nc+12]==p[(layer-1)*nc:(layer-1)*nc+12]
        assert h[node*nc+24]==h[node*nc+1]-h[node*nc]
        assert fields['residual'][node]==h[node*nc] and fields['saturated'][node]==h[node*nc+1]
        assert fields['residual'][node]<=fields['water'][node]<=fields['saturated'][node]
    size=struct.unpack_from('<q',raw,at)[0];at+=8
    assert 136<=size<=67108864 and at+size+8==len(raw)
    nested=private_native(raw[at:at+size],phase,model,binding)
    assert crc64(raw[136:-8])==struct.unpack('<Q',raw[-8:])[0]
    return dict(bytes=len(raw),sha256=SHA(raw),phase=phase,model=model,native_magic='S5TXJ001',actual_original_Grassgrowth_dimensions=[nl,nn,nc],actual_original_saturation_parameter_bits=[p[i*nc+1].hex() for i in range(nl)],physical_active_fields=list(fields),nested_private=nested,all_active_hydraulic_cache_and_alias_values_retained=True)

