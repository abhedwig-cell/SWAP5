"""Current composed pond-energy source/custody owner; no closed owner replay."""
import argparse,hashlib,io,json,re,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(Path(__file__).parent))
BASE='4881f3a5eb56626963c5e108d02fd968b4c7e4df'
SCIENCE='bac40f67f1f72abd9d478e37a68204c80b774694'
DATA='64cbcae8dce65769a5f07eceaf156e284f5c11ae'
DOCUMENTED='3fb31fa99a9863541a4cedcf65e786114b2ec876'
SEAL='0000000000000000000000000000000000000000'
PREFIX='integration/nomacro-energy17/'
SELF='tests/nomacro_energy17/verify.py'
FCI='.github/workflows/fci-canonical.yml'
PUBLICATION='tests/nomacro_drainage/frost_publication_scope.py'
HOOK='''if [[ -f tests/nomacro_energy17/verify.py ]]; then
            mkdir -p "$RUNNER_TEMP/modular-feedback"
            python3 -B tests/nomacro_energy17/verify.py --output "$RUNNER_TEMP/modular-feedback/nomacro-energy17.json"
          el'''
ARTIFACT='            ${{ runner.temp }}/modular-feedback/nomacro-energy17.json\n'
PUBLICATION_HOOK='''    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy17/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy17/verify.py'
        spec=importlib.util.spec_from_file_location('energy17_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
'''
METADATA={PREFIX+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def blob(ref,path):return git('cat-file','blob',ref+':'+path)
def tree(ref):return {name:header for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for header,name in [row.split(b'\t',1)]}
def preservation():
    assert not git('status','--porcelain=v1','--untracked-files=all')
    assert not git('for-each-ref','--format=%(refname)','refs/replace')
    git('merge-base','--is-ancestor',BASE,'HEAD');old,current=tree(BASE),tree('HEAD')
    q=json.loads(blob('HEAD',PREFIX+'SOURCE_INVERSES_V1.json'));assert q['baseline']==BASE and len(q['files'])==5
    assert blob('HEAD',PREFIX+'SOURCE_INVERSES_V1.json')==blob(DOCUMENTED,PREFIX+'SOURCE_INVERSES_V1.json')
    for raw,header in old.items():
        name=raw.decode()
        if name==FCI:
            text=blob('HEAD',name).decode();assert text.count(HOOK)==text.count(ARTIFACT)==1
            assert text.replace(HOOK,'',1).replace(ARTIFACT,'',1)==blob(BASE,name).decode()
        elif name==PUBLICATION:
            text=blob('HEAD',name).decode();assert text.count(PUBLICATION_HOOK)==1
            assert text.replace(PUBLICATION_HOOK,'',1)==blob(BASE,name).decode()
        elif name in q['files']:
            pin=q['files'][name];actual=blob('HEAD',name);original=blob(BASE,name)
            assert actual==blob(DOCUMENTED,name) and H(actual)==pin['target_sha256'] and H(original)==pin['original_sha256']
            if not name.startswith('docs/'):assert actual==blob(SCIENCE,name)
            restored=actual.decode().splitlines(keepends=True)
            for edit in reversed(pin['edits']):
                i,j=edit['new_start'],edit['new_end'];assert ''.join(restored[i:j])==edit['new'];restored[i:j]=edit['old'].splitlines(keepends=True)
            assert ''.join(restored).encode()==original
        else:assert current.get(raw)==header,('Undeclared predecessor change',name)
    allowed={'.github/workflows/nomacro-energy17.yml','src/process/mod_pond_surface_energy17.f90','src/process/mod_pond_heat_state17.f90','src/solver/mod_energy17_water_acceptance.f90'}
    for raw in set(current)-set(old):
        name=raw.decode();assert name in allowed or name.startswith(('tests/nomacro_energy17/','app/soil_energy17/',PREFIX)),name
    for raw in tree(SCIENCE):
        name=raw.decode()
        if name.startswith(('app/soil_energy17/','tests/nomacro_energy17/')) or name in allowed:
            assert blob('HEAD',name)==blob(SCIENCE,name),name
    return True
def publication_dependencies_unchanged():preservation();return True

def verify(output):
    preservation();assert DATA!='0'*40 and SEAL!='0'*40
    git('merge-base','--is-ancestor',SEAL,'HEAD');sealed,current=tree(SEAL),tree('HEAD');ex={p.encode() for p in METADATA}
    assert set(sealed)-ex==set(current)-ex
    for raw,row in current.items():
        name=raw.decode()
        if name in METADATA:continue
        if name==SELF:
            normalize=lambda b:re.sub(br"(?m)^SEAL='[0-9a-f]{40}'$",b"SEAL='ACTUAL_ANCHOR'",b)
            assert normalize(blob('HEAD',name))==normalize(blob(SEAL,name))
        else:assert row==sealed[raw],('Sealed source changed',name)
    from source import parent_custody
    predecessor=parent_custody()
    custody=json.loads(blob(DATA,PREFIX+'RAW_CUSTODY.json'));chunks=[];h=hashlib.sha256()
    for p in custody['parts']:
        b=blob(DATA,p['path']);assert len(b)==p['bytes'] and H(b)==p['sha256'];h.update(b);chunks.append(b)
    assert h.hexdigest()==custody['sha256'] and sum(map(len,chunks))==custody['bytes']
    body=b''.join(chunks);del chunks
    reports=[]
    with zipfile.ZipFile(io.BytesIO(body)) as z:
        assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'));assert H(z.read('MANIFEST.json'))==custody['manifest_sha256']
        payload={pin['member'] for pin in mf['files'].values() if 'member' in pin}
        assert set(z.namelist())==payload|{'MANIFEST.json'}
        for name in payload:
            with z.open(name) as f:
                hh=hashlib.sha256()
                for b in iter(lambda:f.read(1024**2),b''):hh.update(b)
                assert hh.hexdigest()==name.removeprefix('payload/')
        # Verify exact original retained aliases by reading actual prior bytes,
        # not treating a source recipe or logical hash as a replacement.
        for archive in mf['prior_archives_fully_read']:
            raw=blob(archive['data'],archive['archive']);assert H(raw)==archive['sha256']
            with zipfile.ZipFile(io.BytesIO(raw)) as prior:
                assert prior.testzip() is None
                for name,pin in mf['files'].items():
                    a=pin.get('retained_original')
                    if a and a['data']==archive['data'] and a['archive']==archive['archive']:
                        b=prior.read(a['member']);assert len(b)==pin['bytes'] and H(b)==pin['sha256']
        def read(name):
            p=mf['files'][name]
            if 'member' in p:b=z.read(p['member'])
            else:
                a=p['retained_original']
                with zipfile.ZipFile(io.BytesIO(blob(a['data'],a['archive']))) as prior:b=prior.read(a['member'])
            assert H(b)==p['sha256'] and len(b)==p['bytes'];return b
        def record(name):return json.loads(read('audit/'+name))
        from read_http import PINS
        method=read('method/read_http.py');assert method.replace(b'\r\n',b'\n')==blob('HEAD','tests/nomacro_energy17/read_http.py')
        for aid,(host,opt,actor,sha) in PINS.items():
            q=record(f'READ_HTTP_{aid}.json');assert q['HTTP_sha256']==sha and q['actual_source']==actor and q['reader_sha256']==H(method)
            assert q['status']=='INDEPENDENT_ORIGINAL_HTTP_READBACK_PASS' and q['compiler_executions']==q['model_executions']==0
            assert q['excluded_pair_actual_selections']==0 and q['whole_SWAP_energy_qualified'] is False
            raw=read('audit/'+str(aid)+'.zip');assert H(raw)==sha
            if 'native' in q:
                assert q['native']['full']['frames']==19636 and q['native']['cold']['frames']==5000
                assert q['native']['full_result_end_macro_bin_exact'] and q['native']['actual_original_B1_mutation_and_byte_restoration_controls']==5
            else:assert host=='Ubuntu' and actor!=SCIENCE and q['original_job_conclusion']=='failure' and q['native_days_completed']==0
            reports.append(q)
        for name,run_id,actor,conclusion,job_count in [('SCI_FIRST_RUN_FINAL.json',47978673977,'d4ec67033fae4d890c4c84071e82d4e01208dd44','failure',4),('SCI_REPAIR_RUN_FINAL.json',47983361763,SCIENCE,'success',2)]:
            run=record(name);assert run['id']==run_id and run['head_sha']==actor and run['status']=='completed' and run['conclusion']==conclusion
            stem='SCI_FIRST' if job_count==4 else 'SCI_REPAIR'
            jobs=record(stem+'_JOBS_FINAL.json')['jobs'];assert len(jobs)==job_count
            assert all(j['status']=='completed' for j in jobs)
            assert sum(j['conclusion']=='success' for j in jobs)==2
        water=record('READ_WATER_FOUR_HOST.json');assert water['status']=='INDEPENDENT_ORIGINAL_FOUR_HOST_RAW_WATER_LIMITS_PASS' and len(water['reports'])==4
        assert water['reader_sha256']==H(read('method/read_water.py'))
        for opt in ('O0','O2'):
            q=json.loads(read('local/'+opt+'/minimum-v1/RESULT.json'));assert q['accepted_physical_model_days']==q['accepted_thermal_frames']==0
            assert b'ENERGY17_UNCONVERGED_MINIMUM_STEP_REFUSED' in read('local/'+opt+'/minimum-v1/attempt/original/donor.stderr')
        # Original failed energy-water admission and signed-int32 CRC failures
        # stay in this retained raw graph and never become successful physics.
        assert any('native-v1' in n and 'rejected' in n.lower() for n in mf['files']) or 'audit/ORIGINAL_REJECTED_WATER.json' in mf['files']
        assert any('codec-diagnostic' in n for n in mf['files'])
    result=dict(status='ACTUAL_CURRENT_COMPOSED_FOUR_HOST_FINITE_POND_ENERGY_NATIVE_AND_MANAGED_ROLLBACK_PASS',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),baseline=BASE,science_sources=sorted({p[2] for p in PINS.values()}),raw_data=DATA,raw_sha256=custody['sha256'],logical_raw_paths=len(mf['files']),reports=reports,predecessor_custody=predecessor,original_two_Ubuntu_failures_preserved=True,all_physical_limits_unchanged=True,original_B1_source_unchanged=True,model_executions=0,compiler_executions=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0)
    output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(result['status']);return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();verify(a.output.resolve())
