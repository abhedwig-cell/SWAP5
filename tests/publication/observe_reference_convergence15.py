"""Emit a test-only HeadCalc source with the existing convergence flags observed."""
import argparse
from pathlib import Path


def instrument(text):
    start = 'subroutine check_candidate_convergence()\n'
    end = 'end subroutine check_candidate_convergence'
    assert text.count(start) == text.count(end) == 1
    before, convergence = text.split(start)
    body, after = convergence.split(end)
    reset = """      if (macropore_iteration_policy_active()) then
         fsi_ws%nonconverged_balance(1:numnod) = .FALSE.
         fsi_ws%nonconverged_head(1:numnod) = .FALSE.
      end if
"""
    assert body.count(reset) == 1
    body = body.replace(reset, """      fsi_ws%nonconverged_balance(1:numnod) = .FALSE.
      fsi_ws%nonconverged_head(1:numnod) = .FALSE.
""")
    for flag, occurrences in [('nonconverged_balance', 1), ('nonconverged_head', 2)]:
        assignment = f'fsi_ws%{flag}(i) = .TRUE.'
        original = 'if (macropore_iteration_policy_active()) ' + assignment
        assert body.count(original) == occurrences
        body = body.replace(original, assignment)
    return before + start + body + end + after


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    args.output.write_text(instrument(args.source.read_text(encoding='utf-8')),
                           encoding='utf-8', newline='\n')
