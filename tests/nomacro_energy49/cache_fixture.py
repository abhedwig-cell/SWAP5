"""Build native words from ORIGINAL independent GNU records, no model replay."""
import argparse,hashlib,itertools,json,pathlib,struct,sys
from decimal import Decimal
from fractions import Fraction
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy49.source import check
from tests.nomacro_energy49.generate_codecs import schema49
TYPES=schema49()
from tests.nomacro_energy33.reference import Record
from app.soil_energy08.protocol import read_request,read_result
H=lambda b:hashlib.sha256(b).hexdigest()
def quad(decimal):
 x=Fraction(Decimal(decimal));sign=int(x<0);x=abs(x)
 if not x:return b'\0'*16
 e=x.numerator.bit_length()-x.denominator.bit_length()
 if x<Fraction(2)**e:e-=1
 assert -16382<=e<=16383
 scaled=x/Fraction(2)**(e-112);a,b=divmod(scaled.numerator,scaled.denominator)
 if 2*b>scaled.denominator or(2*b==scaled.denominator and a%2):a+=1
 if a==2**113:a//=2;e+=1
 return((sign<<127)|((e+16383)<<112)|(a-2**112)).to_bytes(16,'little')
def water(x):return dict(zip(['liquid','ice','temperature'],x))
def normalize(p):
 p={**p,'candidate':dict(water=water(p['candidate']),temperature_available=p['temperature_available'])}
 p.pop('temperature_available')
 for name in ['mixed','after_sublimation','heated']:p[name]=water(p[name])
 for name in ['mix_inverse','thermal_inverse']:p[name]={**p[name],'candidate':water(p[name]['candidate'])}
 return p
def packed(typename,value,n,positions,prefix=''):
 body=bytearray()
 for name,kind in TYPES[typename][2]:
  v=value[name];path=prefix+name;positions[path]=None
  if isinstance(kind,tuple):
   dtype,rank,unused=kind;body+=struct.pack('<q',int(v is not None))
   if v is None:continue
   shape=[];part=v
   for _ in range(rank):shape.append(len(part));part=part[0]
   body+=struct.pack('<'+'q'*rank,*shape)
   # Fortran order, independently of generated codec's reshape implementation.
   for ix in itertools.product(*(range(s)for s in reversed(shape))):
    val=v
    for i in reversed(ix):val=val[i]
    body+=struct.pack('<d'if dtype=='d'else'<q',val)
  elif kind=='d':body+=struct.pack('<d',v)
  elif kind in ['i','l']:body+=struct.pack('<q',v)
  elif kind=='q':body+=quad(v)
  elif kind=='s':body+=v.encode('ascii').ljust(128,b' ')
  else:body+=packed(kind,v,n,positions,path+'.')
 return bytes(body)
def fixture(previous,output):
 scope=check();execution=json.loads((previous/'EXECUTION.json').read_bytes());assert execution['returncode']==0 and execution['actual_reported_cases']==10;output.mkdir(exist_ok=False);lines=iter((previous/'STDOUT.txt').read_text().splitlines());proof=[]
 for i in [1,2]:
  h=next(lines).split();assert h[0]=='CASE' and int(h[1])==i and h[-2:]==['T','F'];q0=read_request(lines);inter=next(lines).split();transfer=next(lines).split();assert transfer[0]=='TRANSFER49';joint=next(lines).split();v=list(map(float,joint[1:]));q=read_request(lines);soil=read_result(lines,2);raw=(previous/f'CASE49-{i}-observed.bin').read_bytes();p=Record(raw).result();positions={}
  s=dict(status=soil['status'],produced=True,complete_for_soil_contract=True,full_swap_energy_complete=False,top_temperature_constrained=False,top_reaction_energy=0.,storage_change=soil['balance'][0],external_energy=soil['balance'][1],residual=soil['balance'][2],temperature=soil['temperature'],conductive_energy=soil['conductive'],water_energy=soil['water'],gas_energy=soil['gas'],cell_storage_change=soil['storage'],cell_external_energy=soil['external'],cell_residual=soil['residual'])
  names='contact_temperature_used contact_into_phase_j_m2 contact_law_residual_j_m2 heat_rounding_residual_j_m2 soil_inventory_change_j_m2 phase_inventory_change_j_m2 soil_boundary_energy_j_m2 external_phase_heat_j_m2 combined_residual_j_m2 absorbed_shortwave_j_m2 absorbed_longwave_j_m2 outgoing_longwave_j_m2 sensible_air_j_m2 atmosphere_law_residual_j_m2 combined_temperature_law_residual_j_m2 incoming_phase_energy_j_m2 vapor_export_energy_j_m2 liquid_export_energy_j_m2 phase_boundary_energy_j_m2'.split()
  c=dict(zip('status initial_calls soil_calls phase_calls scalar_iterations last_initial_status last_soil_status last_phase_status'.split(),map(int,h[3:11])));c.update(produced=True,whole_swap_energy_qualified=False,interface_temperature_available=inter[1]=='T',empty_phase_after=inter[2]=='T',internal_receiver_validated=inter[3]=='T',interface_temperature_c=float(inter[5]),water_residual_kg_m2=inter[6],phase_heat_used_j_m2=float(inter[7]),phase_source_closure_j_m2=inter[8],internal_mass_residual_kg_m2=transfer[3],internal_enthalpy_residual_j_m2=transfer[4],soil_liquid_receive_energy_j_m2=float(transfer[1]),combined_exterior_energy_j_m2=float(transfer[2]),soil=s,phase=normalize(p),**dict(zip(names,v[3:])));assert len(v[3:])==len(names)
  body=b'S5PC4901'+struct.pack('<qq',1,2)+packed('cache',c,2,positions);(output/f'CACHE49-{i}.bin').write_bytes(body);(output/f'ORIGINAL49-{i}-GNU.bin').write_bytes(raw);proof.append(dict(case=i,original_GNU_sha256=H(raw),native_word_sha256=H(body),native_words=len(body)//8,fully_packed_components=len(positions)))
 result=dict(status='ORIGINAL_GNU_AND_TEXT_TO_NATIVE_FIXTURES_NOT_YET_DECODED',actual_reader_source=scope['actual_source'],original_execution=execution,original_stdout_sha256=H((previous/'STDOUT.txt').read_bytes()),fixtures=proof,model_calls=0,compiler_calls=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0);(output/'FIXTURE.json').write_text(json.dumps(result,indent=2)+'\n');print({k:v for k,v in result.items()if k not in ['original_execution']})
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--previous',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();fixture(a.previous,a.output)
