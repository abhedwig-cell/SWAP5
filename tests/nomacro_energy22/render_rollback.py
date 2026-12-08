"""Extend the retained original B1 transaction control to actual wet inputs."""
import hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];BASE='8bbe16b51e120527b56809f884e9ebe76083215b';H=lambda b:hashlib.sha256(b).hexdigest()
def render():
 original=subprocess.check_output(['git','cat-file','blob',BASE+':tests/nomacro_energy21/rollback.py'],cwd=ROOT).decode();text=original;changes=[]
 def replace(old,new,count=1):
  nonlocal text
  assert text.count(old)==count,(old,text.count(old),count);text=text.replace(old,new);changes.append(dict(old=old,new=new,count=count))
 for old,new in [('energy21','energy22'),('Energy21','Energy22'),('ENERGY21','ENERGY22'),('E21','E22'),('surface21','surface22')]:
  if text.count(old):replace(old,new,text.count(old))
 replace('ENERGY22_DRY_SIMPLE_CROP_V1','ENERGY22_INSTANTANEOUS_WET_SIMPLE_CROP_V1')
 replace('use mod_meteo,only:aintcdt,aintc,wfrac\\n','use mod_meteo,only:aintcdt,aintc,wfrac,graidt\\n use mod_irrigation,only:gird\\n use mod_swap_base,only:swrain\\n')
 replace('sw_inter=1;aintcdt=0d0;aintc=0d0;wfrac=0d0','sw_inter=1;aintcdt=.0001d0;aintc=.0001d0;wfrac=.001d0;graidt=nraidt+aintcdt;gird=nird;grai=graidt;swrain=0')
 replace(' qrot(1:3)=[.01d0,.02d0,.01d0];qrosum=sum(qrot(1:3))\\n initial_reva',' if(trim(label)=="tiny-interception")then;aintcdt=.5d-6;aintc=aintcdt;graidt=nraidt+aintcdt;grai=graidt;end if\\n qrot(1:3)=[.01d0,.02d0,.01d0];qrosum=sum(qrot(1:3))\\n initial_reva')
 replace("case('refuse-wet');aintc=.01d0","case('refuse-interception-ownership');aintc=.01d0")
 replace("'refuse-wet'","'refuse-interception-ownership'",2)
 replace('status/=2101','status/=2201');replace('status/=2102','status/=2202')
 replace('aintc=0d0;sw_inter=1','aintc=.0001d0;sw_inter=1')
 replace('real_bytes([qrosum,aintcdt,aintc,wfrac,rad,lat,alt,','real_bytes([qrosum,aintcdt,aintc,wfrac,graidt,gird,rad,lat,alt,')
 replace('integer_bytes([icrop,croptype,sw_inter,swetr,','integer_bytes([swrain,icrop,croptype,sw_inter,swetr,')
 replace("    return s,dict(","    s=s.replace(\"trim(label)=='dry'\",\"trim(label)=='wet-no-soil-flux'\")\n    return s,dict(")
 replace("['gross','rain','runoff','evap','dry',","['gross','rain','runoff','evap','wet-no-soil-flux','tiny-interception',")
 # Replace the original meteo object in the test link too, never alter provider.
 replace("original_objects=[p for p in original_objects if str(p) not in mains]","original_objects=[p for p in original_objects if str(p) not in mains and p.name not in ('meteo.o','MOD_meteo.o')]\n    original_objects.append(bundle/'MOD_meteo.o')")
 replace('ACTUAL_ORIGINAL_DRY_SIMPLE_CROP_POST_B1_THERMAL_ROLLBACK_INPUT_BYTES_EXACT_RETRY_LOCAL_PASS','ACTUAL_ORIGINAL_WET_INPUT_POST_B1_THERMAL_ROLLBACK_INPUT_BYTES_EXACT_RETRY_LOCAL_PASS')
 replace('positive_contexts=5','positive_contexts=6')
 replace("        reports[label]=report","        if label=='tiny-interception':assert report['observation']['actual_below_original_small_frames']>0\n        reports[label]=report")
 reverse=text
 for q in reversed(changes):reverse=reverse.replace(q['new'],q['old'])
 assert reverse==original
 return text.encode(),dict(base=BASE,original_sha256=H(original.encode()),generated_sha256=H(text.encode()),complete_inverse=True,changes=changes)
if __name__=='__main__':
 body,record=render();Path(__file__).with_name('rollback.py').write_bytes(body);(ROOT/'integration/nomacro-energy22/ROLLBACK_SOURCE_INVERSE_V1.json').write_text(json.dumps(record,indent=2)+'\n')
