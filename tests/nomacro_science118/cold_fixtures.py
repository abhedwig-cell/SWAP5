"""Independent byte-level cold inputs derived from the actual accepted warm state."""
import struct
POLY=0x42F0E1EBA9EA3693;MASK=(1<<64)-1

def crc(body):
    value=0
    for byte in body:
        value^=byte<<56
        for _ in range(8):value=((value<<1)^POLY if value&(1<<63) else value<<1)&MASK
    return value

def fixtures(actual):
    assert len(actual)==136 and actual[:8]==b'S5FT1181'
    assert struct.unpack_from('<Q',actual,128)[0]==crc(actual[:128])
    def replace(offset,fmt,value):
        b=bytearray(actual);b[offset:offset+struct.calcsize(fmt)]=struct.pack(fmt,value)
        b[128:]=struct.pack('<Q',crc(b[:128]));return bytes(b)
    def identity(value):
        b=bytearray(actual);b[64:128]=value;b[128:]=struct.pack('<Q',crc(b[:128]));return bytes(b)
    corrupted=bytearray(actual);corrupted[30]^=0x10
    assert struct.unpack_from('<d',corrupted,24)[0]==1.0
    cases=[('single-stock-bit-corruption',bytes(corrupted),11806),('truncated',actual[:-1],11806),('trailing',actual+b'X',11806),
      ('foreign-magic',replace(0,'8s',b'FOREIGN1'),11806),('foreign-Cp',replace(16,'d',3.),11803),
      ('foreign-identity',identity(b'b'*64),11803),('nonhex-identity',identity(b'z'*64),11801),
      ('NaN-mass',replace(24,'Q',0x7ff8000000000042),11801),('negative-mass',replace(24,'d',-.5),11801),
      ('temperature-outside-law',replace(32,'d',100.),11801),('NaN-clock',replace(40,'Q',0x7ff8000000000042),11801),
      ('negative-generation',replace(8,'q',-1),11801),('zero-Cp',replace(16,'d',0.),11801),
      ('foreign-caloric-range',replace(56,'d',81.),11803),('generation-exhausted',replace(8,'q',(1<<63)-1),0),
      ('signed-zero-mass',replace(24,'d',-0.),0),('signed-zero-clock',replace(40,'d',-0.),0)]
    b=bytearray(actual)
    for offset,value in [(16,1e308),(24,1e308),(32,10.)]:struct.pack_into('<d',b,offset,value)
    b[128:]=struct.pack('<Q',crc(b[:128]));cases.append(('unrepresentable-sensible-stock',bytes(b),11801))
    assert len(cases)==18 and len({n for n,_,_ in cases})==18
    return cases
