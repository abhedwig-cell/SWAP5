"""Read exact stream records; analysis only, no solver or constitutive recreation."""
from pathlib import Path
import numpy as np
def read(path,extended=False):
 a=np.fromfile(path,dtype='<f8');i=0;records=[]
 while i<a.size:
  h=a[i:i+24];i+=24;n,d=map(int,h[1:3]);r={'header':h}
  for name in ['H','theta','F','direction','predicted_F','storage','other','vertical','Qexc','z','dz']:
   r[name]=a[i:i+n];i+=n
  if extended:
   for name in ['sink','source','root','theta_previous','matrix_fraction','conductivity']:
    r[name]=a[i:i+n];i+=n
   for name in ['interface_conductivity','head_gradient']:
    r[name]=a[i:i+n+1];i+=n+1
  for name in ['Qint','Qmain','Qsat','Quns']:
   r[name]=a[i:i+n*d].reshape((d,n),order='F');i+=n*d
  r['cm']=a[i:i+24*d].reshape((24,d),order='F');i+=24*d
  for name in ['reference','age']:
   r[name]=a[i:i+n*d].reshape((d,n),order='F');i+=n*d
  r['stock']=a[i:i+d];i+=d
  if int(h[0])==1:r['J']=a[i:i+n*n].reshape((n,n),order='F');i+=n*n
  records.append(r)
 assert i==a.size
 return records
