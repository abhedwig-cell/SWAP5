"""Prepare the archived Lemvig warm window without synthesizing missing forcing.
Input: previously saved SYMPHONICA_B2_seasonal_restart package, extracted.
Native original 28 July checkpoint is used; SWREDU=0 has no Boesten history.
"""
import csv, hashlib, json, math, re, sys
from datetime import datetime, timedelta
from pathlib import Path
src,out=map(Path,sys.argv[1:])
out.mkdir(parents=True,exist_ok=True)
model=src/'lemvig/b1/lemvig_4212_3697'
spin=src/'seasonal/spinup_2025-07-28/lemvig'
forcing=src/'long_period/inputs_336h.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def scalar(text,key):return float(re.search(r'^\s*'+key+r'\s*=\s*(\S+)',text,re.M).group(1))
def vector(text,key):return list(map(float,re.search(r'^'+key+r'\s*=\s*(.+(?:\n[ \t]+[^\n]+)*)',text,re.M).group(1).split()))
def table(text,heading):
    rows=text.splitlines()
    i=next(i for i,l in enumerate(rows) if l.strip().startswith(heading))
    return [l.split() for l in rows[i+1:next(j for j in range(i+1,len(rows)) if rows[j].startswith('* End'))] if l.strip()]
def daily(path):
    with path.open() as f:return list(csv.DictReader(line for line in f if not line.startswith('*')))
manifest=json.loads((model/'input_manifest.json').read_text())
for name,digest in manifest['input_sha256'].items():assert sha(model/name)==digest,name
assert manifest['cell_id']=='lemvig_4212_3697'
b1=daily(model/'result_output.csv');prefix=daily(spin/'result_output.csv')
assert prefix==[r for r in b1 if r['DATE']<='2025-07-28']
swp=(model/'swap.swp').read_text();crop=(model/'heath2025.crp').read_text();state=(spin/'result.end').read_text()
for k,v in dict(SWSOPHY=0,SWHYST=0,SWMACRO=0,SWBOTB=7,SWBOTBHEA=1,SWKMEAN=1,SWFROST=1,SWSNOW=1,SWREDU=0).items():assert scalar(swp,k)==v,k
for k in ('SWOXYGEN','SWSALINITY','SWCOMPENSATE'):assert scalar(crop,k)==0,k
for k in ('POND','SSNOW','SLW','SIACT','SWREDU'):assert scalar(state,k)==0,k
layers=table(swp,'ISUBLAY ISOILLAY HSUBLAY NCOMP');hyd=table(swp,'ORES     OSAT');tex=table(swp,'PSAND PSILT PCLAY ORGMAT')
assert len(layers)==len(hyd)==len(tex)==6
assert all(float(h[2])==float(h[3]) and float(h[6])==float(h[7]) and float(h[8])==0 for h in hyd)
(out/'lemvig_profile.txt').write_text('6\n'+'\n'.join(' '.join([x[2],x[3],*h[:9],*t]) for x,h,t in zip(layers,hyd,tex))+'\n')
head,temp,root=vector(state,'H'),vector(state,'TSOIL'),vector(state,'CUMDENS_TOP')
assert len(head)==len(temp)==52 and len(root)==int(scalar(state,'NODDRZ'))==32 and root[-1]==1 and min(temp)>0
(out/'lemvig_event_state.txt').write_text('52 32\n0 0\n'+' '.join(map(str,head))+'\n'+' '.join(map(str,temp))+'\n'+' '.join(map(str,[0.,*root]))+'\n')
event,rows=json.loads(forcing.read_text())
assert len(rows)==336 and event['site']=='Lemvig'
start=datetime.fromisoformat('2025-07-29T00:00:00')
target=[r for r in b1 if '2025-07-29'<=r['DATE']<='2025-08-11']
assert len(target)==14
lai,cover,height=[float(target[0][k]) for k in ('LAI','VCOVER','CH')]
assert all(float(r['LAI'])==lai and float(r['VCOVER'])==cover and float(r['CH'])==height for r in target)
height/=100
assert height==10 and lai==4
z=50.
def interp(profile):
    a,b=next((a,b) for a,b in zip(profile,profile[1:]) if a['height_AGL_m']<=z<=b['height_AGL_m'])
    w=(z-a['height_AGL_m'])/(b['height_AGL_m']-a['height_AGL_m'])
    # Match archived interpolation convention (linear in geometric height).
    return {k:a[k]*(1-w)+b[k]*w for k in ('T_C','q_kg_kg','p_kPa','u','v')}
rain={}
for l in (model/'detailed.rain').read_text().splitlines()[1:]:
    d,m,y,t,a=l.split();key=datetime(int(y),int(m),int(d))+timedelta(hours=round(float(t)*24)-1);rain[key]=float(a)
params=[height,lai,cover,scalar(crop,'ALBEDO'),scalar(crop,'KDIR'),scalar(crop,'RSC'),scalar(crop,'SICCAPLAI')*lai,scalar(swp,'COFREDBO'),scalar(crop,'HLIM3H'),scalar(crop,'HLIM3L'),scalar(crop,'HLIM4'),scalar(crop,'ADCRH'),scalar(crop,'ADCRL')]
lines=[];outside=[];minimum=1000
for i,r in enumerate(rows):
    t=start+timedelta(hours=i);assert datetime.fromisoformat(r['time_utc'])==t and abs(rain[t]-r['rain_mm'])<1e-8
    a=interp(r['profile'])
    if 'profile_hi' in r:
        b=interp(r['profile_hi']);w=r['time_weight'];a={k:a[k]*(1-w)+b[k]*w for k in a}
    wind=math.hypot(a['u'],a['v']);sw=r['grid_flux']['SW_down'];assert sw>=-.01
    minimum=min(minimum,a['T_C'])
    if z>.1*r['blh']:outside.append(dict(record=i+1,time_utc=t.isoformat(),BLH_m=r['blh'],max_reference_m=.1*r['blh']))
    lines.append(' '.join(map(str,[i+1,a['T_C'],a['q_kg_kg'],a['p_kPa'],r['ps'],wind,z,r['blh'],max(0,sw),r['lw'],r['rain_mm']/10])))
assert minimum>0
(out/'lemvig_event_forcing.txt').write_text('336\n'+' '.join(map(str,params))+'\n'+'\n'.join(lines)+'\n')
meta=dict(qualification='EXPERIMENTAL_NOT_QUALIFIED',source_archive='SYMPHONICA_B2_seasonal_restart.zip',cell=manifest['cell_id'],input_hashes=manifest['input_sha256'],forcing_sha256=sha(forcing),checkpoint_sha256=sha(spin/'result.end'),checkpoint_daily_sha256=sha(spin/'result_output.csv'),checkpoint_matches_archived_B1=True,start_utc=start.isoformat(),hours=336,reference_m=z,minimum_reference_m=5*height,domain='z <= 0.1 BLH',outside_hours=outside,source_interpolation='first 48h hourly atmosphere; remaining 3-hour knots temporally interpolated as archived; hourly rain, SW, LW and BLH',boesten_initial='SPEV=SAEV=0 explicit new-process initialization; B1 SWREDU=0 lacks Boesten memory',canopy_initial_mm=0,initial_B1_row=prefix[-1],native_snow_frost='enabled in B1, absent in summer native B2 route; initial snow and liquid storage zero and temperatures positive',B1_daily_context=target)
(out/'lemvig_event_manifest.json').write_text(json.dumps(meta,indent=2)+'\n')
print(f'336 hours, {len(outside)} outside reference domain, first {outside[0]}; rain {sum(r["rain_mm"] for r in rows):.3f} mm')
