"""Independent original-artifact ledgers, complete native bytes and source custody."""
from decimal import Decimal as D,localcontext
from pathlib import Path
import argparse,hashlib,io,json,struct,subprocess,zipfile
R=Path(__file__).resolve().parents[2]
PRODUCER='73229ba8c5e88e9b44aee5f5a2891f94ae8e3d5a'
SHAS={'O0':'c4ee6e2946a22f549133c467252b9af029e9fb53a5c8ed549ff2303890a20142',
      'O2':'9f7a5d06906ada5699e304806d8d06366733b8eac1985e3930d5463c95985bb8'}
SHA=lambda b:hashlib.sha256(b).hexdigest()


def rows(raw):return [json.loads(l,parse_float=D) for l in raw.splitlines() if l.strip()]


def native(raw,day,nodes):
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert sorted(z.namelist())==['checkpoint.json','macro.bin','result.end']
        meta=json.loads(z.read('checkpoint.json'));files={k:z.read(k) for k in ['macro.bin','result.end']}
    assert meta['files']=={k:SHA(v) for k,v in files.items()}
    assert meta['receipt']['committed'] and meta['receipt']['day']==day
    b=files['macro.bin'];assert b[:8]==b'S5RCU001'
    assert struct.unpack_from('<i',b,8)[0]==nodes and struct.unpack_from('<d',b,12)[0]==29220+day
    return files,meta


def ledgers(data,days=400):
    assert len(data)==days and [r['day'] for r in data]==list(range(1,days+1))
    initial=sum(data[0]['stock_start_cm']);running=D(0);cumulative_ET=D(0);cumulative_bottom=D(0);cumulative_drain=D(0)
    maximum=D(0);integrated=D(0);sequence=[]
    for i,r in enumerate(data):
        assert r['committed'] is True and r['column']==1 and r['revision']==i+1
        start,end,q=r['stock_start_cm'],r['stock_end_cm'],r['external_flux_cm']
        assert len(start)==len(end)==6 and len(q)==16
        assert all(v.is_finite() if isinstance(v,D) else isinstance(v,int) for v in [*start,*end,*q])
        assert start[4:]==end[4:]==[0,0] and q[14]==0
        if i:assert start==data[i-1]['stock_end_cm']
        net=sum(q[:7])-sum(q[7:]);delta=sum(end)-sum(start)
        error=delta-net;assert abs(error)<=D('1e-10');maximum=max(maximum,abs(error));running+=net
        integrated=max(integrated,abs(sum(end)-initial-running))
        cumulative_ET+=sum(q[k] for k in [7,9,10,11,12])
        cumulative_bottom+=q[15]-q[6];cumulative_drain+=q[13]
        sequence.append(dict(ET=cumulative_ET,bottom=cumulative_bottom,drainage=cumulative_drain,
            storage_delta=sum(end)-initial,GWL=r['groundwater_cm']))
    return sequence,dict(max_daily_water_residual_cm=maximum,max_integrated_water_residual_cm=integrated,
        initial_water_cm=initial,chemical_inactive_by_original_input=True,whole_energy='NOT_QUALIFIED_MISSING_CARRIERS_NOT_ZERO')


