"""Directed typed-codec controls derived from a real accepted joint prefix."""
import json,struct
from pathlib import Path
from tests.nomacro_science71.git_bytes import H
from tests.nomacro_science118.cold_fixtures import crc
def fixtures(origin,root):
 assert len(origin)==472 and origin[:8]==b'S5JT1201';rows=[];inner=len(origin)-136
 def add(name,status,edit=lambda b:None,trust='edited'):
  b=bytearray(origin);edit(b);b=bytes(b);folder=root/name;folder.mkdir();(folder/'INPUT.bin').write_bytes(b);rows.append(dict(name=name,expected_status=status,bytes=len(b),sha256=H(b),trusted_sha256=H(origin) if trust=='origin' else '0'*64 if trust=='wrong' else H(b),original_accepted_prefix_sha256=H(origin),role='Explicit manufactured typed-codec input/control; no new physical trajectory or original field identity'))
 def i64(at,x):return lambda b:struct.pack_into('<q',b,at,x)
 def f64(at,x):return lambda b:struct.pack_into('<d',b,at,x)
 def identity(at):return lambda b:b.__setitem__(slice(at,at+64),b'0'*64)
 def inner_crc(b):struct.pack_into('<Q',b,inner+128,crc(bytes(b[inner:inner+128])))
 def inner_change(at,x,fmt='<d'):
  def change(b):struct.pack_into(fmt,b,inner+at,x);inner_crc(b)
  return change
 add('wrong-trusted-digest',12009,trust='wrong')
 add('soil-temperature-bit-with-original-digest',12009,lambda b:b.__setitem__(320,b[320]^1),trust='origin')
 add('truncated',12007,lambda b:b.pop())
 add('trailing',12007,lambda b:b.extend(b'\x00'))
 add('foreign-magic',12007,lambda b:b.__setitem__(0,ord('X')))
 add('zero-count',12007,i64(8,0));add('too-large-count',12007,i64(8,1000001));add('inconsistent-count',12007,i64(8,3))
 add('negative-header-generation',12003,i64(16,-1))
 for name,at in [('foreign-parameters',24),('foreign-origin',88),('foreign-column',152),('foreign-clock-identity',216)]:add(name,12003,identity(at))
 add('clock-header-NaN',12003,f64(280,float('nan')))
 add('negative-canopy-water',12001,f64(288,-1))
 add('NaN-canopy-water',12001,f64(288,float('nan')))
 add('canopy-temperature-outside',12001,f64(296,81))
 add('soil-water-outside',12001,f64(304,.46))
 add('NaN-soil-temperature',12001,f64(320,float('nan')))
 add('soil-temperature-outside',12001,f64(320,81))
 add('nested-bad-CRC',12008,lambda b:b.__setitem__(inner+128,b[inner+128]^1))
 add('nested-foreign-Cp',12008,inner_change(16,2.125))
 add('nested-foreign-generation',12003,inner_change(8,5,'<q'))
 add('foreign-header-clock',12003,f64(280,0))
 add('signed-zero-canopy-water',0,f64(288,-0.0))
 add('signed-zero-soil-water',0,f64(304,-0.0))
 def zero_clock(b):struct.pack_into('<d',b,280,-0.0);struct.pack_into('<d',b,inner+40,-0.0);inner_crc(b)
 add('signed-zero-clock',0,zero_clock)
 def maximum(b):struct.pack_into('<q',b,16,2**63-1);struct.pack_into('<q',b,inner+8,2**63-1);inner_crc(b)
 add('generation-max',0,maximum)
 assert len(rows)==28 and sum(r['expected_status']!=0 for r in rows)==24
 return rows
