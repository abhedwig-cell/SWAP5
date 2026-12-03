"""Preserve actual native enclosure code, failures, retries, cold bytes and oracles."""
from pathlib import Path
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    seal.RAW=PREVIOUS.parent/'pooled-native-enclosure';seal.NAME='SCIENCE03_POOLED_NATIVE_ENCLOSURE'
    seal.FOLDERS=('pooled-native-enclosure','pooled-enclosure-column','pooled-reference-disc','pooled-contact-path','pooled-reference')
    seal.PRIORS=('SCIENCE03_POOLED_ANALYTIC_GEOMETRY_EVIDENCE.zip','SCIENCE03_POOLED_OUTER_CONTRACT_EVIDENCE.zip','SCIENCE03_POOLED_REFERENCE_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=('worker-science03-pooled-enclosure*','worker-science03-reference-disc*','worker-science03-pooled-reference*','worker-science03-pooled-contact-path*')
    seal.RUNNERS=('*science03_pooled_enclosure*','*science03_reference_disc*','*science03_pooled_contact_path*')
    snapshots=[]
    for folder in seal.FOLDERS:snapshots.extend((PREVIOUS.parent/folder).rglob('before*.f90'))
    for opt in ('O0','O2'):
        for pattern in seal.WORKERS:
            for worker in Path(RES[opt]['path']).glob(pattern):snapshots.extend(worker.glob('*.f90'))
    for p in snapshots:
        target=seal.RAW/('before-source-'+sha(p)+'.f90')
        if target.exists():assert target.read_bytes()==p.read_bytes()
        else:target.write_bytes(p.read_bytes())
    seal.run()
