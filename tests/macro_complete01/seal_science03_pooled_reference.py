"""Preserve actual reference sources, precursors, cold files and independent oracles."""
from run_science03_cold_material import PREVIOUS
from run_science03 import sha
from run_science03_geometry import RES
from pathlib import Path
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    seal.RAW=PREVIOUS.parent/'pooled-reference';seal.NAME='SCIENCE03_POOLED_REFERENCE'
    seal.FOLDERS=('pooled-reference','pooled-contact-path','pooled-geometry-integral')
    seal.PRIORS=('SCIENCE03_POOLED_STOCK_NATIVE_EVIDENCE.zip','SCIENCE03_POOLED_CONTACT_PATH_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=('worker-science03-pooled-reference*','worker-science03-pooled-contact-path*','worker-science03-pooled-geometry-integral*')
    seal.RUNNERS=('*science03_pooled_reference*','*science03_pooled_geometry_integral*','*science03_pooled_contact_path*')
    # Earlier selected contact runners recorded their live source path and
    # retained exact before-snapshots in per-route directories. Materialize
    # only those actual bytes at the generic sealer's recovery lookup level.
    snapshots=[]
    for folder in seal.FOLDERS:
        snapshots.extend((PREVIOUS.parent/folder).rglob('before*.f90'))
    for opt in ('O0','O2'):
        for pattern in seal.WORKERS:
            for worker in Path(RES[opt]['path']).glob(pattern):snapshots.extend(worker.glob('*.f90'))
    for p in snapshots:
        target=seal.RAW/('before-source-'+sha(p)+'.f90')
        if target.exists():assert target.read_bytes()==p.read_bytes()
        else:target.write_bytes(p.read_bytes())
    seal.run()
