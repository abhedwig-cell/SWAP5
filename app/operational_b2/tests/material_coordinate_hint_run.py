"""Full dependency recompilation and paired native material-hint controls."""
import argparse, hashlib, json
from pathlib import Path


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(); p.add_argument('out', type=Path); a = p.parse_args()
    out = a.out.resolve(); out.mkdir(exist_ok=False)
    here = Path(__file__).resolve().parent
    original = here/'ground_one_newton_run.py'
    text = original.read_text()
    # Reuse the existing dependency/compile/physical-capture owner exactly.
    # Test instrumentation observes initial coordinates, never solver policy.
    anchor = ' if g.exists():ground.patch_ground(g)\n'
    assert text.count(anchor) == 1
    text = text.replace(anchor, anchor + ''' if HINT:
  shutil.copyfile(ROOT/app/'material_coordinate_hint_patch.py',frozen/'material_coordinate_hint_patch.py')
  hint=load('material_hint',frozen/'material_coordinate_hint_patch.py')
  hint.patch_shared(shared)
  if g.exists():hint.patch_ground(g)
  s=shared.read_text()
  s=s.replace(' integer,parameter,public::B2_ENERGY_OK=',
   ' real(real64),public,save::test_material_seed(2)=0\\n integer,public,save::test_material_count=0\\n public::pack_operational_material_hint\\n integer,parameter,public::B2_ENERGY_OK=',1)
  marker='   call evaluate(r,x,base,root_environment,topology,dry_branch,air_branch,transfer_geometry)\\n'
  assert s.count(marker)==1
  s=s.replace(marker,'   if(test_material_count==0)then\\n    test_material_seed=x([1,3]);test_material_count=1\\n   endif\\n'+marker,1)
  shared.write_text(s,newline='\\n')
''', 1)
    anchor = ' driver=frozen/driver_name\n'
    assert text.count(anchor) == 1
    text = text.replace(anchor, anchor + ''' if HINT:
  cases=(ROOT/app/'tests/material_coordinate_hint_cases.inc').read_text()
  s=driver.read_text();assert s.count(' r%sw_down=1d8')==1
  driver.write_text(s.replace(' r%sw_down=1d8',cases+'\\n r%sw_down=1d8',1),newline='\\n')
''', 1)
    text = text.replace('  write(91)v%produced,v%status',
                        '  write(91)v%produced,v%status,v%previous_seed_attempted,v%previous_seed_accepted,v%previous_seed_fallback_reason')
    receipt = dict(scope='NATIVE_COMPONENT_ONLY_NOT_FIELD_OR_POPULATION_GO',
                   harness_sha256=sha(original), generator_sha256=sha(here.parent/'material_coordinate_hint_patch.py'), runs=[])
    for opt in ['O0', 'O2']:
        for variant in ['reference', 'candidate']:
            namespace = dict(__file__=str(original), __name__='material_hint_component', HINT=variant=='candidate')
            exec(compile(text, str(original), 'exec'), namespace)
            directory = out/(opt+'-'+variant)
            namespace['run'](directory, opt, numerical=True)
            r = json.loads((directory/'receipt.json').read_text())
            receipt['runs'].append(dict(opt=opt, variant=variant, returncode=r['returncode'],
                                        physical_bytes=(directory/'physical.dat').stat().st_size,
                                        physical_sha256=sha(directory/'physical.dat'),
                                        receipt_path=str(directory/'receipt.json'), receipt_sha256=sha(directory/'receipt.json')))
        assert receipt['runs'][-1]['physical_sha256'] == receipt['runs'][-2]['physical_sha256'], 'default physical/metadata words changed'
        (out/'CHECKS.json').write_text(json.dumps(receipt, indent=2)+'\n')
    receipt['status'] = 'PASS_O0_O2'
    (out/'CHECKS.json').write_text(json.dumps(receipt, indent=2)+'\n')


if __name__ == '__main__':
    main()
