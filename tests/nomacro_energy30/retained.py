"""Recover actual E29/E28 native compiler products at original identities."""
import hashlib,io,json,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy29.control import retained as ancestor_archive
H=lambda b:hashlib.sha256(b).hexdigest()
DATA='8495f9d0adebf0804ed5a641a24b5203eb608782';SHA='0ed3b0edf5cdc520db64cc7f9084a342ff5bddf738aaa94f275235af80e141b3'
PINS={('863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6','O0'):'16226585519',('863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6','O2'):'16225991425',('3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e','O0'):'16224936842',('3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e','O2'):'16224687295'}
def archive(pin,opt):
 def get(p):return subprocess.check_output(['git','cat-file','blob',DATA+':'+p],cwd=ROOT)
 index=json.loads(get('integration/nomacro-energy29/RAW/ENERGY29_CURRENT_RAW_V1.zip.parts.json'));assert index['sha256']==SHA;parts=[]
 for q in index['parts']:
  b=get(q['path']);assert len(b)==q['bytes'] and H(b)==q['sha256'];parts.append(b)
 body=b''.join(parts);assert len(body)==index['bytes'] and H(body)==SHA;outer=zipfile.ZipFile(io.BytesIO(body));assert outer.testzip() is None
 mf=json.loads(outer.read('MANIFEST.json'));name='native/'+PINS[(pin,opt)]+'.zip';b=outer.read(name);q=mf['files'][name];assert len(b)==q['bytes'] and H(b)==q['sha256']
 z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None;meta=json.loads(z.read('build/BUILD.json'));assert (meta['compiler_sha256'],meta['optimization'])==(pin,opt) and meta['actual_source']=='32c7c8c6ccf08a48a7abd6c8c43d2b9f2bb91e0a'
 return z,dict(original_data=DATA,original_RAW_sha256=SHA,original_HTTP_member=name,original_HTTP_sha256=H(b),original_compiled_application_source=meta['actual_source'],compiler_sha256=pin,optimization=opt)
def recover(output,pin,opt):
 output.mkdir(exist_ok=False);prior,provenance=archive(pin,opt);older,older_provenance=ancestor_archive(pin,opt);files={}
 assert H(older.read('build/BUILD.json'))==json.loads(prior.read('build/BUILD.json'))['original_E28_BUILD_sha256']
 for label,z in [('previous',prior),('ancestor',older)]:
  for item in z.infolist():
   n=item.filename
   if item.is_dir():continue
   if n.startswith('build/'):relative=label+'/'+n
   elif label=='previous' and n.startswith('scenario/case/'):relative='previous/case/'+n.removeprefix('scenario/case/')
   elif label=='previous' and n=='scenario/energy29.dat':relative='previous/energy29.dat'
   else:continue
   p=pathlib.PurePosixPath(relative);assert not p.is_absolute() and '..' not in p.parts and item.external_attr>>16&0o170000!=0o120000
   b=z.read(n);target=output/pathlib.Path(relative);target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b)
   if sys.platform!='win32' and target.name in ('energy29-donor','energy28-donor','day_kernel'):target.chmod(target.stat().st_mode|0o111)
   files[relative]=dict(sha256=H(b),bytes=len(b),original_archive=label,original_member=n)
 result=dict(status='EXACT_ORIGINAL_E29_AND_TRANSITIVE_E28_COMPILER_BYTES_RECOVERED',original_E29=provenance,original_E28=older_provenance,files=files,compiler_executions=0,production_model_executions=0,old_identity_rewritten=False)
 (output/'REUSED.json').write_text(json.dumps(result,indent=2)+'\n');return result
