"""Independent raw ledger, generated provider and complete cold/native audit."""
import argparse,hashlib,io,json,sys,zipfile
from pathlib import Path
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_scheduled_subsurface')]
from historical_tspack_archive_science import ledger
from implicit_tabular_conductivity import POLICY,correction_identity,source
from implicit_saturation_derivative import source as analytical_source
from original_output_files import compare
SHA=lambda raw:hashlib.sha256(raw).hexdigest()


def observe(profile,compiled,inputs,original_mvg=None):
    q=json.loads((profile/'RESULT.json').read_text())
    assert q['status']=='ACTUAL_ORIGINAL_IMPLICIT_TABULAR_PHYSICAL_NATIVE_COLD_PASS_NOT_CANONICALLY_ADMITTED'
    assert q['days']==1096 and len(q['cold'])==4
    assert not q['physical_parameters_changed'] and not q['physical_tolerances_changed']
    meta=json.loads((compiled/'BUILD.json').read_text());chemical=q['case']=='soil-tables'
    assert q['case'] in ('soil-tables','water-soil-tables')
    implicit=meta['identity']['implicit_conductivity']
    assert implicit['policy']==POLICY and implicit['numerical_correction']==correction_identity()
    for name,digest in q['actual_input_inventory']:assert SHA((inputs/name).read_bytes())==digest
    assert meta['inputs']==dict(q['actual_input_inventory'])
    for name,digest in meta['identity']['donor_generated'].items():assert SHA((compiled/name).read_bytes())==digest
    for opt_key in ('donor_flags','kernel_flags'):assert '-'+q['optimization'] in meta['identity'][opt_key]
    for role,digest in meta['executable_sha256'].items():
        name='day_'+role+('.exe' if (compiled/('day_'+role+'.exe')).is_file() else '')
        assert SHA((compiled/name).read_bytes())==digest
    if original_mvg is not None:
        expected=analytical_source(source(original_mvg).decode('cp1252').replace('\r\n','\n'))
        assert (compiled/'MOD_MvG_functions.f90').read_bytes().decode('cp1252').replace('\r\n','\n')==expected
    rows,budgets=ledger((profile/'trajectory/daily.jsonl').read_bytes(),0,1096,chemical)
    cold=[]
    for item in q['cold']:
        start,end=item['first'],item['last'];assert (start,end) in ((2,4),(364,367),(729,732),(1094,1096))
        values,control=ledger((profile/('cold-'+str(start))/'daily.jsonl').read_bytes(),start,end,chemical)
        for revision,(actual,expected) in enumerate(zip(values,rows[start:end]),1):
            assert set(actual)==set(expected) and actual['revision']==revision and expected['revision']==actual['day']
            assert all(actual[k]==expected[k] for k in actual if k!='revision')
        native={}
        with zipfile.ZipFile(io.BytesIO((profile/'trajectory'/f'accepted-column-1-day-{end}.zip').read_bytes())) as warm, \
             zipfile.ZipFile(io.BytesIO((profile/('cold-'+str(start))/f'accepted-column-1-day-{end}.zip').read_bytes())) as restarted:
            for name in ('macro.bin','result.end'):
                raw=warm.read(name);assert raw==restarted.read(name);native[name]=SHA(raw)
            if chemical:assert warm.read('macro.bin')[:8]==b'S5TIC001'
        output=None
        if isinstance(profile,Path):
            from experimental_project import load
            from corrected_tspack import POLICY as TABLE_POLICY
            project=load(inputs,soil_table_policy=TABLE_POLICY,original_output=True)
            output=compare(profile/'trajectory/original',profile/('cold-'+str(start))/'original',
                           meta['identity']['original_output'],start,end,project.start_date)
            assert output,'Missing original user output comparison'
        cold.append(dict(first=start,last=end,budgets=control,exact_scientific_rows=True,exact_complete_native=native,
                         original_user_output=output))
    return rows,dict(case=q['case'],optimization=q['optimization'],actual_trajectory_observer=q['actual_source'],
                     actual_binary_producer=q.get('actual_binary_producer_source',q['actual_source']),
                     actual_BUILD_sha256=SHA((compiled/'BUILD.json').read_bytes()),primary_days=1096,
                     budgets=budgets,exact_cold_windows=cold,compiler_executions=0,model_executions=0)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ('profile','compiled','inputs','output'):p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args();rows,result=observe(a.profile,a.compiled,a.inputs)
    with a.output.open('x',encoding='utf8') as stream:json.dump(result,stream,indent=2);stream.write('\n')
    print('INDEPENDENT_IMPLICIT_TABULAR_FULL_NATIVE_AND_DECIMAL80_PASS',flush=True)
