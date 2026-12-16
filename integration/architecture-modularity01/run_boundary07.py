"""Actual ordinary original-reference or typed public boundary run and own cold."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import traceback
import zipfile

R=Path(__file__).resolve().parents[2]
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cache',type=Path,required=True);p.add_argument('--cases',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=('O0','O2'),required=True);p.add_argument('--bottom',type=int,choices=(2,6,7),required=True);p.add_argument('--route',choices=('reference','typed'),required=True);p.add_argument('--typed-reuse-record',type=Path);p.add_argument('--interface',choices=('typed-original-candidate-v1','typed-original-continuous-mvg-v1'),default='typed-original-candidate-v1');a=p.parse_args()
    out=a.output.resolve();out.mkdir(exist_ok=True);work=a.cache.parent;case=a.cases/('bottom'+str(a.bottom));reference=a.cache/'provider'
    sys.path.insert(0,str(R/'app/hybrid_water'))
    import daily_host as host
    from experimental_project import load
    from compiler_reuse07 import build
    project=load(case,original_output=True,time_step_policy='configured-dtmax-physical-growth-v2',tillage_reference='tillage-saturated-redistribution-reference48-v1',water_polish_policy='tillage-strict-water-1e-12-pond-jacobian48-v2')
    record={'status':'RUNNING','source_head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip(),'route':a.route,'hydraulic_interface':a.interface if a.route=='typed' else None,'bottom':a.bottom,'opt':a.opt,'events':[],'no_new_physical_formula':True,'new_authentic_field_claim':False,'original_input_change':'BBC only: bottom2 complete-v1 adds original SW2=1 constant sinusoid parameters; bottom7 changes SWBOTB only; exact hashes in BOUNDARY07_COMPLETE_INPUTS.json'}
    def save():(out/'BOUNDARY07.json').write_text(json.dumps(record,indent=2)+'\n')
    save()
    try:
        if a.route=='reference':baseline=work/('arch-mod02-public-composition-'+a.opt)/'build';receipt=R/'integration/architecture-modularity01'/('PUBLIC_COMPOSITION_'+a.opt+'_RAW.json');kwargs={}
        else:
            baseline=work/('arch-mod06-public-'+a.opt)/'floor-final/bundle';receipt=R/'integration/architecture-modularity01'/('PRIVATE06_FINAL_PUBLIC_'+a.opt+'_RAW.json')
            kwargs={'interface':a.interface,'typed_reuse':a.typed_reuse_record or work/('arch-mod06-private-owner-'+a.opt)/'qualified-final-closure/ORIGINAL_TYPED_CLOSURE.json'}
        tick=time.monotonic();bundle=out/'bundle'
        donor,kernel,actual_case,inputs,identity=build(reference,bundle,a.opt,project,baseline,receipt,**kwargs)
        binding=host.checkpoint_identity(inputs,identity,project=project,budget_retry=True,shared_pond_transfer=False,refresh_macro_final=False)
        meta={'project':{'case':project.case,'model':project.model,'start_date':project.start_date,'nodes':project.nodes,'water_tolerance':project.water_tolerance},'inputs':inputs,'identity':identity,'binding':binding,'executable_sha256':{'donor':H(donor),'kernel':H(kernel)}}
        (bundle/'BUILD.json').write_text(json.dumps(meta,indent=2)+'\n');record['actual_build_seconds']=time.monotonic()-tick;save()
        def run(label,extra):
            command=[sys.executable,'-B',str(R/'tools/solute/run_water.py'),'--model',project.model,'--experimental-project',str(case),'--original-output','--reference-work',str(reference),'--experimental-time-step-policy',project.time_step_policy,'--experimental-tillage-reference',project.tillage_reference,'--experimental-water-polish-policy',project.water_polish_policy,'--build-bundle',str(bundle),'--output',str(out/label),'--timeout-seconds','20',*map(str,extra)]
            if a.route=='typed':command+=['--experimental-hydraulic-interface',a.interface]
            tick=time.monotonic()
            with (out/(label+'.stdout')).open('wb') as stdout,(out/(label+'.stderr')).open('wb') as stderr:q=subprocess.run(command,cwd=R,stdout=stdout,stderr=stderr,timeout=60,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'})
            record['events'].append({'label':label,'argv':command,'returncode':q.returncode,'seconds':time.monotonic()-tick});save()
            assert q.returncode==0,(label,q.returncode)
            result=json.loads((out/label/'RESULT.json').read_text());assert result['first_refusal'] is None
            assert result['committed_days']==result['requested_days']-(result['origin_day'] or 0)
        run('direct',['--days',35,'--checkpoint-at',35]);run('prefix',['--days',2,'--checkpoint-at',2])
        origin=out/'prefix/accepted-column-1-day-2.zip';before=H(origin)
        run('cold',['--days',35,'--checkpoint-at',35,'--restart',origin,'--restart-day',2]);assert H(origin)==before
        with zipfile.ZipFile(out/'direct/accepted-column-1-day-35.zip') as x,zipfile.ZipFile(out/'cold/accepted-column-1-day-35.zip') as y:assert all(x.read(n)==y.read(n) for n in host.CHECKPOINT_FILES)
        record.update(status='ACTUAL_BOUNDARY35_AND_OWN_COLD_PASS',complete_native_direct_cold_byte_exact=True)
    except Exception as error:
        record.update(status='ACTUAL_BOUNDARY_FAILURE_RETAINED',error=repr(error),traceback=traceback.format_exc());raise
    finally:save()
    print(record['route'],a.opt,a.bottom,record['status'])

if __name__=='__main__':main()
