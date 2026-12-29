"""Exact compiler-matched old E30/E33 products, with original source identities."""
import hashlib,io,json,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
WIN='863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6'
UBUNTU='3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e'
PINS={(WIN,'O0'):('16231177080','16242591045'),(WIN,'O2'):('16232201190','16242611070'),(UBUNTU,'O0'):('16230048054','16242581068'),(UBUNTU,'O2'):('16231148453','16241526681')}
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def archive(ref,base,sha):
 index=json.loads(git('cat-file','blob',ref+':'+base+'.parts.json'));assert index['sha256']==sha;parts=[]
 for q in index['parts']:
  b=git('cat-file','blob',ref+':'+q['path']);assert len(b)==q['bytes'] and H(b)==q['sha256'];parts.append(b)
 b=b''.join(parts);assert len(b)==index['bytes'] and H(b)==sha;z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
 for n,p in mf['files'].items():b=z.read(n);assert len(b)==p['bytes'] and H(b)==p['sha256']
 return z
def recover(output,pin,opt):
 assert (pin,opt) in PINS and not git('status','--porcelain=v1','--untracked-files=all')
 output.mkdir(exist_ok=False);names=PINS[(pin,opt)];allfiles={};actors={}
 specs=[('previous','4a87cfc693bb52cedcae80e21161a3cc117ccfbe','integration/nomacro-energy30/RAW/ENERGY30_CURRENT_RAW_V1.zip','72c095ce3fe671485c8faf4aa0eb377b2e63d0daa3d172de99239b809eee553c',names[0],'build/','d17d3748246e3c41144975e61a41214ef8ec38d4'),('phase','9d0b55807653867ade6559c19c6e2e88c7bcea40','integration/nomacro-energy33/RAW/ENERGY33_CURRENT_RAW_V1.zip','0881b9ec1a2283954a33e915ebee583ecddb5d806333d397f7b55a18b1360fda',names[1],'energy33/','ca720699c778f8b61f40f5a5fd3e14c94419cd2d')]
 for label,ref,path,sha,aid,prefix,source in specs:
  raw=archive(ref,path,sha);container='native/'+aid+'.zip';body=raw.read(container);mf=json.loads(raw.read('MANIFEST.json'));assert H(body)==mf['files'][container]['sha256'];z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
  build=json.loads(z.read(prefix+'BUILD.json'));assert build['compiler_sha256']==pin and build['optimization']==opt and build['actual_source']==source
  selected={'BUILD.json','1.o','2.o','mod_phase_energy13.mod','mod_pure_water_phase31.mod','mod_open_water_phase33.mod'}
  for item in z.infolist():
   n=item.filename
   if item.is_dir() or not n.startswith(prefix):continue
   rel=pathlib.PurePosixPath(n.removeprefix(prefix));assert not rel.is_absolute() and '..' not in rel.parts
   if label=='phase' and str(rel) not in selected:continue
   assert item.external_attr>>16&0o170000!=0o120000
   b=z.read(n);p=output/label/rel;assert p.resolve().is_relative_to(output.resolve());p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
   if sys.platform!='win32' and p.name in ['energy30-donor','day_kernel']:p.chmod(p.stat().st_mode|0o111)
   allfiles[label+'/'+rel.as_posix()]=dict(bytes=len(b),sha256=H(b),original_HTTP_member=n,original_HTTP_sha256=H(body),accepted_data=ref)
  actors[label]=dict(original_scientific_source=source,compiler_sha256=pin,optimization=opt,actual_original_BUILD_sha256=H(z.read(prefix+'BUILD.json')),original_native_artifact=aid,original_HTTP_sha256=H(body),accepted_data=ref)
 assert (output/'previous/mod_phase_energy13.mod').read_bytes()==(output/'phase/mod_phase_energy13.mod').read_bytes()
 for n,p in allfiles.items():assert H((output/n).read_bytes())==p['sha256']
 r=dict(status='EXACT_ORIGINAL_E30_E33_NATIVE_COMPILER_PRODUCTS_RECOVERED_NO_OLD_EXECUTIONS',actual_recovery_method_source=git('rev-parse','HEAD').decode().strip(),original_actors=actors,files=allfiles,compiler_executions=0,model_executions=0,old_identity_changed=False,whole_SWAP_energy_qualified=False)
 (output/'REUSED.json').write_text(json.dumps(r,indent=2)+'\n');return r
