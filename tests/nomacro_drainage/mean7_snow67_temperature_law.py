"""Independent actual-object thermal native pointwise laws and literal decay A reads."""
from decimal import Decimal,localcontext
import hashlib,io,json,math,struct,zipfile
from coefficient55_checkpoint_science import native_records
from mean7_constituents61_native_law_science import densities
from mean7_constituents61_archive_science import scalar,geometry
from mean7_constituents61_module_science import input_values
H=lambda b:hashlib.sha256(b).hexdigest()
def native_law(witness,native,end,inputs,row):
 n=struct.unpack_from('<i',witness)[0];assert n==34 and len(witness)==4+24*n
 theta,widths,temperature=[struct.unpack_from('<34d',witness,4+8*n*i) for i in range(3)]
 assert all(math.isfinite(v) for v in (*theta,*widths,*temperature)) and all(v>0 for v in (*theta,*widths)) and widths==geometry(inputs['Kavg_Szymkiewicz_0001_0034.unf'])
 water=abs(math.fsum(t*d for t,d in zip(theta,widths))-row['stock_end_cm'][0]);assert water<=1e-10
 records=native_records(end);integer=lambda i:struct.unpack('<i',records[i])[0];assert integer(2)==n and integer(5)==1
 assert integer(5)==1 and len(records[6])==len(records[7])==8
 snow,liquid=struct.unpack('<d',records[6])[0],struct.unpack('<d',records[7])[0];assert all(math.isfinite(v) and v>=0 for v in (snow,liquid)) and snow==row['stock_end_cm'][2]
 at=8;evaporation=integer(at);assert evaporation in (0,1,2);at+=1+(1 if evaporation==1 else 2 if evaporation==2 else 0)
 assert integer(at)==0 and integer(at+1)==1 and struct.unpack('<34d',records[at+2])==temperature
 kind=integer(at+3);assert kind==int(scalar(inputs['swap.swp'],'SWSOLU')) and kind in (0,1)
 result=dict(water_volume_error_cm=water,restored_temperature_bitexact_to_original_saved_TSOIL=True,temperature_min_C=min(temperature),temperature_max_C=max(temperature),nodes=n,actual_original_thermal_witness_sha256=H(witness))
 if kind==0:assert native[:8]==b'S5WMT060';return dict(result,status='INDEPENDENT_NATIVE_WATER_AND_ORIGINAL_TEMPERATURE_LAW_PASS')
 dissolved=struct.unpack('<34d',records[at+4]);assert all(math.isfinite(v) and v>=0 for v in dissolved)
 with localcontext() as ctx:
  ctx.prec=80;F=Decimal.from_float
  if kind==1:
   assert native[:8]==b'S5MCT061';conserved=struct.unpack_from('<36d',native,48)[:n];layers=struct.unpack('<34i',native_records(inputs['Kavg_Szymkiewicz_0001_0034.unf'])[1]);rho=densities(inputs['swap.swp']);sorption=scalar(inputs['swap.swp'],'SWSP')==1;kf=input_values(inputs['swap.swp'],'KF') if sorption else [0.,0.];exponent=scalar(inputs['swap.swp'],'FREXP') if sorption else 1.;cref=scalar(inputs['swap.swp'],'CREF') if sorption else 1.
   errors=[abs(F(t)*F(c)+F(rho[lay-1])*F(kf[lay-1])*F(cref)*(F(c)/F(cref))**F(exponent)-F(m))*F(dz) for t,c,m,dz,lay in zip(theta,dissolved,conserved,widths,layers)];l1=sum(errors);assert l1<=Decimal('1e-10')
   return dict(result,status='INDEPENDENT_THERMAL_NATIVE_ORIGINAL_THETA_CML_CMSY_FREUNDLICH_NODE_LAW_PASS',integrated_absolute_constitutive_error_mg_cm2=str(l1),CDE_sorption=sorption)
