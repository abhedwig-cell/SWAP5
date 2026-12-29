"""Independent same-size foreign contexts, modifying both native header copies.

No excluded tillage/bottom9 inputs or model periods are selected.
"""
import struct


def mutations(raw,at):
 domain=struct.unpack_from('<8i',raw,at)
 assert domain[0]==54 and domain[7] in range(1,9)
 def pair(index,value):
  return [(at+4*index,'i',value),(at+32+4*index,'i',value)]
 weather,rain=(1,0) if domain[2:4]==(0,3) else (0,3)
 heat,temp=(1,1) if domain[4:6]!=(1,1) else (0,2)
 return [('root-foreign-weather-rain-context',pair(2,weather)+pair(3,rain)),
         ('root-foreign-heat-temperature-context',pair(4,heat)+pair(5,temp)),
         ('root-foreign-boundary-drainage-et-division-context',pair(6,domain[6]^1)),
         ('root-foreign-admitted-bottom-context',pair(7,7 if domain[7]==6 else 6))]
