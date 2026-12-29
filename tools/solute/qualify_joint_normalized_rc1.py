"""Complete only the repaired example and focused interval sensitivity.

No Andelst or nonmacro primary period is executed by this supplemental gate.
"""
import argparse,copy,hashlib,json,math,os,subprocess,sys,time,traceback,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'app/hybrid_water'))
from source_identity import source_commit
from macro_project08 import load_project,verify_bundle,run_project
from macro_inventory_general07 import read_inventory
H=lambda b:hashlib.sha256(b).hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--opt',choices=('O0','O2'),required=True);p.add_argument('--reuse-record',type=Path)
    a=p.parse_args();out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
    q=dict(status='RUNNING',source_commit=source_commit(ROOT),optimization=a.opt,events=[],old_primary_periods_reexecuted=0)
    def save():(out/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n')
    def call(label,args):
        cmd=[sys.executable,'-B',str(ROOT/'tools/solute/run_water.py'),*map(str,args)];t=time.monotonic()
        r=subprocess.run(cmd,cwd=ROOT,capture_output=True,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'})
        (out/(label+'.stdout')).write_bytes(r.stdout);(out/(label+'.stderr')).write_bytes(r.stderr)
        q['events'].append(dict(label=label,command=cmd,returncode=r.returncode,seconds=time.monotonic()-t));save()
        if r.returncode:raise RuntimeError(label+' '+r.stderr.decode(errors='replace')[-1800:])
    try:
        project=ROOT/'integration/release-consolidation01/examples/macro-normalized/project.json'
        bundle=out/'build';build=['--macro-v5-project','--build-only','--input',project,'--output',bundle,'--kernel-opt',a.opt]
        if a.reuse_record:build+=['--reuse-record',a.reuse_record]
        call('build',build)
        call('hot',['--macro-v5-project','--build-bundle',bundle,'--output',out/'hot'])
        call('cold',['--macro-v5-project','--build-bundle',bundle,'--restart',out/'hot/accepted-interval-1.zip','--output',out/'cold'])
        assert(out/'hot/intervals.csv').read_bytes()==(out/'cold/intervals.csv').read_bytes()
        assert(out/'hot/accepted-history.json').read_bytes()==(out/'cold/accepted-history.json').read_bytes()
        assert(out/'hot/interval-0002/native-final.bin').read_bytes()==(out/'cold/interval-0002/native-final.bin').read_bytes()
        meta,data,exe=verify_bundle(bundle)
        histories={}
        def observe(folder,last,typed):
            rows=json.loads((folder/'accepted-history.json').read_text())
            # The public history is a list of actual accepted rows.
            if isinstance(rows,dict):rows=rows['rows']
            residuals=[]
            for row in rows:
                residuals.append(abs(math.fsum([sum(row['stocks_end_cm']),-sum(row['stocks_start_cm']),-row['in_cm'],row['out_cm']])))
                assert residuals[-1]<=1e-9
            native=(folder/f'interval-{last:04d}/native-final.bin').read_bytes()
            inventory=read_inventory(native,typed)
            return dict(intervals=last,inventory=inventory,maximum_independent_interval_water_cm=max(residuals),rows=rows)
        histories['1']=observe(out/'hot',2,data['typed'])
        # Preserve source bytes of all unchanged inputs; only fixed subdivision
        # of the same two forcing intervals changes.
        for factor in(2,4):
            case=out/('subdivision-'+str(factor));case.mkdir();original=load_project(project)
            for name,body in original['sources'].items():
                if name!='project.json':(case/name).write_bytes(body)
            document=copy.deepcopy(original['document']);forcing=copy.deepcopy(original['documents']['forcing']);forcing['intervals']=[]
            for row in original['intervals']:
                dt=(row['t1_day']-row['t0_day'])/factor
                for i in range(factor):forcing['intervals'].append(dict(row,t0_day=row['t0_day']+dt*i,t1_day=row['t0_day']+dt*(i+1)))
            body=(json.dumps(forcing,indent=2)+'\n').encode();name=document['inputs']['forcing']['path'];(case/name).write_bytes(body);document['inputs']['forcing']['sha256']=H(body)
            document['provenance']['reference']='Fixed subdivision x'+str(factor)+' of original manufactured verification pulse; not field data'
            (case/'project.json').write_text(json.dumps(document,indent=2)+'\n')
            target=out/('build-'+str(factor));call('build-refine-'+str(factor),['--macro-v5-project','--build-only','--input',case/'project.json','--output',target,'--kernel-opt',a.opt,'--reuse-record',bundle/'native-build/BUILD.json'])
            folder=out/('refine-'+str(factor));call('run-refine-'+str(factor),['--macro-v5-project','--build-bundle',target,'--output',folder]);_,typed,_=verify_bundle(target)
            histories[str(factor)]=observe(folder,2*factor,typed['typed'])
        inventories={key:value['inventory']['stocks_cm']for key,value in histories.items()}
        sensitivity=dict(stock_end_cm=inventories,max_stock_delta_1_to_2_cm=max(abs(x-y)for x,y in zip(inventories['1'],inventories['2'])),max_stock_delta_2_to_4_cm=max(abs(x-y)for x,y in zip(inventories['2'],inventories['4'])),scope='Measured fixed-forcing interval sensitivity, no universal temporal order or field uncertainty claim')
        negatives=[]
        with zipfile.ZipFile(out/'hot/accepted-interval-1.zip')as z:native=z.read('native.bin');record=json.loads(z.read('record.json'))
        for label,change in [('wrong-binding',lambda d:d.update(binding='0'*64)),('wrong-clock',lambda d:d['rows'][0].update(t1_day=.002)),('false-cumulative-water',lambda d:d.update(total_in_cm=d['total_in_cm']+1.0))]:
            bad=copy.deepcopy(record);change(bad);path=out/(label+'.zip')
            with zipfile.ZipFile(path,'x')as z:z.writestr('native.bin',native);z.writestr('record.json',json.dumps(bad))
            target=out/(label+'-output')
            try:run_project(bundle,target,2,path)
            except(ValueError,KeyError,TypeError)as error:negatives.append(dict(label=label,refused=True,error=str(error),output_created=target.exists()))
            else:raise AssertionError(label+' accepted')
            assert not target.exists()
        q.update(status='REPAIRED_NORMALIZED_PUBLIC_SOURCE_COLD_NEGATIVES_AND_MEASURED_SENSITIVITY_PASS',histories=histories,sensitivity=sensitivity,negatives=negatives,original_fixture_bytes={n:H(b)for n,b in data['sources'].items()},field_qualification=False)
    except Exception as error:q.update(status='FAILED_ORIGINAL_EVIDENCE_PRESERVED',error=repr(error),traceback=traceback.format_exc());raise
    finally:save()
    print(q['status'],flush=True)

if __name__=='__main__':main()
