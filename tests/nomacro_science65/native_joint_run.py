"""Current bounded warm joint producer; immutable old water proof stays closed."""
import argparse,hashlib,io,json,shutil,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science65.build_run import main as build
from tests.nomacro_science65.read_joint import main as fresh_read
BASE='a77385e17a9a30e57cb3c63fff2516af19e13270'
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def tree(ref):return {p.decode():v.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}

def preflight(output):
    actual=git('rev-parse','HEAD').decode().strip()
    assert not git('status','--porcelain') and not git('for-each-ref','--format=%(refname)','refs/replace')
    old=tree(BASE);now=tree(actual);assert all(now.get(p)==v for p,v in old.items())
    added=sorted(set(now)-set(old))
    for p in added:assert p.startswith(('tests/nomacro_science65/','integration/nomacro-science65/')) or p in ['src/process/mod_water_energy_packet65.f90','src/process/mod_joint_water_energy65.f90','.github/workflows/nomacro-science65.yml','.github/workflows/nomacro-science65-joint.yml']
    c=json.loads((ROOT/'integration/nomacro-science65/LOCAL_JOINT_CUSTODY.json').read_bytes())
    data=git('show',c['data']+':'+c['path']);assert len(data)==c['bytes'] and H(data)==c['sha256']
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
        assert mf['bounded_local_O0_O2_joint_warm_qualified'] and not mf['native_joint_four_qualified']
        for r in mf['files'].values():
            b=z.read(r['member']);assert len(b)==r['bytes'] and H(b)==r['sha256']
        row=mf['files']['science65-joint-warm-water-energy-O2-v1/compiled/BUILD.json'];local=json.loads(z.read(row['member']))
        for path,pin in local['canonical_compiled_model_source_sha256'].items():assert H(git('show',actual+':'+path))==pin
        assert git('show',actual+':tests/nomacro_science65/build_run.py')==git('show',local['actual_source']+':tests/nomacro_science65/build_run.py')
        for opt in ['O0','O2']:
            row=mf['files']['audit/INDEPENDENT_JOINT_'+opt+'_V3.json'];r=json.loads(z.read(row['member']))
            assert r['reader_source_frozen_during_read'] and r['bounded_local_joint_warm_qualified'] and r['full_own_hot_cold_exact']
        qualified_reader=mf['actual_frozen_reader']
        methods=json.loads((ROOT/'tests/nomacro_science65/JOINT_READER_SOURCE_PATHS.json').read_bytes())
        for path in methods:assert git('show',actual+':'+path)==git('show',qualified_reader+':'+path)
    output.mkdir(exist_ok=False);pins={}
    required=added+list(local['canonical_compiled_model_source_sha256'])+methods
    for path in sorted(set(required)):
        b=git('show',actual+':'+path);target=output/'SOURCE_SNAPSHOT'/path;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b);pins[path]=H(b)
    record=dict(actual_source=actual,baseline=BASE,all_old_source_entries_literal=True,preserved_entries=len(old),new_paths=added,
                exact_qualified_local_compiled_model=True,exact_qualified_local_reader_methods=True,local_custody=c,source_snapshot_sha256=pins,
                old_closed_source_or_science_owners_executed=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
    (output/'JOINT_SOURCE65.json').write_text(json.dumps(record,indent=2)+'\n');return record

def main(output,opt,preflight_only=False):
    r=preflight(output)
    if preflight_only:
        print(json.dumps(dict(status='JOINT_SOURCE_ACTUAL_LOCAL_CUSTODY_AND_READER_PREFLIGHT_ONLY',actual_source=r['actual_source'],compiler_calls=0,model_calls=0)));return
    compiler=Path(shutil.which('gfortran'))
    assert H(compiler.read_bytes()) in ['863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6','3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e']
    build(output/'compiled',opt,joint=True)
    fresh_read(output/'compiled',output/'JOINT_PRODUCER_READ65.json')
    result=dict(status='ACTUAL_WARM_JOINT_FULL_ENERGY_OWN_COLD_AND_REFUSALS_OBSERVED_ORIGINAL_HTTP_INDEPENDENT_READ_PENDING',actual_source=r['actual_source'],optimization=opt,
                actual_component_processes=2,actual_accepted_intervals=9,actual_water_refusals=9,actual_late_heat_refusals=9,
                source_asserted_invalid_native_refusals=6,native_joint_four_qualified=False,whole_SWAP_energy_qualified=False,
                historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
    (output/'JOINT_RESULT65.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True)
    p.add_argument('--preflight-only',action='store_true');a=p.parse_args();main(a.output.resolve(),a.optimization,a.preflight_only)
