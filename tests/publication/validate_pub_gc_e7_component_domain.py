#!/usr/bin/env python3
"""Qualify the preregistered PUB-GC E7 realistic component-domain outcome.

This is deliberately a fail-closed publication qualification. It does not
change or execute alternative physics. It proves that the two frozen Hupsel
days require active drainage while the current production prescribed-head
groundwater owner rejects drainage_response_active for bottom mode 5.

A component-domain result is a valid preregistered E7 outcome.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

selection = json.loads((ROOT / "docs/publication/PUB_GC_E7_STANDALONE_SELECTION_RESULT.json").read_text())
wu01 = json.loads((ROOT / "integration/audits/PPA_WU01_STATUS.json").read_text())
wu02 = json.loads((ROOT / "integration/audits/PPA_WU02_STATUS.json").read_text())
wu03 = json.loads((ROOT / "integration/audits/PPA_WU03_STATUS.json").read_text())
m1 = json.loads((ROOT / "integration/m1/M1_C3_FINAL_WHOLE_HUPSEL_TYPED_ADAPTER_QUALIFICATION.json").read_text())
e6 = json.loads((ROOT / "docs/publication/PUB_GC_E6_ACTIVE_DRAINAGE_RESULT.json").read_text())
source = (ROOT / "src/runtime/mod_fmr_production_application_bootstrap.f90").read_text()
backend = (ROOT / "src/runtime/mod_fmr_serialized_reference_backend.f90").read_text()

def statements(text: str) -> str:
    # Only the unquoted Fortran guards below are matched. Discard comments
    # and continuation markers so disabled checks cannot satisfy this gate.
    lines = (line.partition("!")[0] for line in text.splitlines())
    return "".join("".join(lines).lower().replace("&", "").split())


def require(cond: bool, message: str) -> None:
    if not cond:
        raise SystemExit("PUB_GC_E7_FAIL " + message)

require(selection["status"] == "FROZEN_BEFORE_COUPLED_OUTPUT", "selection not frozen")
require(selection["coupled_output_observed"] is False, "coupled output observed before selection")
require(selection["prerequisite_authority"]["m1_overall_verdict"] == "M1_CLOSED_CURRENT_CANONICAL", "M1 not closed")
require(m1["qualification_verdict"] == "PASS_FINAL_WHOLE_HUPSEL_TYPED_ADAPTER", "whole-Hupsel typed authority absent")

selected = selection["selected_days"]
for role in ("median_dynamics_control", "high_dynamics_day"):
    require(selected[role]["drainage_out_cm"] > 0.0, role + " has no positive Hupsel drainage evidence")

init_start = source.index("subroutine production_application_initialize")
init_end = source.index("end subroutine production_application_initialize")
init = source[init_start:init_end]
validate_start = source.index("logical function tile_config_valid")
validate_end = source.index("end function tile_config_valid")
validate = source[validate_start:validate_end]

require("groundwater_profile = groundwater_profile .and. config%tiles(i)%parameters%bottom_mode == 5" in init,
        "groundwater owner no longer bound to bottom_mode=5")
# Require the complete dispatch and refusal path, including the four profile
# flags added since the original three-argument E7 check.
dispatch = statements("""
    do i = 1, n
      if (.not. tile_config_valid(config%tiles(i), n, i, config%file_weather_daystart,
          config%file_weather_rooted, config%explicit_pmdirect_interception, config%standard_macropore)) then
        status = FMR_APP_BOOT_PROFILE_NOT_ADMITTED
        return
      end if
