"""Verify accepted Git bytes, preserve leftovers, release only own E21 probe."""
import hashlib,importlib.util,io,json,pathlib,re,subprocess,zipfile
ROOT=pathlib.Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01')
WORK=pathlib.Path('C:/Users/Veldh012/SWAP5-work/01a1e8b4-228b-75f1-8ac4-b07ca1e15713-a9ded600');AUDIT=WORK/'energy21-original-canopy-contract-v1';EVIDENCE=WORK/'evidence'
WRAPPER=pathlib.Path('C:/Users/Veldh012/OneDrive - Wageningen University & Research/Documents/ChatGPT/SWAP5-finaliseren');TASK='01a1e8b4-228b-75f1-8ac4-b07ca1e15713';REF='refs/heads/codex/nomacro-energy21-data01';PARENT='586226789d414011b924d137c885e40ba1ca10bc';PREFIX='integration/nomacro-energy21/'
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def encoded(x):return (json.dumps(x,indent=2)+'\n').encode()
assert git('rev-parse','HEAD').decode().strip()=='8bbe16b51e120527b56809f884e9ebe76083215b' and not git('status','--porcelain=v1','--untracked-files=all')
assert git('rev-parse',REF).decode().strip()==PARENT
src=git('rev-parse','HEAD:src').decode().strip();assert src==git('rev-parse','87bbaa08129b64f9c419c3180a654b6a07d45069:src').decode().strip()
spec=importlib.util.spec_from_file_location('energy21_resource_writer',ROOT/'tests/nomacro_energy13/retain_raw.py');writer=importlib.util.module_from_spec(spec);spec.loader.exec_module(writer)
archives=[('b7a0a2ac38795bac174dd70b89ecf6e00a7440e9','RAW/ENERGY21_LOCAL_CHECKPOINT01.zip','b7c894db7ff22416b9c2929cd1c60f4d527d49c8a4b94b94e52e4dbf6a80a025'),('52f295aba74d31e646e382c5d035736cd709ec0c','RAW/ENERGY21_RAW_V1.zip','c03a6913c39b1a20402a874531d2992a8b9f35abc0a0cd68ba3e7fcf8c8069e7'),('0461e85ed3c38b1d47f375747a10271d158ec754','AUDIT/ENERGY21_ADMISSION_RAW_V1.zip','c840ba21db0dc06a064e788f7921868078ab46c738c797766bd706f594daa8bc'),(PARENT,'AUDIT/ENERGY21_METADATA_SCOPE_V1.zip','0ea7ee40fb535d86f9d866423693cac5b001dd72b868b2009ac6d9691e217925')]
known={};original_http={};checked=[]
for data,path,pin in archives:
 body=git('cat-file','blob',data+':'+PREFIX+path);assert H(body)==pin
 with zipfile.ZipFile(io.BytesIO(body)) as z:
  assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
  for name,q in mf['files'].items():
   b=z.read(name);assert len(b)==q['bytes'] and H(b)==q['sha256']
  for name in z.namelist():
   if name.endswith('/'):continue
   b=z.read(name);location=dict(data=data,path=PREFIX+path,member=name);known.setdefault(H(b),location)
   if re.fullmatch(r'audit/\d+\.zip',name):
    aid=int(pathlib.PurePosixPath(name).stem)
    with zipfile.ZipFile(io.BytesIO(b)) as child:
     assert child.testzip() is None
     for member in child.namelist():
      if member.endswith('/'):continue
      content=child.read(member);ref=dict(**location,nested_member=member);known.setdefault(H(content),ref);original_http[aid,member]=(H(content),ref)
 checked.append(dict(data=data,path=PREFIX+path,bytes=len(body),sha256=pin,members=len(z.namelist())))
leftovers={};inventory={};excluded=0
for p in AUDIT.rglob('*'):
 if not p.is_file():continue
 if p.name.startswith('download-'):excluded+=1;continue
 relative=p.relative_to(AUDIT).as_posix();b=p.read_bytes();sha=H(b);pin=known.get(sha)
 match=re.match(r'(?:inspect-(\d+)-v1|source-[CSM]/SOURCE-read-(\d+))/(.*)',relative)
 if match:
  key=(int(match[1] or match[2]),match[3]);assert key in original_http and original_http[key][0]==sha
  pin=original_http[key][1]
 if pin is None:leftovers[relative]=b;pin=dict(final_audit_member=relative)
 inventory[relative]=dict(bytes=len(b),sha256=sha,retained=pin)
