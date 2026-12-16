"""Exercise the actual compiled implicit-table input reader with zero-day attacks."""
import argparse,hashlib,json,struct,subprocess,zipfile
from pathlib import Path
from implicit_tabular_runtime import R,m,POLICY


def controls(profile,reference,out):
    git=lambda *a:subprocess.check_output(['git',*a],cwd=R)
    head=git('rev-parse','HEAD').decode().strip()
    assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
    q=json.loads((profile/'RESULT.json').read_text())
    assert q['status']=='ACTUAL_ORIGINAL_IMPLICIT_TABULAR_PHYSICAL_NATIVE_COLD_PASS_NOT_CANONICALLY_ADMITTED'
    project=m.e.load(q['input_root'],soil_table_policy=POLICY,original_output=True)
    build=Path(q['build_root']);meta,case=m.validate_bundle(build,reference,project)
    assert project.solute and not project.macro
    source=profile/'trajectory/accepted-column-1-day-4.zip';digest=m.sha(source)
    with zipfile.ZipFile(source) as z:raw=z.read('macro.bin')
    assert raw[:8]==b'S5TIC001'
    header=struct.pack('<10i',1,project.nodes,0,1,0,1,1,1,2,6)
    assert raw.count(header*2)==1
    pos=raw.index(header*2);cp=pos+80
    n,mirror_n=struct.unpack_from('<2i',raw,cp);assert n==mirror_n and 1<=n<=1000
    values=cp+8;mirror=values+24*n
    assert raw[values:mirror]==raw[mirror:mirror+24*n]
    attacks=[('foreign-magic',b'S5BAD999'+raw[8:]),('truncated',raw[:-1]),('trailing',raw+b'x')]
    for index in range(10):
        bad=bytearray(raw)
        for start in [pos,pos+40]:struct.pack_into('<i',bad,start+4*index,struct.unpack_from('<i',raw,start+4*index)[0]+1)
        attacks.append(('paired-domain-'+str(index),bytes(bad)))
    bad=bytearray(raw);struct.pack_into('<i',bad,pos,2);attacks.append(('domain-witness',bytes(bad)))
    bad=bytearray(raw);struct.pack_into('<2i',bad,cp,n+1,n+1);attacks.append(('paired-count',bytes(bad)))
    for label,value,paired in [('paired-table-value',123.,True),('paired-table-nonfinite',float('nan'),True),('table-witness',123.,False)]:
        bad=bytearray(raw)
        for start in ([values,mirror] if paired else [values]):struct.pack_into('<d',bad,start,value)
        attacks.append((label,bytes(bad)))
    zeros=[i for i in range(3*n) if struct.unpack_from('<Q',raw,values+8*i)[0] in (0,1<<63)]
    assert zeros,'Expected original table endpoint with exact zero'
    bad=bytearray(raw)
    for start in [values,mirror]:
        loc=start+8*zeros[0];struct.pack_into('<Q',bad,loc,struct.unpack_from('<Q',bad,loc)[0]^(1<<63))
    attacks.append(('paired-table-signed-zero',bytes(bad)))
    out.mkdir()
    result=dict(status='RUNNING_ACTUAL_IMPLICIT_TABULAR_NATIVE_CONTROLS',actual_source=head,
                actual_profile_source=q['actual_source'],actual_binary_producer_source=q.get('actual_binary_producer_source',q['actual_source']),actual_BUILD_sha256=m.sha(build/'BUILD.json'),
                original_checkpoint_sha256=digest,native_codec='S5TIC001',compiler_executions=0,
                completed_model_days=0,canonical_admission=False,refusals=[])
    save=lambda:(out/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    save()
    try:
        for label,bad in [('genuine-own-positive',None),*attacks]:
            target=out/label;target.mkdir();origin=target/'origin'
            receipt=m.h.verify_checkpoint(source,4,meta['binding'],origin)
            if bad is not None:(origin/'macro.bin').write_bytes(bad)
            worker=target/'original'
            m.h.prepare_column(case,worker,m.h.ColumnStart('original',4,origin,receipt),True,True,project)
            child=subprocess.run([str(m.h.executable(build,'day_donor')),'./swap.swp'],cwd=worker,
                                 input=b'0 0\n',capture_output=True,timeout=20)
            (target/'donor.stdout').write_bytes(child.stdout);(target/'donor.stderr').write_bytes(child.stderr)
            assert b'HYBRID_DAY_RETURN' not in child.stdout
            if bad is None:
                assert child.returncode in (0,100) and not child.stderr and b'HYBRID_READY' in child.stdout
                result['genuine_own_positive_ready']=True
            else:
                assert child.returncode not in (0,100) and b'ERROR STOP' in child.stderr and b'HYBRID_READY' not in child.stdout,(label,child.returncode)
                result['refusals'].append(dict(attack=label,mutant_sha256=hashlib.sha256(bad).hexdigest(),
                    returncode=child.returncode,diagnostic=child.stderr.decode('utf8',errors='replace')))
            save()
        assert len(result['refusals'])==len(attacks) and m.sha(source)==digest
        assert git('rev-parse','HEAD').decode().strip()==head
        assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
        result['status']='ACTUAL_IMPLICIT_TABULAR_NATIVE_OWN_POSITIVE_AND_REFUSALS_PASS_ZERO_MODEL_DAYS'
    except Exception as error:
        result.update(status='FAILED_ACTUAL_IMPLICIT_TABULAR_NATIVE_CONTROLS',error=repr(error));raise
    finally:save()
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ['profile','reference-work','output']:p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args();q=controls(a.profile,a.reference_work,a.output)
    print(q['status'],len(q['refusals']),flush=True)
