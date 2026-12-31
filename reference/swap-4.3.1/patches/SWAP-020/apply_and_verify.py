"""Exact B1.12 -> B1.13 SWAP-020 MFLP/K cutoff correction."""
from pathlib import Path
import hashlib, subprocess, tempfile, zipfile

PATCH_SHA256 = 'b6134efaf43a849f65f3c104af255bcf5f7a632aba8ba2c43d0206b9252bcf5f'
B0_ARCHIVE_SHA256 = '1a2d798994c2990b397f9349317e3a26f40662fbcff55c9ea484dd638af45151'
PREDECESSOR_MANIFEST = '5bab54598c3519c1b1f2f313431ba0947f39c9673eb1fbc7eec719477f9f2d0e'
SOURCE_MANIFEST = '19b24da1f122e9f99bf825b3038c3f51a46cd28bf86dc770d30311536d3edd94'
TARGET = 'RWU_micro.f90'
B0_TARGET = 'cac3d723cc11fb001878d53f2747bbff9fd53fb22949b682906df4361cb90477'
PREIMAGE = B0_TARGET
POSTIMAGE = '4bda65181fad4feed01e709334af42cc64ebe48d45191693191240d8964ece64'

def sha(b):
    return hashlib.sha256(b).hexdigest()

def require(ok, label):
    if not ok:
        raise ValueError(label)

def manifest(data):
    return ''.join(f'{sha(v)}  {len(v):8d}  SWAP/{k}\n' for k,v in sorted(data.items())).encode('ascii')

def verify_b0(archive):
    archive = Path(archive)
    require(sha(archive.read_bytes()) == B0_ARCHIVE_SHA256, 'canonical B0 archive identity')
    with zipfile.ZipFile(archive) as z:
        target = z.read('SWAP/' + TARGET)
    require(sha(target) == B0_TARGET, 'canonical B0 target identity')
    return target

def apply_tree(source_root, patch_path=None):
    source_root = Path(source_root)
    patch = Path(patch_path or Path(__file__).with_name('fix.patch')).read_bytes()
    require(sha(patch) == PATCH_SHA256, 'stored patch identity')
    before = {p.name:p.read_bytes() for p in source_root.iterdir() if p.is_file()}
    require(len(before) == 63 and sha(manifest(before)) == PREDECESSOR_MANIFEST, 'ordered B1.12 source identity')
    require(sha(before[TARGET]) == PREIMAGE, 'ordered preimage identity')
    with tempfile.TemporaryDirectory(prefix='swap020-') as tmp:
        parent = Path(tmp)
        target = parent/'SWAP'
        target.mkdir()
        for n,b in before.items():
            (target/n).write_bytes(b)
        cp = subprocess.run(['patch','--binary','--batch','--forward','--fuzz=0','-p1'], input=patch,cwd=parent,capture_output=True)
        require(cp.returncode == 0, 'exact binary patch application: ' + cp.stdout.decode(errors='replace') + cp.stderr.decode(errors='replace'))
        after = {p.name:p.read_bytes() for p in target.iterdir() if p.is_file()}
    require(set(after) == set(before), 'patch member drift')
    require({n for n in before if before[n] != after[n]} == {TARGET}, 'patch changed foreign member')
    require(sha(after[TARGET]) == POSTIMAGE, 'corrected target postimage')
    require(after[TARGET].count(b'\n') == after[TARGET].count(b'\r\n'), 'CRLF preservation')
    require(sum(map(len, after.values())) == 1887091 and sha(manifest(after)) == SOURCE_MANIFEST, 'B1.13 source identity')
    (source_root/TARGET).write_bytes(after[TARGET])
    return {TARGET:{'before':PREIMAGE,'after':POSTIMAGE}}
