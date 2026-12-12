"""Original ReadSWAP/tillage-only probes; no full crop reader or coupled period."""
from contextlib import ExitStack
from pathlib import Path
import argparse,hashlib,json,shutil,subprocess,time
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from tillage_weather54_materialize import PARENT
R=Path(__file__).resolve().parents[2]
H=lambda raw:hashlib.sha256(raw).hexdigest()


def main():
 p=argparse.ArgumentParser()
 for key in ['inputs','output','work']:p.add_argument('--'+key,type=Path,required=True)
 p.add_argument('--expected-head',required=True);a=p.parse_args()
 git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 assert git('rev-parse','HEAD').decode().strip()==a.expected_head and not git('status','--porcelain=v1','--untracked-files=all','--ignored')
 assert not git('diff','--name-only',PARENT,'HEAD','--','app','src','tools','reference')
 a.output.mkdir();fixture=json.loads((a.inputs/'SOURCE.json').read_bytes());records=[]
 assert fixture['original_weather_and_rainfall_bytes_unchanged'] and fixture['calendar_start']=='2002-05-01'
 q=dict(status='RUNNING_ORIGINAL54_READSWAP_TILLAGE_INPUT_DISCOVERY',actual_observer_source=a.expected_head,source_parent=PARENT,fixture_SOURCE_sha256=H((a.inputs/'SOURCE.json').read_bytes()),records=records,original_dynamic_model_days=0,compiler_executions=0,full_crop_RDSDOR_reader_exercised=False,excluded_tillage9_model_periods=0,canonical_admission=False)
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8')
 with ExitStack() as stack:
  original=Archive(GitArchiveSource(R,PARENT),'TILLAGE49_REAL_ORIGINAL_INTERIOR_DEPTH_COMPONENT_DISCOVERY_RAW_V1',stack)
  for opt in ['O0','O2']:
   build=a.work/('tillage50-original-inline-boundary-'+opt+'-v1');exe=build/'depth49.exe';prefix='work/tillage49-original-depth-discovery-'+opt+'-v1/'
   assert exe.read_bytes()==original.get(prefix+'depth49.exe') and (build/'BUILD.json').read_bytes()==original.get(prefix+'BUILD.json')
   for row in fixture['rows']:
    mode=row['mode'];source=a.inputs/mode;out=a.output/(opt+'-'+mode);out.mkdir()
    for name,digest in row['inventory'].items():
     raw=(source/name).read_bytes();assert H(raw)==digest;target=out/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
    started=time.perf_counter();error=None;censored=False
    try:
     run=subprocess.run([str(exe)],cwd=out,capture_output=True,timeout=60);stdout,stderr,code=run.stdout,run.stderr,run.returncode
    except subprocess.TimeoutExpired as exc:stdout,stderr,code=exc.stdout or b'',exc.stderr or b'',None;error=repr(exc);censored=True
    (out/'original.stdout').write_bytes(stdout);(out/'original.stderr').write_bytes(stderr)
    accepted=code==0 and b'DEPTH49_INITIALIZED' in stdout and b'NO_DYNAMIC_SWAP_TASK_OR_MODEL_PERIOD_EXECUTED' in stdout;density=sum(line.startswith(b'DEPTH49_DENSITY ') for line in stdout.splitlines())
    if accepted:assert density==35
    records.append(dict(optimization=opt,mode=mode,original_reader_accepted=accepted,original_returncode=code,component_censored=censored,error=error,original_reader_scope='READSWAP_AND_TILLAGE_ONLY_NOT_FULL_CROP_RDSDOR_READER',actual_original_binary_producer='ff73aab35aaba5b43a6caad8d627e259248af1c9',actual_original_binary_sha256=H(exe.read_bytes()),actual_original_BUILD_sha256=H((build/'BUILD.json').read_bytes()),original_density_observations=density,input_inventory=row['inventory'],stdout_sha256=H(stdout),stderr_sha256=H(stderr),seconds=time.perf_counter()-started));save()
    for name,digest in row['inventory'].items():assert H((source/name).read_bytes())==digest
    print('ORIGINAL54_READSWAP_TILLAGE',opt,mode,accepted,code,density,flush=True)
 q.update(status='SIX_ORIGINAL54_READSWAP_TILLAGE_INPUT_PROBES_TERMINAL_NO_DYNAMIC_QUALIFICATION',accepted_original_component_initializations=sum(v['original_reader_accepted'] for v in records),original_density_observations=sum(v['original_density_observations'] for v in records));save()
 assert git('rev-parse','HEAD').decode().strip()==a.expected_head and not git('status','--porcelain=v1','--untracked-files=all','--ignored')


if __name__=='__main__':main()
