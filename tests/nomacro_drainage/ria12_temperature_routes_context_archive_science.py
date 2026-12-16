"""Read genuine active RIA archive locations; execute no compiler or model."""
import hashlib,io,json,zipfile
from decimal import Decimal
from explicit_bottom9_archive_science import ReadView
from ria12_active_science import observe
from ria12_active_native_layout import layout,original_reader
from implicit_ria12_archive_science import transactions
from implicit_ria12_noheat_transaction_science import observe as endpoints
from ria12_temperature_routes_inputs import transform
from ria12_active_state import text_domain
SHA=lambda b:hashlib.sha256(b).hexdigest()


def input_identity(store,prefix,item,original):
    actual={}
    for name,value in item['files'].items():
        before=original.get(value['original_member']);raw=store.get(prefix+'/'+name)
        assert SHA(before)==value['original_sha256'] and SHA(raw)==value['actual_sha256']
        if name=='swap.swp':
            values=[('SWKIMPL',str(item['implicit'])),('SWKMEAN',str(item['mean'])),('HeatOn','.TRUE.' if item['HeatOn'] else '.FALSE.'),('VaporCond','.TRUE.' if item['VaporCond'] else '.FALSE.')]
            if item['family']=='analytical':values.append(('SWCALT','1'))
            expected,edits=transform(before,values)
            assert edits==item['literal_selector_edits'] and raw==expected
        else:assert raw==before
        actual[name]=SHA(raw)
    return actual


def native(store,prefix,profile,build,item,nodes,checkpoint_day=15):
    q=json.loads(store.get(prefix+'/RESULT.json'));build_digest=SHA(store.get(build+'/BUILD.json'))
    assert q['status']=='ACTUAL_ACTIVE_RIA_NATIVE_OWN_POSITIVE_ORIGINAL_READER_AND_REFUSALS_PASS_ZERO_MODEL_DAYS'
    assert q['model_days']==q['compiler_executions']==0 and q['actual_BUILD_sha256']==build_digest
    assert q['actual_checkpoint_day']==checkpoint_day
    primary=store.get(profile+f'/trajectory/accepted-column-1-day-{checkpoint_day}.zip')
    assert SHA(primary)==q['original_checkpoint_sha256']
    with zipfile.ZipFile(io.BytesIO(primary)) as z:raw=z.read('macro.bin')
    value=layout(raw,item,nodes)
    dump=store.get(prefix+'/original-reader/original-parameters-and-fixed-cache.bin')
    assert SHA(dump)==q['original_reader_dump_sha256']
    parameters,fixed=original_reader(dump,item)
    assert parameters==value['parameter_bits'] and fixed==value['fixed_cache']
    assert q['original_reader_parameters_and_fixed_cache_exact'] and q['genuine_own_positive_ready']
    assert store.get(prefix+'/genuine-own-positive/origin/macro.bin')==raw
    stdout=store.get(prefix+'/genuine-own-positive/donor.stdout');stderr=store.get(prefix+'/genuine-own-positive/donor.stderr')
    assert b'HYBRID_READY' in stdout and b'HYBRID_DAY_RETURN' not in stdout and not stderr
    attacks=[v['attack'] for v in q['refusals']]
    expected={'foreign-magic','truncated','trailing',*(f'paired-domain-{i}' for i in range(16)),'immutable-parameter-paired-bit','immutable-parameter-paired-nan','immutable-parameter-witness','immutable-input-temperature-paired-bit','immutable-input-temperature-paired-nan','immutable-input-temperature-witness','cache-definedness-pair','cache-definedness-witness'}
    if item['VaporCond'] and not item['HeatOn']:expected|={'immutable-fixed-cache-paired-bit','immutable-fixed-cache-paired-nan','immutable-fixed-cache-witness'}
    if value['dynamic_cache_bytes']:expected|={'paired-cache-nan','cache-witness','paired-negative-cache-temperature'}
    assert len(attacks)==len(set(attacks)) and set(attacks)==expected
    for record in q['refusals']:
        root=prefix+'/'+record['attack'];mutant=store.get(root+'/origin/macro.bin')
        assert SHA(mutant)==record['mutant_sha256'] and mutant!=raw
        stdout=store.get(root+'/donor.stdout');stderr=store.get(root+'/donor.stderr')
        assert record['returncode'] not in (0,100) and SHA(stderr)==record['stderr_sha256']
        assert b'ERROR STOP' in stderr and b'HYBRID_READY' not in stdout and b'HYBRID_DAY_RETURN' not in stdout
    return dict(own_positive_ready=True,compiled_native_refusals=len(attacks),original_reader_parameters_and_fixed_cache_exact=True,original_reader_dump_sha256=SHA(dump),actual_binary_producer=q['actual_binary_producer_source'],model_days=0)


