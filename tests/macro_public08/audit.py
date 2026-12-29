"""Independent complete native readback and stock/receipt reconciliation."""
import argparse,hashlib,json,math,re,struct,zlib
from pathlib import Path
def H(b):return hashlib.sha256(b).hexdigest()
def native(path,material):
 b=Path(path).read_bytes();assert zlib.crc32(b[:-4])==struct.unpack('<I',b[-4:])[0]
 q=struct.unpack('<'+'q'*((len(b)-4)//8),b[:-4]);v=struct.unpack('<'+'d'*len(q),b[:-4]);n=q[13];assert q[1]==4 and n==112
 assert q[3]==struct.unpack_from('<q',material,32)[0]
 start=26+2*n;nd=q[start+2];assert q[start+3]==n and nd==5
 count=7+nd+5*nd*n+n;assert q[14]==count+18+4+2*n
 theta=v[26+n:26+2*n];water=v[start+7+nd+4*nd*n:start+7+nd+5*nd*n]
 surface=start+count;pond=v[24];canopy=v[surface+3]
 identity=surface+18;assert q[identity:identity+4]==(1,q[3],n,0)
 dz=v[identity+4+n:identity+4+2*n]
 static=struct.unpack_from('<112d',material,48+16*8+112*8+112*8+72*8+72*8+24*8)
 assert all(math.isfinite(x)and x>=0 for x in (*theta,*water,pond,canopy))
 stock=math.fsum(t*d*(1-s/d)for t,d,s in zip(theta,dz,static))+math.fsum(water)+pond+canopy
 return dict(sha256=H(b),stock_cm=stock,revision=q[10],clock=v[11],lineage=q[9],bytes=len(b))
def audit(directory):
 d=Path(directory);r=json.loads((d/'result.json').read_text());assert r['complete']
 material=(d/'input/material.bin').read_bytes();files={p.name:native(p,material)for p in d.glob('*.bin')}
 assert files['retry.bin-initial.bin']==files['retry.bin-rejected.bin']
 assert files['retry.bin']==files['direct.bin'];assert files['hot.bin']==files['cold.bin']
 assert files['public.bin']==files['python-public.bin']
 residuals=[]
 for label in ('public','direct','retry','hot','cold'):
  text=r['runs'][label]['stdout'];rows=re.findall(r'PUBLIC_INVENTORY\s+([^\r\n]+)',text)
  assert rows
  values=[[float(x)for x in row.split()]for row in rows];t,origin,end,ins,outs,residual=values[-1]
  before=files[label+'.bin-initial.bin']['stock_cm'];after=files[label+'.bin']['stock_cm']
  assert abs(origin-before)<1e-10 and abs(end-after)<1e-10
  independent=after-before-ins+outs;assert abs(independent)<=1e-9;residuals.append(independent)
 assert abs(files['public.bin-initial.bin']['stock_cm']-154.7122696654261)<=1e-10
 assert re.search(r'PUBLIC_REJECTION_WORK\s+1\s+1',r['runs']['retry']['stdout'])
 return dict(complete=True,files=files,maximum_independent_mass_residual_cm=max(map(abs,residuals)),
  maximum_native_seconds=r['maximum_native_seconds'],complete_native_images_read=len(files))
def main():
 p=argparse.ArgumentParser();p.add_argument('--O0',type=Path,required=True);p.add_argument('--O2',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 zero=audit(a.O0);two=audit(a.O2);assert zero['files']==two['files']
 result=dict(complete=True,independent_reader_sha256=H(Path(__file__).read_bytes()),O0=zero,O2=two,
  all_complete_native_O0_O2_exact=True,MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False)
 a.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k not in ('O0','O2')}))
if __name__=='__main__':main()
