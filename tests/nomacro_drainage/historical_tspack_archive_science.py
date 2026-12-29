"""Independent raw-ledger/native/source audit of corrected original TSPACK."""
from pathlib import Path
from contextlib import ExitStack
from decimal import Decimal,localcontext
import argparse,hashlib,io,json,math,struct,subprocess,tarfile,zipfile
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from explicit_bottom9_archive_science import ReadView
R=Path(__file__).resolve().parents[2]
M='bd9b3b2e74e93fccb8bbcc8b06822efcd740f349'
PRODUCER='35df9496e03dd99f334d416b99e7cf976e64dafb'
POLICY='original-tspack-optional-and-workspace-corrected-v1'
SHA=lambda b:hashlib.sha256(b).hexdigest()


def ledger(raw,first,last,chemical):
    rows=[json.loads(line,parse_float=Decimal) for line in raw.splitlines()]
    assert len(rows)==last-first
    water=solute=prefix=Decimal(0);flows=[Decimal(0)]*6;previous=None
    with localcontext() as context:
        context.prec=80
        for offset,row in enumerate(rows,first+1):
            assert row['day']==offset and row['committed'] is True
            start,end,flow=row['stock_start_cm'],row['stock_end_cm'],row['external_flux_cm']
            assert len(start)==len(end)==6 and len(flow)==16
            if previous is not None:assert start==previous
            previous=end
            error=sum(start)-sum(end)+sum(flow[:7])-sum(flow[7:])
            assert abs(error)<=Decimal('1e-10') and abs(row['kernel_residual_cm'])<=Decimal('1e-10') and abs(row['independent_residual_cm'])<=Decimal('1e-10')
            assert all(x.is_finite() for x in start+end+flow)
            water=max(water,abs(error))
            if chemical:
                c=row['solute_ledger_mg_cm2'];before=row['solute_start_mg_cm2'];after=row['solute_end_mg_cm2']
                error=after-before-sum(c[2:5])+sum(c[5:8])
                assert abs(error)<=Decimal('1e-10') and abs(after-c[0])<=Decimal('1e-10')
                flows=[a+b for a,b in zip(flows,c[2:8])]
                total=after-rows[0]['solute_start_mg_cm2']-sum(flows[:3])+sum(flows[3:]);assert abs(total)<=Decimal('1e-10')
                solute=max(solute,abs(error));prefix=max(prefix,abs(total))
    return rows,dict(days=len(rows),independent_Decimal80_water_max_cm=str(water),independent_Decimal80_solute_max_mg_cm2=str(solute),every_chemical_prefix_max_mg_cm2=str(prefix),unchanged_daily_limits=True,accumulated_water_limit_not_invented=True)


def observe(profile,compiled,actual_inputs):
    q=json.loads((profile/'RESULT.json').read_text());assert q['status']=='ACTUAL_CORRECTED_ORIGINAL_TSPACK_PHYSICAL_FULL_NATIVE_COLD_PASS_NOT_CANONICALLY_ADMITTED'
    assert q['days']==1096 and len(q['cold'])==4 and q['soil_policy']==POLICY and not q['physical_parameters_changed'] and not q['physical_tolerances_changed']
    meta=json.loads((compiled/'BUILD.json').read_text());kind=q['case']=='soil-tables';opt=q['optimization']
    assert '-'+opt in meta['identity']['donor_flags'] and '-'+opt in meta['identity']['kernel_flags']
    assert meta['identity']['soil_table_policy']==POLICY and meta['identity']['soil_table_correction']==q['correction']
    for name,digest in q['actual_input_inventory']:assert SHA((actual_inputs/name).read_bytes())==digest
    source=(compiled/'sptabulated.f90').read_bytes()
    assert SHA(source) in ('b64ffcb0dc17dba5ecc889090e3e7d63194c4112ade9175395d1037b8608a242',
                           'ea8ba4a66a1fa7a590c83f9cacb604af5ccae723844cd634f18795505973900b')
    assert b'logical, parameter :: use_TSPACK = .TRUE.' in source and b'explicit component visibility' not in source
    rows,budgets=ledger((profile/'trajectory/daily.jsonl').read_bytes(),0,1096,kind)
    cold=[]
    for item in q['cold']:
        start,end=item['first'],item['last'];assert (start,end) in [(2,4),(364,367),(729,732),(1094,1096)]
        values,control=ledger((profile/('cold-'+str(start))/'daily.jsonl').read_bytes(),start,end,kind)
        # Existing DailyHost contract: revision belongs to this worker process.
        # Retain and check both real values; no model day/counter is rewritten.
        for local,(actual,expected) in enumerate(zip(values,rows[start:end]),1):
            assert set(actual)==set(expected) and actual['revision']==local and expected['revision']==actual['day']
            assert actual['column']==expected['column']==1
            assert all(actual[k]==expected[k] for k in actual if k!='revision')
        warm=(profile/'trajectory'/('accepted-column-1-day-'+str(end)+'.zip')).read_bytes()
        restarted=(profile/('cold-'+str(start))/('accepted-column-1-day-'+str(end)+'.zip')).read_bytes()
        with zipfile.ZipFile(io.BytesIO(warm)) as a,zipfile.ZipFile(io.BytesIO(restarted)) as b:
            checked={}
            for name in ['macro.bin','result.end']:assert a.read(name)==b.read(name);checked[name]=SHA(a.read(name))
        cold.append(dict(first=start,last=end,exact_complete_native=checked,exact_raw_scientific_rows=True,actual_worker_local_revisions_separately_validated=True,model_day_and_native_counters_not_rewritten=True,budgets=control))
    return rows,dict(actual_scientific_producer=q['actual_source'],case=q['case'],optimization=opt,primary_days=1096,budgets=budgets,exact_cold_windows=cold,compiler_executions=0,model_executions=0,original_default_censors_relabelled=False)


