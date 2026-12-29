"""Append bounded actual finite-water qualification without rewriting closed statements."""
import difflib,hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];BASE='ddf0016abd58355020553e1738301700d71d5428';H=lambda b:hashlib.sha256(b).hexdigest()
TEXT='''## Finite Rutter water heat and complete warm energy (2026-12-08)

Energy24 extends one existing soil/skin/leaf core with the separately owned
warm interception-water inventory4.18*(S1*T1-S0*T0). The original Rutter
routine owns incoming water, reservoir evaporation and both actual stocks;
the bridge observes before/after the real integral update. An explicit initial
water temperature and8-byte native temperature accompany original SIACT.
Original B1, its archive and the default public model stay literal. The new
opt-in model is original-daily-simple-crop-finite-rutter-water-energy24-v1.

Actual science9a801a7e/run48068971693 passes Windows/Ubuntu O0/O2. Four original
HTTP artifacts were independently read without compilers or model replay.
Every cell/column, skin, root/leaf and freshly rebuilt external energy ledger
passes the unchanged1e-9J/cm2 gate; maximum1.224e-12. Positive intercepted-water
heat is restored from native storage, followed by exact same-context complete
result.end/macro.bin and physical hot/cold suffixes. Three real post-B1 thermal
refusals preserve input, thermal and pending heat state; two occur after actual
soil production. Valid finite-heat retry matches the direct result exactly.
The original routing small-flow negatives remain recorded. Old20 dry/33 wet
compiled callers are reused and remain byte-exact in each native context.

This qualification is the labelled warm simple-crop Rutter fill/drain domain,
not measured field calibration or general crop/chemical/tissue/snow energy.
Capacity-loss/harvest heat and universal private crop/water rollback remain
unsupported. Cross-host state bit equality and whole historical scientific
equivalence are not claimed. SWTILL1/SWBOTB9 remains excluded, including tests.
Scientific evidence is retained on codex/nomacro-energy24-data01 at8539a246;
the Energy24 contract/status and actual later C/genuine-S/M receipts distinguish
functional implementation, bounded science and canonical admission. This frozen
paragraph alone never promotes code admission.

'''
def run():
 files={}
 for name in ('CURRENT_STATUS.md','CURRENT_ARCHITECTURE.md','TRACEABILITY.md'):
  path='docs/status-a/'+name;before=subprocess.check_output(['git','cat-file','blob',BASE+':'+path],cwd=ROOT);lines=before.decode().splitlines(keepends=True);assert lines[0].startswith('# ');after=''.join(lines[:2])+TEXT+''.join(lines[2:]);(ROOT/path).write_bytes(after.encode());edits=[]
  for tag,i,j,k,l in difflib.SequenceMatcher(a=lines,b=after.splitlines(keepends=True),autojunk=False).get_opcodes():
   if tag!='equal':edits.append(dict(new_start=k,new_end=l,old=''.join(lines[i:j]),new=''.join(after.splitlines(keepends=True)[k:l])))
  restored=after.splitlines(keepends=True)
  for edit in reversed(edits):assert ''.join(restored[edit['new_start']:edit['new_end']])==edit['new'];restored[edit['new_start']:edit['new_end']]=edit['old'].splitlines(keepends=True)
  assert ''.join(restored).encode()==before;files[path]=dict(original_sha256=H(before),target_sha256=H(after.encode()),edits=edits)
 (ROOT/'integration/nomacro-energy24/DOC_SOURCE_INVERSES_V1.json').write_text(json.dumps(dict(baseline=BASE,files=files),indent=2)+'\n')
if __name__=='__main__':run()
