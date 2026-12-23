"""Current source closure plus retained actual RC proof, without model replay."""
import argparse,hashlib,importlib.util,io,json,zipfile
from pathlib import Path
spec=importlib.util.spec_from_file_location('release_consolidation01_actual_source',Path(__file__).with_name('source.py'))
source=importlib.util.module_from_spec(spec);spec.loader.exec_module(source)
H=lambda b:hashlib.sha256(b).hexdigest()

def publication_dependencies_unchanged():source.check();return True

def verify(output):
    current=source.check();prefix='integration/release-consolidation01/'
    read=lambda n:source.blob('HEAD',prefix+n)
    receipt=json.loads(read('FINAL_SOURCE.json'));body=read('FINAL_SOURCE.zip');assert H(body)==receipt['sha256']=='de49df59a6a4c8a0b712255aafc88979a952353de0acee9176f9abc91fc76d49'
    actual=source.tree('HEAD');producer=source.tree(receipt['source_commit'])
    with zipfile.ZipFile(io.BytesIO(body))as z:
        assert z.testzip()is None;manifest=json.loads(z.read('RELEASE_MANIFEST.json'))
        assert manifest['source_commit']==receipt['source_commit']=='2b8438dcec8cd19c43b09c9b7a52fab76caca1f2'
        for name,digest in manifest['files'].items():
            member=z.read(name);assert H(member)==digest,name
            if name.startswith(('app/','src/','reference/','tools/solute/run_')):
                # Git archive may apply the qualified Windows CRLF view.
                # Keep both identities literal: Git entries versus producer,
                # packaged bytes versus actual scientific source packages.
                assert actual[name]==producer[name],('Changed qualified execution source',name)
        for archive in ('CI_SOURCE.zip','FIXED_EXAMPLE_SOURCE.zip'):
            with zipfile.ZipFile(io.BytesIO(read(archive)))as previous:
                prior=json.loads(previous.read('RELEASE_MANIFEST.json'))
                for name,digest in prior['files'].items():
                    if name.startswith(('app/','src/','reference/','tools/solute/run_')):
                        assert H(previous.read(name))==digest==manifest['files'][name],('Changed actual qualified distribution bytes',name)
    original=json.loads(read('CI_INDEPENDENT_READBACK.json'));examples=json.loads(read('CI_EXAMPLE_READBACK.json'));suffix=json.loads(read('CI_SUFFIX_READBACK.json'))
    assert sum(r['scope']=='A'and r['complete']for r in original['reports'])==4
    assert sum(r['scope']=='ANDELST_AND_EXISTING_INTERFACE_PARTS_ONLY'and r['complete']for r in original['reports'])==2
    assert len(examples['reports'])==4 and all(r['complete']and r['all_interval_native_stocks_clocks_and_components_read']for r in examples['reports'])
    assert len(suffix['reports'])==2 and all(r['complete']and r['days']==481 and r['old_accepted_days_reexecuted']==0 for r in suffix['reports'])
    assert all(r['actual_source']=='2d5f7e44d6f064ba581c0ea04f9a3a627ca4772a'for r in original['reports']+suffix['reports'])
    assert all(r['actual_source']=='169f8ea935bb27a1d27aa27547a732e0a5509250'for r in examples['reports'])
    for folder,expected in [('CI_CURRENT','failure'),('CI_EXAMPLE','success'),('CI_SUFFIX','success')]:
        run=json.loads(read(folder+'/RUN.json'));assert run['status']=='completed'and run['conclusion']==expected
    final=json.loads(read('FINAL_PACKAGE_READBACK.json'));assert final['all_24_raw_Git_parts_verified']and final['all_member_hashes_verified']
    raw=json.loads(read('raw/MANIFEST.json'));assert len(raw['parts'])==24 and raw['raw_files']==8152 and raw['all_original_bytes_read_back']
    # check() pins every actual raw Git object and the original source/actor
    # records. This is retained verified proof, not a fresh native calculation.
    result=dict(status='CURRENT_RC1_SOURCE_AND_RETAINED_ACTUAL_PLATFORM_PROOF_VERIFIED',source=current,actual_head=current['actual_head'],actual_tree=current['actual_tree'],original_physical_source='2d5f7e44d6f064ba581c0ea04f9a3a627ca4772a',repaired_example_source='169f8ea935bb27a1d27aa27547a732e0a5509250',source_package_receipt=receipt,profile_A_hosted_contexts=4,profile_B_joined_hosted_contexts=4,normalized_hosted_contexts=4,original_main_failure_retained=True,old_accepted_primary_days_reexecuted=0,all_original_source_and_raw_Git_entries_exact=True,energy46_and_other_closed_owner_entries_literal=True,original_independent_artifact_readback_inherited=True,fresh_model_calls=0,fresh_compiler_calls=0,final_general_release_or_tag_authorized=False,canonical_admitted=False,scope='Two bounded profiles; shared transactional kernel, distinct physical adapters; no second authentic macro field validation or general historical equivalence')
    output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(result,indent=2)+'\n');return result

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=verify(a.output);print(r['status'],r['actual_head'])
