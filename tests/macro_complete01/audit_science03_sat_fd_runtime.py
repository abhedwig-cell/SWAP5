"""Complete current ABI and actual incumbent host/trajectory byte preservation."""
import json
from pathlib import Path
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
from audit_science03_time_refine import inventory,endpoint
ROOT=PREVIOUS.parent;RAW=ROOT/'sat-fd-runtime'

def load(p):return json.loads(Path(p).read_text())
def compare_trees(new,old):
    files={}
    for p in Path(old).rglob('*.bin'):
        q=Path(new)/p.relative_to(old);assert q.read_bytes()==p.read_bytes(),q
        files[p.relative_to(old).as_posix()]=sha(q)
    assert files
    return files

def run():
    source=(REPO/'src/runtime/mod_macropore_pooled_material_provider.f90').read_text()
    helper=(REPO/'tests/macro_complete01/science03_sat_fd_reuse_private.inc').read_text()
    assert source.count(helper.strip())==1 and 'SWAP5_SAT_FD' not in source and 'SAT_FD_' not in source
    profiles={}
    for opt in ('O0','O2'):
        b=load(RAW/(opt+'-dependency-build.json'));assert b['complete'] and b['public_module_bytes_exact'] and b['all198source_object_module_compiler_hashes_verified']
        assert len(b['objects'])==198 and sum(bool(e.get('private_body_replacement_public_mod_bytes_exact')) for e in b['objects'])==1
        for e in b['objects']:
            assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
            for path,h in e['modules'].items():assert sha(path)==h
        f=load(RAW/(opt+'-result.json'));old=load(ROOT/'two-sided-fmr20'/(opt+'-result.json'))
        for mode,trial in f['runs'].items():assert trial['returncode']==0 and trial['seconds']<20 and trial['stdout']==old['runs'][mode]['stdout']
        native=compare_trees(f['folder'],old['folder'])
        assert f['direct_sha256']==f['cold_sha256']==old['direct_sha256']
        t=load(ROOT/'sat-fd-runtime-trajectory'/(opt+'-result.json'));ot=load(ROOT/'two-sided-trajectory20'/(opt+'-result.json'));cases={}
        for key,c in t['cases'].items():
            assert c['final_sha256']==ot['cases'][key]['final_sha256']
            assert all(x['returncode']==0 and x['seconds']<20 for x in c['runs'])
            cases[key]=dict(native=compare_trees(c['folder'],ot['cases'][key]['folder']),endpoint=endpoint(c),inventory=inventory(c['runs']))
        profiles[opt]=dict(host_native=native,host_inventory=inventory([f['runs']['write'],f['runs']['read']]),cases=cases)
    assert profiles['O0']==profiles['O2']
    result=dict(status='MINIMAL_SAT_FD_RUNTIME_CURRENT198_ABI_HOST_COLD_AND_ALL_ORIGINAL16_32_NATIVE_FILES_EXACT',profiles=profiles,
        implementation='Only original private coupling dispatch plus previously qualified guarded helper. Actual standard contact reconstruction, typed constant source, fresh constitutive tuple/storage increments, stock/lineage/config/endtime checks and all operations charged. Original tangent subtraction/division, fresh final source and independent gates unchanged. No test hooks, state/codec/default/physical law changes.',
        build='Complete current198source dependency closure and every actual source/object/compiler/module hash verified. One private provider object freshly compiled; public module bytes exactly equal prior198ABI so197unchanged verified objects are retained. This is not a claim of198new compilations. Old full198baseline preserved for recovery.',
        preservation='O0checked/trapped andO2byteexact. Incumbent S7original refusal/control, policy2host commits/own S8native cold S9continuation and real no-macro control unchanged. Every native file from all3original16/32fixed endpoint/native cold trajectories exact, not only final endpoints. Independent inventory checks repeated on actual preserved trajectories.',
        next='Select one own64step policy2trajectory and own cold continuation from same controlled initial owner/end under unchanged20000work/20second native bounds. Retain any new refusal rather than select parameters or loosen budget. Global temporal/grid/history/originalfield/application gates remain open.',
        original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])

if __name__=='__main__':run()
