"""Run after run.py. Check native restart rejection in both directions."""
from run import *


def test(public, work, controls):
    meta, original = project.verify_bundle(public)
    registered = (original, public/'input/native-input', meta['project']['material_id'])
    binding = json.loads((work/'binding.json').read_text())
    study = (work/'window',work/'input/native-input',binding['material_id'])
    require(digest(study[0]) == binding['executable'], 'Study host changed')
    require(registered[2] != study[2], 'Shared identifier')
    controls.mkdir()
    def attempt(tag, target, key, src, day, expected):
        exe, folder, _ = target
        dest = controls/(tag+'.bin')
        result = sp.run([str(exe),str(folder),str(src),str(dest),str(key),str(day)],
                        cwd=controls, capture_output=True, timeout=20)
        (controls/(tag+'.log')).write_bytes(result.stdout+result.stderr)
        if expected is None:
            require(result.returncode == 0 and dest.is_file(),tag)
        else:
            require(result.returncode == 1 and not dest.exists() and
                    not Path(str(dest)+'-initial.bin').exists() and
                    b'PROJECT_REFUSAL '+expected in result.stdout,tag)
        return dest

    seed = work/'day-0001/candidate.bin'
    baseline = attempt('public',registered,registered[2],'-',1,None)
    expected = b'complete own native import'
    attempt('wrong_public_seed',study,study[2],baseline,2,expected)
    attempt('wrong_study_seed',registered,registered[2],seed,2,expected)
    attempt('wrong_key',study,registered[2],'-',1,b'research material identity')
    replay = attempt('restart',study,study[2],seed,2,None)
    require(replay.read_bytes()==(work/'day-0002/candidate.bin').read_bytes(), 'Restart replay')
    print('PASS: independent identifiers, two import refusals, one key refusal, exact day 2 replay')


if __name__ == '__main__':
    test(*(Path(p).resolve() for p in sys.argv[1:]))
