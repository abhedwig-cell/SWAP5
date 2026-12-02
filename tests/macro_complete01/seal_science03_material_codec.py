"""Preserve bounded material-component serialization, not whole cold restart."""
import hashlib
import json
from pathlib import Path
import zipfile
from run_science03 import REPO,RECORD,COMPILER,sha
from run_science03_material_codec import RAW,HERE

def load(p):return json.loads(Path(p).read_text())

def run():
    sources=set();artifacts={};results={};seconds=[]
    for opt in ('O0','O2'):
        build=load(RAW/(opt+'-build.json'));result=load(RAW/(opt+'-result.json'));results[opt]=result
        assert build['recipe']['returncode']==0 and result['native']['returncode']==0
        assert build['recipe']['seconds']+result['native']['seconds']<20
        seconds.append(build['recipe']['seconds']+result['native']['seconds'])
        assert result['native']['stdout'].splitlines()[0].split()[1:]==['139','149','0']
        assert result['native']['stdout'].splitlines()[1].split()[1:]==['201','211','2']
        assert 'MATERIAL_STATE_OWNERSHIP_PASS' in result['native']['stdout']
        for path,digest in build['source_sha256'].items():assert sha(path)==digest;sources.add(Path(path))
        assert sha(result['input'])==result['input_sha256'];artifacts['input/'+opt+'.bin']=Path(result['input'])
        assert sha(result['executable'])==result['executable_sha256'];artifacts['native/'+opt+'.exe']=Path(result['executable'])
        for name,row in result['fixtures'].items():
            assert sha(row['path'])==row['sha256'];artifacts['fixtures/'+opt+'/'+name]=Path(row['path'])
    assert results['O0']['native']['stdout']==results['O2']['native']['stdout']
    assert {k:v['sha256'] for k,v in results['O0']['fixtures'].items()}=={k:v['sha256'] for k,v in results['O2']['fixtures'].items()}
    priors=[load(RECORD/name) for name in ('SCIENCE03_FMR_MATERIAL_PRESERVATION.json','SCIENCE03_MATERIAL_STATE_PRESERVATION.json')]
    for prior in priors:assert sha(RECORD/prior['archive'])==prior['sha256']
    q=dict(status='BOUNDED_MATERIAL_WORD_COMPONENT_CODEC_EXACT_AND_ATOMIC_REFUSAL_QUALIFIED',
        compiler_sha256=sha(COMPILER),format='Same-platform fixed64-bit integer words, real64 raw payload bits, magicS5MHW001 and schema1. No allocatable descriptor, compiler padding or worker scratch is encoded.',
        fields='All legacy macro continuation arrays plus optional owned material schema, identities, lineage/revision/time, node activation epochs/reference/volume/begin, every raw frame and its six geometry/support vectors, every patch including physical wet birth and separate activation/closed data, all closed epochs. Legacy-only input is explicitly refused; no implicit scalar-to-material conversion.',
        allocation_bounds=dict(maximum_words=4194304,maximum_payload_bytes=33554432,maximum_each_record_array=20000,maximum_nodes_times_domains=20000),
        validation='Validate magic/schema, signed counts and overflow-safe exact total length before allocation. Reject default-integer overflow and nonfinite binary64 exponent patterns before floating conversion, including signalling NaN under active invalid traps. Decode into a private candidate, then call existing full state readiness; publish once. Failed decode preserves an existing accepted target exactly.',
        qualified_contexts='The original two-domain/two-cell S3WG0001 owned-state fixture and its existing closed-epoch/reactivated-contact fixture. Original25ownership/malformed-state controls and genuine partial-reference refusal/direct retry still pass.',
        codec_controls=dict(all_truncated_word_prefixes=340,malformed_header_or_value_controls=20,trailing_word_controls=2,
            legacy_refusal=True,signed_zero_payload_exact=True,canonical_reencoding_exact=True),
        O0_O2_actual_encoded_bytes_and_native_reports_exact=True,fixture_words=[139,201],maximum_compile_plus_native_seconds=max(seconds),
        harness_corrections='Initial fixture-path key lookup was corrected before the native test. Additional signed-zero checks first compared the wrong prepared target after a successful decode, then changed only one occurrence of an inherited material wet-birth value; the existing bitwise lineage guard correctly refused that invalid fixture. Both compact failure records are retained; all physical occurrences now receive the same signed-zero birth. No production validation was relaxed.',
        limitation='This is an experimental material-component encoder/decoder only. It has no CRC/file integrity envelope, FMR water owner/template/parameter metadata or cold OS process. Structurally valid bit changes are not corruption-detected at this layer. The enclosing versioned file adapter must provide integrity and owner/configuration binding; no complete restart admission.',
        original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False,
        next='Compose this exact bounded component with the existing FMR committed-record metadata and matrix water state in a versioned integrity-checked file adapter. Explicitly refuse unsupported optional stores; qualify writer and reader in separate OS processes with a fresh backend continuation and actual corruption/identity controls.')
    output=RECORD/'SCIENCE03_MATERIAL_CODEC_QUALIFICATION.json';output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,path):
        data=Path(path).read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
        files.append(dict(path=label,member=member,sha256=digest,bytes=len(data)));blobs[member]=data
    for p in sorted(RAW.rglob('*')):
        if p.is_file():add('raw/'+p.relative_to(RAW).as_posix(),p)
    for label,path in artifacts.items():add(label,path)
    for p in sorted(sources):
        label=p.relative_to(REPO).as_posix() if p.is_relative_to(REPO) else p.name
        add('source/'+label,p)
    for name in ('run_science03_material_codec.py',Path(__file__).name):add('source/'+name,HERE/name)
    add('records/'+output.name,output)
    archive=RECORD/'SCIENCE03_MATERIAL_CODEC_EVIDENCE.zip'
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=priors),indent=2))
        for name,data in blobs.items():z.writestr(name,data)
    with zipfile.ZipFile(archive) as z:
        for row in files:
            data=z.read(row['member']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    preservation=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),
        blobs=len(blobs),all_members_read_and_hash_verified=True,required_prior_archives=[p['archive'] for p in priors])
    (RECORD/'SCIENCE03_MATERIAL_CODEC_PRESERVATION.json').write_text(json.dumps(preservation,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['material_codec_qualification']=output.name
    status['science03']['material_codec_preservation']='SCIENCE03_MATERIAL_CODEC_PRESERVATION.json'
    status['stage']='BOUNDED_MATERIAL_WORD_CODEC_QUALIFIED_FMR_FILE_ENVELOPE_AND_COLD_PROCESS_OPEN'
    status['next_action']=q['next'];status['current_hypothesis']+=' The new bounded material-word component preserves active/closed/reactivated history exactly O0/O2 and refuses truncation, malformed dimensions, integer overflow and nonfinite bit patterns atomically. File envelope and cold-process ownership remain open.'
    (RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps(q));print(json.dumps(preservation))

if __name__=='__main__':run()
