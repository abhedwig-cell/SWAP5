"""Verify accepted Git bytes, preserve leftovers, release only own E22 probe."""
import hashlib,importlib.util,io,json,pathlib,re,subprocess,zipfile
ROOT=pathlib.Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01')
WORK=pathlib.Path('C:/Users/Veldh012/SWAP5-work/01a1e8b4-228b-75f1-8ac4-b07ca1e15713-a9ded600');AUDIT=WORK/'energy22-wet-canopy-contract-v1';EVIDENCE=WORK/'evidence'
WRAPPER=pathlib.Path('C:/Users/Veldh012/OneDrive - Wageningen University & Research/Documents/ChatGPT/SWAP5-finaliseren');TASK='01a1e8b4-228b-75f1-8ac4-b07ca1e15713';REF='refs/heads/codex/nomacro-energy22-data01';PARENT='233be2d8646d0cd69ce86d0064439d1d56c361b9';PREFIX='integration/nomacro-energy22/'
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def encoded(x):return (json.dumps(x,indent=2)+'\n').encode()
assert git('rev-parse','HEAD').decode().strip()=='b1d0b88d921d1a1d0b29a251817505635f8bfa55' and not git('status','--porcelain=v1','--untracked-files=all')
assert git('rev-parse',REF).decode().strip()==PARENT
src=git('rev-parse','HEAD:src').decode().strip();assert src==git('rev-parse','22011557b80e6be949aa9bacf3d723301f6433ae:src').decode().strip()
spec=importlib.util.spec_from_file_location('energy22_resource_writer',ROOT/'tests/nomacro_energy13/retain_raw.py');writer=importlib.util.module_from_spec(spec);spec.loader.exec_module(writer)
archives=[('43048b4af78cc7972be1d42c50ad9bc1678ecdfe', 'RAW/ENERGY22_ORIGINAL_PARTITION_V1.zip', 'a3d7b289af0f4a13f7f2d4ff24f65733654b10869da0acfb92a0e57166e08588'), ('17601cbcd99064954c38ff1ce6e0759abf7d781e', 'RAW/ENERGY22_COMPONENT_CHECKPOINT01.zip', '39d5ea66e9abcec70406e368074c7d342c6e005c4da5120f2284da5a4a4f0278'), ('a71c5b310f08c3e66dd62c5350146cb8ebf5086f', 'RAW/ENERGY22_COUPLED_CHECKPOINT01.zip', '03f3d51796a114d60d13d3ef170d41799583133b0f5eb72eebeefe05a66d8204'), ('d0087e6374da26da8e8372b8481ccb569fb1a0e0', 'RAW/ENERGY22_LOCAL_CHECKPOINT01.zip', '71530f99ded9b37fd9b291006dd5972c3eaac9c058addb177e3e7b4ee377ffa3'), ('b154ec055d51863fed87be504a56875e7f4f5e82', 'RAW/ENERGY22_RAW_V1.zip', '818c91025a91724ae472ca1c633f6ba11c317429c41664ab97b83ed1f69231b0'), ('79cb35f90a54d77bd1c18db023b0ca92a608e7e3', 'AUDIT/ENERGY22_ADMISSION_RAW_V1.zip', '7aff3fe2c96be33bc5996894872e636f410506d07f838f0fded002793e8b3661'), ('233be2d8646d0cd69ce86d0064439d1d56c361b9', 'AUDIT/ENERGY22_METADATA_SCOPE_V1.zip', '2f39aa8c1e10b88e5d657cdc6dd763721e8619b278f9b11435a699a4f59c55e8')]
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
 final_manifest=dict(schema='SWAP5_ENERGY22_FINAL_AUDIT_FILES_V1',role='New compact retention/admin/scope-audit files only; original scientific bodies retained once in their accepted archives',files={n:dict(bytes=len(b),sha256=H(b)) for n,b in sorted(leftovers.items())})
 z.writestr('MANIFEST.json',encoded(final_manifest))
