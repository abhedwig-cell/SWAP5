"""Bounded selected original DRAMET3 input fixture, not a general case reader."""
import re,struct
from run import sha
def prepare_original_drainage(case,destination):
    path=case/'swap.dra';body=path.read_bytes();assert 0<len(body)<1048576
    fields={};table=[]
    for raw in body.decode('cp1252').splitlines():
        line=raw.split('!',1)[0].strip()
        if not line or line.startswith('*'):continue
        m=re.fullmatch(r'([A-Za-z][A-Za-z0-9_]*)\s*=\s*(.+)',line)
        if m:
            key=m[1].upper();assert key not in fields;fields[key]=[float(x) for x in m[2].split()];continue
        m=re.fullmatch(r'(\d{4})-(\d{2})-(\d{2})\s+([-+0-9.eEdD]+)',line)
        if m:table.append(([int(x) for x in m.groups()[:3]],float(m[4])))
    scalar=lambda k:fields[k][0] if len(fields[k])==1 else None
    names=['DRAMET','SWDIVD','SWDIVDINF','SWDISLAY','NRLEVS','SWINTFL','SWALLO1','SWDTYP1']
    switches=[int(scalar(k)) for k in names]
    assert switches==[3,1,0,0,1,0,3,1] and len(table)==2
    assert fields['COFANI']==[1.0]*8
    values=[scalar('DRARES1'),scalar('INFRES1'),100*scalar('L1'),scalar('ZBOTDR1')]
    assert values==[500.0,220.0,1000.0,-85.0]
    assert table==[([1998,1,1],-75.0),([1999,12,31],-75.0)]
    data=struct.pack('<10q12d6q2d',*switches,2,1,*values,*fields['COFANI'],*[v for row,_ in table for v in row],*[v for _,v in table])
    destination.write_bytes(data)
    return dict(path=str(path),input_sha256=sha(path),packet_sha256=sha(destination),packet_bytes=len(data),
      switch_fields=names,switches=switches,value_fields=['drainage_resistance_day','infiltration_resistance_day','spacing_cm','drain_bottom_cm'],
      values=values,anisotropy=fields['COFANI'],channel_table=table,
      role='Exact selected original file parameter mapping; source drainage.f90 multiplies L1 by100. Unsupported switch families are refused, not coerced.')
