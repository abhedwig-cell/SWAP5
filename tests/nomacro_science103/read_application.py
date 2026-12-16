"""Independent accepted-root stocks/ports, original daily water receipts and full native crop fields."""
import argparse,json,math,struct,sys,zipfile
from fractions import Fraction as F
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git
from tests.nomacro_energy08.audit import audit
from tests.nomacro_science102.application import prescribed
from app.soil_energy08.protocol import frames
from app.soil_energy08 import original_project as public
SOURCE='3d2fd0416183a7597adb9dbe9d53a8c3e3b71e0b092b008f04c86deb36538251'
def crop_native(raw):
 rows=[];pos=0
 while pos<len(raw):
  assert pos+8<=len(raw);n=struct.unpack_from('<i',raw,pos)[0];assert n>=0 and pos+8+n<=len(raw) and struct.unpack_from('<i',raw,pos+4+n)[0]==n;rows.append(raw[pos+4:pos+4+n]);pos+=8+n
 fields={};indices={};cursor=0
 def read(name,kind='d',count=1):
  nonlocal cursor
  fmt='<'+str(count)+kind;body=rows[cursor];assert len(body)==struct.calcsize(fmt),(name,cursor,len(body),fmt);value=struct.unpack(fmt,body);indices[name]=cursor;cursor+=1;assert all(math.isfinite(x) for x in value);fields[name]=value[0] if count==1 else list(value);return fields[name]
 def integer(name,wanted=None):
  v=read(name,'i')
  if wanted is not None:assert v==wanted,(name,v,wanted)
  return v
 integer('SWEND',1);integer('SWENDFILTER',0);integer('NUMNOD',34);read('H',count=34);read('POND');integer('SWSNOW',0);integer('SWREDU',1);read('LDWET');integer('SWHYST',0);integer('SWHEA',1);read('TSOIL',count=34);integer('SWSOLU',0);integer('SWDRA',0);read('DT');integer('FLIRRIGATE',0)
 for name,value in [('FL_CROPCALENDAR',1),('FL_CROPEMERGENCE',1),('FL_CROPHARVEST',0),('FL_PREP',1),('FL_SOW',1),('FL_GERM',1),('SWINTER',0)]:integer(name,value)
 read('DVS');read('TSUM');integer('CROPTYPE',2);nofd=integer('NOFD');assert 1<=nofd<=7;read('ATMIN7',count=nofd);integer('FL_ANTHESIS',0);integer('FL_VERNALISED',0);read('VERN')
 for suffix in ['POT','']:
  for name in ['WRT','WST','WLV','WSO','DWRT','DWST','DWLV','LAIEXP','LAI']:read(name+suffix)
  n=integer('ILV'+suffix);assert 1<=n<=366
  for name in ['SLA','LVAGE','LV']:read(name+suffix,count=n)
 integer('SWWOFOST',3);integer('SWTSUM',1)
 for suffix in ['POT','']:
  read('DMHRV'+suffix);read('DMLOSS'+suffix)
  for name in ['ICUT','TCUT','TDELAY','FL_GRZ','TGRZ','FL_CUTEND']:integer(name+suffix)
 read('RDPOT');read('RD');integer('MXNODDRZ');n=integer('NODDRZ');assert 1<=n<=34;read('CUMDENS_TOP',count=n);integer('SWDROUGHT',1);integer('SWOXYGEN',0);integer('SWRDC',1)
 for name in ['WROOT_NODE_TOP','WROOT_NODE','LRV_NODE']:read(name,count=n)
 assert cursor==len(rows) and fields['LAI']>0 and fields['RD']>0 and fields['WRT']>=0
 return dict(sha256=H(raw),bytes=len(raw),records=len(rows),all_records_consumed=True,fields=fields,field_record_indices=indices,biomass_growth_not_inferred_from_positive_root_uptake=True)
