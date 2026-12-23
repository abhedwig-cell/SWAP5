"""Fresh independent original-HTTP water-packet reader. Never executes binaries."""
import argparse,hashlib,io,json,subprocess,sys,zipfile
from pathlib import Path,PurePosixPath
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science65.read_actual import read
BASE='a77385e17a9a30e57cb3c63fff2516af19e13270'
ACTOR='fac0c1277abceb40c4740220e257b8c9877b9555'
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def tree(ref):return {p.decode():v.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}

def main(custody,cache,output):
    actual_reader=git('rev-parse','HEAD').decode().strip()
    assert not git('status','--porcelain')
    c=json.loads(custody.read_bytes());raw=git('show',c['data']+':'+c['path'])
    assert len(raw)==c['bytes'] and H(raw)==c['sha256']
    old=tree(BASE);native=tree(ACTOR)
    assert all(native.get(p)==v for p,v in old.items())
    added=sorted(set(native)-set(old))
    for p in added:assert p.startswith(('tests/nomacro_science65/','integration/nomacro-science65/')) or p in ['src/process/mod_water_energy_packet65.f90','.github/workflows/nomacro-science65.yml']
    cache.mkdir(exist_ok=False);routes=[]
    with zipfile.ZipFile(io.BytesIO(raw)) as outer:
        assert outer.testzip() is None;mf=json.loads(outer.read('MANIFEST.json'))
        assert mf['actual_native_actor']==ACTOR and mf['run']==48707332841
        jobs=json.loads(outer.read('ORIGINAL_JOBS65.json'))['jobs']
        assert len(jobs)==4 and all(j['status']=='completed' and j['conclusion']=='success' for j in jobs)
        for name,row in mf['files'].items():
            body=outer.read(name);assert len(body)==row['bytes'] and H(body)==row['sha256']
            meta=row['original_artifact'];assert meta['workflow_run']['head_sha']==ACTOR and not meta['expired']
            assert meta['digest']=='sha256:'+H(body)
            folder=cache/str(meta['id']);folder.mkdir()
            with zipfile.ZipFile(io.BytesIO(body)) as z:
                assert z.testzip() is None
                names=[i.filename for i in z.infolist() if not i.is_dir()]
                assert len(names)==len(set(names)) and set(names)==set(row['member_sha256'])
                for member in names:
                    path=PurePosixPath(member);assert not path.is_absolute() and '..' not in path.parts and '\\' not in member
                    value=z.read(member);pin=row['member_sha256'][member]
                    assert len(value)==pin['bytes'] and H(value)==pin['sha256']
                    # Only the small compiled observation folder is materialized.
                    # Source snapshots are checked directly in memory against Git.
                    if path.parts[0]=='compiled':
                        target=folder.joinpath(*path.parts);target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(value)
                source=json.loads(z.read('SOURCE65.json'));assert source['actual_source']==ACTOR and source['baseline']==BASE
                assert source['all_old_source_entries_literal'] and not source['old_closed_owners_executed']
                assert source['new_paths']==added and source['preserved_entries']==len(old)
                for path,pin in source['source_snapshot_sha256'].items():
                    expected=git('show',ACTOR+':'+path);b=z.read('SOURCE_SNAPSHOT/'+path)
                    assert b==expected and H(b)==pin
                result=json.loads(z.read('RESULT65.json'));assert result['actual_source']==ACTOR and not result['native_four_qualified']
                report=read(folder/'compiled')
                assert report==json.loads(z.read('PRODUCER_READ65.json'))
                assert report['actual_producer']==ACTOR and report['actual_receipts']==6 and report['specific_packet_refusals']==36
                assert report['actual_one_Newton_refusals']==6 and report['selected_beforeimages_equal']
                routes.append(dict(artifact=meta,report=report,actual_HTTP_members_all_read=True,source_snapshot_and_compile_inputs_match_actual_Git=True))
    assert {r['artifact']['name'] for r in routes}=={'SCIENCE65-'+host+'-'+opt for host in ['windows-latest','ubuntu-latest'] for opt in ['O0','O2']}
    # Native scratch cross-host equality is deliberately not an acceptance gate.
    result=dict(status='FOUR_ACTUAL_NATIVE_REFERENCE_WATER_PACKET_ROUTES_INDEPENDENTLY_QUALIFIED',actual_reader=actual_reader,
        actual_native_actor=ACTOR,original_HTTP_custody=c,routes=routes,actual_receipts=24,specific_packet_refusals=144,
        actual_one_Newton_refusals=24,source_asserted_direct_retry_head_and_face_checks=24,
        bounded_water_packet_native_four_qualified=True,joint_water_energy_coupling_qualified=False,
        full_own_coupled_cold_continuation_selected=False,whole_SWAP_energy_qualified=False,
        universal_private_rollback_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0,
        reader_model_executions=0,reader_compiler_executions=0)
    output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ['routes','original_HTTP_custody']}))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--custody',type=Path,required=True);p.add_argument('--cache',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();main(a.custody,a.cache,a.output)
