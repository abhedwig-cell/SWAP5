# Original optional zero selectors

Original readswap.f90, SHA256
3ab42ae4ad9a76d96b01d90b173cf821a9add8514620a965bf31eaf874405cf2,
sets SWPONDMX and SWDIVIDE to zero before conditional RDinqr/rdsinr calls
(lines303..305 and340..341). MOD_meteo independently retains the optional zero
SWDIVIDE default. The frontend previously required both cards explicitly.

The implementation adds only two setdefault calls inside the existing
source-bound experimental adapter. Supplied cards retain their previous parser,
duplicate refusal and process bounds. No equation, native format, numerical
threshold, original physical parameter table or named release profile changes.

Two genuine Windows TTUTIL components execute literal original selector
assignment/reader statements with O0/O2. Twelve valid integer-word pairs and
four original range refusals pass. These fragments do not validate a complete
physical configuration: selector1 alone does not establish management-table
validity. Existing frontend noninteger/duplicate refusals remain.

Six actual source-only pairs cover Hupsel, Grassgrowth, salinity and the accepted
hourly weather deck. Each omitted-card variant has the same effective selectors,
complete generated Fortran, flags and original SDK dependency closure as its
explicit-card counterpart. Case/input identities remain different. Two Hupsel
pairs use controlled explicit SWDIVIDE0 versus its original omitted default0;
this selector composition is not new field data. Named and hourly fixtures retain
their actual compatibility-output mode. Two earlier output-pilot selection
failures, including their original partial sources, are retained separately;
the owning original-output guards were not relaxed.

Next select a small genuine physical/native seam, explicit-zero versus omitted
both, on Windows O0/O2. Each context gets its own current build, input identity,
native origin and cold restart. Require exact journals and complete native payloads
within each pair, distinct envelopes, unchanged1e-10 water/kernel limits, no
source/BUILD rebinding, and no unchanged qualified full-period replay. Existing
source equality and actual original TTUTIL words support inheritance only within
their declared dependency surface; neither source emission nor this small seam
qualifies the full historical denominator or scientific equivalence.

Canonical admission is pending. The frozen root owner must not be executed
against this changed parser and mistaken for an AQ29/selector33 admission owner.

NAMED_RELEASE_READINESS=QUALIFIED_TECHNICAL_ONLY_FIXED_RC3

NOMACRO_FUNCTIONAL_COMPLETENESS=PARTIAL_DENOMINATOR_UNKNOWN

NOMACRO_SCIENTIFIC_EQUIVALENCE=NOT_QUALIFIED
