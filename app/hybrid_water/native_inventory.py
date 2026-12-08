"""Independent inventory of the public certified water/macropore native envelope."""
import hashlib,math,struct,zlib
def read_native(body,material):
 if len(body)<212 or(len(body)-4)%8:raise ValueError('Invalid native envelope size')
 if zlib.crc32(body[:-4])!=struct.unpack('<I',body[-4:])[0]:raise ValueError('Native CRC mismatch')
 nwords=(len(body)-4)//8;q=struct.unpack('<'+'q'*nwords,body[:-4]);v=struct.unpack('<'+'d'*nwords,body[:-4]);n=q[13]
 if q[1]!=4 or n!=112 or q[3]!=struct.unpack_from('<q',material,32)[0]:raise ValueError('Native material/layout mismatch')
 start=26+2*n;nd=q[start+2];count=7+nd+5*nd*n+n;surface=start+count;identity=surface+18
 if nd!=5 or q[start+3]!=n or q[14]!=count+18+4+2*n or q[identity:identity+4]!=(1,q[3],n,0):raise ValueError('Incomplete native certificate')
 theta=v[26+n:26+2*n];water=v[start+7+nd+4*nd*n:start+7+nd+5*nd*n];pond=v[24];canopy=v[surface+3];dz=v[identity+4+n:identity+4+2*n]
 static=struct.unpack_from('<112d',material,48+16*8+112*8+112*8+72*8+72*8+24*8)
 if not all(math.isfinite(x)and x>=0 for x in(*theta,*water,pond,canopy)):raise ValueError('Invalid physical water stock')
 if not all(math.isfinite(x)for x in v[26:26+n])or not all(d>0 and 0<=s<=d for d,s in zip(dz,static)):raise ValueError('Invalid native hydraulic geometry')
 stocks=[math.fsum(t*d*(1-s/d)for t,d,s in zip(theta,dz,static)),math.fsum(water),pond,canopy]
 return dict(sha256=hashlib.sha256(body).hexdigest(),bytes=len(body),clock=v[11],revision=q[10],lineage=q[9],material_id=q[3],stocks_cm=stocks,stock_cm=sum(stocks),groundwater_cm=v[25])