def audit(revision):
    with ExitStack() as stack:
        source=GitArchiveSource(R,revision);store=Archive(source,'HISTORICAL_TSPACK_STATE18_WINDOWS_RAW_V1',stack)
        assert store.record['sha256']=='3318af531df5564c6437e6bc3b1ed9dcff8c781a31d9d417e64d052baa41bab7'
        for member in store.names:store.get(member)
        captured=Archive(source,'HISTORICAL_TSPACK_STATE18_ACTUAL_SOURCE_BYTES_V1',stack)
        assert captured.record['sha256']=='d53b78374ec7daf3182e29e5a72dcd2ab987284e791e66ae491c10bbb4a052fa'
        assert captured.record['actual_scientific_producer']==PRODUCER
        expected={line.split('\t',1)[1]:line.split('\t',1)[0].split()[2] for line in source.git('ls-tree','-r',PRODUCER).decode().splitlines()}
        for name,item in captured.names.items():
            value=captured.get(name)
            blob=lambda raw:hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
            assert item['git_blob']==expected[name]
            assert expected[name] in (blob(value),blob(value.replace(b'\r\n',b'\n')))
        # Exact accepted historical input bytes, rather than a regenerated table.
        old=GitArchiveSource(R,M,prefix='integration/nomacro-coverage01')
        record=json.loads((old/'BLOCK_G_FIRST_PCHIP_ALL_ARCHIVE.json').read_text());raw=(old/record['archive']).read_bytes()
        assert len(raw)==record['bytes'] and SHA(raw)==record['sha256']=='f135d1344975785dabf3c64875a5b501c9ef26001a3293fe8727f8ba5e67744a'
        tar=stack.enter_context(tarfile.open(fileobj=io.BytesIO(raw)))
        inputs=ReadView(store,'observations/historical-tspack18-actual-projects-v1')
        manifest=json.loads((inputs/'SOURCE.json').read_text())
        for case,files in manifest['actual_inputs'].items():
            for name,v in files.items():assert tar.extractfile(v['member']).read()==(inputs/case/name).read_bytes() and SHA((inputs/case/name).read_bytes())==v['sha256']
        contexts=[];pairs={}
        for case in ['soil-tables','water-soil-tables']:
            for opt in ['O0','O2']:
                version='v2' if (case,opt)==('soil-tables','O0') else 'v1'
                profile=ReadView(store,'observations/historical-tspack18-full-'+case+'-'+opt+'-'+version)
                compiled=ReadView(store,'compiled/closure18-default-'+case+'-'+opt+'-v1/bundle')
                meta=json.loads((compiled/'BUILD.json').read_text())
                for name,digest in meta['identity']['kernel_sources']:assert SHA(captured.get(name))==digest
                for name,digest in meta['identity']['donor_generated'].items():assert SHA((compiled/name).read_bytes())==digest
                rows,item=observe(profile,compiled,inputs/case);assert item['actual_scientific_producer']==PRODUCER
                contexts.append(item)
                if case in pairs:assert pairs[case]==rows
                else:pairs[case]=rows
        component=json.loads(store.get('observations/historical-tspack18-optional-v4/RESULT.json'))
        assert len(component['contexts'])==2 and all(v['exact_original_four_output_bytes_preserved'] and v['corrected_optional_matches_full_bits'] and v['original_negative_optional_returncode']!=0 and v['corrected_negative_optional_returncode']==0 for v in component['contexts'])
        for opt in ['O0','O2']:
            before='compiled/closure18-tspack-optional-'+opt+'-v3/original/'
            after='compiled/closure18-tspack-optional-'+opt+'-v3/corrected/'
            assert store.get(before+'full.stdout')==store.get(after+'full.stdout')
            assert b'SIGSEGV' in store.get(before+'negative.stderr')
            assert b'TSPACK_ORIGINAL_SIG2_OBSERVER 128' in store.get('observations/historical-tspack18-progress-v1/'+opt+'-topsoil_sand_b2.stdout')
        return dict(status='FOUR_ACTUAL_WINDOWS_CORRECTED_ORIGINAL_TSPACK_PERIODS_AND_SIXTEEN_COLD_WINDOWS_INDEPENDENT_ARCHIVE_PASS',actual_archive_reader=revision,actual_scientific_producer=PRODUCER,raw_sha256=store.record['sha256'],contexts=contexts,primary_days=4384,exact_cold_windows=16,actual_O0_O2_full_scientific_rows_exact=True,original_sig2_censor_and_optional_failures_preserved=True,independent_Decimal80_guards=True,new_interpolation_or_physical_parameters=False,canonical_admission=False,whole_historical_completion='PARTIAL',whole_scientific_equivalence='NOT_QUALIFIED',global_counts='UNKNOWN',RC3_changed=False,compiler_executions=0,model_executions=0)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--revision',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();q=audit(a.revision)
    with a.output.open('x',encoding='utf8') as f:json.dump(q,f,indent=2);f.write('\n')
    print(q['status'],q['primary_days'],q['exact_cold_windows'],flush=True)
