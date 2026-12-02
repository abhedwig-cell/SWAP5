"""Preserve actual cold-process continuation and integrity/identity controls."""
import hashlib
import json
from pathlib import Path
import struct
import zipfile
from run_science03 import REPO,RECORD,COMPILER,sha
from run_science03_cold_material import RAW,HERE,PREVIOUS,PROBE,generated_probe

def load(p):return json.loads(Path(p).read_text())
def real_word(x):return struct.unpack('<q',struct.pack('<d',float(x)))[0]

def prior_material_words(stdout):
    lines=stdout.splitlines()
    values=next(list(map(float,l.split()[1:])) for l in lines if l.startswith('FMR_MATERIAL_STATE'))
    frames=[l.split() for l in lines if l.startswith('FMR_FRAME')]
    w=[0x53354D4857303031,1,1,2,0,len(frames),0,2]
    for data in ([.002,.003],[.015,.017],[12.3,14.7],[.05,.05],values[4:6],[0,0]):w+=list(map(real_word,data))
    w += [1,1001,1010,1004,5,real_word(frames[-1][4]),1,1]
    for data in (values[6:8],[.95,.95],[0,0]):w+=list(map(real_word,data))
    for row in frames:
        index,node=map(int,row[1:3]);v=list(map(float,row[3:]));assert len(v)==8
        w += [node,index,1]+list(map(real_word,v[:4]))+list(map(real_word,[v[4],v[5],0,0,v[6],v[7]]))
    return w,values

