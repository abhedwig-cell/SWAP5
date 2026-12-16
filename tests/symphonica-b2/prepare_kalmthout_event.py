"""Freeze actual B1 soil/crop, Boesten checkpoint and archived 2-hour forcing.
No temporal interpolation, no physical solver. Rain temperature is a scenario
provided explicitly at execution. The day-end checkpoint is not a matched
14 UTC state; this is a source-bound event application, not a daily B2 result.
"""
import csv, hashlib, json, re, sys
from pathlib import Path
model, checkpoint, archived, out = map(Path, sys.argv[1:])
out.mkdir(parents=True, exist_ok=True)
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
manifest = json.loads((model/'input_manifest.json').read_text())
assert manifest['cell_id']=='kalmthout_3918_3162'
for n in ('swap.swp','heath2025.crp','detailed.rain','daily.met'):
    assert sha(model/n)==manifest['input_sha256'][n],n
assert sha(checkpoint)=='c7b684eb3c47f8787f37f8b10bbba8edcb2b51f53a6219815a40b0ff59882af4'
def table(text,heading):
    rows=text.splitlines()
    i=next(i for i,l in enumerate(rows) if l.strip().startswith(heading))
    return [l.split() for l in rows[i+1:next(j for j in range(i+1,len(rows)) if rows[j].startswith('* End'))] if l.strip()]
def scalar(text,key):
    return float(re.search(r'^\s*'+key+r'\s*=\s*(\S+)',text,re.M).group(1))
def vector(text,key):
    return list(map(float,re.search(r'^'+key+r'\s*=\s*(.+(?:\n[ \t]+[^\n]+)*)',text,re.M).group(1).split()))
swp=(model/'swap.swp').read_text();crop=(model/'heath2025.crp').read_text();state=checkpoint.read_text()
for k,v in dict(SWSOPHY=0,SWHYST=0,SWMACRO=0,SWFROST=0,SWSNOW=0,SWBOTB=7,SWBOTBHEA=1,SWKMEAN=1).items():
    assert scalar(swp,k)==v,k
for k in ('SWOXYGEN','SWSALINITY','SWCOMPENSATE'):
    assert scalar(crop,k)==0,k
layers=table(swp,'ISUBLAY ISOILLAY HSUBLAY NCOMP')
hyd=table(swp,'ORES     OSAT')
tex=table(swp,'PSAND PSILT PCLAY ORGMAT')
assert len(layers)==len(hyd)==len(tex)==6
assert all(float(h[2])==float(h[3]) and float(h[6])==float(h[7]) and float(h[8])==0 for h in hyd)
(out/'kalmthout_3918_3162_profile.txt').write_text('6\n'+'\n'.join(' '.join([x[2],x[3],*h[:9],*t]) for x,h,t in zip(layers,hyd,tex))+'\n')
head,temp,root=vector(state,'H'),vector(state,'TSOIL'),vector(state,'CUMDENS_TOP')
assert len(head)==len(temp)==52 and len(root)==int(scalar(state,'NODDRZ'))==32 and root[-1]==1
assert scalar(state,'SWREDU')==2 and scalar(state,'POND')==0
(out/'kalmthout_event_state.txt').write_text(f'52 32\n{scalar(state,"SPEV")} {scalar(state,"SAEV")}\n'+' '.join(map(str,head))+'\n'+' '.join(map(str,temp))+'\n'+' '.join(map(str,[0.,*root]))+'\n')
rows=[r for r in json.loads(archived.read_text())['rows'] if r['site']=='Kalmthout' and r['state']['height_AGL_m']==50 and r['record'] in (15,16)]
assert [r['record'] for r in rows]==[15,16] and rows[0]['prior_native_replay_storage']==0
rainfile=(model/'detailed.rain').read_text().splitlines()[1:]
rain={round(float(v[3])*24):float(v[4]) for line in rainfile if (v:=line.split())[:3]==['7','6','2025']}
assert all(abs(rain[r['record']]-r['rain'])<1e-12 for r in rows)
# Native cover and LAI from the actual output row; vegetation optics/stomatal
# and Feddes thresholds from the native crop. Other aerodynamic/floor priors
# remain the pre-existing B2 shared-energy experiment's assumptions.
with (model/'result_output.csv').open() as f:
    b1=next(r for r in csv.DictReader(line for line in f if not line.startswith('*')) if r['DATE']=='2025-06-07')
lai=float(b1['LAI']);cover=float(b1['VCOVER'])
assert lai==4 and abs(cover-.53256735)<1e-8
height=float(b1['CH'])/100
(out/'kalmthout_event_forcing.txt').write_text('2\n'+' '.join(map(str,[height,lai,cover,scalar(crop,'ALBEDO'),scalar(crop,'KDIR'),scalar(crop,'RSC'),scalar(crop,'SICCAPLAI')*lai,scalar(swp,'COFREDBO'),scalar(crop,'HLIM3H'),scalar(crop,'HLIM3L'),scalar(crop,'HLIM4'),scalar(crop,'ADCRH'),scalar(crop,'ADCRL')]))+'\n'+'\n'.join(' '.join(map(str,[r['record'],r['state']['T_C'],r['state']['q_kg_kg'],r['state']['p_kPa'],r['ps'],r['state']['wind_m_s'],r['state']['height_AGL_m'],r['blh'],r['sw'],r['lw'],r['rain']/10])) for r in rows)+'\n')
provenance=dict(status='EXPERIMENTAL_NOT_QUALIFIED',source_artifact=16540323057,source_run=48805697192,cell=manifest['cell_id'],input_hashes=manifest['input_sha256'],checkpoint_sha256=sha(checkpoint),forcing_sha256=sha(archived),source_swredu=scalar(swp,'SWREDU'),checkpoint_swredu=scalar(state,'SWREDU'),forcing_records=[15,16],timestamp_convention='hour ending at 15/16 UTC on 2025-06-07; checkpoint from 2025-06-06 end; no missing morning hours filled',rain_temperature='explicit sensitivity input, no measured temperature',B1_daily_context=b1)
(out/'kalmthout_event_manifest.json').write_text(json.dumps(provenance,indent=2)+'\n')
