"""Use the generic actual-Git inventory writer for this explicit dependency set."""
import controller_source_capsule as capsule

capsule.PATHS=(
 'app/hybrid_water/original_tillage_checkpoint.py',
 'app/hybrid_water/original_tillage_initial_checkpoint.py',
 'app/hybrid_water/original_tillage_workspace_checkpoint.py',
 'app/hybrid_water/original_tillage_matching_reference.py',
 'app/hybrid_water/original_tillage_water_reference.py',
 'app/hybrid_water/original_tillage_coupled_checkpoint.py',
 'reference/swap-4.3.1/patches/NOMACRO-TILLAGE-MATCHING-READS-01',
 'reference/swap-4.3.1/patches/NOMACRO-TILLAGE-WATER-01',
 '.github/workflows/nomacro-tillage-coupled36-component.yml',
 'docs/science/NOMACRO_TILLAGE_COUPLED36.md',
 'integration/f-ci/nomacro-complete01/TILLAGE_COUPLED36_STATE_CONTRACT_V1.json',
 'integration/f-ci/nomacro-complete01/TILLAGE_COUPLED36_PORTABLE_SELECTION_V1.json',
 'tests/nomacro_drainage/original_tillage_coupled36_source_capsule.py',
)

if __name__=='__main__':
 capsule.main()
