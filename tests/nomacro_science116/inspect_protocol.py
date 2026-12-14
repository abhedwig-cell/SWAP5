"""Independent IEEE-word oracle for actual transactional kernel observations."""
import argparse,copy,json,re,struct
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H


def words(values):
    return [f'{struct.unpack("<Q",struct.pack("<d",v))[0]:016X}' for v in values]


def expected(column,ticket):
    known={(1,0):[1000.,6.,1.,2.,3.,0.,0.,0.,-10.,-20.,-30.],
      (1,1):[1001.,7.,2.,2.,3.,0.,0.,0.,-11.,-21.,-31.],
      (1,2):[1002.,7.5,2.5,2.,3.,0.,0.,0.,-12.,-22.,-32.],
      (2,0):[2000.,9.,2.,3.,4.,0.,0.,0.,-40.,-50.,-60.],
      (2,1):[2001.,10.,3.,3.,4.,0.,0.,0.,-41.,-51.,-61.]}
    return words(known[column,ticket])


def check(label,text):
    records=[l.split() for l in text.splitlines() if l.startswith('DAILY_')]
    snapshots=[x[1:] for x in records if x[0]=='DAILY_STATE116']
    actual=[]
    for row in snapshots:
        column,ticket,revision=map(int,row[:3]);assert revision==ticket
        assert len(row)==14 and all(re.fullmatch('[0-9A-F]{16}',s) for s in row[3:])
        assert row[3:]==expected(column,ticket)
        actual.append((column,ticket))
    accepted=[x[1:] for x in records if x[0]=='DAILY_ACCEPTED']
    aborted=[x[1:] for x in records if x[0]=='DAILY_ABORTED116']
    refused=[x[1:] for x in records if x[0]=='DAILY_REFUSED']
    if label=='clean':
        assert actual==[(1,0),(2,0),(1,1),(2,0),(1,2),(2,0)]
        assert [x[:3] for x in accepted]==[['1','1','1'],['1','2','2']]
        assert not aborted and not refused
    elif label=='abort-retry':
        assert actual==[(1,0),(2,0)]*3+[(1,1),(2,0)]*2+[(1,2),(2,0)]
        assert [x[:3] for x in accepted]==[['1','1','1'],['1','2','2']]
        assert [x[:3] for x in aborted]==[['1','1','0'],['1','1','0'],['1','2','1']]
        assert [float(x[3]) for x in aborted]==[1000.,1000.,1001.]
        assert not refused
    elif label=='oversized-control':
        assert actual==[(1,0),(2,0)] and not accepted and not aborted and not refused
    else:
        assert label in ['foreign-column','foreign-day','foreign-kind','extra-token','short-control','physical-mass-refusal']
        assert actual==[(1,0),(2,0)]*2+[(1,0),(2,1)]
        assert [x[:3] for x in accepted]==[['2','1','1']]
        assert len(refused)==1 and refused[0][:3]==['1','1','0'] and not aborted
        if label=='physical-mass-refusal':assert float(refused[0][3])==1.
    assert all(list(map(float,x[3:]))==[0.,0.] for x in accepted)
    return dict(snapshots=len(snapshots),accepted=len(accepted),aborted=len(aborted),refused=len(refused),records=records)


def run(work,raw,output):
    assert not git('status','--porcelain');actor=git('rev-parse','HEAD').decode().strip()
    q=json.loads((raw/'PROTOCOL116.json').read_bytes())
    assert q['manufactured_protocol_only'] and q['SWAP_model_executions']==q['thermal_model_executions']==0
    assert not q['real_worker_replacement_qualified'] and not q['whole_coupled_private_rollback_qualified']
    assert set(q['observations'])=={'O0','O2'}
    summaries={};texts={}
    for opt,b in q['observations'].items():
        build=work/('science116-abort-kernel-'+opt+'-v1')
        assert H((build/'day-abort116.exe').read_bytes())==b['executable_sha256']
        for name,inv in b['complete_source_inverses'].items():
            data=(build/name).read_bytes();assert H(data)==inv['generated_sha256']
            for edit in reversed(inv['edits']):
                old,new=[edit[k].encode() for k in ['before','after']];assert data.count(new)==1;data=data.replace(new,old,1)
            assert H(data)==inv['parent_sha256']
        summaries[opt]={};texts[opt]={}
        for label,row in b['cases'].items():
            assert not row['censored']
            for key in ['stdin','stdout','stderr']:
                data=(raw/row[key]['path']).read_bytes();assert len(data)==row[key]['bytes'] and H(data)==row[key]['sha256']
            text=(raw/row['stdout']['path']).read_text();texts[opt][label]=text
            if label=='oversized-control':
                assert row['returncode']!=0 and 'Oversized or failed owned control record' in (raw/row['stderr']['path']).read_text()
            else:assert row['returncode']==0
            summaries[opt][label]=check(label,text)
    assert summaries['O0']==summaries['O2']
    controls=[]
    source=texts['O0']['abort-retry']
    first=next(l for l in source.splitlines() if l.startswith('DAILY_STATE116'))
    changed=source.replace(first,first[:-1]+('1' if first[-1]!='1' else '2'),1)
    for name,label,bad in [('changed-committed-pressure-word','abort-retry',changed),
      ('omitted-abort-receipt','abort-retry',source.replace('DAILY_ABORTED116','HIDDEN_ABORT116',1)),
      ('physical-mass-failure-promoted','physical-mass-refusal',texts['O0']['physical-mass-refusal'].replace('DAILY_REFUSED','DAILY_ACCEPTED',1))]:
        try:check(label,bad)
        except AssertionError:controls.append(name)
        else:raise AssertionError(('Independent reader accepted invalid outcome',name))
    result=dict(status='INDEPENDENT_REAL_KERNEL_O0_O2_TYPED_ABORT_STATE_AND_DIRECT_RETRY_PROTOCOL_PROOF_READ',
      actual_reader_source=actor,actual_producer_source=q['actual_source'],
      profiles={opt:{label:{k:v for k,v in row.items() if k!='records'} for label,row in cases.items()} for opt,cases in summaries.items()},
      all_committed_state_IEEE_words_equal_to_independent_oracle=True,
      repeated_abort_keeps_clock_ticket_revision_and_full_exposed_state=True,
      unchanged_other_column_and_direct_retry_match_clean_control=True,
      genuine_physical_mass_refusal_keeps_committed_state=True,
      malformed_control_is_not_a_physical_reply=True,all_O0_O2_protocol_records_exact=True,
      semantic_reader_controls_refused=controls,model_executions=0,compiler_executions=0,
      qualification_scope='Local actual transactional-kernel protocol with manufactured replies only; no SWAP trajectory or legacy-worker recovery is qualified',
      real_worker_replacement_qualified=False,whole_coupled_private_rollback_qualified=False,
      whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0,root_task_active=True)
    output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(status=result['status'],profiles=2,cases_per_profile=9,semantic_controls=len(controls),SWAP_model_executions=0)))
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--raw',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();run(a.work,a.raw,a.output)
