"""Affected fixed-history joint qualification; old numerical evidence stays closed."""
import argparse,hashlib,io,json,shutil,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science65.build_run import main as build
from tests.nomacro_science65.read_joint_v2 import main as fresh_read
BASE='a77385e17a9a30e57cb3c63fff2516af19e13270'
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def tree(ref):return {p.decode():v.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}

def preflight(output):
    actual=git('rev-parse','HEAD').decode().strip()
    assert not git('status','--porcelain') and not git('for-each-ref','--format=%(refname)','refs/replace')
    git('merge-base','--is-ancestor',BASE,actual)
    old=tree(BASE);now=tree(actual)
    inverses=json.loads(git('show',actual+':tests/nomacro_science65/CURRENT_SOURCE_CONTRACT_V1.json'))['shared_inverse_insertions']
    assert set(inverses)=={'.github/workflows/fci-canonical.yml','.github/workflows/joint-rc1-admission.yml','.github/workflows/fci96-fross12-postimage-preservation.yml','tests/nomacro_drainage/frost_publication_scope.py'}
    for path,entry in old.items():
        if path not in inverses:assert now.get(path)==entry,('Changed admitted source',path)
        else:
            assert now[path].rsplit(' ',1)[0]==entry.rsplit(' ',1)[0]
            b=git('show',actual+':'+path)
            for insertion in inverses[path]:
                raw=insertion.encode();assert b.count(raw)==1;b=b.replace(raw,b'',1)
            assert b==git('show',BASE+':'+path)
    added=sorted(set(now)-set(old))
    for p in added:assert p.startswith(('tests/nomacro_science65/','integration/nomacro-science65/')) or p in ['src/process/mod_water_energy_packet65.f90','src/process/mod_joint_water_energy65.f90','.github/workflows/nomacro-science65.yml','.github/workflows/nomacro-science65-joint.yml','.github/workflows/nomacro-science65-joint-v2.yml']
    c=json.loads((ROOT/'integration/nomacro-science65/LOCAL_FIXED_HISTORY_CUSTODY_V2.json').read_bytes())
    raw=git('show',c['data']+':'+c['path']);assert len(raw)==c['bytes'] and H(raw)==c['sha256']
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
        assert mf['bounded_local_fixed_history_joint_qualified'] and not mf['native_fixed_history_joint_four_qualified']
        assert mf['context_fixed_origins_and_shared_exterior_exact'] and mf['actual_malformed_native_inputs_and_afterimages']==24
        for r in mf['files'].values():b=z.read(r['member']);assert len(b)==r['bytes'] and H(b)==r['sha256']
        row=mf['files']['science65-joint-history-v2-O2-v1/compiled/BUILD.json'];local=json.loads(z.read(row['member']))
        for path,pin in local['canonical_compiled_model_source_sha256'].items():assert H(git('show',actual+':'+path))==pin
        assert git('show',actual+':tests/nomacro_science65/build_run.py')==git('show',local['actual_source']+':tests/nomacro_science65/build_run.py')
        methods=json.loads((ROOT/'tests/nomacro_science65/JOINT_V2_READER_SOURCE_PATHS.json').read_bytes())
        for path in methods:assert git('show',actual+':'+path)==git('show',mf['actual_frozen_reader']+':'+path)
        for opt in ['O0','O2']:
            r=mf['files']['audit/INDEPENDENT_JOINT_HISTORY_V2_'+opt+'_V1.json'];r=json.loads(z.read(r['member']))
            assert r['reader_source_frozen_during_read'] and r['context_fixed_origins_and_shared_exterior_exact'] and r['all_twelve_native_attempted_and_after_frames_read']
    output.mkdir(exist_ok=False);pins={}
    for path in sorted(set(added+list(local['canonical_compiled_model_source_sha256'])+methods+list(inverses))):
        b=git('show',actual+':'+path);target=output/'SOURCE_SNAPSHOT'/path;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b);pins[path]=H(b)
    result=dict(actual_source=actual,baseline=BASE,all_old_source_entries_literal_after_four_dispatch_inverses=True,preserved_entries=len(old),new_paths=added,
                shared_inverse_insertions=inverses,exact_local_fixed_history_model_and_reader=True,local_custody=c,source_snapshot_sha256=pins,
                old_closed_source_or_science_owners_executed=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
    (output/'JOINT_V2_SOURCE65.json').write_text(json.dumps(result,indent=2)+'\n');return result

def main(output,opt,preflight_only=False):
    source=preflight(output)
    if preflight_only:
        print(json.dumps(dict(status='FIXED_HISTORY_V2_SOURCE_LOCAL_ACTUAL_CUSTODY_PREFLIGHT_ONLY',actual_source=source['actual_source'],compiler_calls=0,model_calls=0)));return
    compiler=Path(shutil.which('gfortran'))
    assert H(compiler.read_bytes()) in ['863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6','3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e']
    build(output/'compiled',opt,joint=True)
    fresh_read(output/'compiled',output/'JOINT_V2_PRODUCER_READ65.json')
    result=dict(status='ACTUAL_FIXED_HISTORY_WARM_JOINT_FULL_ENERGY_OWN_COLD_AND_TWELVE_FULL_NATIVE_REFUSALS_OBSERVED_ORIGINAL_HTTP_READ_PENDING',
                actual_source=source['actual_source'],optimization=opt,actual_component_processes=2,actual_accepted_intervals=9,
                actual_water_refusals=9,actual_late_heat_refusals=9,actual_native_refusals_with_full_attempt_and_after=12,
                native_fixed_history_joint_four_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
    (output/'JOINT_V2_RESULT65.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True)
    p.add_argument('--preflight-only',action='store_true');a=p.parse_args();main(a.output.resolve(),a.optimization,a.preflight_only)
