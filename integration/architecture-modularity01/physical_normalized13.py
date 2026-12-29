"""Exact native physical comparison: only declared material/source IDs differ."""
import struct,zlib

def physical_words(original,normalized,original_id,normalized_id):
 assert len(original)==len(normalized)
 for b in (original,normalized):assert zlib.crc32(b[:-4])==struct.unpack('<I',b[-4:])[0]
 count=(len(original)-4)//8;a=struct.unpack('<'+str(count)+'q',original[:-4]);b=struct.unpack('<'+str(count)+'q',normalized[:-4]);n=a[13]
 assert a[1]==b[1]==4 and b[13]==n
 start=26+2*n;nd=a[start+2];surface=start+7+nd+5*nd*n+n;certificate=surface+18
 identities={3,certificate+1}
 assert all(a[i]==original_id and b[i]==normalized_id for i in identities)
 if a[surface+2]==2:
  assert a[surface+4]==b[surface+4]==1
  assert a[surface+5]-original_id==b[surface+5]-normalized_id>=0
  identities.add(surface+5)
 else:assert a[surface+4]==b[surface+4]==0 and a[surface+5]==b[surface+5]==0
 assert all(x==y for i,(x,y)in enumerate(zip(a,b))if i not in identities),'Undeclared physical native word differs'
 return dict(words=count,declared_material_identity_words=sorted(identities),all_other_native_words_exact=True)
