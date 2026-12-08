"""Verify accepted Git bytes, preserve leftovers, release only own E23 probe."""
import hashlib,importlib.util,io,json,pathlib,re,subprocess,zipfile
ROOT=pathlib.Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01')
WORK=pathlib.Path('C:/Users/Veldh012/SWAP5-work/01a1e8b4-228b-75f1-8ac4-b07ca1e15713-a9ded600');AUDIT=WORK/'energy23-gash-contract-v1';EVIDENCE=WORK/'evidence'
WRAPPER=pathlib.Path('C:/Users/Veldh012/OneDrive - Wageningen University & Research/Documents/ChatGPT/SWAP5-finaliseren');TASK='01a1e8b4-228b-75f1-8ac4-b07ca1e15713';REF='refs/heads/codex/nomacro-energy23-data01';PARENT='48c06be0d30b807fb5ec7a99b45ee7a9e39edd70';PREFIX='integration/nomacro-energy23/'
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def encoded(x):return (json.dumps(x,indent=2)+'\n').encode()
assert git('rev-parse','HEAD').decode().strip()=='bea0a3188afb3197395a4c1ea59acb6819438c25' and not git('status','--porcelain=v1','--untracked-files=all')
assert git('rev-parse',REF).decode().strip()==PARENT
src=git('rev-parse','HEAD:src').decode().strip();assert src==git('rev-parse','b1d0b88d921d1a1d0b29a251817505635f8bfa55:src').decode().strip()
spec=importlib.util.spec_from_file_location('energy23_resource_writer',ROOT/'tests/nomacro_energy13/retain_raw.py');writer=importlib.util.module_from_spec(spec);spec.loader.exec_module(writer)
archives=[('03e1781f576d0dffade142900be0ed78949450da', 'RAW/ENERGY23_LOCAL_GASH_CHECKPOINT01.zip', 'bf18e5da077fa7f30c2bb3b31a1ddda0a7657102b60ee05d3bb9a07540dd692c'), ('8384a9dd1bfde2f5d4af630ffda29749dda0e5a2', 'RAW/ENERGY23_RAW_V1.zip', 'e0bd2742ff7bffb5f7a463522d044702c81d63bf5380fdfaf0db669838430582'), ('9d53769a16365ffcb28ed0132dabc390bc7bc7f8', 'AUDIT/ENERGY23_ADMISSION_RAW_V1.zip', '52a522fad93bd085b82c81e1a3b514f8c8db6b9c791c956008c944f7b090a2b6'), ('48c06be0d30b807fb5ec7a99b45ee7a9e39edd70', 'AUDIT/ENERGY23_METADATA_SCOPE_V1.zip', 'f6e1d5e202ce1b5f8e75d4e9ed91110ac2d572d65f789d41a550a3c0bf960f68')]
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
# The read-only local association copied old producer binaries. Retain their
# actual E22 object location, never duplicate them as new scientific products.
raw=git('cat-file','blob','8384a9dd1bfde2f5d4af630ffda29749dda0e5a2:'+PREFIX+'RAW/ENERGY23_RAW_V1.zip')
with zipfile.ZipFile(io.BytesIO(raw)) as z:external=json.loads(z.read('LOCAL_REUSED_COMPILER_BYTES.json'))
cache={}
for entry in external.values():
 key=(entry['data'],entry['path'])
 if key not in cache:
  original=git('cat-file','blob',key[0]+':'+key[1]);cache[key]=zipfile.ZipFile(io.BytesIO(original));assert cache[key].testzip() is None
 b=cache[key].read(entry['member']);assert H(b)==entry['sha256'] and len(b)==entry['bytes'];known.setdefault(H(b),dict(data=key[0],path=key[1],member=entry['member']))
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
 final_manifest=dict(schema='SWAP5_ENERGY23_FINAL_AUDIT_FILES_V1',role='New compact retention/admin/scope-audit files only; original scientific bodies retained once in their accepted archives',files={n:dict(bytes=len(b),sha256=H(b)) for n,b in sorted(leftovers.items())})
 z.writestr('MANIFEST.json',encoded(final_manifest))
