"""Targeted original Ubuntu object witnesses; never re-run the primary cases."""
from contextlib import ExitStack
from pathlib import Path,PurePosixPath
import argparse,hashlib,json,subprocess,sys,time,traceback,zipfile
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'tests/nomacro_drainage'))
from mean7_constituents61_retained import ubuntu,DATA
from mean7_constituents61_host_science import CASES,PRODUCERS
from mean7_constituents61_native_law_science import law
from coefficient59_source_snapshot import capture
H=lambda b:hashlib.sha256(b).hexdigest()


def main():
    p=argparse.ArgumentParser();p.add_argument('--optimization',choices=('O0','O2'),required=True)
    for key in ('work','output'):p.add_argument('--'+key,type=Path,required=True)
    a=p.parse_args();a.work.mkdir();a.output.mkdir()
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()
    assert not subprocess.check_output(['git','status','--porcelain=v1'],cwd=R)
    q=dict(status='RUNNING_TARGETED_UBUNTU_NATIVE_THETA_OBJECT_WITNESS',actual_source=head,
        actual_original_artifact_source=PRODUCERS['linux'],actual_original_artifact_data=DATA,optimization=a.optimization,
        physical_model_days=0,primary_periods_reexecuted=0,contexts=[],canonical_admission=False)
    save=lambda:(a.output/'RESULT.json').write_bytes(json.dumps(q,indent=2).encode()+b'\n');save();started=time.perf_counter()
    try:
        source=a.output/'source';source.mkdir();capture(R,head,source/'actual-producer-source.zip',source/'actual-producer-source-inventory.json',scopes=('app','src','tools','tests'))
        original=a.work/'original-retained';original.mkdir()
        with ExitStack() as stack:
            archive=ubuntu(R,a.optimization,stack)
            q['original_artifact_archive_sha256']=archive.record['sha256'];q['original_artifact_manifest_sha256']=archive.manifest_sha256
            names=[]
            for name in archive.names:
                path=PurePosixPath(name);assert not path.is_absolute() and '..' not in path.parts
                selected=name.startswith(('original-provider/','inputs/')) or any(name.startswith('builds/'+case+'/bundle/') for case in CASES)
                selected |= any(name=='qualification/'+case+'-profile/RESULT.json' or name in ['qualification/'+case+'-profile/trajectory/accepted-column-1-day-'+str(day)+'.zip' for day in (1,2,4)] for case in CASES)
                if selected:
                    raw=archive.get(name);dest=original/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw);names.append(dict(path=name,sha256=H(raw),bytes=len(raw)))
            assert names;q['retained_original_member_inventory']=names;save()
        for case in CASES:
            work=a.work/('probe-'+case);work.mkdir();output=a.output/case
            cmd=[sys.executable,'-B',R/'tests/nomacro_drainage/mean7_constituents61_native_theta_probe.py','--inputs',original/'inputs'/case,
                '--reference-work',original/'original-provider','--build',original/'builds'/case/'bundle','--profile',original/'qualification'/(case+'-profile'),
                '--work',work,'--output',output]
            with (a.output/(case+'.stdout')).open('xb') as stdout,(a.output/(case+'.stderr')).open('xb') as stderr:
                subprocess.run(list(map(str,cmd)),cwd=R,stdout=stdout,stderr=stderr,check=True,timeout=90)
            raw=(output/'RESULT.json').read_bytes();value=json.loads(raw);assert value['status']=='REAL_ORIGINAL_RESTORED_NATIVE_THETA_DZ_READ_ONLY_WITNESS_PASS_ZERO_MODEL_DAYS'
            meta=json.loads((original/'builds'/case/'bundle/BUILD.json').read_bytes());inputs={n:(original/'inputs'/case/n).read_bytes() for n in meta['inputs']};observations=[]
            for day in (1,2,4):
                witness=(output/('day-'+str(day))/'original/native-theta-dz-witness.bin').read_bytes()
                with zipfile.ZipFile(original/'qualification'/(case+'-profile')/'trajectory'/f'accepted-column-1-day-{day}.zip') as z:
                    native=z.read('macro.bin');end=z.read('result.end');row=json.loads(z.read('checkpoint.json'))['receipt']
                observations.append(dict(day=day,**law(witness,native,end,inputs,row)))
            compiled=output/'actual-compiled-probe';compiled.mkdir()
            for path in work.iterdir():
                if path.is_file():(compiled/path.name).write_bytes(path.read_bytes())
            q['contexts'].append(dict(name=case,actual_original_probe_source=value['actual_observer'],actual_probe_build_sha256=value['actual_BUILD_sha256'],probe_result_sha256=H(raw),observations=observations));save()
            print('TARGETED_ZERO_DAY_UBUNTU_NATIVE_LAW_PASS',a.optimization,case,flush=True)
        assert len(q['contexts'])==6
        q.update(status='SIX_ORIGINAL_UBUNTU_OBJECT_NATIVE_THETA_AND_POINTWISE_CDE_AGE_LAWS_PASS_ZERO_MODEL_DAYS',Fortran_compiler_commands=12,native_initializations=18,physical_model_days=0)
    except Exception as error:q.update(status='FAILED_TARGETED_UBUNTU_NATIVE_CONSTITUTIVE_WITNESS_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
    finally:q['seconds']=time.perf_counter()-started;save()
    print(q['status'],flush=True)


if __name__=='__main__':main()
