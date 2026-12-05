"""Independent actual WOFOST root growth against original input initialization."""
from decimal import Decimal
import hashlib,re
H=lambda b:hashlib.sha256(b).hexdigest()


def observe(crop,science):
 assert science['status'] in ('INDEPENDENT_ACTIVE_CROP_ROOT_NATIVE_DIMENSIONAL_THERMAL_UPTAKE_EVENT_AND_COLD_PASS',
                             'INDEPENDENT_RETAINED_CROP63_NATIVE_OBJECT_SOURCE_GROWTH_ROOT_DIMENSIONS_THERMAL_POINT_LAWS_PASS')
 if science['crop_type']==1:
  active=next(v for v in science['observations'] if v['day']==2)
  assert active['DVS']>0 and active['RD_cm']>0 and active['restored_WOFOST_WRT_kg_ha']==0
  return dict(status='ACTIVE_ORIGINAL_SIMPLE_PHENOLOGY_AND_ROOT_EXTENSION_WOFOST_BIOMASS_CORRECTLY_INACTIVE',DVS=active['DVS'],RD_cm=active['RD_cm'],compiler_executions=0,model_executions=0)
 text=crop.decode('cp1252')
 values=re.findall(r'(?mi)^\s*TDWI\s*=\s*([^!\r\n]+)',text);assert len(values)==1
 tdwi=Decimal(values[0].strip())
 tables=re.findall(r'(?ms)^\s*FRTB\s*=\s*\n(.*?)^\* End of table',text);assert len(tables)==1
 points=[tuple(map(Decimal,line.split())) for line in tables[0].splitlines() if line.strip()]
 assert points and all(len(v)==2 for v in points) and points[0][0]==0
 initial=tdwi*points[0][1]
 active=next(v for v in science['observations'] if v['day']==2)
 actual=Decimal.from_float(active['restored_WOFOST_WRT_kg_ha'])
 assert actual>initial and active['restored_WOFOST_LAI']>0 and active['DVS']>0
 return dict(status='ORIGINAL_WOFOST_INITIAL_ROOT_MASS_VS_ACTUAL_RESTORED_POSITIVE_ROOT_BIOMASS_GROWTH_PASS',
             actual_crop_bytes_sha256=H(crop),TDWI_kg_ha=str(tdwi),original_FRTB_at_initial_DVS0=str(points[0][1]),
             original_initial_root_mass_kg_ha=str(initial),actual_native_root_mass_kg_ha=str(actual),
             positive_actual_root_growth_kg_ha=str(actual-initial),DVS=active['DVS'],RD_cm=active['RD_cm'],
             historical_field_calibration=False,whole_WOFOST_physiology_qualified=False,compiler_executions=0,model_executions=0)
