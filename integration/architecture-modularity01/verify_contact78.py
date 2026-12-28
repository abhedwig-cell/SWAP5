from zipfile import ZipFile
from pathlib import Path
import struct,zlib,sys,json,hashlib,subprocess,csv,io
here=Path(__file__).parent
H=lambda x:hashlib.sha256(x).hexdigest()
prior={"progress.csv":"e5790b88261be308ad4e81d6dcb349d9523cd8d0c1e0fb7f3679359f5f058952","cost.csv":"896e6009383b9b128d3fd14814823c5bd02fe5a2589145d88e4afe48ae23afa6","actual-thermal.csv":"94da57860c9b4a5232128c14814f538c3ff4cd44d44f77f25f0bfe6f6d84f79a","input.nml":"88b0816089b75fbdf82e121155ecd5b62d889838438553fb2983c12bf7f81fe7","input.swp":"c87ef0f8561f90277a2ae22f74fd12e050e4cafb26cb3b475768a737c76c059b","input.bbc":"ed83fe31870676cef7a57a27ce2372abc53cc0755b0f4ea6b0b6248e152480ff","input.dra":"4c23dec437ee72338db01b04d82829d57b2cf994f9395bba1691aebaa32cface","macro.nml":"674a1c12564322e15eccf9c6301fcfa9043a0432e677dc8089d9923b2e4b66cc","origin.bin":"80f7b494873f5ec0d8c37d09d113ebed59b1905caea547264cf556e75e0bf3d1"}
src=dict((l.split(b'\t')[1].decode(),l.split(b'\t')[0].split()[2].decode())for l in subprocess.check_output(['git','ls-tree','-r','HEAD','src','app','tools','integration/audits/evidence','tests']).splitlines()if b'\t' in l)
assert subprocess.check_output(['git','rev-parse','HEAD']).decode().strip()=='4a9814650194e4f54223ef8fea38272d2000e1bc'
def verify(o,sha):
 f=here/('contact-'+o+'.zip')
 assert H(f.read_bytes())==sha
 with ZipFile(f)as z:
  assert len(z.namelist())==len(set(z.namelist())) and z.testzip() is None
  r=json.loads(z.read('RESULT.json'))
  assert r['measurement_commit']=='cc50d61567f01dfefff8307422de83784a0089fb' and r['optimization']==o
  assert all(src.get(f)==h for f,h in r['source_git_blob'].items()) and len(r['source_git_blob'])==213
  assert all(H(z.read('overlay/'+f))==h for f,h in r['rendered_overlay_sha256'].items())
  assert r['executable_sha256']==H(z.read('build/native.exe'))
  assert all(x['returncode']==0 for x in r['events']) and r['events'][-1]['label']=='link'
  read=lambda p:z.read('contact-0/'+p)
  s=read('origin.bin')
  assert zlib.crc32(s[:-4])==struct.unpack('=I',s[-4:])[0]
  binding=H(read('input.nml')+read('input.swp')+read('macro.nml')+r['executable_sha256'].encode())
  assert s[8:72]==binding.encode()
  hashes={p:H(read(p) if p!='origin.bin' else s[72:-4]) for p in prior}
  print('differing from prior',[(p,h)for p,h in hashes.items()if h!=prior[p]])
  assert hashes==prior
  rows=list(csv.DictReader(io.StringIO(read('progress.csv').decode())))
  assert len(rows)==34 and not read('budget.csv') and not read('diagnostics.csv')
  assert not any(n.startswith('contact-1/') for n in z.namelist())
  rec=dict(optimization=o,measurement_commit=r['measurement_commit'],compiler=r['compiler'],archive_sha256=sha,completed_segments=len(rows),last_segment=rows[-1],unpublished_budget=True,next_case_started=False,verified_source_blobs=len(src.keys() & r['source_git_blob'].keys()),exe=r['executable_sha256'],binding=binding,origin_crc_checked=True,verified_overlays=r['rendered_overlay_sha256'],unchanged_hashes_origin_payload_only=hashes)
  print(o,rec['binding'],rec['last_segment'])
  (here/('status-'+o+'.json')).write_text(json.dumps(rec,indent=2)+'\n')
if __name__=='__main__':verify(*sys.argv[1:])
