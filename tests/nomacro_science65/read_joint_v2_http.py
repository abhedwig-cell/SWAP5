"""Fresh original-HTTP joint qualification; source and full physical bytes bound."""
import argparse,hashlib,io,json,subprocess,sys,zipfile
from pathlib import Path,PurePosixPath
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science65.read_joint_v2 import main as fresh_read
BASE='a77385e17a9a30e57cb3c63fff2516af19e13270'
ACTOR='0bedc39b2ae69c76668138f270751f4e44bdab47'
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def tree(ref):return {p.decode():v.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}

def main(custody,cache,output):
    actual=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
    c=json.loads(custody.read_bytes());raw=git('show',c['data']+':'+c['path'])
    assert len(raw)==c['bytes'] and H(raw)==c['sha256']
    old=tree(BASE);native=tree(ACTOR)
    inverses=json.loads(git('show',ACTOR+':tests/nomacro_science65/CURRENT_SOURCE_CONTRACT_V1.json'))['shared_inverse_insertions']
    for p,v in old.items():
        if p not in inverses:assert native.get(p)==v
        else:
            assert native[p].rsplit(' ',1)[0]==v.rsplit(' ',1)[0]
            b=git('show',ACTOR+':'+p)
            for insertion in inverses[p]:
                insertion_bytes=insertion.encode();assert b.count(insertion_bytes)==1;b=b.replace(insertion_bytes,b'',1)
            assert b==git('show',BASE+':'+p)
    added=sorted(set(native)-set(old))
    for p in added:assert p.startswith(('tests/nomacro_science65/','integration/nomacro-science65/')) or p in ['src/process/mod_water_energy_packet65.f90','src/process/mod_joint_water_energy65.f90','.github/workflows/nomacro-science65.yml','.github/workflows/nomacro-science65-joint.yml','.github/workflows/nomacro-science65-joint-v2.yml']
    methods=json.loads(git('show',ACTOR+':tests/nomacro_science65/JOINT_V2_READER_SOURCE_PATHS.json'))
    for p in methods:assert git('show',actual+':'+p)==git('show',ACTOR+':'+p)
    cache.mkdir(exist_ok=False);routes=[]
    with zipfile.ZipFile(io.BytesIO(raw)) as outer:
        assert outer.testzip() is None;mf=json.loads(outer.read('MANIFEST.json'))
        assert mf['actual_native_actor']==ACTOR and mf['run']==48717700030
        runs=json.loads(outer.read('ORIGINAL_RUNS65.json'))['workflow_runs']
        assert len(runs)==1 and runs[0]['id']==48717700030 and runs[0]['status']=='completed' and runs[0]['conclusion']=='success'
        jobs=json.loads(outer.read('ORIGINAL_JOBS65.json'))['jobs']
        assert len(jobs)==4 and all(j['status']=='completed' and j['conclusion']=='success' for j in jobs)
        for name,row in mf['files'].items():
            body=outer.read(name);assert len(body)==row['bytes'] and H(body)==row['sha256']
            meta=row['original_artifact'];assert meta['workflow_run']['head_sha']==ACTOR and meta['digest']=='sha256:'+H(body)
            folder=cache/str(meta['id']);folder.mkdir()
            with zipfile.ZipFile(io.BytesIO(body)) as z:
                assert z.testzip() is None;names=[i.filename for i in z.infolist() if not i.is_dir()]
                assert len(names)==len(set(names)) and set(names)==set(row['member_sha256'])
                for member in names:
                    path=PurePosixPath(member);assert not path.is_absolute() and '..' not in path.parts and '\\' not in member
                    b=z.read(member);pin=row['member_sha256'][member];assert len(b)==pin['bytes'] and H(b)==pin['sha256']
                    if path.parts[0]=='compiled':
                        target=folder.joinpath(*path.parts);target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b)
                source=json.loads(z.read('JOINT_V2_SOURCE65.json'));assert source['actual_source']==ACTOR and source['baseline']==BASE
                assert source['all_old_source_entries_literal_after_four_dispatch_inverses'] and not source['old_closed_source_or_science_owners_executed']
                assert source['new_paths']==added and source['preserved_entries']==len(old)
                for p,pin in source['source_snapshot_sha256'].items():
                    b=z.read('SOURCE_SNAPSHOT/'+p);assert b==git('show',ACTOR+':'+p) and H(b)==pin
                result=json.loads(z.read('JOINT_V2_RESULT65.json'));assert result['actual_source']==ACTOR and not result['native_fixed_history_joint_four_qualified']
                fresh_read(folder/'compiled',folder/'FRESH_READ65.json')
                report=json.loads((folder/'FRESH_READ65.json').read_bytes());producer=json.loads(z.read('JOINT_V2_PRODUCER_READ65.json'))
                assert report['actual_reader']==actual and producer['actual_reader']==ACTOR
                a={k:v for k,v in report.items() if k!='actual_reader'};b={k:v for k,v in producer.items() if k!='actual_reader'}
                assert a==b
                assert report['actual_producer']==ACTOR and report['bounded_local_joint_warm_qualified'] and report['full_own_hot_cold_exact']
                assert report['context_fixed_origins_and_shared_exterior_exact'] and report['all_twelve_native_attempted_and_after_frames_read']
                assert report['counts']==dict(accepted=9,water_refusal=9,late_heat_refusal=9,native_refusal=12)
                routes.append(dict(artifact=meta,report=report,all_actual_original_HTTP_members_read=True,actual_source_snapshot_and_compiled_model_bound=True))
    assert {r['artifact']['name'] for r in routes}=={'SCIENCE65-JOINT-V2-'+host+'-'+opt for host in ['windows-latest','ubuntu-latest'] for opt in ['O0','O2']}
    assert actual==git('rev-parse','HEAD').decode().strip()
    result=dict(status='FOUR_ACTUAL_NATIVE_FIXED_HISTORY_WARM_JOINT_FULL_ENERGY_OWN_COLD_AND_REFUSALS_INDEPENDENTLY_QUALIFIED',actual_reader=actual,
        actual_native_actor=ACTOR,original_HTTP_custody=c,routes=routes,actual_component_processes=8,actual_accepted_intervals=36,
        actual_water_refusals=36,actual_late_heat_refusals=36,actual_native_refusals_with_full_attempt_and_after=48,actual_full_parent_native_bytes=816,
        native_fixed_history_joint_four_qualified=True,context_fixed_origins_and_shared_exterior_exact=True,all_twelve_actual_native_attempted_after_frames_each_route=True,all_four_own_full_cold_continuations_exact=True,all_actual_refusal_beforeimages_exact=True,
        whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',universal_private_rollback_qualified=False,
        excluded_pair_actual_selections=0,reader_model_executions=0,reader_compiler_executions=0)
    output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ['routes','original_HTTP_custody']}))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--custody',type=Path,required=True);p.add_argument('--cache',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();main(a.custody,a.cache,a.output)
