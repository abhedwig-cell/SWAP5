"""Exact accepted day62/63 context, staged only in a registered decoded cache."""
import hashlib,json,os,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'app/hybrid_water'))
from macro_v5_mapping import ENVELOPE
from macro_project import prepare_project
H=lambda b:hashlib.sha256(b).hexdigest();DATA='bf901fc5eda19f0364548f78ca49e7c591915748';ARCHIVES={'PREDECESSORS_RAW_001.zip':'d1e950d1a58730cf5d1559f6d4dedada110dfd202cbbd9a219021836496d18a0','FULL_RAW_002.zip':'b375663cbb3eb3332fa39fa569bcea1aad1822651452b2c48090a0b35c6770b0'}
def git(*args,body=None):
 env=dict(os.environ)
 if env.get('GITHUB_ACTIONS')=='true':env.pop('GIT_NO_LAZY_FETCH',None)
 else:env['GIT_NO_LAZY_FETCH']='1'
 return subprocess.check_output(['git',*args],input=body,cwd=ROOT,env=env)
def ensure(ref):
 if os.environ.get('GITHUB_ACTIONS')=='true':
  q=subprocess.run(['git','cat-file','-e',ref+'^{commit}'],cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'},capture_output=True)
  if q.returncode:git('fetch','--filter=blob:none','--depth=1','origin',ref)
def fixture(cache):
 cache=Path(cache);cache.mkdir(parents=True,exist_ok=True);ensure(DATA);roles=[];selected={}
 for name,digest in ARCHIVES.items():
  path='integration/macro-release06/'+name;p=cache/name
  if not p.exists():p.write_bytes(git('cat-file','blob',DATA+':'+path))
  assert H(p.read_bytes())==digest
  with zipfile.ZipFile(p)as z:
   m=json.loads(z.read('manifest.json'));rows={r['path']:r for r in m['files']}
   wanted=[n for n in rows if n.startswith('builds/O2/build006/input/native-input/')or n=='builds/O2/build006/APPLICATION.json']if name.startswith('PRE')else[n for n in rows if any(n==f'evidence/{opt}-full006/'+s for opt in('O0','O2')for s in('day-0063/native.bin','day-0063/native.bin-initial.bin','day-0063/stdout','daily.jsonl'))]
   for n in wanted:
    r=rows[n];b=z.read(r['member']);assert H(b)==r['sha256']and len(b)==r['bytes'];target=cache/'selected'/n;target.parent.mkdir(parents=True,exist_ok=True)
    if target.exists():assert target.read_bytes()==b
    else:target.write_bytes(b)
    selected[n]=target;roles.append(dict(archive_ref=DATA,archive_path=path,archive_blob=git('rev-parse',DATA+':'+path).decode().strip(),archive_sha256=digest,decoding_recipe='Python zipfile manifest files[path].member; exact member SHA256/bytes',**r))
 envelope=json.loads(ENVELOPE.read_text());ensure(envelope['source_commit']);original=cache/'original';original.mkdir(exist_ok=True)
 for n,h in envelope['original_inputs'].items():
  b=git('cat-file','blob',envelope['source_commit']+':'+envelope['source_directory']+n);assert H(b)==h;p=original/n;p.parent.mkdir(parents=True,exist_ok=True)
  if p.exists():assert p.read_bytes()==b
  else:p.write_bytes(b)
 current=cache/'regenerated'
 if not current.exists():prepare_project(original,current)
 native=current/'native-input';old=cache/'selected/builds/O2/build006/input/native-input'
 metadata_eol=[]
 for p in native.rglob('*'):
  if p.is_file():
   actual=p.read_bytes();accepted=(old/p.relative_to(native)).read_bytes()
   if p.suffix=='.json':
    assert json.loads(actual)==json.loads(accepted)and actual.replace(b'\r\n',b'\n')==accepted.replace(b'\r\n',b'\n'),p.name
    if actual!=accepted:metadata_eol.append(dict(path=p.relative_to(native).as_posix(),current_sha256=H(actual),accepted_sha256=H(accepted),only_difference='JSON metadata CRLF/LF; never binary or source normalization'))
   else:assert actual==accepted,p.name
 seeds={opt:cache/f'selected/evidence/{opt}-full006/day-0063/native.bin-initial.bin'for opt in('O0','O2')};ends={opt:cache/f'selected/evidence/{opt}-full006/day-0063/native.bin'for opt in('O0','O2')};assert seeds['O0'].read_bytes()==seeds['O2'].read_bytes()and ends['O0'].read_bytes()==ends['O2'].read_bytes()
 receipt=dict(schema='macro-table12-inherited-context/1',archive_ref=DATA,source_commit=envelope['source_commit'],source_directory=envelope['source_directory'],original_inputs=envelope['original_inputs'],roles=roles,current_source_packets_exact_to_accepted=True,seed_day=62,seed_sha256=H(seeds['O0'].read_bytes()),accepted_boundary_day=63,accepted_boundary_sha256=H(ends['O0'].read_bytes()),material_sha256=H((native/'material.bin').read_bytes()),material_id=6906876280054752825,not_claimed='No newly executed normalized-input or day0..62prefix')
 receipt['explicit_metadata_EOL_images']=metadata_eol
 (cache/'FIXTURE_CUSTODY.json').write_text(json.dumps(receipt,indent=2));return native,seeds,ends,receipt
