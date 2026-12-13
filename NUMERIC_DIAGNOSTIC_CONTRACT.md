# Additive signed-zero/numeric diagnostic

Preserve the exact original V1 source and report. V2 additionally reports
ordinary equality of the finite parsed numeric vectors, alongside every original
strict binary64 comparison. Signed-zero bit distinctions remain in original
counts and first words. Numeric equality is diagnostic only: signed zero can
matter in downstream operations, so no complete caller/operator-state equality,
new tolerance, general scientific promotion or source-level cause is inferred.
No models, compiler processes, physical inputs or budgets are changed.
