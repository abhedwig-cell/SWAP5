"""Independent read of actual process/native ledgers in an original HTTP ZIP."""
from pathlib import Path
import argparse,hashlib,io,json,subprocess,sys,zipfile
from decimal import Decimal as D, localcontext
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'tests/nomacro_energy08'))
from app.soil_energy08.protocol import frames
from app.soil_energy09.ledger import advance,digest
from audit import audit


def read(archive,output,kind='original-http'):
    output.mkdir(exist_ok=False)
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        def checkpoint(name):
            with zipfile.ZipFile(io.BytesIO(z.read(name))) as native:
                assert sorted(native.namelist())==['checkpoint.json','macro.bin','result.end']
                manifest=json.loads(native.read('checkpoint.json'))
                files={n:native.read(n) for n in ('result.end','macro.bin')}
                assert manifest['files']=={n:hashlib.sha256(b).hexdigest() for n,b in files.items()}
                return manifest,files
        report=json.loads(z.read('process/RESULT.json'));assert report['status']=='REAL_GUARDED_ENERGY_PROCESS_AND_DURABLE_NATIVE_PASS'
        assert report['actual_source']=='8f0b7064f9246fb131e9e1deab92b120eb88175c'
        m1,n1=checkpoint('process/warm/accepted-column-1-day-1.zip')
        m2,n2=checkpoint('process/warm/accepted-column-1-day-2.zip')
        cold,ncold=checkpoint('process/cold/accepted-column-1-day-2.zip')
        assert n2==ncold and m2['receipt']['energy09']==cold['receipt']['energy09']
        state=None;pieces=[]
        for day,trial,manifest,physical in [(1,2,m1,n1),(2,3,m2,n2)]:
            name=f'process/warm/trial-{trial}/original/energy08-trace.txt';path=output/f'day-{day}-trace.txt';body=z.read(name);path.write_bytes(body);pieces.append(body)
            for frame in frames(path):state=advance(state,*frame)
            record=manifest['receipt']['energy09'];assert record['ledger']==state
            assert record['native_files']==manifest['files'] and record['binding_sha256']==digest(manifest['binding'])
            for name,pin in record['runtime'].items():
                source=subprocess.check_output(['git','cat-file','blob',report['actual_source']+':app/soil_energy09/'+name],cwd=ROOT)
                assert pin in [hashlib.sha256(source).hexdigest(),hashlib.sha256(source.replace(b'\n',b'\r\n')).hexdigest()]
            _,raw=checkpoint(f'process/warm/trial-{trial}/accepted-column-1-day-{day}.zip');assert raw==physical
        _,discarded=checkpoint('process/warm/trial-1/accepted-column-1-day-1.zip');assert discarded==n1
        joined=output/'complete-trace.txt';joined.write_bytes(b''.join(p.rstrip(b'\r\n')+b'\n' for p in pieces));independent=audit(joined)
        with localcontext() as ctx:
            ctx.prec=100;b=state['body'];actual=D(b['final_stock'])-D(b['initial_stock'])-D(b['external_energy'])
            assert abs(actual-D(independent['final_cumulative_J_cm2']))<D('1e-80')
        assert state==report['final_ledger']
        cold_trace=output/'cold-trace.txt';cold_trace.write_bytes(z.read('process/cold/trial-1/original/energy08-trace.txt'));restored=m1['receipt']['energy09']['ledger']
        for frame in frames(cold_trace):restored=advance(restored,*frame)
        assert restored==state
        artifact_replay=json.loads(z.read('replay/RESULT.json'));assert artifact_replay['status']=='FOUR_ORIGINAL_HOST_TRACE_CUMULATIVE_GUARD_PASS' and len(artifact_replay['contexts'])==4
        result=dict(status='ORIGINAL_HTTP_NATIVE_AND_INDEPENDENT_CUMULATIVE_ACCEPTANCE_PASS' if kind=='original-http' else 'LOCAL_RAW_NATIVE_AND_INDEPENDENT_CUMULATIVE_ACCEPTANCE_PASS',archive_source_kind=kind,artifact_sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),actual_source=report['actual_source'],independent_two_day_energy=independent,exact_cold_and_discard_native=True,original_report_counter_erratum={'reported_short_worker_attempts':report['new_short_worker_attempts'],'actual_short_worker_attempts':4,'evidence':'warm/trial-1,2,3 and cold/trial-1; old checkpoint constructor and mutation refusals start no workers'},model_executions=0,compiler_executions=0,whole_scientific_equivalence='NOT_QUALIFIED')
        (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status']);return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('archive',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args();read(a.archive,a.output)
