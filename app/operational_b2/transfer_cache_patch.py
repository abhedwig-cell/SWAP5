"""Materialize an unchanged native law plus additive local cache in a NEW copy.

No Shared/evaluate/probe patching. The destination must be inside an explicitly
owned external build root; native source and any previous build stay untouched.
"""
import argparse,hashlib,json
from pathlib import Path

NATIVE_OWNER_SHA256_LF='9a5cfcd9d3f7c2640f90acabe52b468ff63c993a6b324c5bcbf35770c1bce4c1'

def sha(b):return hashlib.sha256(b).hexdigest()

def generate(native_owner,owned_root,destination=None):
    native_owner=Path(native_owner);owned_root=Path(owned_root)
    if not owned_root.is_dir():raise ValueError('Existing registered owned build root required')
    if any(p.is_symlink() or p.is_junction() for p in (owned_root,*owned_root.parents)):
        raise ValueError('Linked build root refused')
    owned_root=owned_root.resolve()
    destination=owned_root/'transfer_cache_sources' if destination is None else Path(destination)
    if destination.exists():raise ValueError('New cache materialization required; never overwrite')
    if any(p.is_symlink() or p.is_junction() for p in destination.parents):raise ValueError('Linked destination refused')
    destination=destination.resolve()
    if owned_root not in destination.parents:raise ValueError('Cache copy outside owned root')
    if any((p/'.git').exists() for p in (destination,*destination.parents)):
        raise ValueError('Git worktree is not an owned external materialization')
    source=native_owner.read_bytes()
    if sha(source.replace(b'\r\n',b'\n'))!=NATIVE_OWNER_SHA256_LF:
        raise ValueError('Unreviewed native atmospheric transfer source SHA')
    template=Path(__file__).with_name('mod_operational_b2_transfer_cache.f90').read_bytes()
    destination.mkdir()
    files={'mod_b2_atmospheric_transfer.f90':source,'mod_operational_b2_transfer_cache.f90':template}
    for name,value in files.items():
        (destination/name).write_bytes(value)
        if (destination/name).read_bytes()!=value:raise ValueError('Frozen cache source readback differs')
    receipt=dict(scope='ADDITIVE_CALLER_LOCAL_EXACT_BIT_TRANSFER_CACHE_NOT_PHYSICS',
        unchanged_native_owner_sha256=sha(source),native_owner_sha256_LF=NATIVE_OWNER_SHA256_LF,
        copied_source_sha256={n:sha(b) for n,b in files.items()},
        slots=8,key='IEEE64 exact nodeT/nodeq bits; -0 distinct; nonfinite never cached',
        fixed_context='Owned copies of full native parameters, reference air and optional validated geometry',
        native_owner_changed=False,Shared_evaluate_probe_changed=False,
        only_native_status_OK_produced_finite_full_results_stored=True)
    (destination/'TRANSFER_CACHE_SOURCE.json').write_text(json.dumps(receipt,indent=2)+'\n')
    return receipt

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('native_owner',type=Path);p.add_argument('--owned-root',type=Path,required=True)
    p.add_argument('--destination',type=Path);a=p.parse_args()
    print(json.dumps(generate(a.native_owner,a.owned_root,a.destination),indent=2))