final_archive=buffer.getvalue();assert len(final_archive)<10*1024**2
stage=writer.put_files(PARENT,{PREFIX+'AUDIT/ENERGY22_FINAL_AUDIT_FILES_V1.zip':final_archive,PREFIX+'AUDIT/ENERGY22_RESOURCE_INVENTORY_V1.json':encoded(inventory),PREFIX+'AUDIT/energy22-final-resource.py':pathlib.Path(__file__).read_bytes()},REF,'Preserve verified E22 resource inventory and remaining audit files before releasing the own probe')
actual=git('cat-file','blob',stage+':'+PREFIX+'AUDIT/ENERGY22_FINAL_AUDIT_FILES_V1.zip');assert actual==final_archive
with zipfile.ZipFile(io.BytesIO(actual)) as z:
 assert z.testzip() is None
 for n,pin in final_manifest['files'].items():assert len(z.read(n))==pin['bytes'] and H(z.read(n))==pin['sha256']
git('push','origin',REF)
command=['python','-B',str(WRAPPER/'tools/storage/cleanup.py')]
dependency=WORK/'energy22-native-O2-v1/native'
unprotect=subprocess.run(command+['unprotect','--task',TASK,'--path',str(dependency)],cwd=WRAPPER,capture_output=True);assert unprotect.returncode==0,unprotect.stderr
for name in ('energy22-native-O2-v1','energy22-native-O2-v2','energy23-gash-O2-v1'):
 release=subprocess.run(command+['release','--task',TASK,'--path',str(WORK/name)],cwd=WRAPPER,capture_output=True);assert release.returncode==0,release.stderr
release=subprocess.run(command+['release','--task',TASK,'--path',str(AUDIT)],cwd=WRAPPER,capture_output=True);assert release.returncode==0,release.stderr
preview=subprocess.run(command+['cleanup','--task',TASK],cwd=WRAPPER,capture_output=True);assert preview.returncode==0
preview_report=json.loads(preview.stdout)
allowed={str(AUDIT),*[str(WORK/name) for name in ('energy22-native-O2-v1','energy22-native-O2-v2','energy22-coupled-O2-v1')]}
for row in preview_report['results']:
 if row['status'].startswith('eligible'):assert str(pathlib.Path(row['path'])) in allowed,row
cleanup=subprocess.run(command+['cleanup','--apply','--task',TASK],cwd=WRAPPER,capture_output=True);assert cleanup.returncode in (0,3)
report=json.loads(cleanup.stdout);deleted=not AUDIT.exists()
receipt=dict(schema='SWAP5_ENERGY22_FINAL_RESOURCE_RECEIPT_V1',code='22011557b80e6be949aa9bacf3d723301f6433ae',metadata='b1d0b88d921d1a1d0b29a251817505635f8bfa55',code_PR=1910,metadata_PR=1911,admitted_energy22_production_src_tree=src,archives_fully_read_back=checked,precleanup_retention=stage,final_audit_sha256=H(final_archive),inventory_files=len(inventory),new_audit_files=len(leftovers),excluded_disposable_signed_download_helpers=excluded,own_probe_deleted=deleted,cleanup_exit=cleanup.returncode,free_before=report['free_before'],free_after=report['free_after'],net_free_change=report['net_free_change'],blocked_count=report['blocked_count'],cleanup_nonretained=[x for x in report['results'] if x['status']!='retained'],active_migration_task_not_finished=True,other_chats_not_released=True,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',universal_private_water_crop_rollback_qualified=False,excluded_pair_actual_selections=0)
final=writer.put_files(stage,{PREFIX+'AUDIT/ENERGY22_FINAL_RESOURCE_RECEIPT_V1.json':encoded(receipt)},REF,'Record verified E22 byte custody and actual own-probe cleanup while migration stays active')
assert git('cat-file','blob',final+':'+PREFIX+'AUDIT/ENERGY22_FINAL_RESOURCE_RECEIPT_V1.json')==encoded(receipt)
git('push','origin',REF)
result=dict(data_commit=final,final_receipt_bytes=len(encoded(receipt)),final_receipt_sha256=H(encoded(receipt)),**receipt);(EVIDENCE/'ENERGY22_FINAL_RESOURCE_RESULT.json').write_bytes(encoded(result));print(json.dumps({k:v for k,v in result.items() if k not in ('archives_fully_read_back','cleanup_nonretained')},indent=2))
if not deleted:raise SystemExit('Own probe was retained by policy; inspect recorded blocker, do not force removal')
