"""Preserve all original28 read-only attempts, paid traces and unchanged owners."""
from run_science03_cold_material import PREVIOUS
import seal_science03_refinement128_recovery as seal
if __name__=='__main__':
    seal.RAW=PREVIOUS.parent/'arrival28-diagnostic';seal.NAME='SCIENCE03_ARRIVAL28_DIAGNOSTIC'
    seal.FOLDERS=('arrival28-diagnostic',)
    seal.PRIORS=('SCIENCE03_CLOCK_PREFIX_RUNTIME_EVIDENCE.zip',*seal.PRIORS)
    seal.WORKERS=('worker-science03-arrival28-diagnostic*',)
    seal.RUNNERS=('*science03_arrival28_diagnostic*','run_science03_refinement128_diagnostic.py')
    seal.run()
