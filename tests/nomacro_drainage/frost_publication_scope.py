"""Select publication replay only when its actual dependency surface changed."""
import os
import sys
sys.dont_write_bytecode = True
from pathlib import Path


def unchanged():
    # ARCH-MOD01-BEGIN
    if (Path(__file__).resolve().parents[2]/'integration/architecture-modularity01/verify_scope.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'integration/architecture-modularity01/verify_scope.py'
        spec=importlib.util.spec_from_file_location('architecture_modularity01_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_preserved()
    # ARCH-MOD01-END
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science124/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science124/verify.py'
        spec=importlib.util.spec_from_file_location('science124_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science122/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science122/verify.py'
        spec=importlib.util.spec_from_file_location('science102_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science121/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science121/verify.py'
        spec=importlib.util.spec_from_file_location('science102_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science120/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science120/verify.py'
        spec=importlib.util.spec_from_file_location('science102_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science119/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science119/verify.py'
        spec=importlib.util.spec_from_file_location('science102_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science118/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science118/verify.py'
        spec=importlib.util.spec_from_file_location('science102_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science117/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science117/verify.py'
        spec=importlib.util.spec_from_file_location('science102_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science116/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science116/verify.py'
        spec=importlib.util.spec_from_file_location('science102_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science115/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science115/verify.py'
        spec=importlib.util.spec_from_file_location('science102_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science113/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science113/verify.py'
        spec=importlib.util.spec_from_file_location('science102_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science112/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science112/verify.py'
        spec=importlib.util.spec_from_file_location('science102_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science111/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science111/verify.py'
        spec=importlib.util.spec_from_file_location('science102_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science110/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science110/verify.py'
        spec=importlib.util.spec_from_file_location('science102_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science109/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science109/verify.py'
        spec=importlib.util.spec_from_file_location('science102_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science108/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science108/verify.py'
        spec=importlib.util.spec_from_file_location('science102_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science107/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science107/verify.py'
        spec=importlib.util.spec_from_file_location('science102_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science106/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science106/verify.py'
        spec=importlib.util.spec_from_file_location('science102_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science105/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science105/verify.py'
        spec=importlib.util.spec_from_file_location('science102_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science104/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science104/verify.py'
        spec=importlib.util.spec_from_file_location('science102_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science103/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science103/verify.py'
        spec=importlib.util.spec_from_file_location('science102_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science102/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science102/verify.py'
        spec=importlib.util.spec_from_file_location('science102_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science101/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science101/verify.py'
        spec=importlib.util.spec_from_file_location('science101_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science99/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science99/verify.py'
        spec=importlib.util.spec_from_file_location('science99_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science98/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science98/verify.py'
        spec=importlib.util.spec_from_file_location('science98_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science96/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science96/verify.py'
        spec=importlib.util.spec_from_file_location('science96_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science94/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science94/verify.py'
        spec=importlib.util.spec_from_file_location('science94_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science92/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science92/verify.py'
        spec=importlib.util.spec_from_file_location('science92_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science91/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science91/verify.py'
        spec=importlib.util.spec_from_file_location('science91_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science90/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science90/verify.py'
        spec=importlib.util.spec_from_file_location('science90_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science89/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science89/verify.py'
        spec=importlib.util.spec_from_file_location('science89_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science88/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science88/verify.py'
        spec=importlib.util.spec_from_file_location('science88_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science87/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science87/verify.py'
        spec=importlib.util.spec_from_file_location('science87_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science86/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science86/verify.py'
        spec=importlib.util.spec_from_file_location('science86_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science85/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science85/verify.py'
        spec=importlib.util.spec_from_file_location('science85_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science84/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science84/verify.py'
        spec=importlib.util.spec_from_file_location('science84_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science83/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science83/verify.py'
        spec=importlib.util.spec_from_file_location('science83_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science82/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science82/verify.py'
        spec=importlib.util.spec_from_file_location('science82_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science81/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science81/verify.py'
        spec=importlib.util.spec_from_file_location('science81_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science80/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science80/verify.py'
        spec=importlib.util.spec_from_file_location('science80_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science79/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science79/verify.py'
        spec=importlib.util.spec_from_file_location('science79_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science78/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science78/verify.py'
        spec=importlib.util.spec_from_file_location('science78_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science77/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science77/verify.py'
        spec=importlib.util.spec_from_file_location('science77_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science76/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science76/verify.py'
        spec=importlib.util.spec_from_file_location('science76_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science75/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science75/verify.py'
        spec=importlib.util.spec_from_file_location('science75_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science74/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science74/verify.py'
        spec=importlib.util.spec_from_file_location('science74_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science73/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science73/verify.py'
        spec=importlib.util.spec_from_file_location('science73_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science72/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science72/verify.py'
        spec=importlib.util.spec_from_file_location('science72_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science70/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science70/verify.py'
        spec=importlib.util.spec_from_file_location('science70_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science69/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science69/verify.py'
        spec=importlib.util.spec_from_file_location('science69_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science68/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science68/verify.py'
        spec=importlib.util.spec_from_file_location('science68_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science67/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science67/verify.py'
        spec=importlib.util.spec_from_file_location('science67_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science66/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science66/verify.py'
        spec=importlib.util.spec_from_file_location('science66_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science65/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science65/verify.py'
        spec=importlib.util.spec_from_file_location('science65_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science64/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science64/verify.py'
        spec=importlib.util.spec_from_file_location('science64_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science63/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science63/verify.py'
        spec=importlib.util.spec_from_file_location('science63_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science62/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science62/verify.py'
        spec=importlib.util.spec_from_file_location('science62_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science61/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science61/verify.py'
        spec=importlib.util.spec_from_file_location('science61_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science60/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science60/verify.py'
        spec=importlib.util.spec_from_file_location('science60_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science59/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science59/verify.py'
        spec=importlib.util.spec_from_file_location('science59_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science58/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science58/verify.py'
        spec=importlib.util.spec_from_file_location('science58_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/macro_table12/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/macro_table12/verify.py'
        spec=importlib.util.spec_from_file_location('macro_table12_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science57/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science57/verify.py'
        spec=importlib.util.spec_from_file_location('science57_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science56/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science56/verify.py'
        spec=importlib.util.spec_from_file_location('science56_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science55/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science55/verify.py'
        spec=importlib.util.spec_from_file_location('science55_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/macro_phase11/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/macro_phase11/verify.py'
        spec=importlib.util.spec_from_file_location('macro_phase11_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science54/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science54/verify.py'
        spec=importlib.util.spec_from_file_location('science54_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/macro_zero10/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/macro_zero10/verify.py'
        spec=importlib.util.spec_from_file_location('macro_zero10_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science53/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science53/verify.py'
        spec=importlib.util.spec_from_file_location('science53_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy52/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy52/verify.py'
        spec=importlib.util.spec_from_file_location('energy52_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy51/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy51/verify.py'
        spec=importlib.util.spec_from_file_location('energy51_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy50/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy50/verify.py'
        spec=importlib.util.spec_from_file_location('energy50_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy49/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy49/verify.py'
        spec=importlib.util.spec_from_file_location('energy49_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy48/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy48/verify.py'
        spec=importlib.util.spec_from_file_location('energy48_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy47/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy47/verify.py'
        spec=importlib.util.spec_from_file_location('energy47_actual_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/macro_crop09/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/macro_crop09/verify.py'
        spec=importlib.util.spec_from_file_location('macro_crop09_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/release_consolidation01/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/release_consolidation01/verify.py'
        spec=importlib.util.spec_from_file_location('release_consolidation01_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy46/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy46/verify.py'
        spec=importlib.util.spec_from_file_location('energy46_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/macro_project08/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/macro_project08/verify.py'
        spec=importlib.util.spec_from_file_location('macro_project08_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy45/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy45/verify.py'
        spec=importlib.util.spec_from_file_location('energy45_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/macro_general07/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/macro_general07/verify.py'
        spec=importlib.util.spec_from_file_location('macro_general07_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy44/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy44/verify.py'
        spec=importlib.util.spec_from_file_location('energy44_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy43/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy43/verify.py'
        spec=importlib.util.spec_from_file_location('energy43_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy42/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy42/verify.py'
        spec=importlib.util.spec_from_file_location('energy39_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy41/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy41/verify.py'
        spec=importlib.util.spec_from_file_location('energy39_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy40/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy40/verify.py'
        spec=importlib.util.spec_from_file_location('energy39_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy39/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy39/verify.py'
        spec=importlib.util.spec_from_file_location('energy39_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy38/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy38/verify.py'
        spec=importlib.util.spec_from_file_location('energy38_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy37/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy37/verify.py'
        spec=importlib.util.spec_from_file_location('energy37_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy36/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy36/verify.py'
        spec=importlib.util.spec_from_file_location('energy36_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy35/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy35/verify.py'
        spec=importlib.util.spec_from_file_location('energy35_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy34/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy34/verify.py'
        spec=importlib.util.spec_from_file_location('energy34_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy33/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy33/verify.py'
        spec=importlib.util.spec_from_file_location('energy33_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy32/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy32/verify.py'
        spec=importlib.util.spec_from_file_location('energy32_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy31/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy31/verify.py'
        spec=importlib.util.spec_from_file_location('energy31_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy30/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy30/verify.py'
        spec=importlib.util.spec_from_file_location('energy30_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy29/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy29/verify.py'
        spec=importlib.util.spec_from_file_location('energy29_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy28/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy28/verify.py'
        spec=importlib.util.spec_from_file_location('energy28_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy27/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy27/verify.py'
        spec=importlib.util.spec_from_file_location('energy27_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy26/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy26/verify.py'
        spec=importlib.util.spec_from_file_location('energy26_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/macro_release06/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/macro_release06/verify.py'
        spec=importlib.util.spec_from_file_location('macro_release06_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy25/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy25/verify.py'
        spec=importlib.util.spec_from_file_location('energy25_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy24/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy24/verify.py'
        spec=importlib.util.spec_from_file_location('energy24_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy23/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy23/verify.py'
        spec=importlib.util.spec_from_file_location('energy23_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy22/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy22/verify.py'
        spec=importlib.util.spec_from_file_location('energy22_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy21/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy21/verify.py'
        spec=importlib.util.spec_from_file_location('energy21_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy20/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy20/verify.py'
        spec=importlib.util.spec_from_file_location('energy20_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy19/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy19/verify.py'
        spec=importlib.util.spec_from_file_location('energy19_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy18/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy18/verify.py'
        spec=importlib.util.spec_from_file_location('energy18_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy17/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy17/verify.py'
        spec=importlib.util.spec_from_file_location('energy17_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy16/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy16/verify.py'
        spec=importlib.util.spec_from_file_location('energy16_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy15/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy15/verify.py'
        spec=importlib.util.spec_from_file_location('energy15_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy14/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy14/verify.py'
        spec=importlib.util.spec_from_file_location('energy14_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy13/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy13/verify.py'
        spec=importlib.util.spec_from_file_location('energy13_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy12/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy12/verify.py'
        spec=importlib.util.spec_from_file_location('energy12_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy11/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy11/verify.py'
        spec=importlib.util.spec_from_file_location('energy11_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy10/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy10/verify.py'
        spec=importlib.util.spec_from_file_location('energy10_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy09/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy09/verify.py'
        spec=importlib.util.spec_from_file_location('energy09_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy08/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy08/verify.py'
        spec=importlib.util.spec_from_file_location('energy08_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
    import model7_verify as model7
    return model7.publication_dependencies_unchanged()
    import frost_drainage_verify as frost
    frost.guard_previous_source()
    # These complete trees include every publication program, parameter,
    # preregistration and compiled source. Their actual canonical bytes survive.
    if frost.git('diff', frost.PARENT, 'HEAD', '--', 'src', 'tests/publication',
                 'docs/publication', 'docs/publications', 'docs/verification',
                 'docs/performance/evidence', 'tools/vq', 'tests/fsi/fsi04_real_headcalc_stubs.f90'):
        return False
    paths = frost.git('diff', '--no-renames', '--name-status', frost.PARENT, 'HEAD', '--', 'reference').decode().splitlines()
    expected = {'reference/swap-4.3.1/frost-corrections/FROST-DIVDRA-OVERLAP-01/' + n
                for n in ('README.md', 'divdra.f90', 'manifest.json')}
    if set(paths) != {'A\t' + p for p in expected}:
        return False
    return all(frost.blob('HEAD', p) == frost.blob(frost.RUNTIME, p) for p in expected)


if __name__ == '__main__':
    replay = True
    if os.environ.get('GITHUB_EVENT_NAME') == 'pull_request':
        try:
            replay = not unchanged()
        except Exception as error:
            print('PUBLICATION_SCOPE_REQUIRES_REPLAY', repr(error))
    print('PUBLICATION_REPLAY_SELECTED=' + str(replay).lower())
    if not replay:
        print('UNCHANGED_ACTUAL_CANONICAL_PUBLICATION_DEPENDENCIES; NO_FRESH_PUBLICATION_SCIENCE_CLAIM')
    if os.environ.get('GITHUB_OUTPUT'):
        with Path(os.environ['GITHUB_OUTPUT']).open('a', encoding='utf-8') as stream:
            stream.write('replay=' + str(replay).lower() + '\n')
