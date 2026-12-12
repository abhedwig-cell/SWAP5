"""Minimal B0-to-corrected-reference root concentration units patch."""
AUDIT_ID = 'NOMACRO-ROOT-MASS-CONCENTRATION-01'
REPLACEMENTS = (
    ('wroot_node(1) / dz(1) - wroot_node_top(2) / dz(2)',
     'wroot_node(1) / dz(1) - wroot_node_top(2)'),
    ('wroot_node_top(1:noddrz) * 1.0d-4 / (1.0d-2 * dz(1:noddrz))',
     'wroot_node_top(1:noddrz) * 1.0d-4 / 1.0d-2'),
)


def source(original):
    result = original
    for before, after in REPLACEMENTS:
        if result.count(before) != 1:
            raise ValueError('Foreign original root concentration source: '+before)
        result = result.replace(before, after)
    return result
