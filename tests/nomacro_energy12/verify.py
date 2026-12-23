"""Actual composed source owner for the separately qualified bottom-temperature boundary."""
from pathlib import Path
import argparse,hashlib,io,json,re,subprocess,sys,zipfile
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(Path(__file__).parent))
BASE='55c8d2d69b9ef5653bb7c123f429410b9b2bf350'
SCIENCE='48b5c60036d3062efcebdbc170ac6afd0457bcb4'
DATA='f8fbe82c8df0cee9f5de513f69e6e169a108428a'
SEAL='825e794dcec06b22abc37425bf53ccce8839cdb1'
PREFIX='integration/nomacro-energy12/'
FCI='.github/workflows/fci-canonical.yml'
PUBLICATION='tests/nomacro_drainage/frost_publication_scope.py'
HOOK='''if [[ -f tests/nomacro_energy12/verify.py ]]; then
            mkdir -p "$RUNNER_TEMP/modular-feedback"
            python3 -B tests/nomacro_energy12/verify.py --output "$RUNNER_TEMP/modular-feedback/nomacro-energy12.json"
          el'''
ARTIFACT='            ${{ runner.temp }}/modular-feedback/nomacro-energy12.json\n'
PUBLICATION_HOOK='''    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy12/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy12/verify.py'
        spec=importlib.util.spec_from_file_location('energy12_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
'''
METADATA={PREFIX+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
SELF='tests/nomacro_energy12/verify.py'
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def blob(ref,path):return git('cat-file','blob',ref+':'+path)
def tree(ref):return {n:h for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for h,n in [row.split(b'\t',1)]}


def preservation():
    assert not git('status','--porcelain=v1','--untracked-files=all')
    assert not git('for-each-ref','--format=%(refname)','refs/replace')
    git('merge-base','--is-ancestor',BASE,'HEAD');old,current=tree(BASE),tree('HEAD')
    inverse=PREFIX+'SOURCE_INVERSES_V1.json';raw=blob('HEAD',inverse);assert raw==blob(SCIENCE,inverse)
    q=json.loads(raw);assert q['baseline']==BASE and set(q['files'])=={'app/soil_energy08/original_project.py','app/soil_energy08/original_temperature.f90','src/process/mod_soil_energy08.f90'}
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
            assert actual==blob(SCIENCE,name) and H(actual)==pin['target_sha256'] and H(original)==pin['original_sha256']
            restored=actual.decode().splitlines(keepends=True)
            for edit in reversed(pin['edits']):
                i,j=edit['new_start'],edit['new_end'];assert ''.join(restored[i:j])==edit['new'];restored[i:j]=edit['old'].splitlines(keepends=True)
            assert ''.join(restored).encode()==original
        else:assert current.get(raw)==header,('Undeclared predecessor change',name)
    for raw in set(current)-set(old):
        name=raw.decode();assert name.startswith(('tests/nomacro_energy12/',PREFIX)) or name=='.github/workflows/nomacro-energy12.yml',name
    assert not git('diff',BASE,'HEAD','--','reference','app/hybrid_water','app/soil_energy09','tools')
    return True


def publication_dependencies_unchanged():
    preservation()
    assert not git('diff',BASE,'HEAD','--','tests/publication','docs/publication','docs/publications','docs/verification','docs/performance/evidence','tools/vq')
    return True


def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();preservation()
    assert SEAL!='0'*40;git('merge-base','--is-ancestor',SEAL,'HEAD');old,current=tree(SEAL),tree('HEAD');excluded={n.encode() for n in METADATA}
    assert set(old)-excluded==set(current)-excluded
    for raw,row in current.items():
        name=raw.decode()
        if name in METADATA:continue
        if name==SELF:
            normalize=lambda b:re.sub(br"(?m)^SEAL='[0-9a-f]{40}'$",b"SEAL='ACTUAL_ANCHOR'",b)
            assert normalize(blob('HEAD',name))==normalize(blob(SEAL,name))
        else:assert old[raw]==row,('Sealed source changed',name)
    # Actual predecessor metadata C/S/M, never an old closed owner on this HEAD.
    prior=blob('abbb6075be395d8119c765c4d57018cb0b5dd6ee','integration/nomacro-energy11/AUDIT/ENERGY11_METADATA_SCOPE_V1.zip')
    assert H(prior)=='43f36641f13432039c8e70789142b4312439ca14cbd65c3645b562495efa8dd1'
    with zipfile.ZipFile(io.BytesIO(prior)) as z:
        assert z.testzip() is None
        for n in ('C','S','M'):
            q=json.loads(z.read('METADATA_'+n+'_SCOPE.json'));assert q['status']=='ACTUAL_METADATA_FOUR_FILE_SCOPE_AND_REAL_GIT_CUSTODY_PASS'
        assert q['actual_head']==BASE and q['actual_final_code']=='c6c88381dab7018d7e62332107b4854007d7ef0b' and q['model_executions']==0
    raw=blob(DATA,PREFIX+'RAW/ENERGY12_RAW_V1.zip');custody=json.loads(blob(DATA,PREFIX+'RAW_CUSTODY.json'))
    assert H(raw)==custody['sha256']=='d79b88efdbed3910a9bd204058560704381d965b5a2fbebe4af52c943912b963' and len(raw)==custody['bytes'] and custody['original_source']==SCIENCE
    a.output.parent.mkdir(parents=True,exist_ok=True);work=a.output.parent/'energy12-independent-read';work.mkdir(exist_ok=False)
    from read_http import read
    reports=[]
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None;manifest=json.loads(z.read('MANIFEST.json'));assert set(z.namelist())==set(manifest['files'])|{'MANIFEST.json'}
        for n,pin in manifest['files'].items():
            b=z.read(n);assert len(b)==pin['bytes'] and H(b)==pin['sha256']
        metadata=json.loads(z.read('audit/SCI_HTTP_METADATA_FINAL.json'))['artifacts'];assert len(metadata)==4
        for row in metadata:
            assert row['workflow_run']['head_sha']==SCIENCE and row['workflow_run']['id']==47914620298
            name=str(row['id'])+'.zip';b=z.read('audit/'+name);sha=row['digest'].removeprefix('sha256:');assert H(b)==sha
            path=work/name;path.write_bytes(b);reports.append(read(path,work/(name+'-read'),SCIENCE,sha))
        for n in ['local/O0/qualification/application/RESULT.json','local/O2/qualification/application/RESULT.json']:
            q=json.loads(z.read(n));assert q['status']=='REAL_ORIGINAL_TOP4_CONSTRAINT_REACTION_FULL_ENERGY_NATIVE_AND_CUMULATIVE_PASS'
        for opt in ('O0','O2'):
            q=json.loads(z.read('local/'+opt+'/qualification/application/RESULT.json'));events={e['name']:e['result'] for e in q['events']}
            assert events['changed_active_TTOP_input_refused_before_worker']['model_executions']==0
            app=json.loads(z.read('local/'+opt+'/qualification/RESULT.json'));reuse=app['primitive_evidence'];assert reuse['reused'] and reuse['all_compiled_source_and_generated_driver_bytes_exact']
            name='O0-v2' if opt=='O0' else 'O2-v1';original=z.read('local-primitive/'+name+'/RESULT.json');assert H(original)==reuse['report_sha256']
            primitive=json.loads(original);assert primitive['actual_source']==reuse['actual_source']=='f964e0cb6dad13f01fe30957c6267afede3ac5ac'
            assert len(primitive['constrained_cases'])==27 and len(primitive['old_primitive_preservation'])==12 and len(primitive['refusals'])==20
            for path,pin in primitive['build']['sources'].items():
                b=blob(SCIENCE,path);lf=b.replace(b'\r\n',b'\n');assert pin in (H(b),H(lf),H(lf.replace(b'\n',b'\r\n')))
            assert events['wrong_reaction_amount_refused_without_committed_ledger_mutation']['model_executions']==0
    result=dict(status='CURRENT_SOURCE_AND_INDEPENDENT_FOUR_HOST_TOP4_CONSTRAINT_REACTION_ENERGY_PASS',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),predecessor=BASE,whole_predecessor_literal_after_exact_application_and_two_dispatch_inverses=True,old_B1_reference_hybrid_cumulative_guard_and_old_material_equations_literal=True,source_or_HEAD_projected=False,original_science_source=SCIENCE,data_commit=DATA,all_raw_members_read_back=len(manifest['files']),independent_original_HTTP_reports=reports,model_executions=0,compiler_executions=0,canonical_admitted=False,whole_scientific_equivalence='NOT_QUALIFIED',excluded_tillage_bottom9_model_and_negative_selections=0)
    a.output.write_text(json.dumps(result,indent=2)+'\n');print(result['status'])

if __name__=='__main__':main()
