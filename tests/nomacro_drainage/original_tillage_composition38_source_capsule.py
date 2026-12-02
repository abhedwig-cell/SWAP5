"""Use the generic actual-Git inventory writer for this explicit dependency set."""
import controller_source_capsule as capsule

capsule.PATHS=(
 'app/hybrid_water/original_tillage_texture_reference.py',
 'reference/swap-4.3.1/patches/NOMACRO-TILLAGE-TEXTURE-01',
 'tests/nomacro_drainage/original_tillage_composition38_texture_witness.py',
 'tests/nomacro_drainage/original_tillage_composition38_weighted_witness.py',
 'tests/nomacro_drainage/original_tillage_composition38_texture_probe.py',
 'tests/nomacro_drainage/original_tillage_composition38_process_probe.py',
 'tests/nomacro_drainage/original_tillage_composition38_state_probe.py',
 'app/hybrid_water/original_tillage_hydraulic_reference.py',
 'reference/swap-4.3.1/patches/NOMACRO-TILLAGE-HYDRAULIC-01',
 'tests/nomacro_drainage/original_tillage_hydraulic37_discovery.py',
 'tests/nomacro_drainage/original_tillage_coupled36_discovery.py',
 'app/hybrid_water/original_tillage_checkpoint.py',
 'app/hybrid_water/original_tillage_initial_checkpoint.py',
 'app/hybrid_water/original_tillage_workspace_checkpoint.py',
 'app/hybrid_water/original_tillage_matching_reference.py',
 'app/hybrid_water/original_tillage_water_reference.py',
 'app/hybrid_water/original_tillage_coupled_checkpoint.py',
 'reference/swap-4.3.1/patches/NOMACRO-TILLAGE-MATCHING-READS-01',
 'reference/swap-4.3.1/patches/NOMACRO-TILLAGE-WATER-01',
 '.github/workflows/nomacro-tillage-composition38-component.yml',
 'docs/science/NOMACRO_TILLAGE_COMPOSITION38.md',
  'integration/f-ci/nomacro-complete01/TILLAGE_COMPOSITION38_PORTABLE_SELECTION_V1.json',
 'tests/nomacro_drainage/original_tillage_composition38_source_capsule.py',
)

if __name__=='__main__':
 capsule.main()
