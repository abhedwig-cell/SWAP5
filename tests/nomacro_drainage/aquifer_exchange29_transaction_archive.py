"""Independent public trial, replay, publication and recovered complete native state."""
import hashlib,io,json,zipfile
SHA=lambda raw:hashlib.sha256(raw).hexdigest()

def observe(store,prefix,primary,profile):
    q=json.loads(store.get(prefix+'/RESULT.json'))
    assert q['status']=='ACTUAL_RIA12_DISCARD_REPLAY_ACCEPT_AND_RECOVERED_FOLLOWING_DAY_PASS'
    day0=q['origin_day'];assert day0 in (2,15)
    assert all(q[k] for k in ['discard_no_day_advance','replay_exact','accept_exact','recovered_next_day_exact','origin_unchanged'])
    origin=primary.get(profile+'/trajectory/accepted-column-1-day-'+str(day0)+'.zip')
    epoch=json.loads(primary.get(profile+'/trajectory/BUILD.json'))['identity']['original_output']['original_output_epoch']
    rows=[json.loads(line) for line in primary.get(profile+'/trajectory/daily.jsonl').splitlines()]
    data=[]
    for file,day in [('external/trial-1/accepted-column-1-day-'+str(day0+1)+'.zip',day0+1),('external/trial-2/accepted-column-1-day-'+str(day0+1)+'.zip',day0+1),('external/accepted-column-1-day-'+str(day0+1)+'.zip',day0+1),('recovered/trial-1/accepted-column-1-day-'+str(day0+2)+'.zip',day0+2)]:
        with zipfile.ZipFile(io.BytesIO(store.get(prefix+'/'+file))) as z:
            envelope=json.loads(z.read('checkpoint.json'));row=envelope['receipt']
            assert row['revision']==1 and rows[day-1]['revision']==day
            if file=='external/accepted-column-1-day-'+str(day0+1)+'.zip':
                coupling=row['coupling'];assert coupling['id']=='original-output' and coupling['revision']==1 and coupling['origin_revision']==0
                assert coupling['origin_day']==day0 and coupling['origin_sha256']==SHA(origin) and coupling['forcing']=='original-project'
                assert coupling['window_day1900']==[epoch+day0,epoch+day0+1]
                assert set(row)==set(rows[day-1])|{'coupling'}
            else:assert set(row)==set(rows[day-1])
            assert all(row[k]==rows[day-1][k] for k in rows[day-1] if k!='revision')
            for name,digest in envelope['files'].items():assert SHA(z.read(name))==digest
            with zipfile.ZipFile(io.BytesIO(primary.get(profile+'/trajectory/accepted-column-1-day-'+str(day)+'.zip'))) as uninterrupted:
                for name in ['macro.bin','result.end']:assert z.read(name)==uninterrupted.read(name)
            data.append({name:z.read(name) for name in ['macro.bin','result.end']})
    assert data[0]==data[1]==data[2]
    return dict(discard_replay_accept_complete_native_exact=True,recovery_next_day_exact_to_original_full_ledger=True,actual_public_origin_day=day0,actual_complete_native_endpoints=4)