def context(store,profile,compiled,inputs,native_prefix,transaction_prefix,item,original):
    inventory=input_identity(store,inputs,item,original)
    raw=store.get(profile+'/RESULT.json');q=json.loads(raw)
    domain=text_domain(store.get(inputs+'/swap.swp').decode('cp1252'),True)
    assert q['selected']==domain and domain['native_semantic_version']==2
    assert q['input_inventory'] and dict(q['input_inventory'])==inventory and q['case']==item['case']
    assert q['time_step_policy']==item['declared_time_policy']
    rows,science=observe(ReadView(store,profile),ReadView(store,compiled),ReadView(store,inputs))
    assert science['actual_raw_profile_sha256']==SHA(raw)
    build=json.loads(store.get(compiled+'/BUILD.json'))
    assert build['identity']['time_step_policy']==item['declared_time_policy']
    if item['declared_time_policy']=='original-adaptive-event-closure-v1':
        assert item['implicit']==1 and item['original_case']=='cde-snow1'
        assert build['identity']['time_event_closure']['audit_id']=='TIME-EVENT-CLOSURE-01'
        time=store.get(compiled+'/timecontrol.f90').replace(b'\r\n',b'\n')
        head=store.get(compiled+'/headcalc.f90').replace(b'\r\n',b'\n')
        assert time.count(b'      if (dt+dtCrit > dtevent) then')==1
        assert head.count(b'if(abs(terminal_water_residual())>1d-10)flnonconv=.true.')==1
    for role,digest in build['executable_sha256'].items():
        # Windows and Linux spell executable suffixes differently; retain the
        # actual archived filename and require exactly one matching form.
        candidates=[compiled+'/day_'+role,compiled+'/day_'+role+'.exe']
        present=[name for name in candidates if name in store.names];assert len(present)==1
        assert SHA(store.get(present[0]))==digest
    with zipfile.ZipFile(io.BytesIO(store.get(profile+'/trajectory/accepted-column-1-day-15.zip'))) as z:macro=z.read('macro.bin')
    # The independent immutable layout includes both complete header copies.
    # Obtain the actual node count from the original grid, not a mutable report.
    import re
    text=store.get(inputs+'/swap.swp').decode('cp1252')
    tables=re.findall(r'(?mi)^\s*ISUBLAY\s+ISOILLAY\s+HSUBLAY\s+NCOMP\s*\n(.*?)^\* End of table',text,re.S);assert len(tables)==1
    nodes=sum(int(line.split('!')[0].split()[3]) for line in tables[0].splitlines() if line.split('!')[0].strip())
    layout(macro,domain,nodes)
    assert store.get(native_prefix+'/original-reader/actual_input.swp')==store.get(inputs+'/swap.swp')
    native_report=native(store,native_prefix,profile,compiled,domain,nodes)
    tx=transactions(store,transaction_prefix,store,profile)
    complete=endpoints(ReadView(store,profile),ReadView(store,transaction_prefix))
    daily=store.get(profile+'/trajectory/daily.jsonl');states={}
    for day in [1,2,3,14,15,16,17,32,33,34,35]:
        with zipfile.ZipFile(io.BytesIO(store.get(profile+f'/trajectory/accepted-column-1-day-{day}.zip'))) as z:states[day]={name:z.read(name) for name in ['macro.bin','result.end']}
    return dict(science=science,native=native_report,transactions=tx,complete_endpoints=complete),(daily,states)
