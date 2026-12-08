import hashlib,importlib.util,io,json,subprocess,zipfile
from pathlib import Path
r=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');e=Path(__file__).parent;w=e.parent
g=lambda *args:subprocess.check_output(['git',*args],cwd=r)
H=lambda b:hashlib.sha256(b).hexdigest()
parent='86ac8984b9eb2b742fdc089b5cc580e00d48aeec';prefix='integration/nomacro-energy15/'
head=g('rev-parse','HEAD').decode().strip();assert head=='998d4593656ab21aa3c01c763932edd6bb30c40d' and not g('status','--porcelain')
archives={
 'RAW/ENERGY15_RAW_V1.zip':'f9eaeb47ac28ff173c08ffe5bf6eef33585ca7674033ffee06b10db9152ef8b3',
 'AUDIT/ENERGY15_ADMISSION_RAW_V1.zip':'b2146aa00586ec8af47a3ebe40ad642976e5c2907889a9b642e98cf47ed80b50',
 'AUDIT/ENERGY15_METADATA_SCOPE_V1.zip':'91f506d5bcdaa2e99fd0c5c777bdadbfaf1e9f9fed64d3702ae469060a29809c'}
verified={};kept={}
for path,digest in archives.items():
    body=g('cat-file','blob',parent+':'+prefix+path);assert H(body)==digest
    with zipfile.ZipFile(io.BytesIO(body)) as z:
        assert z.testzip() is None
        manifest=json.loads(z.read('MANIFEST.json'));assert set(z.namelist())==set(manifest['files'])|{'MANIFEST.json'}
        for n,pin in manifest['files'].items():
            b=z.read(n);assert H(b)==pin['sha256'] and len(b)==pin['bytes']
        verified[path]=dict(sha256=digest,bytes=len(body),members=len(z.namelist()),all_member_hashes_verified=True)
        if path.startswith('RAW/'):
            for opt in ('O0','O2'):
                p=w/('energy15-'+opt+'-v1')/'qualified-v3/RESULT.json';b=p.read_bytes()
                assert b==z.read('local/'+opt+'/qualified-v3/RESULT.json')
                kept[opt]=dict(path=str(p.parent),source='ed5846b86fd78c317cf23596f2a752685fccf23d',result_sha256=H(b))
registry=json.loads(Path('C:/Users/Veldh012/.codex/storage/swap5/state.json').read_bytes())
task='01a1e8b4-228b-75f1-8ac4-b07ca1e15713';assert registry['tasks'][task]['state']=='active'
preview=json.loads((e/'ENERGY15_FINAL_RESOURCE_PREVIEW.json').read_bytes());applied=json.loads((e/'ENERGY15_FINAL_RESOURCE_APPLY.json').read_bytes())
deleted=[q for q in applied['results'] if q['status']=='deleted'];blocked=[q for q in applied['results'] if q['status']=='blocked']
assert {Path(q['path']).name for q in deleted}=={'energy14-O0-v1','energy14-O2-v1','energy15-surface-contract-v1'}
assert all(not Path(q['path']).exists() for q in deleted)
assert len(blocked)==2 and all(q['reason']=='Resource is absent; no deletion attempted' for q in blocked)
for opt in ('O0','O2'):
    root=w/('energy15-'+opt+'-v1');assert root.is_dir()
    rows=[q for q in applied['results'] if Path(q['path'])==root];assert len(rows)==1 and rows[0]['status']=='retained'
result=dict(schema='SWAP5_ENERGY15_FINAL_RESOURCE_RECEIPT_V1',actual_canonical=head,actual_code='5b354f9a82c518ccced4b43603478e67c921b9b8',
 source_data_parent=parent,archives=verified,released_deleted=deleted,retained_latest_released_builds=kept,
 blocked_old_absent_worktree_records=blocked,cleanup_CLI_exit=1,
 cleanup_exit_reason='Two known already absent worktree registrations remain blocked; all three current eligible candidates deleted, no failed physical deletion or permission workaround',
 free_before=applied['free_before'],free_after=applied['free_after'],measured_net_free_change=applied['free_after']-applied['free_before'],
 free_change_includes_concurrent_activity=True,task_still_active=True,
 scientific_workflow_conclusion='cancelled',cancelled_Windows_O2_complete_original_observation_role_retained=True,
 B1_changed=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0,
 next_safe_work='Expose actual radiation and aerodynamic sensible contact from existing modern Penman calculators without changing their ET results; bind explicit actual water ownership to the admitted E15 skin. Keep crop snow pond and phase storage separately unqualified until real physical qualification.')
body=(json.dumps(result,indent=2)+'\n').encode();(e/'ENERGY15_FINAL_RESOURCE_RECEIPT_V1.json').write_bytes(body)
files={prefix+'FINAL_RESOURCE_RECEIPT_V1.json':body,prefix+'AUDIT/FINAL_RESOURCE_METHOD.py':Path(__file__).read_bytes(),
 prefix+'AUDIT/FINAL_RESOURCE_PREVIEW.json':(e/'ENERGY15_FINAL_RESOURCE_PREVIEW.json').read_bytes(),
 prefix+'AUDIT/FINAL_RESOURCE_APPLY.json':(e/'ENERGY15_FINAL_RESOURCE_APPLY.json').read_bytes()}
spec=importlib.util.spec_from_file_location('energy15_resource_writer',r/'tests/nomacro_energy13/retain_raw.py')
writer=importlib.util.module_from_spec(spec);spec.loader.exec_module(writer)
commit=writer.put_files(parent,files,'refs/heads/codex/nomacro-energy15-data01','Retain final bare soil energy resource receipt and next scientific action')
assert g('cat-file','blob',commit+':'+prefix+'FINAL_RESOURCE_RECEIPT_V1.json')==body
custody=dict(data_commit=commit,receipt_sha256=H(body),measured_net_free_change=result['measured_net_free_change'],task_still_active=True)
(e/'ENERGY15_FINAL_RESOURCE_CUSTODY.json').write_text(json.dumps(custody,indent=2)+'\n',encoding='utf8')
print(json.dumps(custody))