final_archive=buffer.getvalue();assert len(final_archive)<10*1024**2
stage=writer.put_files(PARENT,{PREFIX+'AUDIT/ENERGY23_FINAL_AUDIT_FILES_V1.zip':final_archive,PREFIX+'AUDIT/ENERGY23_RESOURCE_INVENTORY_V1.json':encoded(inventory),PREFIX+'AUDIT/energy23-final-resource.py':pathlib.Path(__file__).read_bytes()},REF,'Preserve verified E23 resource inventory and remaining audit files before releasing the own probe')
actual=git('cat-file','blob',stage+':'+PREFIX+'AUDIT/ENERGY23_FINAL_AUDIT_FILES_V1.zip');assert actual==final_archive
with zipfile.ZipFile(io.BytesIO(actual)) as z:
 assert z.testzip() is None
 for n,pin in final_manifest['files'].items():assert len(z.read(n))==pin['bytes'] and H(z.read(n))==pin['sha256']
git('push','origin',REF)
command=['python','-B',str(WRAPPER/'tools/storage/cleanup.py')]
release=subprocess.run(command+['release','--task',TASK,'--path',str(AUDIT)],cwd=WRAPPER,capture_output=True);assert release.returncode==0,release.stderr
preview=subprocess.run(command+['cleanup','--task',TASK],cwd=WRAPPER,capture_output=True);assert preview.returncode==0
preview_report=json.loads(preview.stdout)
for row in preview_report['results']:
 if row['status'].startswith('eligible'):assert pathlib.Path(row['path'])==AUDIT,row
cleanup=subprocess.run(command+['cleanup','--apply','--task',TASK],cwd=WRAPPER,capture_output=True);assert cleanup.returncode in (0,3)
report=json.loads(cleanup.stdout);deleted=not AUDIT.exists()
receipt=dict(schema='SWAP5_ENERGY23_FINAL_RESOURCE_RECEIPT_V1',code='5761c3441e042bccbe072aa29ace8fb770f39f02',metadata='bea0a3188afb3197395a4c1ea59acb6819438c25',code_PR=1912,metadata_PR=1914,unchanged_production_src_tree=src,archives_fully_read_back=checked,precleanup_retention=stage,final_audit_sha256=H(final_archive),inventory_files=len(inventory),new_audit_files=len(leftovers),excluded_disposable_signed_download_helpers=excluded,own_probe_deleted=deleted,cleanup_exit=cleanup.returncode,free_before=report['free_before'],free_after=report['free_after'],net_free_change=report['net_free_change'],blocked_count=report['blocked_count'],cleanup_nonretained=[x for x in report['results'] if x['status']!='retained'],active_migration_task_not_finished=True,other_chats_not_released=True,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',universal_private_water_crop_rollback_qualified=False,excluded_pair_actual_selections=0)
final=writer.put_files(stage,{PREFIX+'AUDIT/ENERGY23_FINAL_RESOURCE_RECEIPT_V1.json':encoded(receipt)},REF,'Record verified E23 byte custody and actual own-probe cleanup while migration stays active')
assert git('cat-file','blob',final+':'+PREFIX+'AUDIT/ENERGY23_FINAL_RESOURCE_RECEIPT_V1.json')==encoded(receipt)
git('push','origin',REF)
result=dict(data_commit=final,final_receipt_bytes=len(encoded(receipt)),final_receipt_sha256=H(encoded(receipt)),**receipt);(EVIDENCE/'ENERGY23_FINAL_RESOURCE_RESULT.json').write_bytes(encoded(result));print(json.dumps({k:v for k,v in result.items() if k not in ('archives_fully_read_back','cleanup_nonretained')},indent=2))
if not deleted:raise SystemExit('Own probe was retained by policy; inspect recorded blocker, do not force removal')
