"""Recover actual original material and accepted Reference endpoints; no model."""
import json,struct
from pathlib import Path
from tests.nomacro_science71.git_bytes import RetainedArchive,H,git
ROOT=Path(__file__).resolve().parents[2]
BASE='24211f13f9ef14703ede1e90945b89115b7c2742'
PIN=dict(data='bcd1c39ba03bd14e0acd1221c634b548d2c3a98d',
 path='integration/nomacro-science72/RAW/SCIENCE72_LOCAL_ORIGINAL34_ROBIN_ENERGY_V1.zip',
 sha256='2555c92f32214c40f4d2f14595cc145bd3b7a1d32aba4ef8a758331ed295a6a6')
def floating(h):return struct.unpack('>d',bytes.fromhex(h))[0]
def bits(v):return struct.pack('>d',v).hex().upper()
def prepare():
 a=RetainedArchive(PIN);prefix='science72-original-profile513-O0-v2/compiled/original/hot/'
 before=a.read(prefix+'before.bin');after=a.read(prefix+'accepted.bin')
 assert len(before)==len(after)==454*8
 x=struct.unpack('<454d',before);y=struct.unpack('<454d',after)
 assert struct.unpack_from('<Q',before)[0]==0x53354A5745303731
 inp=git('show',BASE+':integration/nomacro-science72/INPUTS/profile513-original.bits')
 assert H(inp)=='9c4992ffbf9093c7a36ea1791258506f2574133bb83544b339c0bdf236978bb1'
 lines=inp.decode().splitlines();props=list(map(floating,lines[2].split()))
 assert y[13]-x[13]==props[2] and x[13]==props[0]
 m=json.loads(git('show',BASE+':integration/nomacro-science66/ORIGINAL_MATERIAL_OBSERVATION_V1.json'))['routes'][0]['material']
 t=json.loads((ROOT/'integration/nomacro-science73/ORIGINAL_TEXTURE_DECODED73_V1.json').read_bytes())
 rows=[];dz=m['dz'];distance=[.5*dz[0]]+[.5*(dz[i-1]+dz[i]) for i in range(1,34)]
 for i in range(34):
  node=list(map(floating,lines[3+i].split()));assert node[1]==x[48+i] and node[3]==dz[i]
  tex=[v['actual_value'] for v in t['material_rows'][0 if i<14 else 1]]
  rows.append([dz[i],distance[i],m['porosity'][i],*tex,x[48+i],y[48+i]])
 body=('\n'.join([bits(props[2])]+[' '.join(map(bits,r)) for r in rows])+'\n').encode()
 out=ROOT/'integration/nomacro-science73/INPUTS/material-original34.bits';out.write_bytes(body)
 pin=dict(status='ACTUAL_RETAINED_ORIGINAL_MATERIAL_AND_ACCEPTED_REFERENCE_ENDPOINTS_RECOVERED',
  retained_archive=PIN,actual_member_rows=a.read_rows,input_sha256=H(body),actual_dt_day=props[2],
  actual_before_clock_day=x[13],actual_accepted_clock_day=y[13],
  theta0_source=prefix+'before.bin:joint66 theta words49..82',theta1_source=prefix+'accepted.bin:joint66 theta words49..82',
  geometry_source=BASE+':integration/nomacro-science66/ORIGINAL_MATERIAL_OBSERVATION_V1.json',
  distance_recipe='Literal app/solute_column/link_context.f90 half-cell first and adjacent half-thickness sum',
  original_texture=t['original_case_sha256'],original_texture_decoder=t['retained_parser'],
  no_new_field_dataset=True,compiler_executions=0,model_executions=0,
  whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 (out.with_suffix('.bits.json')).write_text(json.dumps(pin,indent=2)+'\n')
 print(json.dumps({k:pin[k] for k in ['status','input_sha256','actual_dt_day','actual_before_clock_day','actual_accepted_clock_day']}))
if __name__=='__main__':prepare()