""")
initializer = statements(init)
require(initializer.count(dispatch) == 1, "tile validation or profile rejection missing")
require(initializer.index(dispatch) < initializer.index("allocate(self%columns"),
        "profile rejection no longer precedes owner-state allocation")
require("groundwater_profile=groundwater_profile.and.config%tiles(i)%parameters%bottom_mode==5.and."
        ".not.config%tiles(i)%ordinary_prescribed_head" in initializer, "mode-5 owner changed")

guard = statements(validate)
require(guard.count("valid=.true.") == 1, "unexpected tile admission")
before = guard.split("valid=.true.")[0]
require("valid=.false.if(macro_profile)thenvalid=ntiles==1.and.slot==1.and."
        "standard_macro_tile_valid(tile)returnendif" in before, "macro profile dispatch changed")
macro = source[source.index("logical function standard_macro_tile_valid"):validate_start]
require("if(tile%parameters%bottom_mode/=2.and.tile%parameters%bottom_mode/=7.and."
        "tile%parameters%bottom_mode/=3)return" in statements(macro).split("valid=.true.")[0],
        "standard macro profile may now admit mode 5")
require(".or.(tile%parameters%drainage_response_active.and..not.tile%parameters%frost_response_drainage_active)"
        ".or.tile%parameters%tabulated_hydraulics_active)return" in before,
        "ordinary drainage-response rejection missing")
require("if(tile%parameters%root_extraction_active)then" in before and
        "if(tile%parameters%bottom_mode/=2.and.tile%parameters%bottom_mode/=7)return" in
        before.split("if(tile%parameters%root_extraction_active)then", 1)[1].split(
            "if(allocated(tile%base_forcing%crop_oxygen))", 1)[0], "root-extraction rejection missing")

# The frost exception requires active frost drainage, itself confined to mode 2.
check = "if(.not.fmr_frost_response_drainage_configuration_valid(tile%parameters))return"
require(check in before, "frost response dispatch missing")
response = backend[backend.index("logical function fmr_frost_response_drainage_configuration_valid"):
                   backend.index("end function fmr_frost_response_drainage_configuration_valid")]
response = statements(response)
require("if(.not.parameters%frost_response_drainage_active)then" in response and
        "returnendifok=.false.if(.not.parameters%frost_drainage%active.or."
        ".not.parameters%drainage_response_active)return" in response,
        "frost response need not activate frost drainage")
frost = before.split(check, 1)[1].partition("if(tile%parameters%frost_drainage%active)then")[2]
require("if(tile%parameters%bottom_mode/=2)return" in frost.split("endif", 1)[0],
        "frost drainage not restricted to mode 2")
require("if(tile%parameters%bottom_mode/=5.and.tile%parameters%bottom_mode/=7.and." in before,
        "mode-5/mode-7 lower-boundary authority disappeared")
require("tile%parameters%bottom_mode/=7.and.tile%parameters%bottom_mode/=2.and." in before,
        "PPA-WU02 typed prescribed-qbot mode-2 admission missing from reconciled source")

profiles = wu01["admitted_restricted_profiles"]
require("bottom_mode=5" in profiles["groundwater"], "WU01 groundwater profile changed")
require(wu01["verdict"] == "CANONICAL_ADMITTED_RESTRICTED_PRODUCTION_CLOSED", "WU01 not admitted/closed")
require(wu02["status"] == "CANONICAL_ADMITTED_CLOSED", "WU02 state unexpected")
require(wu02["first_slice"]["semantic_delta"].startswith("Admit homogeneous bottom_mode=2"),
        "WU02 unexpectedly changed from bounded mode-2 admission")
require("mixed bottom-mode production profiles" in wu02["first_slice"]["explicitly_not_admitted"],
        "WU02 unexpectedly broadened mixed profile ownership")
require(wu03["state"] == "CANONICAL_ADMITTED_CLOSED", "WU03 state unexpected")
require(any("mixed PPA-WU01 bottom_mode=5/7" in x for x in wu03["explicit_nonclaims"]),
        "WU03 unexpectedly broadened WU01 ownership")

cause = e6["structural_cause"]
require("bottom_mode == 5" in cause["head_forcing_materializer_requirement"],
        "prescribed-head mode-5 authority changed")
require("bottom_mode == 2" in cause["smooth_drainage_projection_requirement"],
        "active-drainage route authority changed")
require(e6["reference_corrector"]["transaction_calls"] == 0,
        "E6 precedent no longer pretransactional")
require(e6["reference_corrector"]["kernel_result_status_name"] == "KERNEL_STATUS_NOT_ADMITTED",
        "E6 precedent status changed")

print("PUB_GC_E7_SELECTED_DAYS_FROZEN=PASS")
print("PUB_GC_E7_M1_WHOLE_HUPSEL_AUTHORITY=PASS")
print("PUB_GC_E7_HUPSEL_DRAINAGE_REQUIRED_ON_MEDIAN_DAY=PASS")
print("PUB_GC_E7_HUPSEL_DRAINAGE_REQUIRED_ON_HIGH_DAY=PASS")
print("PUB_GC_E7_PRESCRIBED_HEAD_OWNER_BOTTOM_MODE5=PASS")
print("PUB_GC_E7_ACTIVE_DRAINAGE_PROFILE_FAILS_BEFORE_OWNER_ALLOCATION=PASS")
print("PUB_GC_E7_E6_PRECEDENT_PRETRANSACTION_NOT_ADMITTED=PASS")
print("PUB_GC_E7_NO_WU02_PROCESS_PROFILE_WIDENING=PASS")
print("PUB_GC_E7_NO_WU03_PROFILE_WIDENING=PASS")
print("PUB_GC_E7_OUTCOME=REALISTIC_COMPONENT_DOMAIN_LIMIT")
