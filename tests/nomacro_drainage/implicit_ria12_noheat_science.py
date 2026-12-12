"""Independent raw RIA12 ledgers, source/input custody and complete cold state."""
import hashlib,io,json,re,zipfile
from historical_tspack_archive_science import ledger
from original_output_files import compare

SHA=lambda b:hashlib.sha256(b).hexdigest()
CASES=[*(f'{kind}-d{dra}-b{bottom}' for kind in ['water','cde'] for dra in [0,1] for bottom in [5,6,8]),'water-wet-primary-top','cde-wet-primary-top','water-wet8-d0','cde-wet8-d1']
CODECS={name:b'S5RNC001' if name.startswith('cde') else b'S5RNW001' for name in CASES}


def observe(profile,compiled,inputs,*,expected_mean=1):
    if hasattr(profile,'store'):
        from explicit_bottom9_archive_science import ReadView
        profile=ReadView(profile.store,profile.path)
    q=json.loads((profile/'RESULT.json').read_bytes())
    assert q['status']=='ACTUAL_IMPLICIT_RIA12_PHYSICAL_NATIVE_COLD_PASS_NOT_ADMITTED'
    assert q['days']==35 and len(q['cold'])==3
    if expected_mean==1:
        assert q['case'] in CODECS
        codec=CODECS[q['case']]
    else:
        assert expected_mean in range(2,7)
        suffix='-mean'+str(expected_mean);assert q['case'].endswith(suffix)
        original=q['case'][:-len(suffix)];assert original in CODECS;codec=CODECS[original]
    from implicit_ria12_noheat_state import POLICY
    assert q['selected']['policy']==POLICY and q['selected']['heat']==0 and q['selected']['snow']==0
    assert q['selected']['models']==[12,12] and q['selected']['implicit']==1 and q['selected']['mean']==expected_mean
    meta=json.loads((compiled/'BUILD.json').read_bytes())
    assert SHA((compiled/'BUILD.json').read_bytes())==q['actual_BUILD_sha256']
    assert meta['inputs']==dict(q['input_inventory'])
    domain=meta['identity']['original_output']['implicit_ria12_state']
    assert domain['native_codec'].encode()==codec and domain['implicit']==1 and domain['mean']==expected_mean
    for name,digest in q['input_inventory']:assert SHA((inputs/name).read_bytes())==digest
    for name,digest in meta['identity']['donor_generated'].items():assert SHA((compiled/name).read_bytes())==digest
    for name in ['donor_flags','kernel_flags']:assert '-'+q['optimization'] in meta['identity'][name]
    chemical=q['case'].startswith('cde')
    rows,budgets=ledger((profile/'trajectory/daily.jsonl').read_bytes(),0,35,chemical)
    cold=[]
    for low,high in [(1,3),(15,17),(33,35)]:
        values,control=ledger((profile/f'own-{low}/daily.jsonl').read_bytes(),low,high,chemical)
        for revision,(actual,expected) in enumerate(zip(values,rows[low:high]),1):
            assert set(actual)==set(expected) and actual['revision']==revision and expected['revision']==expected['day']
            assert all(actual[k]==expected[k] for k in actual if k!='revision')
        native={}
        with zipfile.ZipFile(io.BytesIO((profile/f'trajectory/accepted-column-1-day-{high}.zip').read_bytes())) as warm,zipfile.ZipFile(io.BytesIO((profile/f'own-{low}/accepted-column-1-day-{high}.zip').read_bytes())) as restarted:
            for name in ['macro.bin','result.end']:
                raw=warm.read(name);assert raw==restarted.read(name);native[name]=SHA(raw)
            assert warm.read('macro.bin')[:8]==codec
        starts=re.findall(r'(?m)^\s*TSTART\s*=\s*(\d{4}-\d{2}-\d{2})\s*(?:!.*)?$',(inputs/'swap.swp').read_bytes().decode('cp1252'))
        assert len(starts)==1
        output=compare(profile/'trajectory/original',profile/f'own-{low}/original',meta['identity']['original_output'],low,high,starts[0])
        assert output,'Missing original user continuation output'
        cold.append(dict(first=low,last=high,budgets=control,all_physical_fields_exact=True,complete_native_exact=native,original_user_output_exact=output))
    return rows,dict(case=q['case'],optimization=q['optimization'],actual_trajectory_observer=q['actual_source'],actual_binary_producer=q['actual_binary_producer_source'],actual_raw_profile_sha256=SHA((profile/'RESULT.json').read_bytes()),budgets=budgets,cold=cold,original_input_inventory=meta['inputs'],native_codec=codec.decode())
