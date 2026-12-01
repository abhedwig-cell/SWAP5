"""Execute literal original optional-selector statements with real TTUTIL.

This extracts selector assignments, not a complete ReadSwap configuration or
physical event. In particular a selector1 result alone does not validate its
required management tables. No scientific parameters or model days are supplied.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import time

R = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R / 'app/hybrid_water'))
import experimental_project as frontend

SHA = lambda raw: hashlib.sha256(raw).hexdigest()
ORIGINAL = '3ab42ae4ad9a76d96b01d90b173cf821a9add8514620a965bf31eaf874405cf2'
CASES = [('', (0, 0)), ('SWPONDMX=0\nSWDIVIDE=0\n', (0, 0)),
         ('SWDIVIDE=1\n', (0, 1)), ('SWPONDMX=1\n', (1, 0)),
         ('SWPONDMX=+0000\nSWDIVIDE=00\n', (0, 0)),
         ('SWPONDMX=01\nSWDIVIDE=+1\n', (1, 1)),
         ('SWPONDMX=2\n', None), ('SWDIVIDE=-1\n', None)]


def driver(original):
    assert SHA(original) == ORIGINAL
    lines = original.decode('cp1252').splitlines()
    pond = lines[302:305]; divide = lines[339:341]
    assert [s.strip().lower() for s in pond] == ['swpondmx = 0', "if (rdinqr('swpondmx')) then", "call rdsinr ('swpondmx',0,1,swpondmx)"]
    assert [s.strip().lower() for s in divide] == ['swdivide = 0', "if (rdinqr('swdivide')) call rdsinr ('swdivide',0,1,swdivide)"]
    return '\n'.join(['program original_optional_selector_component', 'implicit none',
                      'integer :: swpondmx,swdivide', 'logical :: rdinqr',
                      'character(len=2048) :: input,output',
                      'call get_command_argument(1,input)', 'call get_command_argument(2,output)',
                      'call rdinit(31,6,trim(input))', *pond, '      end if', *divide,
                      "open(33,file=trim(output),status='new',access='stream',form='unformatted')",
                      'write(33)swpondmx,swdivide', 'close(33)',
                      "write(*,'(a,2(1x,i0))')'ORIGINAL_OPTIONAL_SELECTOR_WORDS',swpondmx,swdivide",
                      'end program']) + '\n'


def main():
    p = argparse.ArgumentParser()
    for key in ['reference-work', 'build-O0', 'build-O2', 'output']: p.add_argument('--' + key, type=Path, required=True)
    a = p.parse_args(); head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=R).decode().strip()
    assert not subprocess.check_output(['git', 'status', '--porcelain=v1', '--untracked-files=all', '--ignored'], cwd=R)
    assert not a.output.exists(); a.output.mkdir()
    original = (a.reference_work / 'build/swap-selected/readswap.f90').read_bytes()
    library = a.reference_work / 'build/ttutil-obj/libttutil.a'
    compiler = Path(shutil.which('gfortran'))
    prepared = json.loads((a.reference_work / 'PREPARED.json').read_bytes())
    assert SHA(compiler.read_bytes()) == prepared['toolchain']['gfortran']['sha256']
    q = dict(status='RUNNING_ORIGINAL_TTUTIL_OPTIONAL_SELECTOR_COMPONENT', actual_source=head,
             original_readswap_sha256=SHA(original), original_TTUTIL_sha256=SHA(library.read_bytes()),
             actual_compiler_sha256=SHA(compiler.read_bytes()), model_executions=0, model_days=0,
             compiler_executions=0, selector_process_executions=0, physical_input_validation_claimed=False, contexts=[])
    save = lambda: (a.output / 'RESULT.json').write_text(json.dumps(q, indent=2) + '\n', encoding='utf8')
    save()
    for opt, build in [('O0', a.build_O0), ('O2', a.build_O2)]:
        assert build.is_dir() and not list(build.iterdir())
        source = build / 'original-selector-component.f90'; source.write_text(driver(original), encoding='utf8')
        exe = build / ('original-selector-component.exe' if os.name == 'nt' else 'original-selector-component')
        command = [str(compiler), '-' + opt, '-fcheck=all', '-ffree-line-length-none', '-ffp-contract=off', str(source), str(library), '-o', str(exe)]
        child = subprocess.run(command, cwd=build, capture_output=True, timeout=60)
        (build / 'compile.stdout').write_bytes(child.stdout); (build / 'compile.stderr').write_bytes(child.stderr)
        q['compiler_executions'] += 1; save(); child.check_returncode()
        item = dict(optimization=opt, command=command, generated_source_sha256=SHA(source.read_bytes()),
                    executable_sha256=SHA(exe.read_bytes()), cases=[])
        for index, (text, expected) in enumerate(CASES):
            out = build / ('case' + str(index)); out.mkdir(); deck = out / 'selector.inp'; dump = out / 'selector.bin'
            deck.write_bytes(('* Original selector component, no physical configuration\n' + text).encode())
            started = time.perf_counter(); result = subprocess.run([str(exe), str(deck), str(dump)], cwd=out, capture_output=True, timeout=20)
            (out / 'reader.stdout').write_bytes(result.stdout); (out / 'reader.stderr').write_bytes(result.stderr)
            q['selector_process_executions'] += 1
            actual = None
            if expected is not None:
                result.check_returncode(); raw = dump.read_bytes(); assert len(raw) == 8
                actual = struct.unpack('<2i', raw); assert actual == expected
                parsed = frontend.switches(text)
                assert parsed['SWDIVIDE'] == actual[1]
                # The earlier original ReadBase makes SWPONDMX mandatory.
                # This later ReadSwap fragment is not full input reachability.
                if 'SWPONDMX' in parsed: assert parsed['SWPONDMX'] == actual[0]
            else:
                assert result.returncode != 0 and not dump.exists()
            item['cases'].append(dict(index=index, literal=text, expected=expected, actual=actual,
                                      returncode=result.returncode, seconds=time.perf_counter() - started,
                                      input_sha256=SHA(deck.read_bytes()), bit_comparison_tolerance=0))
            save()
        q['contexts'].append(item); save()
    for text in ['SWPONDMX=0.0', 'SWDIVIDE=1.0', 'SWPONDMX=0\nSWPONDMX=0', 'SWDIVIDE=0\nSWDIVIDE=+0']:
        try: frontend.switches(text)
        except ValueError: pass
        else: raise AssertionError('Changed original frontend lexical refusal: ' + text)
    q['status'] = 'ORIGINAL_TTUTIL_O0_O2_TWELVE_VALID_SELECTOR_WORD_PAIRS_FOUR_RANGE_REFUSALS_AND_FRONTEND_LEXICAL_GUARDS_PASS'
    save(); print(q['status'], flush=True)


if __name__ == '__main__': main()
