"""Recover only exact admitted117/19 products; never rebuild unchanged physics."""
import argparse,json,shutil
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H,RetainedArchive
from tests.nomacro_science112.custody import Archive
R=Path(__file__).resolve().parents[2]

def prepare(cache):
    assert not git('status','--porcelain') and cache.is_dir() and not list(cache.iterdir())
    actor=git('rev-parse','HEAD').decode().strip()
    pin=json.loads(git('show','60fdc070bc6d5b2c6f1060fbaeeb3ede765539b3:integration/nomacro-science117/CURRENT_CUSTODY_V1.json'))['local117']
    a=RetainedArchive(pin);old_binding=a.manifest['unchanged_actual_input_members'];old=Archive(old_binding['retained'])
    compiler=Path(shutil.which('gfortran')).resolve();compiler_sha=H(compiler.read_bytes());rows={}
    for opt in ['O0','O2']:
        (cache/opt).mkdir()
        main=json.loads(a.read('raw/EXECUTION_'+opt+'117.json'))
        relaxation=json.loads(a.read('raw/RELAXATION_EXECUTION_'+opt+'117.json'))
        assert main['opt']==opt and main['compiler']['sha256']==compiler_sha and old_binding['compiler']['sha256']==compiler_sha
        assert main['actual_source']==relaxation['actual_component_producer']
        assert main['events'][0]==relaxation['actual_component_generation_event']
        source='src/process/mod_finite_canopy_tissue117.f90'
        assert git('cat-file','blob',main['actual_source']+':'+source)==git('cat-file','blob','HEAD:'+source)
        for name in ['mod_finite_canopy_tissue117.o','mod_finite_canopy_tissue117.mod']:
            logical='main-products/'+opt+'/'+name;b=a.read(logical)
            expected=[sha for path,sha in relaxation['prelink_reused_object_module_sha256'].items() if path.replace('\\','/').endswith('/science117-finite-tissue-'+opt+'-v1/'+name)]
            assert expected==[H(b)]
            (cache/opt/name).write_bytes(b);rows[opt+'/'+name]=dict(pin=pin,logical=logical,bytes=len(b),sha256=H(b),actual_source=main['actual_source'],generation_event=main['events'][0],hash_measurement_role=relaxation['object_hash_measurement_role'])
        for name in ['mod_dry_canopy_energy19.o','mod_dry_canopy_energy19.mod']:
            row=old_binding['materialized'][opt+'/'+name];b=old.read(row['logical']);assert H(b)==row['sha256']
            (cache/opt/name).write_bytes(b);rows[opt+'/'+name]=dict(pin=old_binding['retained'],logical=row['logical'],bytes=len(b),sha256=H(b))
    q=dict(status='EXACT_ADMITTED117_AND_ORIGINAL19_O0_O2_INPUTS_WITH_MATCHED_COMPILER_RECOVERED_NO_MODEL_OR_COMPILE',actual_source=actor,
           compiler=dict(path=str(compiler),sha256=compiler_sha),materialized=rows,original_physics_compiles=0,model_executions=0)
    (cache/'PREPARED118.json').write_text(json.dumps(q,indent=2)+'\n');print(q['status']);return q

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);a=p.parse_args();prepare(a.cache)