def run():
    assert PROBE.read_text()==generated_probe()
    artifacts={};sources=set();results={};routes=[];fresh_build=[]
    for opt in ('O0','O2'):
        r=load(RAW/(opt+'-result.json'));results[opt]=r;b=load(RAW/(opt+'-build.json'))
        assert r['status']=='SEPARATE_OS_PROCESS_FMR_MATERIAL_COLD_CONTINUATION_EXACT_AND_BOUNDED_FILE_REFUSAL_PASSED'
        assert r['direct_sha256']==r['cold_sha256'] and r['corruption_controls']==19 and r['independent_crc32_verified']
        assert len(r['records'])==29 and all(v['native']['returncode']==0 and v['native']['seconds']<20 for v in r['records'])
        routes.extend(v['native']['seconds'] for v in r['records'])
        assert sha(b['executable'])==b['executable_sha256'];artifacts['native/'+opt+'.exe']=Path(b['executable'])
        fresh=0
        for e in b['objects']:
            assert sha(COMPILER)==e['compiler_sha256']
            path=REPO/e['source'];assert sha(path)==e['source_sha256'];sources.add(path)
            assert sha(e['object'])==e['object_sha256'];artifacts['objects/'+opt+'/'+Path(e['object']).name]=Path(e['object'])
            for path,digest in e['modules'].items():
                assert sha(path)==digest;artifacts['modules/'+opt+'/'+Path(path).name]=Path(path)
            if not e.get('reused_from_qualified_FMR_cache',False):
                assert e['recipe']['returncode']==0;fresh+=1
                fresh_build.append(e['recipe']['seconds'])
        assert fresh==3
        folder=Path(r['folder']);data=(folder/'direct.bin').read_bytes()
        assert sha(folder/'direct.bin')==r['direct_sha256'] and sha(folder/'restarted.bin')==r['cold_sha256']
        words=list(struct.unpack('<'+'q'*((len(data)-4)//8),data[:-4]));assert words[13]==2
        old=load(PREVIOUS/(opt+'-fmr-result.json'));expected,values=prior_material_words(old['native']['stdout'])
        assert words[30:]==expected,'Cold continuation raw material differs from independently qualified FMR case'
        assert words[26:30]==list(map(real_word,values[:4]))
        comparison=dict(status='WHOLE_MATERIAL_PAYLOAD_AND_MATRIX_HEAD_THETA_EXACT_TO_PRIOR_INDEPENDENTLY_QUALIFIED_FMR',
            prior_result_sha256=sha(PREVIOUS/(opt+'-fmr-result.json')),material_word_count=len(expected),
            cold_file_sha256=r['cold_sha256'],kernel_revision=words[10],source_order=8)
        (RAW/(opt+'-prior-state-comparison.json')).write_text(json.dumps(comparison,indent=2)+'\n')
    assert results['O0']['direct_sha256']==results['O2']['direct_sha256']
    assert results['O0']['checkpoint_sha256']==results['O2']['checkpoint_sha256']
    previous=load(RECORD/'SCIENCE03_FMR_MATERIAL_QUALIFICATION.json')
    q=dict(status='EXPERIMENTAL_FMR_OWNED_MATERIAL_FILE_COLD_PROCESS_CONTINUATION_QUALIFIED',
        compiler_sha256=sha(COMPILER),source_order=8,context=previous['context'],
        format='Same-platformS5MM0001 envelope, schema1, fixed64-bit words with CRC-32/ISO-HDLC over the entire payload. Exact total size, dimensions and record count checked before state allocations. Read/check one bounded byte buffer, verify EOF, decode that same buffer. Maximum file34603008bytes; nested material payload33554432bytes and exact record bounds remain unchanged.',
        ownership='One committed water owner: FMR/kernel schemas, stable parameter registry identity, column/parameter/forcing handles, complete template identity, kernel lineage/revision/time/time-bound flag, matrix heads/theta/ponding/groundwater and all owned macro material words. Existing FMR export/restore remains the authority for kernel reconstruction. Immutable physical configuration is externally reconstructed and matched against state physics/source-rule IDs and accepted time.',
        scope='Exact base FMR physical state with selected material operator only. Unsupported snow, soil temperature, salt, Rutter, hysteresis, reactive-solute and micro-drought continuation stores are explicitly refused; other concrete physical subclasses and numerical continuation layouts are refused. This is not qualification of those compositions or of all macropore functionality.',
        actual_cold_process='Writer executes and commits a native full/two-half step, writes checkpoint, then executes its direct follow-up and exits. A new OS process initializes a fresh backend/worker and uninitialized owner, restores the checkpoint, runs its own native full/two-half follow-up, and writes the result. Entire final file including matrix, all macro/history fields, kernel provenance and CRC is byte-exact to direct continuation.',
        independent_relation='The final matrix head/theta and the ENTIRE encoded raw material payload are independently reconstructed from the preceding real128-qualified FMR report and declared unchanged metadata/legacy diagnostics, then compared exactly to the cold continuation. Those prior four half-step independent matrix/macro balances remain below'+previous['maximum_independent_cell_or_macro_residual_cm']+'cm. This is an explicit byte/source/input identity transfer of that evidence, not a new independent full-application proof.',
        controls='Nineteen actual corrupt files per optimization: payload/header/checksum bit flips, five truncations, trailing byte, bad magic/version, oversized dimensions/lengths, unbound time, signalling-NaN time, infinite pressure, invalid revision and inner physics/source-rule mismatches. Repaired CRCs separate structural/physical rejection from simple checksum rejection. Independent Python zlib confirms the actual CRC. Additional cases refuse wrong parameter/physics/rule/forcing/template identities, an initialized target, an existing output file and an unsupported physical store without changing its input file or publishing an owner.',
        corruption_controls_each_optimization=19,all_native_invocations_each_optimization=29,
        O0_O2_checkpoint_and_entire_continued_file_exact=True,checkpoint_bytes=results['O0']['checkpoint_bytes'],
        maximum_native_route_seconds=max(routes),maximum_new_single_source_compilation_seconds=max(fresh_build),
        build='Three new units compiled per optimization; complete prior FMR source/ABI/object/module/toolchain closure verified before reuse. No stale ABI, separate legacy runtime or larger numerical work budget. Native model invocations remain hard20seconds and each physical proposal retains20000actual work.',
        immutable_output='Writer validates the complete semantic payload before opening a file and uses exclusive new-file creation. Existing checkpoint bytes are preserved. I/O failure is reported; a failed write is never accepted as a valid checkpoint.',
        limitation='Experimental already-active unsaturated single pooled domain with fixed geometry, original layer1 soil, source8. Closed/reactivated material bit transport is separately qualified at component level, not live phase execution. Full future-history temporal metric, inactive/drying/SAT phase transitions, multiple domains/MB, evolving geometry/topology, canonical and original field/full-application admission remain open.',
        original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False,
        next='Define and qualify inactive/SAT/drying ownership and conservative phase transitions in this same native architecture; extend multiple-domain/geometry and full-history temporal/source-resolution contracts before original day65/66, full481/coldstart and independent full application. Keep original root UNKNOWN and whole RouteC until their actual gates pass.')
    output=RECORD/'SCIENCE03_COLD_MATERIAL_QUALIFICATION.json';output.write_text(json.dumps(q,indent=2)+'\n')
    priors=[load(RECORD/name) for name in ('SCIENCE03_FMR_MATERIAL_PRESERVATION.json','SCIENCE03_MATERIAL_CODEC_PRESERVATION.json')]
    archives={};external={};verified=set();files=[];blobs={}
    try:
        for prior in priors:
            assert sha(RECORD/prior['archive'])==prior['sha256']
            z=zipfile.ZipFile(RECORD/prior['archive']);archives[prior['archive']]=z
            for row in json.loads(z.read('MANIFEST.json'))['files']:
                external[row['sha256']]=(prior['archive'],row['member'])
        def add(label,path):
            data=Path(path).read_bytes();digest=hashlib.sha256(data).hexdigest()
            row=dict(path=label,sha256=digest,bytes=len(data))
            if digest in external:
                name,member=external[digest]
                if digest not in verified:
                    assert archives[name].read(member)==data;verified.add(digest)
                row.update(archive=name,member=member)
            else:
                member='blobs/'+digest;blobs[member]=data;row['member']=member
            files.append(row)
        for p in sorted(RAW.rglob('*')):
            if p.is_file():add('raw/'+p.relative_to(RAW).as_posix(),p)
        for label,path in artifacts.items():add(label,path)
        for p in sorted(sources):add('source/'+p.relative_to(REPO).as_posix(),p)
        for name in ('run_science03_cold_material.py',Path(__file__).name):add('source/'+name,HERE/name)
        add('records/'+output.name,output)
        archive=RECORD/'SCIENCE03_COLD_MATERIAL_EVIDENCE.zip'
        with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
            z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=priors,
                external_blob_contract='Rows with archive refer to exact accepted prior archive members; verify its recorded archive SHA256 before reading. Other rows are in this archive. All logical bytes were actually read and verified, not inferred reproducible.'),indent=2))
            for member,data in blobs.items():z.writestr(member,data)
        with zipfile.ZipFile(archive) as z:
            for row in files:
                source=archives[row['archive']] if 'archive' in row else z
                data=source.read(row['member']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    finally:
        for z in archives.values():z.close()
    preservation=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),
        new_blobs=len(blobs),external_verified_logical_files=sum('archive' in f for f in files),
        all_logical_members_read_and_hash_verified=True,required_prior_archives=[p['archive'] for p in priors])
    (RECORD/'SCIENCE03_COLD_MATERIAL_PRESERVATION.json').write_text(json.dumps(preservation,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['cold_material_qualification']=output.name
    status['science03']['cold_material_preservation']='SCIENCE03_COLD_MATERIAL_PRESERVATION.json'
    status['stage']='EXPERIMENTAL_NATIVE_MATERIAL_COLD_PROCESS_RESTART_QUALIFIED_PHASES_AND_COMPLETE_APPLICATIONS_OPEN'
    status['current_hypothesis']='The explicit owned-material FMR route now survives an actual integrity-checked file restart in a separate OS process with a fresh backend and uninitialized kernel owner. Entire continued payload and provenance are byte-exact to direct O0/O2 continuation and to the preceding independently qualified material state. Nineteen corruption cases and identity/unsupported-store/immutable-output guards pass per optimization. Phase execution, complete history/time/source/grid contracts, topology/MB/geometry, canonical reconciliation and all original field/application gates remain open; day66 UNKNOWN, whole RouteC.'
    status['next_action']=q['next'];status['interfaces_changed'].append('Explicit experimental same-platform FMR material restart file adapter, bounded exact whole-owner encoding, CRC and existing kernel restore, unsupported-store refusal; default runtime selection unchanged.')
    (RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','checkpoint_bytes','maximum_native_route_seconds')}));print(json.dumps(preservation))

if __name__=='__main__':run()
