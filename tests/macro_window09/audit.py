"""Independent complete native readback, original rain measure and period mass."""
import argparse,hashlib,importlib.util,json,math,re,struct,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('public08_native_reader',ROOT/'tests/macro_public08/audit.py')
reader=importlib.util.module_from_spec(spec);spec.loader.exec_module(reader);read_native=reader.native

def inspect(directory,material):
 d=Path(directory);r=json.loads((d/'result.json').read_text());assert r['complete']
 files={p.name:read_native(p,material)for p in d.glob('*.bin')}
 residuals=[]
 for label in ('prefix','wet','wet-two','cold','wet-direct','wet-retry'):
  rows=re.findall(r'WINDOW09_INVENTORY\s+([^\r\n]+)',r['runs'][label]['stdout']);assert len(rows)==1
  t,old,new,ins,outs,recorded=map(float,rows[0].split())
  before=files[label+'.bin-initial.bin']['stock_cm'];after=files[label+'.bin']['stock_cm']
  assert abs(old-before)<=1e-10 and abs(new-after)<=1e-10
  residual=after-before-ins+outs;assert abs(residual)<=1e-9;residuals.append(residual)
 assert files['wet-two.bin']==files['cold.bin']
 assert files['wet-direct.bin']==files['wet-retry.bin']
 assert files['wet-retry.bin-initial.bin']==files['wet-retry.bin-rejected.bin']
 for label in ('prefix','wet','wet-two','cold'):
  b=(d/(label+'.bin')).read_bytes();q=struct.unpack('<'+'q'*((len(b)-4)//8),b[:-4]);v=struct.unpack('<'+'d'*len(q),b[:-4]);n=q[13];start=26+2*n;nd=q[start+2];surface=start+7+nd+5*nd*n+n
  if label=='prefix':assert v[11]==v[surface+7]==v[surface+9]and v[surface+8]==0
  else:
   assert v[surface+3]>0,'genuine positive rain enters the canopy'
   source0,source1,amount,accepted=v[surface+6:surface+10]
   rate=amount/(source1-source0)
   # Independently calculated from the exact first original nonzero record:
   # 0.301mm over day1 .86650 to day2 .01700. Existing1e-14 forcing bound.
   expected=(.301*.1)/((1+.017)-.8665)
   assert abs(rate-expected)<=1e-14 and abs(source0-.8665)<=1e-14 and source1==1
   assert accepted==v[11]
 return dict(complete=True,files=files,maximum_independent_mass_residual_cm=max(map(abs,residuals)),
  maximum_route_seconds=r['maximum_route_seconds'],real_positive_rain_canopy=True,original_first_nonzero_rain_measure_cm=.0301)

def main():
 p=argparse.ArgumentParser();p.add_argument('--O0',type=Path,required=True);p.add_argument('--O2',type=Path,required=True);p.add_argument('--material',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 m=a.material.read_bytes();zero=inspect(a.O0,m);two=inspect(a.O2,m);assert zero['files']==two['files']
 result=dict(complete=True,reader_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),O0=zero,O2=two,
  all_complete_O0_O2_native_images_exact=True,MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False)
 a.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(dict(complete=True,all_complete_O0_O2_native_images_exact=True,maximum_mass_residual_cm=zero['maximum_independent_mass_residual_cm'])))
if __name__=='__main__':main()
