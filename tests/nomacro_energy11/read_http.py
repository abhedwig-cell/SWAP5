"""Re-read bottom-temperature original HTTP, exact sources/material/native and laws."""
from pathlib import Path
import argparse,hashlib,io,json,re,subprocess,sys,zipfile
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(Path(__file__).parent))
from application import bottom_audit,prior
boundary_audit=prior.boundary_audit
from app.soil_energy08.protocol import frames
from app.soil_energy09.ledger import advance,digest
from audit import audit
H=lambda b:hashlib.sha256(b).hexdigest()
_SOURCES={}


def source_blobs(science,paths):
    # Immutable Git objects only. Never cache a branch name or working file.
    assert re.fullmatch(r'[0-9a-f]{40}',science)
    missing=sorted({p for p in paths if (science,p) not in _SOURCES})
    if missing:
        assert all('\n' not in p and '\r' not in p for p in missing)
        raw=subprocess.check_output(['git','cat-file','--batch'],input=''.join(science+':'+p+'\n' for p in missing).encode(),cwd=ROOT)
        stream=io.BytesIO(raw)
        for path in missing:
            header=stream.readline().split();assert len(header)==3 and header[1]==b'blob'
            size=int(header[2]);body=stream.read(size);assert len(body)==size and stream.read(1)==b'\n'
            _SOURCES[science,path]=body
        assert not stream.read()
    return {p:_SOURCES[science,p] for p in paths}