def audit(path,opt):
    raw=Path(path).read_bytes();assert SHA(raw)==SHAS[opt]
    q=dict(platform='Ubuntu',optimization=opt,actual_source=PRODUCER,original_archive_sha256=SHA(raw),contexts=[])
    sequences=[];allrows=[]
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None and len(z.namelist())==608
        producer=json.loads(z.read('source/RESULT.json'));assert producer['producer_head']==PRODUCER
        source=zipfile.ZipFile(io.BytesIO(z.read('source/actual-producer-source.zip')))
        patch='reference/swap-4.3.1/patches/NOMACRO-ROOT-MASS-CONCENTRATION-01/source.py'
        for name in ['app/hybrid_water/root_mass_reference.py',patch,
                     'app/hybrid_water/daily_host.py','app/hybrid_water/experimental_project.py',
                     'app/hybrid_water/daily_coupling.py','tools/solute/run_water.py']:
            expected=subprocess.check_output(['git','-c','gc.auto=0','-c','maintenance.auto=false','show',PRODUCER+':'+name],cwd=R)
            assert source.read(name)==expected,(opt,name)
        restored=json.loads(z.read('inputs/RESTORATION.json'))
        for factor,nodes in [(1,113),(2,226),(4,452)]:
            prefix=f'grid{factor}/';report=json.loads(z.read(prefix+'RESULT.json'))
            assert report['source']==PRODUCER and report['optimization']==opt
            assert report['status']=='ACTUAL_CORRECTED_ROOT_CLI_COLD_NATIVE_DISCARD_REPLAY_ACCEPT_RECOVERY_AND_FOREIGN_NATIVE_PASS'
            assert report['primary_days']==400 and report['exact_cold_days']==2 and report['public_trial_days']==3
            buildraw=z.read(f'builds/grid{factor}/bundle/BUILD.json');build=json.loads(buildraw);identity=build['identity']
            assert SHA(buildraw)==report['actual_BUILD_sha256']
            assert identity['donor_flags'][0]==identity['kernel_flags'][0]=='-'+opt
            assert identity['root_mass_reference']['native_magic']=='S5RCU001'
            assert build['inputs']==restored['actual_inputs'][str(factor)]
            for name,digest in build['inputs'].items():assert SHA(z.read(f'inputs/grid{factor}/'+name))==digest
            for name,digest in identity['donor_generated'].items():assert SHA(z.read(f'builds/grid{factor}/bundle/'+name))==digest
            for role in ['donor','kernel']:assert SHA(z.read(f'builds/grid{factor}/bundle/day_{role}'))==build['executable_sha256'][role]
            primary=rows(z.read(prefix+'primary/daily.jsonl'));sequence,budget=ledgers(primary)
            cold=rows(z.read(prefix+'cold/daily.jsonl'));assert len(cold)==2
            assert all(dict(a,revision=a['revision']+30)==b for a,b in zip(cold,primary[30:32]))
            endpoints={}
            for role,member,day in [('origin30','primary/accepted-column-1-day-30.zip',30),
                ('discarded31','external/trial-1/accepted-column-1-day-31.zip',31),
                ('replayed31','external/trial-2/accepted-column-1-day-31.zip',31),
                ('accepted31','external/accepted-column-1-day-31.zip',31),
                ('recovered32','recovered/trial-1/accepted-column-1-day-32.zip',32),
                ('cold32','cold/accepted-column-1-day-32.zip',32)]:
                files,manifest=native(z.read(prefix+member),day,nodes);endpoints[role]=files
                physical={k:v for k,v in manifest['receipt'].items() if k not in ['revision','coupling']}
                expected={k:v for k,v in json.loads(z.read(prefix+'primary/daily.jsonl').splitlines()[day-1]).items() if k not in ['revision','coupling']}
                assert physical==expected,(opt,factor,role)
            assert endpoints['discarded31']==endpoints['replayed31']==endpoints['accepted31']
            assert endpoints['recovered32']==endpoints['cold32']
            events=report['events'];assert len(events)==4
            assert [v['returncode'] for v in events[:3]]==[0,0,0] and events[3]['returncode']!=0
            rejected_journal=prefix+'foreign-native/daily.jsonl'
            assert rejected_journal not in z.namelist() or not z.read(rejected_journal).strip()
            with zipfile.ZipFile(io.BytesIO(z.read(prefix+'foreign-literal-native-valid-envelope.zip'))) as attack:
                header=attack.read('macro.bin');m=json.loads(attack.read('checkpoint.json'))
                assert header[:8]==b'S5WAT007' and m['files']['macro.bin']==SHA(header)
                assert header[8:]==endpoints['origin30']['macro.bin'][8:]
            stderr=z.read(prefix+'foreign-native/original/donor.stderr')
            assert b'Foreign nonmacro checkpoint' in stderr
            q['contexts'].append(dict(grid_factor=factor,nodes=nodes,actual_build_sha256=SHA(buildraw),primary_days=400,
                cold_physical_days_exact=2,complete_transaction_native_endpoints_exact=True,
                foreign_native_valid_envelope_refused_by_real_consumer=True,budgets=budget))
            sequences.append(sequence);allrows.append(primary)
        metrics={}
        for key in sequences[0][0]:
            a=max(abs(x[key]-y[key]) for x,y in zip(sequences[0],sequences[1]));b=max(abs(x[key]-y[key]) for x,y in zip(sequences[1],sequences[2]))
            metrics[key]=dict(coarse_medium_max=a,medium_fine_max=b,ratio=b/a if a else None)
        q['spatial_diagnostics_not_admission_thresholds']=metrics
    q.update(status='INDEPENDENT_ROOT_REFERENCE_ORIGINAL_SOURCE_INPUT_BUDGET_COLD_COMPLETE_NATIVE_AND_TRANSACTION_BYTES_PASS',
        primary_days=1200,exact_cold_days=6,public_trial_days=9,whole_scientific_equivalence='NOT_QUALIFIED',canonical_admission=False)
    return q,allrows


def main():
    p=argparse.ArgumentParser();p.add_argument('--O0',type=Path,required=True);p.add_argument('--O2',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    result=dict(status='RUNNING_INDEPENDENT_READER',platforms={})
    try:
        with localcontext() as ctx:
            ctx.prec=80
            first,arows=audit(a.O0,'O0');result['platforms']['O0']=first
            second,brows=audit(a.O2,'O2');result['platforms']['O2']=second
            assert arows==brows
            result.update(status='INDEPENDENT_SIX_UBUNTU_FULL400_ROOT_REFERENCE_AND_COMPLETE_PUBLIC_NATIVE_PASS',
                actual_original_O0_O2_primary_journals_exact=True,primary_days=2400,exact_cold_days=12,public_trial_days=18,
                root_units_oracle_role='Separate original component proof; no full oxygen-physics oracle claim',
                NAMED_RELEASE_READINESS='QUALIFIED_TECHNICAL_ONLY_FIXED_RC3',NOMACRO_FUNCTIONAL_COMPLETENESS='PARTIAL_DENOMINATOR_UNKNOWN',NOMACRO_SCIENTIFIC_EQUIVALENCE='NOT_QUALIFIED')
    except Exception as exc:result.update(status='FAILED_INDEPENDENT_SCIENCE_NOT_QUALIFIED',error=repr(exc));raise
    finally:a.output.write_text(json.dumps(result,indent=2,default=str)+'\n')
    print(result['status'])

if __name__=='__main__':main()
