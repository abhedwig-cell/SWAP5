"""Read completed current zero-surface runs against accepted70; no model replay."""
import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science73.preserve_zero import normalized,OLD
from tests.nomacro_science73.source_scope import check

def main(o0,o2,output):
    actual=check()['actual_head']
    retained=RetainedArchive(OLD);all_pairs={};full_pairs={};builds={};models=None
    for opt,folder in [('O0',o0),('O2',o2)]:
        build=json.loads((folder/'BUILD.json').read_bytes());builds[opt]=build
        assert build['status']=='CURRENT73_EXACT_ACCEPTED70_ZERO_SURFACE_NATIVE_PRESERVATION_PASS' and build['compiled_closure_files']==44
        assert all(e['returncode']==0 for e in build['events']) and len(build['events'])==6
        assert sum(e['kind'].startswith('compile') for e in build['events'])==1 and sum(e['kind']=='link' for e in build['events'])==1
        assert len(build['reused_objects'])==43 and not build['old_closed_scientific_owners_executed']
        for ref in [build['actual_source'],actual]:
            for path,body in blobs(ref,build['model_source_sha256']).items():assert H(body)==build['model_source_sha256'][path]
        cache=RetainedArchive(build['retained_compiler_custody'])
        for path,row in build['reused_objects'].items():
            value=cache.read(row['retained_logical_member'])
            assert H(value)==row['object_sha256']==H((folder/(str(list(build['model_source_sha256']).index(path))+'.o')).read_bytes())
        assert H((folder/'preserve_zero73.exe').read_bytes())==build['executable_sha256']
        if models is None:models=build['model_source_sha256']
        else:assert models==build['model_source_sha256']
        prefix='science70-distributed-ports-'+opt+'-v1/compiled/zero/'
        expected={name[len(prefix):]:name for name in retained.manifest['files'] if name.startswith(prefix) and name.endswith('.bin') and name[len(prefix):].split('/')[0] in ['N1','N2']}
        assert len(expected)==278,len(expected)
        current={p.relative_to(folder).as_posix():p for p in folder.rglob('*.bin')};assert set(current)==set(expected)
        for rel,name in expected.items():
            n=int(rel.split('/')[0][1:]);old=retained.read(name);new=current[rel].read_bytes()
            assert normalized(old,n)==normalized(new,n),rel
            all_pairs[opt+'/'+rel]=dict(retained_sha256=H(old),current_sha256=H(new))
        for n in [1,2]:assert (folder/f'N{n}/hot/final.bin').read_bytes()==(folder/f'N{n}/cold/final.bin').read_bytes()
    for p in o0.rglob('*.bin'):
        rel=p.relative_to(o0).as_posix();raw=p.read_bytes();assert raw==(o2/rel).read_bytes(),rel;full_pairs[rel]=H(raw)
    assert len(all_pairs)==556 and len(full_pairs)==278
    result=dict(status='CURRENT73_EXACT_ACCEPTED70_ZERO_SURFACE_FULL_NATIVE_PRESERVATION_INDEPENDENTLY_READ',actual_producers={o:b['actual_source'] for o,b in builds.items()},actual_reader=actual,model_source_sha256=models,retained_custody=OLD,retained_full_native_pairs=all_pairs,O0_O2_full_native_pairs=full_pairs,actual_model_processes_previously_completed=8,reader_model_executions=0,reader_compiler_executions=0,retained_full_native_pair_count=556,O0_O2_full_native_pair_count=278,only_normalization='Exactly three64byte context identities; no physical/magic/version/origin/exterior/native-refusal/cold normalization',earlier71_original_inventory_refusal_remains_preserved=True,current73_original_inventory_selected_correctly_from_start=True,old_closed_scientific_owner_executed=False,old_owner_HEAD_projected=False,old_zero_surface_behavior_qualified=True,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
    assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
    output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ['model_source_sha256','retained_full_native_pairs','O0_O2_full_native_pairs']}))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--o0',type=Path,required=True);p.add_argument('--o2',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.o0,a.o2,a.output)