def read(archive,output,science,sha256):
    raw=archive.read_bytes();assert H(raw)==sha256;output.mkdir(exist_ok=False)
    def blob(path):return source_blobs(science,[path])[path]
    def source_hash(path,pin):
        b=blob(path);lf=b.replace(b'\r\n',b'\n');assert pin in (H(b),H(lf),H(lf.replace(b'\n',b'\r\n'))),('Actual compile/runtime source differs',path)
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None
        def obj(name):return json.loads(z.read('qualification/'+name))
        report=obj('RESULT.json');assert report['status']=='BOTTOM_TEMPERATURE_REAL_MATERIAL_AND_FULL_ENERGY_PORTABLE_PASS' and report['actual_source']==science
        assert report['optimization'] in ('O0','O2') and report['application']['status']=='REAL_BOTTOM_TEMPERATURE_NODAL_FULL_ENERGY_NATIVE_AND_CUMULATIVE_PASS'
        events={e['name']:e['result'] for e in report['application']['events']}
        assert events['changed_active_TBOT_input_refused_before_worker']['model_executions']==0
        material=obj('material/RESULT.json');assert material['status']=='REAL_MATERIAL_INTERFACE_INDEPENDENT_ORACLE_AND_ATOMIC_REFUSAL_PASS' and material['actual_source']==science and material['production_modules']==5
        assert 'ATOMIC_REFUSALS=10' in z.read('qualification/material/material.stdout').decode()
        a=json.loads(z.read('SOURCE_A.json'));assert a['status']=='EXACT_MATERIAL_QUERY_BOTTOM_CONTACT_INVERSES_AND_OLD_PHYSICS_STATE_PRESERVATION_PASS' and a['actual_source']==science
        build=obj('energy/BUILD.json');assert build['actual_source']==science and not build['legacy_B1_sources_changed'] and not build['existing_legacy_objects_recompiled']
        source_blobs(science,set(build['sources'])|set(build['runtime_sources'])|
                     {'reference/swap-4.3.1/projects/1.hupselbrook/'+n for n in obj('control/INPUT_ROLES.json')['original_inputs']}|
                     {'app/soil_energy09/ledger.py','app/soil_energy09/transactions.py'})
        for path,pin in {**build['sources'],**build['runtime_sources']}.items():source_hash(path,pin)
        roles=obj('control/INPUT_ROLES.json');inputs=build['parent_BUILD']['binding']['inputs'];assert len(inputs)==10 and 'energy10.tgs' in inputs
        for name,pin in inputs.items():assert H(z.read('qualification/control/case/'+name))==pin==roles['controlled_inputs'][name]
        for name,pin in roles['original_inputs'].items():
            b=blob('reference/swap-4.3.1/projects/1.hupselbrook/'+name);lf=b.replace(b'\r\n',b'\n');assert pin in (H(b),H(lf),H(lf.replace(b'\n',b'\r\n')))
            if name!='swap.swp':assert H(z.read('qualification/control/case/'+name))==pin
        original=blob('reference/swap-4.3.1/projects/1.hupselbrook/swap.swp').replace(b'\r\n',b'\n').decode('cp1252')
        expected,n=re.subn(r'(?mi)^([ \t]*SWTOPBHEA[ \t]*=[ \t]*)1(?=[ \t!\r\n])',r'\g<1>3',original);assert n==1
        expected+="\n* Explicit Energy10 controlled surface-flux input; not field measurements.\nTGSOILFILE = 'energy10'\n"
        expected,n=re.subn(r'(?mi)^([ \t]*SWBOTBHEA[ \t]*=[ \t]*)1(?=[ \t!\r\n])',r'\g<1>2',expected);assert n==1
        rows='2001-12-31 16.0\n2002-01-02 16.0\n2002-01-03 4.0\n2002-01-04 22.0\n2005-01-01 22.0\n'
        expected,n=re.subn(r'(?ms)^([ \t]*DATET[ \t]+TBOT[^\n]*\n).*?(?=^[ \t]*\* End of table)',lambda m:m[1]+rows,expected);assert n==1
        assert z.read('qualification/control/case/swap.swp').replace(b'\r\n',b'\n').decode('cp1252')==expected
        for opt_name,pin in [('energy08-donor',build['donor_sha256']),('day_kernel',build['kernel_sha256'])]:
            name='qualification/energy/'+opt_name
            if name not in z.namelist():name+='.exe'
            assert H(z.read(name))==pin
        traces={}
        for mode in ('full','cold'):
            folder=output/mode;folder.mkdir()
            for name in ('energy08-trace.txt','energy10-boundary.txt','energy11-bottom.txt'):(folder/name).write_bytes(z.read('qualification/application/'+mode+'/original/'+name))
            traces[mode]=dict(energy=audit(folder/'energy08-trace.txt'),boundary=boundary_audit(folder/'energy08-trace.txt',folder/'energy10-boundary.txt',roles),bottom=bottom_audit(folder/'energy08-trace.txt',folder/'energy11-bottom.txt',roles))
        def native(name):
            with zipfile.ZipFile(io.BytesIO(z.read('qualification/application/'+name))) as q:
                assert q.testzip() is None and sorted(q.namelist())==['checkpoint.json','macro.bin','result.end']
                manifest=json.loads(q.read('checkpoint.json'));files={n:q.read(n) for n in ('result.end','macro.bin')}
                assert manifest['files']=={n:H(b) for n,b in files.items()};return manifest,files
        _,warm=native('full/accepted-column-1-day-3.zip');_,cold=native('cold/accepted-column-1-day-3.zip');assert warm==cold
        all_frames=list(frames(output/'full/energy08-trace.txt'));cut=all_frames[0][0]+1
        assert [f for f in all_frames if f[0]>=cut-1e-8]==list(frames(output/'cold/energy08-trace.txt'))
        assert [line for line in (output/'full/energy10-boundary.txt').read_text().splitlines() if float(line.split()[1])>=cut-1e-8]==(output/'cold/energy10-boundary.txt').read_text().splitlines()
        bottom_lines=(output/'full/energy11-bottom.txt').read_text().splitlines();bottom_expected=[]
        for i in range(0,len(bottom_lines),2):
            if float(bottom_lines[i].split()[1])>=cut-1e-8:bottom_expected.extend(bottom_lines[i:i+2])
        assert bottom_expected==(output/'cold/energy11-bottom.txt').read_text().splitlines()
        oracle_path=material['independent_oracle_source'];oracle=blob(oracle_path);assert H(oracle)==material['independent_oracle_sha256']
        oracle_text=oracle.decode();body=oracle_text[oracle_text.index('  subroutine independent_devries('):oracle_text.index('  subroutine dense_solve(')]
        params=oracle_text[oracle_text.index('  integer, parameter :: n ='):oracle_text.index('  type(soil_temperature_parameters_t)')]
        for name,expected_source in [('qualified_material_oracle.inc',body),('qualified_material_parameters.inc',params)]:
            assert z.read('qualification/material/'+name).replace(b'\r\n',b'\n').decode()==expected_source.replace('\r\n','\n')
        assert len(material['source_sha256'])==5
        for path,pin in material['source_sha256'].items():source_hash(path,pin)
        state=None;public_ledger=None
        for day,trial in [(1,2),(2,3)]:
            folder=output/('public-'+str(day));folder.mkdir();path=folder/'energy08-trace.txt';path.write_bytes(z.read(f'qualification/application/transaction/trial-{trial}/original/energy08-trace.txt'))
            for f in frames(path):state=advance(state,*f)
            manifest,physical=native(f'transaction/accepted-column-1-day-{day}.zip');_,ordinary=native(f'full/accepted-column-1-day-{day}.zip');assert physical==ordinary
            record=manifest['receipt']['energy09'];assert record['ledger']==state and record['native_files']==manifest['files'] and record['binding_sha256']==digest(manifest['binding'])
            for name,pin in record['runtime'].items():source_hash('app/soil_energy09/'+name,pin)
            public_ledger=record
        _,discard=native('transaction/trial-1/accepted-column-1-day-1.zip');_,retry=native('transaction/trial-2/accepted-column-1-day-1.zip');assert discard==retry
        restored,physical=native('transaction-cold/accepted-column-1-day-2.zip');_,warm=native('transaction/accepted-column-1-day-2.zip')
        assert physical==warm and restored['receipt']['energy09']==public_ledger
        result=dict(status='ORIGINAL_HTTP_BOTTOM_TEMPERATURE_MATERIAL_NATIVE_AND_INDEPENDENT_FULL_ENERGY_PASS',artifact_sha256=sha256,actual_source=science,optimization=report['optimization'],compiler_sha256=build['compiler_sha256'],all_ten_inputs_exact=True,all_unmodified_original_carrier_bytes_bound=True,controlled_boundary_not_measured_field_data=True,independent_traces=traces,whole_native_every_frame_boundary_cache_and_public_ledger_cold_exact=True,discard_direct_retry_exact=True,model_executions=0,compiler_executions=0,whole_historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_tillage_bottom9_model_and_negative_selections=0)
        result['actual_reader_source']=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip()
        (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status']);return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('archive',type=Path);p.add_argument('--output',type=Path,required=True);p.add_argument('--source',required=True);p.add_argument('--sha256',required=True);a=p.parse_args();read(a.archive,a.output,a.source,a.sha256)
