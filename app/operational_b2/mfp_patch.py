"""Define three missing ORIGINAL SWAP431 MFP lookup endpoint words.

No new hydraulic law, quadrature, head clipping or uptake floor. Existing
M(1:start) and K(1:start-1) construction is untouched. The coarse original
M(start)=0 at -10**4.30 ~= -19952.623 cm is retained, not reinterpreted as an
exact integral from the unchanged -20000 cm wiltpoint. The next log-grid head
is below that native dry cutoff, whose public branch already defines M=K=0.
Only explicitly owned, unlinked external source materializations may be changed.
"""
import argparse,hashlib,json
from pathlib import Path

ORIGINAL_SOURCE_SHA256={
 'cac3d723cc11fb001878d53f2747bbff9fd53fb22949b682906df4361cb90477', # original ZIP CRLF
 'fc58936589fe0289b2d8f3b0fb132e9984d324ae93c452ea07224d168a6a77e4'} # GNU LF
FIXED_GNU_SHA256='31d122f8948e3933787f4712a7e9abe6963be1555ec9b1b35772c2a71c3155e5'
def sha(raw):return hashlib.sha256(raw).hexdigest()
def patch_bytes(raw):
    if sha(raw) not in ORIGINAL_SOURCE_SHA256:raise ValueError('Original RWU_micro source SHA mismatch')
    nl=b'\r\n' if b'\r\n' in raw else b'\n'
    old=b'if (start > Mcount)'
    if raw.count(old)!=1:raise ValueError('Original Mcount guard not unique')
    result=raw.replace(old,b'if (start+1 > Mcount)')
    old=b'         M_table(start,lay) = 0.0d0'
    if result.count(old)!=1:raise ValueError('Original endpoint construction not unique')
    result=result.replace(old,nl.join([old,
        b'         ! Complete existing grid: next head lies below native wiltpoint.',
        b'         K_table(start,lay) = conduc1',
        b'         M_table(start+1,lay) = 0.0d0',
        b'         K_table(start+1,lay) = 0.0d0']))
    if sha(result.replace(b'\r\n',b'\n'))!=FIXED_GNU_SHA256:
        raise ValueError('Patch differs from actually validated native source')
    return result
def apply(path,owned_root):
    path=Path(path);owned_root=Path(owned_root)
    if path.is_symlink() or path.is_junction() or owned_root.is_symlink() or owned_root.is_junction():
        raise ValueError('Linked source/root refused')
    path=path.resolve();owned_root=owned_root.resolve()
    # This generator is frozen into external build images. Its own location
    # cannot identify the repository; inspect the target's actual ancestors.
    in_git_worktree=any((ancestor/'.git').exists() for ancestor in path.parents)
    if path.name!='RWU_micro.f90' or owned_root not in path.parents or in_git_worktree:
        raise ValueError('Expected owned external original RWU_micro copy')
    if path.stat().st_nlink!=1:raise ValueError('Hardlinked scientific source refused')
    raw=path.read_bytes();result=patch_bytes(raw);path.write_bytes(result)
    if path.read_bytes()!=result:raise ValueError('Source post-write readback differs')
    return dict(schema='ORIGINAL_NATIVE_MFP_ENDPOINT_DEFINEDNESS_V1',source_before_sha256=sha(raw),
                source_after_sha256=sha(result),gnu_source_after_sha256=FIXED_GNU_SHA256,
                original_zip_unchanged=True,existing_defined_prefix_unchanged=True,
                change='K(start)=native conduc1; M(start+1)=K(start+1)=native dry-branch zero; start+1 guard')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('--owned-root',type=Path,required=True)
    a=p.parse_args();print(json.dumps(apply(a.source,a.owned_root),indent=2))
