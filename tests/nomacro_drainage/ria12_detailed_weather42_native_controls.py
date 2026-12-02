"""Genuine compiled active-RIA startup controls and independent original reader."""
from pathlib import Path
import argparse,hashlib,json,struct,subprocess,sys,zipfile
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_scheduled_subsurface')]
from explicit_bottom9_runtime import m
from ria12_detailed_weather42_layout import layout,summary,original_reader
SHA=lambda b:hashlib.sha256(b).hexdigest()


def controls(profile,reference,oracle,out):
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()
    q=json.loads((profile/'RESULT.json').read_bytes());assert q['status']=='ACTUAL_DETAILED_WEATHER_RIA12_PHYSICAL_NATIVE_COLD_PASS_NOT_ADMITTED'
    item=q['selected'];assert item['active_constitutive']
    project=m.e.load(q['input_root'],original_output=True,time_step_policy=q['time_step_policy'])
    build=Path(q['build_root']);meta,inputs=m.validate_bundle(build,reference,project)
    source=profile/'trajectory/accepted-column-1-day-15.zip';source_digest=SHA(source.read_bytes())
    with zipfile.ZipFile(source) as z:raw=z.read('macro.bin')
    value=layout(raw,item,project.nodes);out.mkdir()
    oracle_record=json.loads((oracle/'RESULT.json').read_bytes());executable=Path(oracle_record['executable'])
    assert SHA(executable.read_bytes())==oracle_record['executable_sha256']
    assert oracle_record['actual_driver_raw_sha256']==SHA((R/'tests/nomacro_drainage/ria12_active_input_reference.f90').read_bytes())
    # Each observation owns a fresh reader scratch directory. The executable
    # and its original build identity remain reusable across native versions.
    worker=executable.parent/'input-references'/SHA(str(out.resolve()).encode())/q['case'];worker.mkdir(parents=True)
    actual_input=(Path(q['input_root'])/'swap.swp').read_bytes();(worker/'actual_input.swp').write_bytes(actual_input)
    reader_out=out/'original-reader';reader_out.mkdir();(reader_out/'actual_input.swp').write_bytes(actual_input)
    command=[str(executable),str(worker/'actual_input.swp'),str(reader_out/'original-parameters-and-fixed-cache.bin')]
    child=subprocess.run(command,cwd=worker,capture_output=True,timeout=20)
    for extension,data in [('stdout',child.stdout),('stderr',child.stderr)]:(reader_out/('original-reader.'+extension)).write_bytes(data)
    child.check_returncode();assert not child.stderr and b'ACTUAL_ORIGINAL_ACTIVE_RIA_READER_REFERENCE' in child.stdout
    independent=(reader_out/'original-parameters-and-fixed-cache.bin').read_bytes()
    parameters,fixed=original_reader(independent,item)
    assert parameters==value['parameter_bits'] and fixed==value['fixed_cache']
    attacks=[('foreign-magic',b'S5BAD999'+raw[8:]),('truncated',raw[:-1]),('trailing',raw+b'x')]
    for index in range(16):
        mutant=bytearray(raw)
        for offset in [value['header_offset'],value['header_offset']+value['header_bytes']]:
            old=struct.unpack_from('<i',raw,offset+index*4)[0];struct.pack_into('<i',mutant,offset+index*4,old+1)
        attacks.append(('paired-domain-'+str(index),bytes(mutant)))
    footer=value['weather_footer_offset']
    for index in range(8):
        mutant=bytearray(raw)
        for offset in [footer,footer+32]:
            old=struct.unpack_from('<i',raw,offset+index*4)[0];struct.pack_into('<i',mutant,offset+index*4,old+1)
        attacks.append(('weather-paired-domain-'+str(index),bytes(mutant)))
    for label,offset,number in [('clock',footer+64,value['weather_clock']+1),('wet-nan',footer+72,float('nan')),('dry-negative',footer+80,-1.0),('wet-witness',footer+88,0.5),('dry-witness',footer+96,0.5)]:
        mutant=bytearray(raw);struct.pack_into('<d',mutant,offset,number);attacks.append(('weather-'+label,bytes(mutant)))
    def word_attacks(prefix,offset,paired_offset):
        for label,paired,payload in [('paired-bit',True,bytes([raw[offset]^1])+raw[offset+1:offset+16]),('paired-nan',True,(0x7fff<<112|1).to_bytes(16,'little')),('witness',False,bytes([raw[offset]^1])+raw[offset+1:offset+16])]:
            mutant=bytearray(raw)
            for pos in [offset,paired_offset] if paired else [offset]:mutant[pos:pos+16]=payload
            attacks.append((prefix+'-'+label,bytes(mutant)))
    word_attacks('immutable-parameter',value['parameter_offset'],value['parameter_offset']+value['parameter_bytes'])
    word_attacks('immutable-input-temperature',value['parameter_offset']+value['parameter_bytes']-16,value['parameter_offset']+2*value['parameter_bytes']-16)
    if value['fixed_cache_bytes']:
        word_attacks('immutable-fixed-cache',value['fixed_cache_offset'],value['fixed_cache_offset']+value['fixed_cache_bytes'])
    for label,paired,new in [('cache-definedness-pair',True,2),('cache-definedness-witness',False,1-value['cache_present'])]:
        mutant=bytearray(raw)
        for offset in [value['cache_present_offset'],value['cache_present_offset']+4] if paired else [value['cache_present_offset']]:struct.pack_into('<i',mutant,offset,new)
        attacks.append((label,bytes(mutant)))
    if value['dynamic_cache_bytes']:
        first=value['dynamic_cache_offset'];second=first+value['dynamic_cache_bytes']
        for label,pair,payload,word in [('paired-cache-nan',True,(0x7fff<<112|1).to_bytes(16,'little'),0),('cache-witness',False,bytes([raw[first]^1])+raw[first+1:first+16],0),('paired-negative-cache-temperature',True,(int.from_bytes(raw[first+16:first+32],'little')^(1<<127)).to_bytes(16,'little'),1)]:
            mutant=bytearray(raw)
            for offset in [first,second] if pair else [first]:mutant[offset+16*word:offset+16*(word+1)]=payload
            attacks.append((label,bytes(mutant)))
    result=dict(status='RUNNING_ACTUAL_ACTIVE_RIA_NATIVE_STARTUP_CONTROLS',actual_source=head,actual_controller_raw_sha256=SHA(Path(__file__).read_bytes()),actual_profile_source=q['actual_source'],actual_binary_producer_source=q['actual_binary_producer_source'],actual_BUILD_sha256=SHA((build/'BUILD.json').read_bytes()),original_checkpoint_sha256=source_digest,original_reader_executable_sha256=SHA(executable.read_bytes()),original_reader_dump_sha256=SHA(independent),original_reader_parameters_and_fixed_cache_exact=True,active_native_layout=summary(value),model_days=0,compiler_executions=0,canonical_admission=False,refusals=[])
    def save():(out/'RESULT.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
    save()
    for label,mutant in [('genuine-own-positive',None),*attacks]:
        target=out/label;target.mkdir();origin=target/'origin';receipt=m.h.verify_checkpoint(source,15,meta['binding'],origin)
        if mutant is not None:(origin/'macro.bin').write_bytes(mutant)
        worker=target/'original';m.h.prepare_column(inputs,worker,m.h.ColumnStart('original',15,origin,receipt),True,True,project)
        child=subprocess.run([str(m.h.executable(build,'day_donor')),'./swap.swp'],cwd=worker,input=b'0 0\n',capture_output=True,timeout=20)
        (target/'donor.stdout').write_bytes(child.stdout);(target/'donor.stderr').write_bytes(child.stderr)
        assert b'HYBRID_DAY_RETURN' not in child.stdout
        if mutant is None:
            assert child.returncode in (0,100) and not child.stderr and b'HYBRID_READY' in child.stdout
            result['genuine_own_positive_ready']=True
        else:
            assert child.returncode not in (0,100) and b'ERROR STOP' in child.stderr and b'HYBRID_READY' not in child.stdout,(label,child.returncode)
            result['refusals'].append(dict(attack=label,mutant_sha256=SHA(mutant),returncode=child.returncode,stderr_sha256=SHA(child.stderr)))
        save()
    assert len(result['refusals'])==len(attacks) and SHA(source.read_bytes())==source_digest
    result['status']='ACTUAL_ACTIVE_RIA_NATIVE_OWN_POSITIVE_ORIGINAL_READER_AND_REFUSALS_PASS_ZERO_MODEL_DAYS';save();return result


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ['profile','reference-work','oracle','output']:p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args();print(controls(a.profile,a.reference_work,a.oracle,a.output)['status'],flush=True)
