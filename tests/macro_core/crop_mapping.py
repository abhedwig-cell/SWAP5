"""Selected original static-crop input fixture; immutable source identities."""
import datetime,re,struct
from run import sha
def prepare_original_fixed_crop(case,destination,name='wintcer1.crp'):
    path=case/name;raw=path.read_bytes();assert 0<len(raw)<1048576
    fields={};active=None
    for source in raw.decode('cp1252').splitlines():
        line=source.split('!',1)[0].strip()
        if not line:continue
        if line.startswith('*'):active=None;continue
        m=re.fullmatch(r'([A-Za-z][A-Za-z0-9_]*)\s*=\s*(.*)',line)
        if m:
            key=m[1].upper();assert key not in fields;fields[key]=[];active=key
            if m[2]:fields[key]=[float(x) for x in m[2].split()];active=None
        else:
            assert active is not None,line
            fields[active]+=[float(x) for x in line.split()]
    scalar=lambda k:fields[k][0] if len(fields[k])==1 else None
    names=['IDEV','LCC','SWRD','SWRDC','SWDROUGHT','SWOXYGEN','SWSALINITY','SWCOMPENSATE','SWINTER','SWGERM','SWHARV','SWCF']
    switches=[int(scalar(k)) for k in names]
    assert switches[0]==1 and switches[2:]==[1,0,1,0,0,0,3,0,0,1]
    assert scalar('SCHEDULE')==0
    assert scalar('SWSOW')==0 and scalar('SWPREP')==0
    swp=(case/'swap.swp').read_text();rds=float(re.search(r'^\s*RDS\s*=\s*([^\s!]+)',swp,re.M|re.I)[1])
    tables=[fields[k] for k in ('CFTB','LAITB','RDTB','RDCTB')]
    assert all(len(t)>0 and len(t)%2==0 and len(t)<=2000 for t in tables)
    # IDEV1 does not consume thermal sums for development. Zero is an explicit
    # unused diagnostic base here, not a claim that the source reader defined it.
    values=[rds,scalar('KDIR'),scalar('KDIF'),scalar('SICCAPLAI'),scalar('SICACT'),scalar('HLIM3H'),
      scalar('HLIM3L'),scalar('HLIM4'),scalar('ADCRH'),scalar('ADCRL'),0.0]
    header=[*switches,*[len(t)//2 for t in tables]]
    body=struct.pack('<16q11d',*header,*values)+b''.join(struct.pack('<'+str(len(t))+'d',*t) for t in tables)
    destination.write_bytes(body)
    return dict(path=str(path),input_sha256=sha(path),packet_sha256=sha(destination),packet_bytes=len(body),
      header_fields=[*names,'CFTB_count','LAITB_count','RDTB_count','RDCTB_count'],header=header,
      value_fields=['RDS','KDIR','KDIF','SICCAPLAI','SICACT','HLIM3H','HLIM3L','HLIM4','ADCRH','ADCRL','unused_IDEV1_temperature_base'],
      values=values,tables={k:v for k,v in zip(('CFTB','LAITB','RDTB','RDCTB'),tables)},
      role='Selected original file-to-typed fixture, not general production file admission; native decimal conversion compared to original TTUTIL component values under explicit input-rounding bounds.')

def prepare_original_crop_calendar(case,destination):
    path=case/'swap.swp';text=path.read_text()
    rows=re.findall(r"^\s*(\d{4}-\d{2}-\d{2})\s+(\d{4}-\d{2}-\d{2})\s+'([^']+)'\s+(\d+)\s*$",text,re.M)
    assert [r[2:] for r in rows]==[('wintcer1','1'),('wintcer2','1')]
    dates=[datetime.date.fromisoformat(d).toordinal() for row in rows for d in row[:2]]
    destination.write_bytes(struct.pack('<4q',*dates))
    return dict(path=str(path),input_sha256=sha(path),packet_sha256=sha(destination),rows=rows,ordinal_days=dates,
      role='Exact selected original prescribed schedule to existing typed calendar, not a general production file reader.')

def prepare_original_cauchy(case,destination):
    path=case/'swap.bbc';body=path.read_bytes();assert 0<len(body)<1048576
    fields={};table=[]
    for source in body.decode('cp1252').splitlines():
        line=source.split('!',1)[0].strip()
        if not line or line.startswith('*'):continue
        m=re.fullmatch(r'([A-Za-z][A-Za-z0-9_]*)\s*=\s*([-+0-9.eEdD]+)',line)
        if m:fields[m[1].upper()]=float(m[2].replace('D','E').replace('d','e'))
        m=re.fullmatch(r'(\d{4})-(\d{2})-(\d{2})\s+([-+0-9.eEdD]+)',line)
        if m:table.append(([int(x) for x in m.groups()[:3]],float(m[4])))
    assert [int(fields[k]) for k in ('SWBOTB','SWBOTB3RESVERT','SWBOTB3IMPL','SW3')]==[3,0,1,2]
    assert fields['SHAPE_3']==1 and fields['RIMLAY']==10 and len(table)>=3
    assert table[:3]==[([1998,1,1],-80.9),([1998,1,2],-80.5),([1998,1,3],-70.2)]
    destination.write_bytes(struct.pack('<5q2d',len(table),1,3,0,1,fields['RIMLAY'],fields['HDRAIN'])+
      struct.pack('<'+str(3*len(table))+'q',*[x for row,_ in table for x in row])+
      struct.pack('<'+str(len(table))+'d',*[x for _,x in table]))
    return dict(path=str(path),input_sha256=sha(path),packet_sha256=sha(destination),events=len(table),
      resistance_day=fields['RIMLAY'],first_rows=table[:3],last_row=table[-1],
      role='Complete original implicit Cauchy head table; source epoch resolved by existing calendar and boundary owners.')
