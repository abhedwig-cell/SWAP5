"""Independent original HTTP native reads, without compiler/model repetition."""
import argparse,contextlib,copy,hashlib,io,json,subprocess,sys,zipfile
from pathlib import Path,PurePosixPath
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science70.read_joint import main as fresh_read
from tests.nomacro_science70.native_run import git_batch,tree,BASE,CHANGED
from tests.nomacro_science70.source_inverse import inverse
H=lambda b:hashlib.sha256(b).hexdigest();ACTORS={48783864128:'76fce57a8088c97e2366ea31e9118bf65505a9b2'}
CASES=['zero','cycle']

def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def main(cache,output):
    actual=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
    manifest=json.loads((cache/'DOWNLOAD_MANIFEST.json').read_bytes());runs=json.loads((cache/'ORIGINAL_RUNS70.json').read_bytes())['workflow_runs'];jobs=json.loads((cache/'ORIGINAL_JOBS70.json').read_bytes())['jobs']
    assert len(runs)==1 and {r['id'] for r in runs}==set(ACTORS)
    for run in runs:
        assert run['head_sha']==ACTORS[run['id']] and run['status']=='completed'
        assert run['conclusion']=='success'
    assert len(jobs)==4 and all(j['run_id'] in ACTORS and j['status']=='completed' for j in jobs)
    failed=[j for j in jobs if j['conclusion']=='failure']
    assert not failed
    selected_jobs=[j for j in jobs if j['conclusion']=='success'];assert len(selected_jobs)==4
    assert len(manifest['artifacts'])==4
    old=tree(BASE)
    for actor in ACTORS.values():
        now=tree(actor)
        for path in CHANGED:assert inverse(path,git('show',actor+':'+path))==git('show',BASE+':'+path)
        for path,entry in old.items():
            if path not in CHANGED:assert now.get(path)==entry,('Changed admitted source',actor,path)
    rows=[];hosts={};counts=dict(accepted=0,water_refusal=0,late_heat_refusal=0,native_refusal=0)
    for artifact in manifest['artifacts']:
        run_id=artifact['workflow_run']['id'];actor=ACTORS[run_id]
        assert artifact['workflow_run']['head_sha']==actor and not artifact['expired']
        expected_host='windows-latest' if 'windows-latest' in artifact['name'] else 'ubuntu-latest'
        assert expected_host in artifact['name']
        expected_opt='O0' if artifact['name'].endswith('-O0') else 'O2'
        assert sum(j['name']=='single-volume ('+expected_host+', '+expected_opt+')' and j['run_id']==run_id for j in selected_jobs)==1
        raw=(cache/(str(artifact['id'])+'.zip')).read_bytes();assert len(raw)==artifact['size_in_bytes'] and H(raw)==artifact['digest'][7:]
        destination=cache/'materialized'/str(artifact['id']);destination.mkdir(parents=True,exist_ok=True);pins={}
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            assert z.testzip() is None
            for entry in z.infolist():
                path=PurePosixPath(entry.filename);assert not path.is_absolute() and '..' not in path.parts and '\\' not in entry.filename and ':' not in entry.filename
                if entry.is_dir():continue
                body=z.read(entry.filename);target=destination.joinpath(*path.parts);target.parent.mkdir(parents=True,exist_ok=True)
                if target.exists():assert target.read_bytes()==body,('Changed original materialization',entry.filename)
                else:target.write_bytes(body)
                pins[entry.filename]=dict(bytes=len(body),sha256=H(body))
        source=json.loads((destination/'SOURCE70.json').read_bytes());result=json.loads((destination/'RESULT_NATIVE70.json').read_bytes())
        assert source['actual_source']==result['actual_source']==actor and source['qualified_local_model_exact']
        for path,body in git_batch(actor,list(source['source_snapshot_sha256'])).items():
            assert (destination/'SOURCE_SNAPSHOT'/path).read_bytes()==body and H(body)==source['source_snapshot_sha256'][path]
        compiled=destination/'compiled';build=json.loads((compiled/'zero/BUILD.json').read_bytes())
        assert build['actual_source']==actor and build['reused_core_objects']==0 and len([e for e in build['events'] if e['kind']=='compile'])==35
        reports={}
        for case in CASES:
            for n in [1,2]:
                target=output.parent/f'HTTP{artifact["id"]}_{case}_N{n}_FRESH_READ70.json'
                with contextlib.redirect_stdout(io.StringIO()):fresh_read(compiled/case,target,n)
                report=json.loads(target.read_bytes());producer=json.loads((destination/f'PRODUCER_READ_{case}_N{n}.json').read_bytes());a=copy.deepcopy(report);b=copy.deepcopy(producer)
                assert a.pop('actual_reader')==actual and b.pop('actual_reader')==actor and a==b
                reports[case+'/N'+str(n)]=report
                for key,value in report['counts'].items():counts[key]+=value
        host='windows' if 'windows-latest' in artifact['name'] else 'ubuntu';opt=result['optimization'];assert opt in ['O0','O2'] and opt not in hosts.setdefault(host,{})
        hosts[host][opt]=destination;rows.append(dict(artifact=artifact,reports=reports,actual_member_sha256=pins))
    assert set(hosts)=={'windows','ubuntu'};frame_pairs={}
    for host,variants in hosts.items():
        assert set(variants)=={'O0','O2'};pairs={}
        for case in CASES:
            for n in [1,2]:
                root=variants['O0']/'compiled'/case/('N'+str(n))
                for path in root.rglob('*.bin'):
                    raw=path.read_bytes();assert raw==(variants['O2']/path.relative_to(variants['O0'])).read_bytes(),(host,case,n,path)
                    pairs[case+'/N'+str(n)+'/'+path.relative_to(root).as_posix()]=H(raw)
        assert len(pairs)==556;frame_pairs[host]=pairs
    assert counts==dict(accepted=144,water_refusal=144,late_heat_refusal=144,native_refusal=224)
    assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
    features={k:sum(report['features'][k] for row in rows for report in row['reports'].values()) for k in rows[0]['reports']['zero/N1']['features']}
    assert features==dict(root_active_rows=40,irrigation_active_rows=40,drainage_active_rows=40,bare_evaporation_rows=32,incoming_source_donor_refusals=40,root_input_refusals=288)
    r=dict(status='NATIVE_FOUR_BOUNDED_DISTRIBUTED_WATER_FULL_WARM_ENERGY_INDEPENDENTLY_READ',actual_native_actors=ACTORS,actual_reader=actual,routes=rows,counts=counts,features=features,
           actual_component_processes=32,native_distinct_malformed_inputs_summed_per_case=sum(report['native_distinct_malformed_inputs'] for row in rows for report in row['reports'].values()),
           O0_O2_full_native_frame_pairs=frame_pairs,full_own_native_bytes=[728,816],all_own_cold_exact=True,
           O0_O2_full_native_exact_on_each_host=True,cross_host_native_equality_claimed=False,native_four_bounded_distributed_ports_qualified=True,
           root_biology_or_plant_private_state_qualified=False,original_B1_heat_defect_established=False,whole_SWAP_energy_qualified=False,universal_private_rollback_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0,
           reader_model_executions=0,reader_compiler_executions=0)
    output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k not in ['routes','O0_O2_full_native_frame_pairs']}))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.cache,a.output)
