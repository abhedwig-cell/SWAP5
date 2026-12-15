# Resume authority, 15 December 2026

Current task: ARCHITECTURE-AND-CLOSURE02 / issue2105.
Initial canonical d56aaaaf513f9dc060477ff4697043370e2e30f0 reconciled128 successors
to original4bec9bd. PR2118 admits the first isolation slice at current canonical
1900d9715397ee43e52e03de58cf443b2d998f39. Working branch:codex/architecture-closure02.
Read STATUS.json, DECISION.md, ACTUAL_CALLGRAPH.md and STATE_OWNERSHIP.csv first.
Real O0/O2 typed/global-isolation, supported off/on/off and native disk probes
have now executed; raw failures remain distinct. Current canonical admission
and complete functional closure are not granted by these local observations.

PR2119 is the pending second slice: one shared eleven-argument HeadCalc declaration
and safe absent-optional guards, final production source93da0adf16ab. Its final
O0/O2 component and native/cold/refusal proofs pass (COMPLETE_INTERFACE_*_RAW.json).
The original-provider typed bridge no longer crashes but fails the unchanged
day-one mass gate; ORIGINAL_BRIDGE_DECISION.md and ORIGINAL_TYPED_*_RAW.json retain
all actual roles. Public hydraulic/drainage/tillage composition passes35 days at
O0/O2, manufactured software scope only. INTERACTION_DEPENDENCIES.json reports
each functional end criterion explicitly; complete public donor/private-state and
generic seasonal macro closure remain open. ORIGINAL_PRIVATE_DECLARATIONS.json
is only a source-bound lexical inventory, never private-state rollback proof.

The affected481-day current Andelst regressions are continuing through normal
public own native checkpoints in at most16-day controller segments. Original
outer900-second interruptions remain ACTUAL_FAILURE_RETAINED. The native20-second
deadline and all physical gates stay unchanged. No completed481-day claim until
the actual CONTROLLER_RECOVERY.json records full direct/independent-cold equality.
All live actors/builds remain registered under the current chat task. Check actual
process/session status before resuming; never launch a duplicate active actor.
Selected PR2119 workflows and the prior canonical metadata retry are queued as
of15December10:09UTC; a queued/skipped/cancelled role is not a PASS.

The bounded RC1 was owner-approved and published on11December with the frozen
tag swap5-water-profiles-2026.12.11 at63ca899. Its original candidate/admission
records are historical snapshots, not current publication status. This work
creates no new release/tag and leaves that frozen distribution unchanged.

The original research contract below is retained as historical starting context.
Its statements that probes were not yet executed and that RC1 was unpublished
must not override the newer actual execution/publication records above.

---

# ARCH-MOD01: uitvoerbare architectuurproef

**Startpunt:** `integration/f-ci-canonical@4bec9bd860b6ff1eec545f1074345108856e5bf0` (GitHub compare op 14 december 2026).
**Issue:** https://github.com/abhedwig-cell/SWAP5/issues/2105
**Scope:** één hydraulisch solvercontract, procescompositie, accepted/private-state ownership, rollback en herstart.
**Status:** SOURCE_REVIEW_COMPLETE_FIRST_PASS; NO_NEW_COMPILE_OR_NUMERICAL_RUN. De volgende proeven zijn nog niet uitgevoerd.

## 1. Reeds broncodegebonden observaties

1. `integration/release-consolidation01/MODULARITY_ASSESSMENT.json`: twaalf gemeenschappelijk gecompileerde transactionele/canonical modules, maar verschillende fysische donor- en FMR-adapters. Geen identieke fysieke solver-callgraph aangetoond.
2. `src/solver/mod_soil_water_solver_contract.f90`: `soil_water_solver_t` en bestaande typed request/result en constitutive, source_sink, root_sink, top, dynamic_top en macropore_exchange provider interfaces. Bouw hierop, introduceer niet een tweede abstractielaag.
3. `src/adapter/mod_reference_richards_legacy_binding.f90`: concrete `reference_richards_legacy_solver_t`, `headcalc` interface en imports `variables`, `MOD_grid`, `MOD_swap_base`; `reference_richards_legacy_workspace_t` houdt worker, state binding, trial guess en converged surface state vast. Bewijs of private trial mutations volledig gescheiden blijven, neem dat niet aan.
4. `src/runtime/mod_fmr_serialized_multiswap_runtime.f90`: `kernel_committed_state_t`, `kernel_checkpoint_t`, `kernel_candidate_state_t` en expliciete FMR receipts. Onderzoek welke output/state uit dit pad generiek gedeeld kan worden.
5. `src/runtime/mod_fmr_serialized_reference_backend.f90`: provider/backend met transactionele en kernelcontracten. Traceer de actuele public callers en exact source bindings.
6. De bestaande gezamenlijke RC1 (`integration/release-consolidation01/CANONICAL_ADMISSION_RECEIPT.json`) is canoniek geadmitteerd in een **begrensde** twee-profielscope, niet formeel gepubliceerd. Freeze zijn bestaande echte fysieke en native bewijs.

Dit zijn statische inspecties, geen bewezen defecten of uitgevoerd experiment.

