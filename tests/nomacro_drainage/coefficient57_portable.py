"""Fresh original Ubuntu provider and seven affected process57 compositions."""
from pathlib import Path
from contextlib import ExitStack
import argparse,hashlib,json,os,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from coefficient57_source_snapshot import capture
import user_prepare
DATA='6350ed702f2dd5828b6f4322364eb33c3e3db857'
STEM='COEFFICIENT57_ORIGINAL_INITIALIZER_SHORT_MODELS_NATIVE_CONTROLS_AND_FAILURES_RAW_V1'
H=lambda b:hashlib.sha256(b).hexdigest()


def main():
    p=argparse.ArgumentParser();p.add_argument('--optimization',choices=('O0','O2'),required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()
    assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
    a.output.mkdir();q=dict(status='RUNNING_FRESH_PORTABLE_PROCESS57_QUALIFICATION',actual_source=head,optimization=a.optimization,commands=[],old_qualified_full_periods_reexecuted=0,historical_field_data_claimed=False,canonical_admission=False)
    save=lambda:(a.output/'PORTABLE.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8')
    def run(command,label,timeout):
        item=dict(command=list(map(str,command)),role=label);q['commands'].append(item);started=time.perf_counter();save()
        try:
            with (a.output/(label+'.stdout')).open('xb') as out,(a.output/(label+'.stderr')).open('xb') as err:
                result=subprocess.run(item['command'],cwd=R,stdout=out,stderr=err,timeout=timeout)
            item['returncode']=result.returncode;result.check_returncode()
        finally:item['seconds']=time.perf_counter()-started;save()
    save()
    try:
        provider=a.output/'original-provider';prepared=user_prepare.prepare(provider);assert prepared['original_model_executions']==0;user_prepare.validate(provider)
        q['actual_PREPARED_sha256']=H((provider/'PREPARED.json').read_bytes())
        workflow='.github/workflows/nomacro-external-coefficient57.yml';assert workflow in os.environ['GITHUB_WORKFLOW_REF']
        (a.output/'actual-workflow.yml').write_bytes((R/workflow).read_bytes());(a.output/'actual-source.txt').write_text(head+'\n',encoding='utf8')
        source=a.output/'source';source.mkdir();capture(R,head,source/'actual-producer-source.zip',source/'actual-producer-source-inventory.json')
        inputs=a.output/'inputs';inputs.mkdir();prefix='work/evidence/coefficient57-inputs-v3/'
        with ExitStack() as stack:
            archive=Archive(GitArchiveSource(R,DATA),STEM,stack);raw=archive.get(prefix+'SOURCE.json');manifest=json.loads(raw);(inputs/'SOURCE.json').write_bytes(raw)
            for row in manifest['rows']:
                for name,digest in row['inventory'].items():
                    raw=archive.get(prefix+row['name']+'/'+name);assert H(raw)==digest;path=inputs/row['name']/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
        assert len(manifest['rows'])==7;q['original_input_data']=DATA;q['actual_original_input_manifest_sha256']=H((inputs/'SOURCE.json').read_bytes());save()
        for index,name in enumerate(('closed-constant-explicit-mean1-age','groundwater-explicit-numerical-mean5-age')):
            row=next(row for row in manifest['rows'] if row['name']==name);build=a.output/('component-build-'+str(index));build.mkdir()
            run([sys.executable,'-B',R/'tests/nomacro_drainage/coefficient57_age_component.py','--provider',provider,'--inputs',inputs/name,'--build',build,'--output',a.output/('component-'+str(index)),'--optimization',a.optimization,'--expected-age',str(row['controlled_initial_age_days']),'--fresh-source-provider'],'component-'+str(index),240)
        builds=a.output/'builds';builds.mkdir()
        run([sys.executable,'-B',R/'tests/nomacro_drainage/coefficient57_qualification.py','--inputs',inputs,'--reference-work',provider,'--build',builds,'--output',a.output/'qualification','--optimization',a.optimization],'qualification',3300)
        q['status']='FRESH_PORTABLE_PROCESS57_SEVEN_FULL35_AND_NATIVE_PUBLIC_QUALIFICATION_PASS_NOT_ADMITTED'
    except Exception as error:q.update(status='FAILED_PORTABLE_PROCESS57_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
    finally:save()
    print(q['status'],flush=True)


if __name__=='__main__':main()
