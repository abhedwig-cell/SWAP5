# Read-only late outer coupling witness

The optional existing diagnostics unit now emits a general pool/root witness
at outer153..160, after the current ground trial has produced. The older bare
trace is retained. No numerical policy, physical request, source, gate, state
or flux is changed. All arrays are actual current native trial inputs/results.
An incomplete forensic execution remains incomplete; partial CSV/profile output
must never be reconstructed or admitted as a complete interval/state.

Fields, in native write order after each label:

- COUPLED_PHASE_POINT: iteration, bare logical, bare skinC, actual groundC,
  canopyC, numerical poolT/poolicefraction, Qg/Qc/Rg/Rc/errorJm-2 per step.
- COUPLED_VAPOR: iteration, lagged/actual groundmm, lagged/actual unweighted wet
  potentialmm, lagged/actual unweighted dry potentialmm, lagged/actual nodeC.
- COUPLED_GROUND_INPUT: iteration, rain/snowmm and donorC, generic material
  liquid/icemm and donorC, signed vapormm/donorC, infiltration/exfiltrationmm,
  soil donorC, actual pool heatJm-2.
- COUPLED_STORES: iteration, retained initial canopyL/I, actual canopyL/I/T,
  actual groundL/I/T, pre-water available groundL/I/T. Stocksmm, temperaturesC.
- COUPLED_ROOT_TOTAL: iteration, potential/actual transpirationmm, previous
  nodal root quantity defectmm, hydraulic weight, sticky relaxation logical.
- COUPLED_ROOT_SINK: iteration, actual used native nodal sinks in cm/day.
- COUPLED_GUESS_H / RAW_H: iteration, actual guessed/raw candidate heads in cm.
- COUPLED_GUESS_THETA / RAW_THETA: iteration, native water-equivalent total
  contents in cm3/cm3, including fixed soilice for the water solve.
- COUPLED_USED_DONOR_T / CURRENT_HEAT_T: iteration, root input/native heat
  temperaturesC. The latter is not substituted into the already-used sink.

The first bounded actual diagnostic uses immutable compiled0530 source plus
ONLY this print override, original Catmaize January1 seed/full1035 inputs,
with no foreign-image checkpoint import. Before the May17 19h witness,
3321complete accepted interval rows match the same physical0530 monthly-native
cold run byte exactly. The compared172739complete profile rows also match,
excluding duplicate month bootstrap profiles. This is accepted-prefix parity,
not full May completion or a claim that a timed-out profile tail is complete.
Exact build/run source hashes, arrays and elapsed times remain in the owned
forensic recipe until central custody; no physical fix is inferred from them.
