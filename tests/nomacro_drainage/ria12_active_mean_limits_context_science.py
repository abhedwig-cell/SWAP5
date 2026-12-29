"""Independent immutable-address science plus complete zero-mean source inverses."""
import hashlib,json,re,subprocess,sys
from functools import lru_cache
from pathlib import Path
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from ria12_active_context_archive_science import context
import ria12_active_mean_limits as limits
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *a:subprocess.check_output(['git',*a],cwd=R)


@lru_cache(maxsize=8)
def producer_sources(producer):
    paths={'source_sha256':'app/hybrid_water/ria12_active_state.py','native_provider_sha256':'app/hybrid_water/ria12_active_native.f90','constitutive_patch_sha256':'reference/swap-4.3.1/patches/NOMACRO-RIA12-ACTIVE-CONSTITUTIVE-01/source.py','constitutive_manifest_sha256':'reference/swap-4.3.1/patches/NOMACRO-RIA12-ACTIVE-CONSTITUTIVE-01/manifest.json'}
    return {field:SHA(git('show',producer+':'+path).replace(b'\r\n',b'\n')) for field,path in paths.items()}


def mean_sources(store,compiled,item,original_functions):
    build=json.loads(store.get(compiled+'/BUILD.json'));identity=build['identity']
    domain=identity['original_output']['implicit_ria12_state']
    assert domain['native_semantic_version']==2 and domain['mean']==item['mean']
    assert domain['actual_pressure_state_or_inputs_normalized'] is False
    head=store.get(compiled+'/headcalc.f90').replace(b'\r\n',b'\n').decode('cp1252')
    if item['mean'] in [3,4,5,6]:
        metadata=domain['mean_zero_limits']
        assert metadata['policy']==limits.POLICY
        helper=(R/'app/hybrid_water/ria12_active_mean_limits.py').read_bytes().replace(b'\r\n',b'\n')
        assert metadata['source_sha256']==SHA(helper)
        assert metadata['original_functions_LF_sha256']==limits.FUNCTIONS_LF_SHA256
        assert metadata['zero_K_or_actual_pressure_normalized'] is False
        assert metadata['new_physical_state'] is False and metadata['native_codec_unchanged'] is True
        functions=store.get(compiled+'/functions.f90')
        assert SHA(functions)==identity['donor_generated']['functions.f90']
        assert functions==limits.render_functions(original_functions)
        assert 'functions.o' not in identity['donor_objects']
        before=limits.inverse_headcalc(head)
        assert before!=head and limits.render_headcalc(before)==head
        assert head.count(limits.CHAIN)==1
    else:
        assert item['mean']==1 and 'mean_zero_limits' not in domain
        assert 'ria12_mean_chain' not in head and 'functions.f90' not in identity['donor_generated']
        assert 'functions.o' in identity['donor_objects']
        before=head
    # Keep the original internal derivative body literal even on corrected paths.
    body=re.search(r'(?m)^      function dkmean\([^\n]*\n.*?^      end function dkmean[^\n]*\n',before,re.S)
    assert body and SHA(body[0].encode('cp1252'))=='5ae0984846cd1bdf902cd06efdb734006e042e55fa3a4047b52ffa1858186168'
    return dict(actual_mean=item['mean'],complete_functions_inverse=item['mean'] in [3,4,5,6],complete_eight_site_head_inverse=item['mean'] in [3,4,5,6],original_internal_derivative_body_exact=True,actual_K_or_pressure_normalized=False,native_codec_unchanged=True)


def observe(store,location,item,original,original_functions):
    result,pair=context(store,location['archive_profile'],location['archive_build'],location['archive_inputs'],location['archive_native'],location['archive_transactions'],item,original)
    build=json.loads(store.get(location['archive_build']+'/BUILD.json'))
    domain=build['identity']['original_output']['implicit_ria12_state']
    for field,digest in producer_sources(result['science']['actual_binary_producer']).items():assert domain[field]==digest
    result['mean_source_inverse']=mean_sources(store,location['archive_build'],item,original_functions)
    result['declared_context_role']=item['role']
    assert item['role'] in ['existing-mean6-requalification','new-representative-mean-composition']
    if item['role']=='existing-mean6-requalification':assert item['mean']==6
    else:assert item['mean'] in [1,3,4,5]
    return result,pair
