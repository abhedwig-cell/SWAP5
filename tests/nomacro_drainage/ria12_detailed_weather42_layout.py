"""Independent byte parsing of the appended original weather/root carry."""
import math,struct
from ria12_active_native_layout import layout as original_layout,summary,original_reader

def layout(raw,item,nodes):
 assert len(raw)>108
 header=struct.unpack_from('<8i',raw,len(raw)-108);witness=struct.unpack_from('<8i',raw,len(raw)-76)
 clock,wet,dry,wetcopy,drycopy,size=struct.unpack_from('<5di',raw,len(raw)-44)
 assert header==witness and header[0] in (42,43) and header[1]==nodes and header[4:]==(0,2,1,6)
 assert (header[2],header[3]) in ((0,3),(1,0)) and size==108
 assert all(map(math.isfinite,(clock,wet,dry))) and 0<=wet<=1 and 0<=dry<=1 and (wet,dry)==(wetcopy,drycopy)
 result=original_layout(raw[:-108],item,nodes)
 result.update(weather_domain=list(header),weather_clock=clock,weather_memory=[wet,dry],weather_footer_offset=len(raw)-108,weather_footer_raw=raw[-108:])
 return result
