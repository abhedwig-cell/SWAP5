"""Read actual immutable HTTP artifact bytes without compilers or model replay."""
import argparse,hashlib,io,json,math,sys,zipfile
from decimal import Decimal,localcontext
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'app/hybrid_water'))
from native_inventory import read_native
H=lambda b:hashlib.sha256(b).hexdigest()

def inspect(path):
    with zipfile.ZipFile(path)as z:
        read=z.read;names=set(z.namelist());record=json.loads(read('proof/RESULT.json'))
        source_name='SOURCE.zip'if'SOURCE.zip'in names else'SWAP5-JOINT-RC1-SOURCE.zip'
        raw=read(source_name);source_receipt=json.loads(read(source_name.replace('.zip','.json')))
        assert H(raw)==source_receipt['sha256']
        with zipfile.ZipFile(io.BytesIO(raw))as s:
            manifest=json.loads(s.read('RELEASE_MANIFEST.json'))
            for name,digest in manifest['files'].items():assert H(s.read(name))==digest,name
        assert record['source_commit']==manifest['source_commit']
        result=dict(artifact=path.name,artifact_sha256=H(path.read_bytes()),actual_source=record['source_commit'],original_status=record['status'],source_members_verified=len(manifest['files']),model_calls=0,compiler_calls=0)
        if record.get('phase')=='A':
            assert record['status']=='SELECTED_JOINT_RELEASE_INTEGRATION_PASS';cases=[]
            for name,last,start in(('grass',1827,2),('hupsel',1096,2),('saltfarm',1461,2),('independent',35,14)):
                stem='proof/'+('three/'+name if name!='independent'else'independent')
                hot=stem+'-full';cold=stem+'-cold';previous=None;maximum=Decimal(0);prefix=Decimal(0);prefix_max=Decimal(0);solute_max=Decimal(0)
                lines=read(hot+'/daily.jsonl').splitlines()
                with localcontext()as context:
                    context.prec=100
                    for index,line in enumerate(lines,1):
                        row=json.loads(line,parse_float=Decimal);stocks=row['stock_start_cm'];end=row['stock_end_cm'];flux=row['external_flux_cm']
                        assert row['day']==index and row['committed']and len(stocks)==len(end)==6 and len(flux)==16
                        if previous is not None:assert stocks==previous
                        previous=end;residual=sum(stocks)-sum(end)+sum(flux[:7])-sum(flux[7:]);assert abs(residual)<=Decimal('1e-10');maximum=max(maximum,abs(residual));prefix+=residual;prefix_max=max(prefix_max,abs(prefix))
                        if 'solute_ledger_mg_cm2'in row:
                            total,delta,rain,irrig,bottom,drain,decay,root,reported=row['solute_ledger_mg_cm2'];solute=total-row['solute_start_mg_cm2']-rain-irrig-bottom+drain+decay+root;assert abs(solute)<=Decimal('1e-10');solute_max=max(solute_max,abs(solute))
                assert len(lines)==last
                physical=lambda row:{k:v for k,v in row.items()if k not in('revision','column','active_tillage_state')}
                a=[physical(json.loads(x))for x in lines[start:]];b=[physical(json.loads(x))for x in read(cold+'/daily.jsonl').splitlines()];assert a==b
                with zipfile.ZipFile(io.BytesIO(read(hot+f'/accepted-column-1-day-{last}.zip')))as h,zipfile.ZipFile(io.BytesIO(read(cold+f'/accepted-column-1-day-{last}.zip')))as c:
                    for member in('macro.bin','result.end'):assert h.read(member)==c.read(member)
                assert any(n.startswith(hot+'/original/')and n.lower().endswith('.csv')and len(read(n).splitlines())>2 for n in names)
                cases.append(dict(application=name,days=last,water_daily_max_cm=str(maximum),water_prefix_max_cm=str(prefix_max),solute_daily_max_mg_cm2=str(solute_max),full_physical_cold_suffix_exact=True,complete_native_endpoint_exact=True,original_csv_present=True))
            result.update(scope='A',complete=True,applications=cases)
        elif record.get('phase')=='B':
            # A broken example must remain FAILED. Only preceding complete,
            # independently verified Andelst/interface parts can be reused.
            censored='TimeoutExpired'in record.get('error','')
            if record['status']!='SELECTED_JOINT_RELEASE_INTEGRATION_PASS'and not censored:
                assert record['status']=='FAILED_ORIGINAL_EVIDENCE_PRESERVED'
                assert record['events'][-1]['label']=='normalized-build'and record['events'][-1]['returncode']!=0
                assert 'Source hash differs: material'in read('proof/normalized-build.stderr').decode()
                assert all(e['returncode']==0 for e in record['events'][:-1])
            stem='proof/macro-release06-evidence/public-run';bundle='proof/macro-release06-'+record['optimization']+'/build006';material=read(bundle+'/input/native-input/material.bin')
            rows=[json.loads(line)for line in read(stem+'/daily.jsonl').splitlines()]
            native_result=json.loads(read(stem+'/RESULT.json'));last=native_result['accepted_day'];assert len(rows)==last
            if censored:assert native_result['status']=='RUNNING'and 0<last<481
            else:assert native_result['status']=='FULL_ORIGINAL_PERIOD_COMPLETED'and last==481
            assert len(native_result['day_routes'])==last and all(r['returncode']==0 and not r['censored']and r['seconds']<=r['limit_seconds']==20 for r in native_result['day_routes'])
            previous=None;origin=None;ins=[];outs=[];max_daily=0.;max_prefix=0.;max_component=0.
            for day,row in enumerate(rows,1):
                folder=stem+f'/day-{day:04d}';before=read_native(read(folder+'/native.bin-initial.bin'),material);after=read_native(read(folder+'/native.bin'),material)
                assert before['clock']==day-1 and after['clock']==day and after['sha256']==row['native_sha256']
                if previous is not None:assert before['sha256']==previous['sha256']
                else:origin=before['stock_cm']
                assert before['stocks_cm']==row['stocks_start_cm']and after['stocks_cm']==row['stocks_end_cm']
                ins.append(row['in_cm']);outs.append(row['out_cm']);daily=math.fsum([after['stock_cm'],-before['stock_cm'],-ins[-1],outs[-1]]);prefix=math.fsum([after['stock_cm'],-origin,-math.fsum(ins),math.fsum(outs)])
                c=row['components_cm'];mr=math.fsum([c[0],-c[2],-c[4],-c[5],-c[6]]);wr=math.fsum([c[1],-c[3],-c[7],c[8],c[9]])
                assert max(abs(daily),abs(prefix),abs(mr),abs(wr),abs(math.fsum(c[2:4])))<=1e-9
                max_daily=max(max_daily,abs(daily));max_prefix=max(max_prefix,abs(prefix));max_component=max(max_component,abs(mr),abs(wr));previous=after
            if censored:
                with zipfile.ZipFile(io.BytesIO(read(stem+'/latest-accepted.zip')))as c:
                    accepted=json.loads(c.read('record.json'));assert accepted['day']==last and accepted['rows']==rows and H(c.read('native.bin'))==previous['sha256']
                result.update(scope='CENSORED_ANDELST_ACCEPTED_PREFIX_ONLY',complete=False,accepted_days=last,missing_primary_days=[last+1,481],water_daily_max_cm=max_daily,water_prefix_max_cm=max_prefix,component_daily_max_cm=max_component,all_accepted_native_budgets_20_seconds=True,original_failed_role_retained=True)
                return result
            for start,end in((2,3),(232,233),(365,366),(480,481)):
                cold='proof/macro-release06-evidence/cold-'+str(start)
                assert read(cold+f'/day-{end:04d}/native.bin')==read(stem+f'/day-{end:04d}/native.bin')
                assert read(cold+'/daily.csv').splitlines()==read(stem+'/daily.csv').splitlines()[:end+1]
            refusals=json.loads(read('proof/macro-release06-evidence/preflight-refusals/RESULT.json'));assert len(refusals['cases'])==8 and all(x['returncode']!=0 and not x['output_published']for x in refusals['cases'])
            for suffix in('008', 'independent009'):
                control=json.loads(read('proof/macro-release06-evidence/accepted-output-controls'+suffix+'-'+record['optimization']+'/RESULT.json'));assert control['complete']
            result.update(scope='ANDELST_AND_EXISTING_INTERFACE_PARTS_ONLY',complete=True,days=481,water_daily_max_cm=max_daily,water_prefix_max_cm=max_prefix,component_daily_max_cm=max_component,all_own_cold_and_output_exact=True,eight_actual_refusals=True,original_failed_example_role_retained=record['status']!='SELECTED_JOINT_RELEASE_INTEGRATION_PASS')
        else:
            assert record['status']=='REPAIRED_NORMALIZED_PUBLIC_SOURCE_COLD_NEGATIVES_AND_MEASURED_SENSITIVITY_PASS'
            assert read('proof/hot/intervals.csv')==read('proof/cold/intervals.csv')
            assert read('proof/hot/interval-0002/native-final.bin')==read('proof/cold/interval-0002/native-final.bin')
            assert len(record['negatives'])==3 and all(n['refused']and not n['output_created']for n in record['negatives'])
            result.update(scope='REPAIRED_NORMALIZED_EXAMPLE',complete=True,sensitivity=record['sensitivity'],original_example_source_hashes=record['original_fixture_bytes'])
        return result

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--custody-root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();rows=[]
    for path in sorted(a.custody_root.glob('artifact-*.zip')):
        receipt=json.loads(path.with_name(path.stem+'-CUSTODY.json').read_text());assert H(path.read_bytes())==receipt['sha256'];rows.append(inspect(path))
    a.output.write_text(json.dumps(dict(status='ACTUAL_ORIGINAL_ARTIFACT_READBACK_PASS',reports=rows,artifact_count=len(rows),model_calls=0,compiler_calls=0),indent=2)+'\n');print([(r['artifact'],r['scope'],r['complete'])for r in rows])

if __name__=='__main__':main()
