"""Preserve actual strict native equality/inequality without normalization."""
import io,json,zipfile
from tests.nomacro_science71.git_bytes import H
from app.soil_energy26 import original_project as literal

def compare(read_a,read_b,label_a,label_b):
 rows=[]
 for calendar,days,post in [('application',4,3),('later-harvest',5,4)]:
  for kind,start in [('full',0),('cold',2),('cold-bare',post)]:
   for day in range(start+1,days+1):
    path=calendar+'/selected/'+kind+'/accepted-column-1-day-'+str(day)+'.zip'
    with zipfile.ZipFile(io.BytesIO(read_a(path))) as x,zipfile.ZipFile(io.BytesIO(read_b(path))) as y:
     for name in literal.host.CHECKPOINT_FILES:
      a,b=x.read(name),y.read(name);equal=a==b;first=None if equal else next((i for i,(u,v) in enumerate(zip(a,b)) if u!=v),min(len(a),len(b)))
      rows.append(dict(calendar=calendar,kind=kind,day=day,file=name,left_bytes=len(a),right_bytes=len(b),left_sha256=H(a),right_sha256=H(b),strict_equal=equal,first_unequal_byte=first))
 assert len(rows)==32
 return dict(left=label_a,right=label_b,rows=rows,strict_equal_files=sum(r['strict_equal'] for r in rows),strict_unequal_files=sum(not r['strict_equal'] for r in rows),normalization=False,source_level_cause='NOT_ESTABLISHED',universal_cross_host_bitwise_qualified=False,whole_SWAP_energy_qualified=False,model_executions=0,compiler_executions=0)