def physical(trace,case,daily):
 rows=list(frames(trace));assert rows;origin=rows[0][2];start=F(rows[0][0]);elapsed=F(0);external=F(0);root=F(0);surface=F(0);maxcell=maxprefix=maxprescribed=F(0);buckets={};heat_signs=set();energy=audit(trace)
 for t,dt,c,r in rows:
  assert len(c['dz'])==34 and c['water_cp']==4.18 and c['gas_cp']==.001212 and c['reference']==0 and c['gas_source_t']==[8.]*34
  assert not any(c[k] for k in ['phase_change_active','vapor_active','snow_active','macro_active','mechanical_active']);assert not any(c['gas_face']+c['water_in']+c['contact']) and c['water_face'][-1]==0 and c['heat_into'][1]==0 and all(x>=0 for x in c['water_out'])
  residual=[]
  for i in range(34):
   change=F(c['dz'][i])*(F(c['water1'][i])-F(c['water0'][i]));port=F(c['water_face'][i])-F(c['water_face'][i+1])-F(c['water_out'][i]);residual.append(10*(change-port))
   assert abs(F(c['gas_in'][i])-max(-change,F(0)))<=F(1,10**13) and abs(F(c['gas_out'][i])-max(change,F(0)))<=F(1,10**13)
  cell=max(map(abs,residual));assert cell<=F(1,10**12);maxcell=max(maxcell,cell)
  rr=sum(map(F,c['water_out']));ss=-F(c['water_face'][0]);assert ss>=0;root+=rr;surface+=ss;elapsed+=F(dt);external-=10*(rr+ss)
  stock=10*sum(F(dz)*(F(w)-F(w0)) for dz,w,w0 in zip(c['dz'],c['water1'],origin['water0']));prefix=stock-external;prescribed_mass=stock+elapsed
  assert abs(prefix)<=F(1,10**12) and abs(prescribed_mass)<=F(1,10**12),'Fixed-origin root/evaporation or independently prescribed 1 mm/day demand budget'
  maxprefix=max(maxprefix,abs(prefix));maxprescribed=max(maxprescribed,abs(prescribed_mass))
  wanted=prescribed(case,F(t))*F(dt)*F(216,25);assert abs(F(c['heat_into'][0])-wanted)<=F(1,10**9);heat_signs.add((c['heat_into'][0]>0)-(c['heat_into'][0]<0))
  key=int(F(t)-start+F(1,10**8))+1;b=buckets.setdefault(key,[F(0),F(0)]);b[0]+=rr;b[1]+=ss
 assert root>0 and heat_signs=={-1,1}
 receipt={}
 for line in daily.read_text().splitlines():
  d=json.loads(line);day=d['day'];flow=d['external_flux_cm'];assert len(flow)==16 and flow[9]>0 and flow[11]>=0 and all(v==0 for i,v in enumerate(flow) if i not in (9,11))
  wanted=buckets[day];differences=[10*abs(wanted[j]-F(flow[k])) for j,k in enumerate([9,11])];assert max(differences)<=F(1,10**12)
  receipt[str(day)]=dict(original_integral_root_cm=flow[9],original_integral_evaporation_cm=flow[11],thermal_port_differences_kg_m2=list(map(float,differences)),original_stock_residue_kg_m2=10*d['independent_residual_cm'])
 assert len(receipt)==len(buckets)==2
 return dict(status='ROOT103_INDEPENDENT_CELL_FIXED_ORIGIN_PRESCRIBED_DEMAND_AND_ORIGINAL_DAILY_ROOT_EVAPORATION_PASS',energy=energy,frames=len(rows),actual_root_export_cm=float(root),actual_surface_export_cm=float(surface),maximum_cell_mass_kg_m2=float(maxcell),maximum_fixed_origin_mass_kg_m2=float(maxprefix),maximum_independent_prescribed_demand_mass_kg_m2=float(maxprescribed),original_daily_receipts=receipt,whole_crop_energy_qualified=False,whole_SWAP_energy_qualified=False)
def read(output,case,build,dest):
 assert H((build/'parent/swapoutput.f90').read_bytes().replace(b'\r\n',b'\n'))==SOURCE
 original=json.loads((output/'FIRST103.json').read_bytes());assert public.identity(build/'energy',case,case.parent/'forcing.dat')==original['binding'];full=output/'full';assert H((full/'original/energy08-trace.txt').read_bytes())==original['independent_sensible_energy']['trace_sha256'];p=physical(full/'original/energy08-trace.txt',case,full/'daily.jsonl');native={}
 for day in [1,2]:
  with zipfile.ZipFile(full/('accepted-column-1-day-'+str(day)+'.zip')) as z:b=z.read('result.end')
  native[str(day)]=crop_native(b)
 r=dict(status='ROOT103_FIRST_APPLICATION_INDEPENDENT_PHYSICAL_AND_FULL_NATIVE_CROP_READ_PASS_COLD_PENDING',actual_reader_source=git('rev-parse','HEAD').decode().strip(),actual_application_execution_source=original['actual_execution_source'],actual_compile_source=original['actual_compile_source'],actual_original_input_forcing_and_build_binding_verified=True,physical=p,native_crop=native,actual_positive_LAI_and_root_uptake=True,biomass_growth_qualification_claimed=False,whole_crop_energy_qualified=False,whole_SWAP_energy_qualified=False,model_executions=0,compiler_executions=0,excluded_pair_actual_selections=0);dest.write_text(json.dumps(r,indent=2)+'\n');print(r['status']);return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--application',type=Path,required=True);p.add_argument('--case',type=Path,required=True);p.add_argument('--build',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();read(a.application.resolve(),a.case.resolve(),a.build.resolve(),a.output.resolve())
