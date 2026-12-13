"""Original term activity determines applicability, never a manufactured forcing."""
import io,json,zipfile
from decimal import Decimal as D,localcontext
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H
R=Path(__file__).resolve().parents[2]

def original_rain_activity():
 prospect=json.loads((R/'tests/nomacro_science106/PROSPECTIVE_PREFIX106_V1.json').read_bytes());p=prospect['original_energy24'];raw=git('cat-file','blob',p['data']+':'+p['path']);assert H(raw)==p['sha256'];z=zipfile.ZipFile(io.BytesIO(raw));m=json.loads(z.read('MANIFEST.json'));result={}
 for aid in p['original_HTTPs']:
  name='audit/'+str(aid)+'.zip';body=z.read(name);assert H(body)==m['files'][name]['sha256'];a=zipfile.ZipFile(io.BytesIO(body));report=json.loads(a.read('RESULT.json'));opt=report['optimization'];host='Windows' if any(n.endswith('energy24-donor.exe') for n in a.namelist()) else 'Ubuntu'
  for kind in ['full','cold']:
   path='native/'+kind+'/original/energy24-surface.txt';b=a.read(path);lines=b.decode().splitlines();assert len(lines)%4==0
   with localcontext() as ctx:
    ctx.prec=100;Rsum=Isum=heat=D(0);count=0
    for i in range(0,len(lines),4):
     header=lines[i].split();assert header[0]=='ENERGY24_SURFACE';v=list(map(D.from_float,map(float,lines[i+1].split())));wet=list(map(D.from_float,map(float,lines[i+3].split())));assert len(v)==16 and len(wet)==12
     rain=v[4];intercepted=wet[0];assert rain>=0 and intercepted>=0;Rsum+=rain;Isum+=intercepted;heat+=D.from_float(4.18)*(rain*v[5]+intercepted*wet[2]);count+=1
    result[host+'-'+opt+'-'+kind]=dict(artifact_id=aid,original_HTTP_sha256=H(body),trace_member=path,trace_sha256=H(b),frames=count,actual_soil_gross_liquid_supply_cm=str(Rsum),actual_intercepted_liquid_supply_cm=str(Isum),actual_gross_liquid_supply_heat_J_cm2=str(heat),all_original_gross_rain_volumes_zero=Rsum==Isum==0,energy_rain_units_control_applicable=heat!=0,raw_trace_or_model_changed=False)
 assert len(result)==8;return result
