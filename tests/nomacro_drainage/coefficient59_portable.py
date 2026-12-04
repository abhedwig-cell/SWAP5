"""Fresh original Ubuntu provider and eight bounded calendar59 compositions."""
from pathlib import Path
from contextlib import ExitStack
import argparse,hashlib,json,os,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from coefficient59_source_snapshot import capture
import user_prepare
DATA='01378c3eb2820d786dfc86f440bd2a5611bacc03'
STEM='COEFFICIENT59_INITIAL_ORIGINAL_INPUTS_SOURCE_REFUSALS_AND_INHERITANCE_RAW_V1'
H=lambda b:hashlib.sha256(b).hexdigest()


def main():
    p=argparse.ArgumentParser();p.add_argument('--optimization',choices=('O0','O2'),required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()
    assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
    a.output.mkdir();q=dict(status='RUNNING_FRESH_PORTABLE_CALENDAR59_QUALIFICATION',actual_source=head,optimization=a.optimization,commands=[],old_qualified_full_periods_reexecuted=0,historical_field_data_claimed=False,canonical_admission=False)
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
        workflow='.github/workflows/nomacro-external-coefficient59.yml';assert workflow in os.environ['GITHUB_WORKFLOW_REF']
        (a.output/'actual-workflow.yml').write_bytes((R/workflow).read_bytes());(a.output/'actual-source.txt').write_text(head+'\n',encoding='utf8')
        source=a.output/'source';source.mkdir();capture(R,head,source/'actual-producer-source.zip',source/'actual-producer-source-inventory.json')
        inputs=a.output/'inputs';inputs.mkdir();prefix='original-inputs-v1/'
        with ExitStack() as stack:
            archive=Archive(GitArchiveSource(R,DATA),STEM,stack);raw=archive.get(prefix+'SOURCE.json');manifest=json.loads(raw);(inputs/'SOURCE.json').write_bytes(raw)
            for row in manifest['rows']:
                for name,digest in row['inventory'].items():
                    raw=archive.get(prefix+row['name']+'/'+name);assert H(raw)==digest;path=inputs/row['name']/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
        assert len(manifest['rows'])==8;q['original_input_data']=DATA;q['actual_original_input_manifest_sha256']=H((inputs/'SOURCE.json').read_bytes());save()
        builds=a.output/'builds';builds.mkdir()
        run([sys.executable,'-B',R/'tests/nomacro_drainage/coefficient59_qualification.py','--inputs',inputs,'--reference-work',provider,'--build',builds,'--output',a.output/'qualification','--optimization',a.optimization],'qualification',3300)
        q['status']='FRESH_PORTABLE_CALENDAR59_EIGHT_FOURDAY_NATIVE_PUBLIC_QUALIFICATION_PASS_NOT_ADMITTED'
    except Exception as error:q.update(status='FAILED_PORTABLE_CALENDAR59_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
    finally:save()
    print(q['status'],flush=True)


if __name__=='__main__':main()