## 2. Eerste verticale slice: actual callgraph en ownership

Reconcilieer actuele canonical HEAD bij hervatting, inventariseer overlapping PR's en lees `AGENTS.md`, `docs/architecture/invariants.md`, `docs/verification/principles.md`.

Schrijf twee broncodegebonden, volledig doorlopen callgraphs:

- Donor non-macro: user input → material, root/drain/ET → typed solver request → `headcalc`/donor → final mass/residual → accepted commit or discard → native/restart.
- FMR macro: user input → core material, state and potential-wall-v5 → typed solver → fresh same-state coupled residual + opposite exchanges → candidate + commit/discard → native/restart.

Per grens: welke module bezit de authoritative parameters, de base/candidate/accepted toestand, de numerieke workspace, historische private `SAVE`/globale toestand, afgeleide caches, de flux- en massaledger en de native encoding? Vind actieve concrete callers en noteer file/function/line.

## 3. Uitvoerbare discriminatoren, eerst klein

**T1 Backend-neutraliteit:** Kies aantoonbaar dezelfde fysieke subcase voor beide backends; zo'n fysiek gemeenschappelijke scope moet vooraf uit broncontracten worden afgeleid, niet aangenomen. Vergelijk hydraulische toestanden, fluxen, solver status, mass/residual contract op relevante toleranties. Als geen gedeelde fysische scope bestaat: test contractvorm en lifecycle met afzonderlijke eigen referenties en markeer direct fysiek vergelijken NOT_APPLICABLE.

**T2 Macro off/on/off:** Zelfde worker en twee onafhankelijke kolommen, onafhankelijke committed checkpoints, off exact terugkeer onder onveranderde source/native identity; geen lekken via scratch of global/private state.

**T3 Procescompositie:** Hydraulica+drainage+grondbewerking in een al source-valid profiel. Vervang eerst één bestaande configuratiebridge door een module-/interfacegestuurde compositie zonder nieuwe fysische vergelijking; meet of nieuwe selectors zonder codewijziging werken. Indien de onderzochte triple originele beperkingen heeft, kies een andere geldige triple en registreer waarom.

**T4 Transactionele private state:** Na een werkelijk geweigerde trial inspecteer volledige accepted/public en private `SAVE`/module state en native bytes; herhaal direct vanuit hetzelfde committed origin zonder herstel buiten het owning contract. Een fresh direct trial moet dezelfde fysische eindtoestand geven. Reporteer ontbrekende private-state observability als onbeslist en voorkom een valse PASS.

Alle tests: O0/O2, relevante compiler/platform en volledige per-component mass/energy afhankelijkheden; fail closed.

## 4. Beslisboom voor codewijzigingen

- *Echt nieuw gekoppeld proces?* Kies beperkte nieuw gekwalificeerde interface en integratieproef.
- *Verborgen state/caches?* Maak één generieke ownership/invalidatie-oplossing, niet ad-hoc combinaties.
- *Alleen input/dispatcher guard?* Hergebruik bestaande typed contract en bestaand bewijs als dependency unchanged; geen physics opnieuw.
- *Alleen metadata?* Source/CI qualification, geen ongewijzigde modelperiode.
- *Een nieuw solverbeleid?* Houd afzonderlijk van fysica en behoud invariants.

Kies maximaal één bewezen generieke verbetering in deze eerste slice, test op ten minste twee concrete use cases. Geen brede refactoring.

## 5. Meetbaar resultaat

Maak de volgende compacte records onder deze directory:

- `ACTUAL_CALLGRAPH.md`: beide concrete routes met source location.
- `STATE_OWNERSHIP.csv`: owners/readers/writers, private and public state, rollback semantics.
- `TEST_SELECTION.json`: tests, fysieke claim, afhankelijkheden, selecties, bestaande evidence en NO_TESTED-rollen.
- `COMPOSITION_RESULTS.md`: real compiler/model logs, failures, conservation, restart and code delta.
- `DECISION.md`: of en waarom één uniforme fysieke interface haalbaar is; concrete volgende architectuurslice.

Bewaar voor alle uitgevoerde proeven de actual Git source, binary and CI identities. Rapporteer geen QUALIFIED voor niet-uitgevoerde proeven. Laat RC1, macro-off en v5 evidence ongemoeid.

## 6. Uitvoering

Voer nu het echte T1–T4-onderzoek uit, met de kleinste hard bewijsbare case eerst; breng daarna één generieke structurele verbetering aan indien de test die rechtvaardigt. Werk in grote autonome blokken, geen nieuwe code voor elk historisch selectorproduct.

Ga na iedere succesvolle batch door naar de volgende dependency-ordered architectuurslice binnen de werkende sessie. Maak na afloop recoverable commit/PR en draag over aan eventuele parallelle F-CI/energy eigenaren zonder concurrerende shared-source edits.

**Acceptance:** geen fictieve volledige modulariteit. Toon één concrete compositie zonder extra combinatie-specifieke fysische code én een echte rollback/restart-proef met behoud; onderscheid de reeds gemeenschappelijke lifecycle van de nog verschillende fysische adaptors.
