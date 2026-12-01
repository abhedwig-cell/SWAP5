"""Read actual M24 emissions against immutable accepted default and active sources."""
from contextlib import ExitStack
import hashlib,json,subprocess,sys
from pathlib import Path
R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01')
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
import ria12_active_mean_limits as limits
from ria12_active_mean_limits_accepted_sources import AcceptedMembers,STEM as SUBSET_STEM,EXPECTED_SHA as SUBSET_SHA
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *a:subprocess.check_output(['git',*a],cwd=R)
EMITTER='ef65bcdab61c7d3fe86d7887c0a99338e5089eef'
PARENT='49ce65ebbba6791eb1a9790295ea7ae28d507e4a'


def preservation(subset_proof=None):
    head=git('rev-parse','HEAD').decode().strip();proof=GitArchiveSource(R,head)
    assert not git('diff','--name-only',EMITTER,head,'--','app','src','tools','reference')
    key=lambda v:tuple(v[k] for k in ['family','case','optimization'])
    fields=['generated','donor_flags','donor_modules','ttutil_modules','ttutil_library','unchanged_donor_objects','implicit_tabular_witness_selected']
    with ExitStack() as stack:
        current=Archive(proof,'HYDRAULIC24_COMPONENT_AND_SOURCE_RAW_V1',stack)
        assert current.record['sha256']=='34c7d53c0e7725f56c732f416b5d10919569ca720d89f953272aaef1b79acfd8'
        old=Archive(proof,'RIA12_ACTIVE_CONSTITUTIVE23_SIGNED_SOURCE_COMPONENT_RAW_V3',stack)
        assert old.record['sha256']=='979edffc544aadbe232f33dda804af268fadfb370fbbcd5e3b51d7aaebf7b1ad'
        baseline=json.loads(old.get('observations-and-controllers/RIA12_ACTIVE_CONSTITUTIVE23_DEFAULT_SIGNED_SOURCE_EMISSIONS_V2.json'))
        default=json.loads(current.get('observations/HYDRAULIC24_DEFAULT_SOURCE_EMISSIONS_V1.json'))
        assert default['actual_source']==EMITTER and default['passes']==64 and len(default['contexts'])==64
        lookup={key(v):v for v in baseline['contexts']};assert len(lookup)==64
        for item in default['contexts']:
            address=key(item);before=lookup[address]
            assert item['inputs']==before['inputs'] and item['options']==before['options']
            actual=item['actual_emission'];assert actual['actual_head']==EMITTER
            assert actual['compiler_executions']==actual['model_executions']==0
            for field in fields:assert actual[field]==before['actual_emission'][field]
            for name,digest in actual['generated'].items():
                raw=current.get('actual-emissions/DEFAULT/'+'/'.join(address)+'/'+name)
                assert SHA(raw)==digest and raw==old.get('actual-default-source/DEFAULT/'+'/'.join(address)+'/'+name)
        sdk=Archive(GitArchiveSource(R,PARENT),'CLOSED_DEFAULT_CALENDAR_STATE14_ORIGINAL_MIXED_J_SDK_RAW_V5',stack)
        assert sdk.record['sha256']=='0fb81e6854395c858153dd9efd33e34b5c48b79a7c9f1d964ecf909ab967271e'
        original_functions=sdk.get('original-provider-build/swap-selected/functions.f90')
        prepared=json.loads(sdk.get('original-PREPARED.json'));sdk_count=0
        for name,digest in prepared['provider_files'].items():
            if name.endswith(('.o','.mod','.a')):
                assert SHA(sdk.get('original-provider-'+name))==digest;sdk_count+=1
        assert sdk_count==281
        active=json.loads(current.get('observations/HYDRAULIC24_ACTIVE_SOURCE_EMISSIONS_V1.json'))
        assert active['actual_source']==EMITTER and active['passes']==120 and len(active['contexts'])==120
        subset=Archive(proof if subset_proof is None else subset_proof,SUBSET_STEM,stack)
        assert subset.record['sha256']==SUBSET_SHA
        contexts=[]
        for family,opt,stem,digest in [
            ('noheat',None,'RIA12_ACTIVE_CONSTITUTIVE23_NOHEAT_WINDOWS_RAW_V1','feca5adaa754159be25f7647686788e8f7a0bb8647705fe248c0589f7fefd66e'),
            ('thermal','O0','RIA12_ACTIVE_CONSTITUTIVE23_THERMAL_WINDOWS_O0_RAW_V1','24b94d87386802ab4e42d0db3ec3255ff6c1df5b83605d1e0bcc13bae3dbb6f7'),
            ('thermal','O2','RIA12_ACTIVE_CONSTITUTIVE23_THERMAL_WINDOWS_O2_RAW_V1','38dfb675dd20f1e2f1ec25f5c194933eaf0462f3b7da76d5badf1e629582bd26')]:
            with ExitStack() as old_stack:
                archive=AcceptedMembers(subset,stem);assert archive.original_record['sha256']==digest
                for item in active['contexts']:
                    if item['family']!=family or opt is not None and item['optimization']!=opt:continue
                    address=key(item);mean=2 if '-mean2-' in item['case'] else 6
                    original_prefix='windows/'+item['optimization']+'/'+item['case']+'/compiled/'
                    restored=[];exact=0
                    for name,expected in item['actual_emission']['generated'].items():
                        raw=current.get('actual-emissions/ACTIVE/'+'/'.join(address)+'/'+name);assert SHA(raw)==expected
                        if mean==6 and name=='functions.f90':
                            assert raw==limits.render_functions(original_functions);restored.append(name)
                        elif mean==6 and name=='headcalc.f90':
                            ending=b'\r\n' if b'\r\n' in raw else b'\n'
                            before=limits.inverse_headcalc(raw.decode('cp1252').replace('\r\n','\n')).encode('cp1252').replace(b'\n',ending)
                            assert before==archive.get(original_prefix+name);restored.append(name)
                        else:
                            assert raw==archive.get(original_prefix+name);exact+=1
                    assert sorted(restored)==(['functions.f90','headcalc.f90'] if mean==6 else [])
                    contexts.append(dict(family=family,case=item['case'],optimization=item['optimization'],mean=mean,whole_generated_sources_exact=exact,complete_source_inverse_files=restored))
        assert len(contexts)==120 and sum(v['mean']==2 for v in contexts)==60
        for name in current.names:current.get(name)
    assert git('rev-parse','HEAD').decode().strip()==head
    return dict(status='ACTUAL_CURRENT_DEFAULT64_SOURCE_CLOSURES_EXACT_AND_ACTIVE120_WHOLE_SOURCE_BRIDGES_PASS',actual_observer=head,actual_source_emitter=EMITTER,whole_production_unchanged_since_actual_emission=True,default_complete_source_flags_and_SDK_closures_exact=64,original_SDK_manifest_members_verified=sdk_count,active_source_contexts=contexts,unchanged_mean2_emitted_source_contexts=60,inherited_unchanged_mean2_physical_contexts=120,mean6_emitted_source_inverse_contexts=60,mean6_changed_implementation_requires_separate_physical_requalification=True,accepted_active_source_subset_sha256=SUBSET_SHA,accepted_source_bytes_checked_against_original_immutable_member_manifests=True,original_active_large_model_archives_not_re_read_by_this_observer=True,original_complete_archives_still_centrally_retained=True,old_source_or_BUILD_rebound=False,compiler_executions=0,model_executions=0)


if __name__=='__main__':
    result=preservation();print(json.dumps({k:v for k,v in result.items() if k!='active_source_contexts'},indent=2))
