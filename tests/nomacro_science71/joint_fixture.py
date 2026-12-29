"""Decode retained initial fixtures; not a new joint scientific result."""
import io,json,struct,zipfile
from tests.nomacro_science71.build_surface_energy import DATA,ARCHIVE,SHA,H,git

def decode(output):
    # Initial fixtures only: the new joint owner recomputes water for its changed transaction.
    raw=git('show',DATA+':'+ARCHIVE);assert H(raw)==SHA
    z=zipfile.ZipFile(io.BytesIO(raw));mf=json.loads(z.read('MANIFEST.json'))
    assert mf['result']['local_native_surface_water_observer_O0_O2_qualified']
    inputs=[];locators=[];proof=[]
    for n in [2,4]:
        name=f'science71-native-water-observer-O0-v3/compiled/model_N{n}.stdout'
        row=mf['files'][name];body=z.read(row['member']);assert H(body)==row['sha256'] and len(body)==row['bytes']
        # Both optimizations really emitted identical complete original bytes.
        other=mf['files'][f'science71-native-water-observer-O2-v1/compiled/model_N{n}.stdout']
        b2=z.read(other['member']);assert b2==body and H(b2)==other['sha256']
        locators.append(dict(logical_member=name,**row));(output/f'original_water_N{n}.stdout').write_bytes(body)
        cases=body.decode().split('CASE ')[1:];assert len(cases)==6
        for case in range(1,7):
            lines=cases[case-1].splitlines();assert lines[0].split()==[str(n),str(case)]
            def values(label):
                words=next(x for x in lines if x.startswith(label+' ')).split()[1:]
                return [struct.unpack('>d',bytes.fromhex(v))[0] for v in words]
            forcing=values('FORCING');mass=values('SURFACE_MASS');assert len(mass)==7
            raw_surface=values('NATIVE_SURFACE')
            pool=next(x for x in lines if x.startswith('SURFACE_RESIDUAL ')).split()[1]
            inputs.append(f'{n} {case}')
            inputs.append(' '.join(map(str,[forcing[0],*mass,*raw_surface])))
            inputs.append(pool)
            rest=[*values('DZ'),*values('THETA0'),*values('THETA1'),*values('FACE'),*values('SOURCE'),*values('SINK'),*values('HYDRAULIC')]
            inputs.append(' '.join(map(str,rest)))
            proof.append(dict(nodes=n,case=case,dt_day=forcing[0],surface_mass=mass,retained_member=name))
    data=('\n'.join(inputs)+'\n').encode();(output/'ACTUAL_WATER_INPUT.txt').write_bytes(data)
    custody=dict(data=DATA,path=ARCHIVE,sha256=SHA,blob=git('rev-parse',DATA+':'+ARCHIVE).decode().strip(),members=locators,rows=proof,input_sha256=H(data),new_water_model_executions=0)
    (output/'WATER_INPUT_CUSTODY.json').write_text(json.dumps(custody,indent=2)+'\n')
    return data,custody