buffer=io.BytesIO()
with zipfile.ZipFile(buffer,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for name,b in sorted(leftovers.items()):z.writestr(name,b)
 final_manifest=dict(schema='SWAP5_ENERGY21_FINAL_AUDIT_FILES_V1',role='New compact retention/admin/scope-audit files only; original scientific bodies retained once in their accepted archives',files={n:dict(bytes=len(b),sha256=H(b)) for n,b in sorted(leftovers.items())})
 z.writestr('MANIFEST.json',encoded(final_manifest))
final_archive=buffer.getvalue();assert len(final_archive)<10*1024**2
stage=writer.put_files(PARENT,{PREFIX+'AUDIT/ENERGY21_FINAL_AUDIT_FILES_V1.zip':final_archive,PREFIX+'AUDIT/ENERGY21_RESOURCE_INVENTORY_V1.json':encoded(inventory),PREFIX+'AUDIT/energy21-final-resource.py':pathlib.Path(__file__).read_bytes()},REF,'Preserve verified E21 resource inventory and remaining audit files before releasing the own probe')
actual=git('cat-file','blob',stage+':'+PREFIX+'AUDIT/ENERGY21_FINAL_AUDIT_FILES_V1.zip');assert actual==final_archive
with zipfile.ZipFile(io.BytesIO(actual)) as z:
 assert z.testzip() is None
 for n,pin in final_manifest['files'].items():assert len(z.read(n))==pin['bytes'] and H(z.read(n))==pin['sha256']
git('push','origin',REF)
command=['python','-B',str(WRAPPER/'tools/storage/cleanup.py')]
release=subprocess.run(command+['release','--task',TASK,'--path',str(AUDIT)],cwd=WRAPPER,capture_output=True);assert release.returncode==0,release.stderr
preview=subprocess.run(command+['cleanup','--task',TASK],cwd=WRAPPER,capture_output=True);assert preview.returncode==0
cleanup=subprocess.run(command+['cleanup','--apply','--task',TASK],cwd=WRAPPER,capture_output=True);assert cleanup.returncode in (0,3)
report=json.loads(cleanup.stdout);deleted=not AUDIT.exists()
receipt=dict(schema='SWAP5_ENERGY21_FINAL_RESOURCE_RECEIPT_V1',code='1933f99d301405a3dc520b41179ba619a4dda240',metadata='8bbe16b51e120527b56809f884e9ebe76083215b',code_PR=1908,metadata_PR=1909,unchanged_production_src_tree=src,archives_fully_read_back=checked,precleanup_retention=stage,final_audit_sha256=H(final_archive),inventory_files=len(inventory),new_audit_files=len(leftovers),excluded_disposable_signed_download_helpers=excluded,own_probe_deleted=deleted,cleanup_exit=cleanup.returncode,free_before=report['free_before'],free_after=report['free_after'],net_free_change=report['net_free_change'],blocked_count=report['blocked_count'],cleanup_nonretained=[x for x in report['results'] if x['status']!='retained'],active_migration_task_not_finished=True,other_chats_not_released=True,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',universal_private_water_crop_rollback_qualified=False,excluded_pair_actual_selections=0)
final=writer.put_files(stage,{PREFIX+'AUDIT/ENERGY21_FINAL_RESOURCE_RECEIPT_V1.json':encoded(receipt)},REF,'Record verified E21 byte custody and actual own-probe cleanup while migration stays active')
assert git('cat-file','blob',final+':'+PREFIX+'AUDIT/ENERGY21_FINAL_RESOURCE_RECEIPT_V1.json')==encoded(receipt)
git('push','origin',REF)
result=dict(data_commit=final,final_receipt_bytes=len(encoded(receipt)),final_receipt_sha256=H(encoded(receipt)),**receipt);(EVIDENCE/'ENERGY21_FINAL_RESOURCE_RESULT.json').write_bytes(encoded(result));print(json.dumps({k:v for k,v in result.items() if k not in ('archives_fully_read_back','cleanup_nonretained')},indent=2))
if not deleted:raise SystemExit('Own probe was retained by policy; inspect recorded blocker, do not force removal')
