"""Keep the phase material request on the SAME selected dry graph as can.

ec0 is selected by the existing dry-branch enumeration; raw dry_gradient stays
in the existing final complementarity/sign gate. No constitutive law is copied.
Apply after the operational ground hook, preferably before shared_probe.
"""
from pathlib import Path
import re


def patch_shared(path):
    path = Path(path)
    text = path.read_text()
    pattern = (r"(call (?:trial|probe)_operational_wet_callback\([^\n]*\n\s*)"
               r"dry_gradient\*r%seconds,(can%dry_condensation_mm)")
    changed, count = re.subn(pattern, r"\1ec0*r%seconds,\2", text)
    if count not in (1, 2):
        raise ValueError(("selected dry graph material packing", count))
    path.write_text(changed, newline="\n")
