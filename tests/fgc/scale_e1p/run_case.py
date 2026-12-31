"""One isolated SCALE-E1P case through canonical FGC49D ABI.

The independent oracle calls real SWAP accepted-origin trials and fresh native
WEL solves, not production affine terms. Failure records are retained.
"""
from __future__ import annotations

import argparse
import csv
import ctypes as ct
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import traceback

ROOT = Path(__file__).resolve().parents[3]
DESIGN = ROOT / "research/literature/manuscript_synthesis/scale_e1p"
DAY_SECONDS = 86400.0
DURATION_DAY = 0.5
WINDOW_SECONDS = DAY_SECONDS * DURATION_DAY
FLUX_TOL = 1e-15
HEAD_GUARD = 5e-10
ROOT_WIDTH_M = 5e-11   # reference search precision, not a production gate
MASS_TOL_CM = 1e-12
STOPPING_FLOW_GATE = 4.32e-11
# Separately registered, internal IMS controls; native/physical acceptance gates above remain frozen.
IMS_PROFILES = {
    "baseline": {"rclose": STOPPING_FLOW_GATE},
    "tight_rclose": {"rclose": 2.5e-12},
    "tight_rclose_no_relax": {"rclose": 2.5e-12, "under_relaxation": "NONE"},
    # Symmetric one-active-cell confined system only; separate post-pilot diagnostic.
    "tight_rclose_no_relax_cg": {"rclose": 2.5e-12, "under_relaxation": "NONE", "linear_acceleration":"CG"},
}
REPRESENTATION = {"explicit": 1, "effective": 2, "homogeneous_n1": 3, "homogeneous_11": 4}


def require(condition, detail):
    if not condition:
        raise RuntimeError(detail)


def read_case(case_id):
    cases = list(csv.DictReader((DESIGN / "SCALE_E1P_EXPERIMENT_MATRIX.csv").open()))
    matches = [c for c in cases if c["case_id"] == case_id]
    require(len(matches) == 1, f"unknown or duplicate case: {case_id}")
    return matches[0]


def weighted(values):
    require(len(values) in (1, 2), "unexpected topology")
    return math.fsum(values) / len(values)


def accepted_storage_and_exchange(initial, end, fractions):
    """Ledger amounts are already cell-area weighted (F-GC49B/D context).

    Keep each column's physical gate in native cm, and check its cell-area
    contribution separately. Summing the ledger amounts gives the cell uptake;
    averaging them again would weight the tiles twice.
    """
    require(len(initial)==len(end)==len(fractions) and math.fsum(fractions)==1.0,
            "tile fractions")
    tiles=[]
    for a,b,fraction in zip(initial,end,fractions,strict=True):
        require(fraction>0, "positive tile fraction")
        delta=b["storage_cm"]-a["storage_cm"]
        ledger=b["swap_outward_m"]
        residual=delta+100*ledger/fraction
        tiles.append({"area_fraction":fraction,"storage_change_cm":delta,
            "cell_weighted_swap_outward_m":ledger,
            "native_column_mass_residual_cm":residual,
            "weighted_mass_residual_cm":fraction*residual})
        require(abs(b["ledger_residual_m"])<=MASS_TOL_CM*0.01,"interface ledger balance")
        require(abs(residual)<=MASS_TOL_CM,"SWAP accepted physical storage/exchange balance")
    uptake=-100*math.fsum(r["swap_outward_m"] for r in end)
    cell_residual=math.fsum(f*(b["storage_cm"]-a["storage_cm"])
                            for a,b,f in zip(initial,end,fractions,strict=True))-uptake
    require(abs(cell_residual)<=MASS_TOL_CM,"cell area-weighted SWAP storage/exchange balance")
    return uptake,tiles,cell_residual


def qswap(tiles):
    """Positive outward from SWAP; input tile uptake is positive inward (cm)."""
    return -0.01 * weighted([t["uptake_cm"] for t in tiles]) / WINDOW_SECONDS


def bisection(residual, lo, hi):
    """Bracketed physical endpoint; strict reference precision, no gate relaxation."""
    rlo, rhi = residual(lo), residual(hi)
    if lo == hi:
        require(abs(rlo) <= FLUX_TOL, "zero-rise physical oracle does not close")
        return lo, rlo, [lo, hi], [rlo, rhi]
    if rlo == 0:
        return lo, rlo, [lo, lo], [rlo, rlo]
    if rhi == 0:
        return hi, rhi, [hi, hi], [rhi, rhi]
    require(rlo * rhi < 0, f"unbracketed independent endpoint: {rlo}, {rhi}")
    for _ in range(100):
        mid = (lo + hi) / 2
        rm = residual(mid)
        if rm == 0:
            return mid, rm, [mid, mid], [rm, rm]
        if (hi - lo) <= ROOT_WIDTH_M and abs(rm) <= FLUX_TOL:
            return mid, rm, [lo, hi], [rlo, rhi]
        if mid in (lo, hi):
            break
        if rlo * rm < 0:
            hi, rhi = mid, rm
        else:
            lo, rlo = mid, rm
    raise RuntimeError("independent oracle could not reach frozen residual gate")


class Fixture:
    def __init__(self, path, case):
        self.lib_path = Path(path).resolve()
        self.lib = ct.CDLL(str(self.lib_path))
        self.case = case
        fn = self.lib.scale_e1p_initialize_c
        fn.restype = ct.c_int
        fn.argtypes = [ct.c_int, ct.c_double, ct.c_double, ct.c_int,
                       ct.POINTER(ct.c_int), ct.POINTER(ct.c_double)]
        count, href = ct.c_int(), ct.c_double()
        rc = fn(REPRESENTATION[case["representation"]], float(case["initial_bottom_pressure_cm"]),
                float(case["temporal_budget_cm"]), int(case["nodes"]),
                ct.byref(count), ct.byref(href))
        require(rc == 0, f"fixture initialization rc={rc}")
        self.npart, self.href = count.value, href.value
        require(self.npart == (2 if case["representation"] in ("explicit", "homogeneous_n1") else 1),
                "participant count")
        require(abs(self.href - (-0.03 + float(case["initial_bottom_pressure_cm"])/100)) < 1e-14,
                "datum alignment")
        self.probe_cache = {}

    def receipt(self):
        fn = self.lib.scale_e1p_receipt_c
        fn.restype = ct.c_int
        fn.argtypes = [ct.POINTER(ct.c_int64), ct.POINTER(ct.c_int), ct.POINTER(ct.c_double)]
        rev, commits, data = (ct.c_int64*2)(), (ct.c_int*2)(), (ct.c_double*8)()
        require(fn(rev, commits, data) == 0, "ledger/state receipt")
        return [{"revision": rev[i], "ledger_commits": commits[i], "storage_cm": data[4*i],
                 "swap_outward_m": data[4*i+1], "groundwater_outward_m": data[4*i+2],
                 "ledger_residual_m": data[4*i+3]} for i in range(self.npart)]

    def probe(self, head):
        if head in self.probe_cache:
            return self.probe_cache[head]
        fn = self.lib.scale_e1p_probe_c
        fn.restype = ct.c_int
        fn.argtypes = [ct.c_double, ct.POINTER(ct.c_double), ct.POINTER(ct.c_int)]
        values, counts = (ct.c_double*12)(), (ct.c_int*12)()
        before = self.receipt()
        rc = fn(head, values, counts)
        tiles = []
        for i in range(self.npart):
            v, n = list(values[6*i:6*i+6]), list(counts[6*i:6*i+6])
            tiles.append(dict(zip(("uptake_cm", "storage_start_cm", "storage_end_cm",
                                   "mass_residual_cm", "temporal_indicator", "max_step_mass_residual_cm"), v))
                         | dict(zip(("kernel_status", "accepted_substeps", "retries", "solver_rejections",
                                     "mass_rejections", "temporal_rejections"), n)))
        self.probe_cache[head] = {"head_m": head, "tiles": tiles, "status": rc}
        require(self.receipt() == before, "independent trial changed committed state or ledger")
        require(rc == 0, f"independent accepted-origin trial refused at {head}: rc={rc}, tiles={tiles}")
        require(all(abs(t["mass_residual_cm"]) <= MASS_TOL_CM for t in tiles), "independent SWAP mass gate")
        return self.probe_cache[head]

    def plan(self):
        fn = self.lib.scale_e1p_plan_c
        fn.restype = ct.c_int
        fn.argtypes = [ct.POINTER(ct.c_int64), ct.POINTER(ct.c_double)]
        handle, seed = ct.c_int64(), (ct.c_double*6)()
        before = self.receipt()
        rc = fn(ct.byref(handle), seed)
        require(self.receipt() == before, "predictor probe mutated accepted authority")
        require(rc == 0 and handle.value > 0, f"production plan refused rc={rc}, seed={list(seed)}")
        return handle.value, [list(seed[3*i:3*i+3]) for i in range(self.npart)]


def mf_model(workdir, href, capacitance, rise_cm, source=None, ims_profile="baseline"):
    """Exactly the unit-confined two-cell model, absolute datum aligned.
    source=None selects the live API; numeric source selects independent WEL.
    """
    import flopy
    sim = flopy.mf6.MFSimulation(sim_name="SCALE_E1P", version="mf6", sim_ws=str(workdir))
    flopy.mf6.ModflowTdis(sim, time_units="DAYS", nper=1, perioddata=[(DURATION_DAY, 1, 1.0)])
    # Existing one-cell fixed-interface compatible stopping settings. The
    # actual independent physical and native-budget gates still apply.
    profile=IMS_PROFILES[ims_profile]
    extra={k:profile[k] for k in ("under_relaxation","linear_acceleration") if k in profile}
    flopy.mf6.ModflowIms(sim, complexity="MODERATE", outer_dvclose=1e-14,
                       inner_dvclose=1e-15, rcloserecord=[profile["rclose"], "STRICT"],
                       outer_maximum=100, inner_maximum=100, **extra)
    gwf = flopy.mf6.ModflowGwf(sim, modelname="GWF_1", model_nam_file="GWF_1.nam",
                             list="GWF_1.lst", save_flows=True)
    flopy.mf6.ModflowGwfdis(gwf, nlay=1, nrow=1, ncol=2, delr=1.0, delc=1.0,
                          top=href-0.1, botm=href-1.1)
    flopy.mf6.ModflowGwfic(gwf, strt=href)
    flopy.mf6.ModflowGwfnpf(gwf, icelltype=0, k=capacitance, save_flows=True)
    flopy.mf6.ModflowGwfsto(gwf, iconvert=0, ss=capacitance/2, sy=0.0, transient={0: True})
    flopy.mf6.ModflowGwfchd(gwf, stress_period_data={0: [((0,0,1), href+2*rise_cm/100)]})
    if source is None:
        flopy.mf6.ModflowGwfapi(gwf, maxbound=1, pname="API_SWAP", filename="api_swap.api",
                              save_flows=True)
    else:
        flopy.mf6.ModflowGwfwel(gwf, maxbound=1, stress_period_data={0: [((0,0,0), source)]},
                              save_flows=True)
    flopy.mf6.ModflowGwfoc(gwf, budget_filerecord="scale.cbc", head_filerecord="scale.hds",
                         saverecord=[("BUDGET","ALL"),("HEAD","ALL")],
                         printrecord=[("BUDGET","ALL")])
    sim.write_simulation(silent=True)


def native_budget(workdir, expected_api=None):
    import flopy
    import numpy as np
    listing = flopy.utils.Mf6ListBudget(str(workdir/"GWF_1.lst"))
    require(listing.isvalid(), "native model budget absent")
    inc = listing.get_incremental()
    require(inc is not None and len(inc), "native model budget empty")
    row = inc[-1]
    incoming, outgoing, residual = (float(row[n]) for n in ("TOTAL_IN","TOTAL_OUT","IN-OUT"))
    require(all(math.isfinite(x) for x in (incoming,outgoing,residual)), "nonfinite native budget")
    require(abs(residual) <= max(1e-9,1e-8*(abs(incoming)+abs(outgoing))), "native model balance")
    require(abs(residual) <= STOPPING_FLOW_GATE, "native stopping-flow budget")
    rec = {"total_in_m3_day": incoming, "total_out_m3_day": outgoing, "residual_m3_day": residual,
           "percent_discrepancy": float(row["PERCENT_DISCREPANCY"])}
    if expected_api is not None:
        budget = flopy.utils.CellBudgetFile(str(workdir/"scale.cbc"), precision="double")
        records = []
        try:
            for raw in budget.get_unique_record_names():
                if raw.decode("ascii","ignore").strip().upper() == "API":
                    for data in budget.get_data(kstpkper=(0,0),text=raw.decode("ascii","ignore").strip()):
                        a = np.asarray(data)
                        records.append(float(np.sum(a["q"] if a.dtype.names else a)))
        finally:
            budget.close()
        require(records, "binary API package record absent")
        binary = math.fsum(records)
        scale = max(1.0,abs(binary),abs(expected_api))
        require(abs(binary-expected_api) <= 256*np.finfo(float).eps*scale, "native API component identity")
        rec["binary_api_m3_day"] = binary
    return rec


def wel_solve(exe, href, c, rise, q_m_per_s):
    import flopy
    with tempfile.TemporaryDirectory(prefix="scale-e1p-wel-") as directory:
        work = Path(directory)
        mf_model(work,href,c,rise,source=q_m_per_s*DAY_SECONDS)
        run = subprocess.run([str(exe)],cwd=work,capture_output=True,text=True)
        require(run.returncode == 0 and "Normal termination" in run.stdout,
                "independent WEL solve failed: "+run.stdout[-3000:]+run.stderr[-1000:])
        hds = flopy.utils.HeadFile(str(work/"scale.hds"),precision="double")
        try:
            heads = hds.get_data(kstpkper=(0,0))
            head=float(heads[0,0,0]); boundary=float(heads[0,0,1])
        finally:
            hds.close()
        require(abs(boundary-(href+2*rise/100)) <= HEAD_GUARD, "CHD head mismatch")
        return {"head_m":head,"q_source_m_per_s":q_m_per_s,"native_budget":native_budget(work)}


def endpoint_oracle(fixture, exe, c, rise, output):
    href=fixture.href
    # A measured GW relation, from fresh processes and constant WEL fluxes.
    gw=[wel_solve(exe,href,c,rise,q) for q in (-1e-9,0.0,1e-9)]
    output["groundwater_oracle_samples"]=gw
    m=(gw[2]["head_m"]-gw[0]["head_m"])/2e-9
    hfree=gw[1]["head_m"]
    require(m>0 and math.isfinite(m), "invalid independent q(H) slope")
    require(abs(hfree-(href+rise/100)) <= HEAD_GUARD,"free rise control")
    require(all(abs((g["head_m"]-hfree)/m-g["q_source_m_per_s"]) <= FLUX_TOL for g in gw),
            "independent linear response not resolved")
    def residual(head):
        return qswap(fixture.probe(head)["tiles"])-(head-hfree)/m
    root,r,bracket,bracket_r=bisection(residual,href,href+rise/100)
    tiles=fixture.probe(root)["tiles"]
    source=qswap(tiles)
    fresh=wel_solve(exe,href,c,rise,source)
    require(abs(fresh["head_m"]-root)<=HEAD_GUARD,"fresh WEL endpoint mismatch")
    output["oracle"]={"head_m":root,"residual_m_per_s":r,"q_swap_m_per_s":source,
                      "uptake_cm":weighted([t["uptake_cm"] for t in tiles]),"root_bracket_m":bracket,
                      "root_bracket_residuals_m_per_s":bracket_r,"tile_receipts":tiles,"fresh_wel":fresh,
                      "head_per_flux":m,"free_head_m":hfree}
    return root,m,hfree


def production(fixture, libmf6, exe, c, rise, root, slope, hfree, output, ims_profile="baseline"):
    from xmipy import XmiWrapper
    sys.path.insert(0,str(ROOT/"src/adapter"))
    from fmr_groundwater_application_runtime import FmrGroundwaterApplicationRuntime
    from modflow6_fgc34_ctypes_publisher import Fgc34CtypesPublisher
    from modflow6_groundwater_application_service import (GroundwaterApplicationServiceConfig,
        GroundwaterApplicationServiceStatus,run_groundwater_application_window)
    from modflow6_prepared_solve_session import Modflow6PreparedSolveSession
    class CountingKernel:
        def __init__(self,kernel):
            self.kernel=kernel
            self.counter={"prepare_solve":0,"solve":0,"finalize_solve":0,"finalize_time_step":0}
        def __getattr__(self,name):
            method=getattr(self.kernel,name)
            if name not in self.counter:
                return method
            def wrapped(*args,**kwargs):
                self.counter[name]+=1
                return method(*args,**kwargs)
            return wrapped
    trace=[]
    class ObservedSession(Modflow6PreparedSolveSession):
        def publish_and_solve_iteration(self,bindings,terms):
            status,iterate=super().publish_and_solve_iteration(bindings,terms)
            point={"solve_status":int(status),"terms":[{
                "hcof_m2_per_day":t.hcof_m2_per_day,"rhs_m3_per_day":t.rhs_m3_per_day}
                for t in terms]}
            if iterate is not None:
                head=float(iterate.head_m[0])
                point.update({"iteration":iterate.iteration,"head_m":head,
                    "modflow_converged":bool(iterate.modflow_converged),
                    "head_minus_oracle_m":head-root})
            trace.append(point)
            return status,iterate
    class ObservedRuntime(FmrGroundwaterApplicationRuntime):
        def evaluate_groundwater_fluxes(self,terms,cell_heads_m):
            fluxes=super().evaluate_groundwater_fluxes(terms,cell_heads_m)
            trace[-1]["q_groundwater_m_per_s"]=list(fluxes)
            return fluxes
        def trial_cell_heads(self,cell_heads_m):
            batch=super().trial_cell_heads(cell_heads_m)
            trace[-1]["corrector_valid"]=bool(batch.valid)
            trace[-1]["q_swap_candidate_m_per_s"]=list(batch.cell_q_swap_m_per_s)
            trace[-1]["dq_swap_dh_per_s"]=list(batch.cell_dq_swap_dh_per_s)
            if batch.valid:
                trace[-1]["candidate_independent_physical_residual_m_per_s"]=(
                    batch.cell_q_swap_m_per_s[0]-(cell_heads_m[0]-hfree)/slope)
            trace[-1]["authoritative_receipts_after_trial"]=fixture.receipt()
            return batch
    output["iteration_trace"]=trace
    handle, seed = fixture.plan()
    output["predictor_fd_heads_m"]=seed
    initial=fixture.receipt()
    require(all(r["revision"]==0 and r["ledger_commits"]==0 for r in initial),"dirty origin")
    output["initial_receipts"]=initial
    runtime=ObservedRuntime(fixture.lib_path,handle)
    require(len(runtime.tiles)==fixture.npart and all(t.groundwater_cell_id==830101 for t in runtime.tiles),
            "topology routing")
    require(all(t.area_fraction==1/fixture.npart for t in runtime.tiles),"area fractions")
    fractions=[t.area_fraction for t in runtime.tiles]
    output["area_fractions"]=fractions
    with tempfile.TemporaryDirectory(prefix="scale-e1p-api-") as directory:
        work=Path(directory)
        mf_model(work,fixture.href,c,rise,ims_profile=ims_profile)
        raw=XmiWrapper(lib_path=libmf6,working_directory=work)
        raw.initialize()
        try:
            require("6.8.0" in raw.get_version(),"MODFLOW library version")
            kernel=CountingKernel(raw)
            raw.prepare_time_step(0.0)
            session=ObservedSession(kernel,"GWF_1","API_SWAP",
                                                 Fgc34CtypesPublisher(fixture.lib_path),solution_id=1)
            result=run_groundwater_application_window(runtime,session,GroundwaterApplicationServiceConfig(
                flux_tolerance_m_per_s=FLUX_TOL,max_coupling_iterations=40))
            output["production"]={"status":int(result.status),"published":result.published,
                "iterations":result.iterations,"failure_stage":result.failure_stage,
                "heads_m":list(result.final_heads_m),"residuals_m_per_s":list(result.final_residuals_m_per_s),
                "calls":kernel.counter,"tile_receipts":fixture.receipt()}
            require(all(t.get("authoritative_receipts_after_trial")==initial for t in trace
                        if "authoritative_receipts_after_trial" in t),"tentative trial changed authority")
            if not result.published:
                require(fixture.receipt()==initial, "refused window altered committed authority")
            require(result.status==GroundwaterApplicationServiceStatus.OK and result.published,
                    f"production service refused: {result.status} {result.failure_stage}")
            require(len(result.final_heads_m)==len(result.final_residuals_m_per_s)==1,"per-cell result")
            require(max(map(abs,result.final_residuals_m_per_s))<=FLUX_TOL,"production interface closure")
            require(all(kernel.counter[k]==1 for k in ("prepare_solve","finalize_solve","finalize_time_step")),
                    "production exactly-once solve/publication")
        finally:
            raw.finalize()
            runtime.release()
        end=fixture.receipt()
        require(all(r["revision"]==1 and r["ledger_commits"]==1 for r in end),"tile exactly-once publication")
        uptake,closure,cell_residual=accepted_storage_and_exchange(initial,end,fractions)
        output["production"]["tile_mass_closure"]=closure
        output["production"]["cell_weighted_mass_residual_cm"]=cell_residual
        head=result.final_heads_m[0]
        q=-uptake*0.01/WINDOW_SECONDS
        # The binary API package must match its actual groundwater flux,
        # not the accepted SWAP flux (which may differ within FLUX_TOL).
        q_gw=trace[-1]["q_groundwater_m_per_s"][0]
        q_corrector=trace[-1]["q_swap_candidate_m_per_s"][0]
        require(abs(q-q_corrector)*WINDOW_SECONDS*100<=MASS_TOL_CM,
                "committed ledger and final corrector exchange disagree")
        output["production"].update({"uptake_cm":uptake,"head_m":head,"q_swap_m_per_s":q,
            "q_groundwater_m_per_s":q_gw,
            "native_budget":native_budget(work,expected_api=q_gw*DAY_SECONDS),
            "independent_physical_residual_m_per_s":q-(head-hfree)/slope,
            "head_error_m":head-root,"uptake_error_cm":uptake-output["oracle"]["uptake_cm"]})
        require(abs(q-(head-hfree)/slope)<=FLUX_TOL,"independent physical residual gate")
        require(abs(head-root)<=HEAD_GUARD,"independent endpoint head guard")
        if rise==0:
            require(abs(q)<=FLUX_TOL and abs(head-fixture.href)<=HEAD_GUARD,"zero exchange control")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case-id",required=True)
    parser.add_argument("--fixture",required=True,type=Path)
    parser.add_argument("--mf6",required=True,type=Path)
    parser.add_argument("--libmf6",required=True,type=Path)
    parser.add_argument("--output",required=True,type=Path)
    parser.add_argument("--common-reference",type=Path)
    parser.add_argument("--ims-profile",choices=IMS_PROFILES,default="baseline")
    args=parser.parse_args()
    case=read_case(args.case_id)
    record={"case":case,"status":"NOT_COMPLETED"}
    start=time.perf_counter()
    fixture=None
    try:
        version=subprocess.check_output([str(args.mf6.resolve()),"-v"],text=True).strip()
        require("6.8.0" in version,"MODFLOW executable version")
        record["mf6_version"]=version
        record["configuration"]={"fixed_budget_cm":float(case["temporal_budget_cm"]),
            "registry_optional_temporal_policy":"default-disabled (direct FGC49D fixture route)",
            "nodes":int(case["nodes"]),"seed_qbot_step_cm_day":1e-4,
            "storage_role":"HEAD_STATE_CAPACITANCE","drainage_owner":"NONE",
            "ims_inner_dvclose_m":1e-15,"ims_outer_dvclose_m":1e-14,
            "ims_rclose_m3_day":IMS_PROFILES[args.ims_profile]["rclose"],
            "ims_profile":args.ims_profile,"ims_under_relaxation":IMS_PROFILES[args.ims_profile].get("under_relaxation","MODERATE default"),
            "ims_linear_acceleration":IMS_PROFILES[args.ims_profile].get("linear_acceleration","MODERATE default"),
            "independent_oracle_ims_profile":"baseline","unchanged_native_stopping_flow_gate":STOPPING_FLOW_GATE,
            "analytic_confined_dq_dh_per_s":float(case["C"])/WINDOW_SECONDS}
        fixture=Fixture(args.fixture,case)
        c,rise=float(case["C"]),float(case["free_head_rise_cm"])
        root,slope,hfree=endpoint_oracle(fixture,args.mf6.resolve(),c,rise,record)
        if args.common_reference and args.common_reference.is_file():
            reference=json.loads(args.common_reference.read_text())
            if "oracle" in reference:
                common=reference["oracle"]["head_m"]
                tiles=fixture.probe(common)["tiles"]
                record["common_explicit_head"]={"head_m":common,"tile_receipts":tiles,
                    "uptake_cm":weighted([t["uptake_cm"] for t in tiles])}
            else:
                record["common_explicit_head"]={"status":"BLOCKED_EXPLICIT_ORACLE"}
        production(fixture,args.libmf6.resolve(),args.mf6.resolve(),c,rise,root,slope,hfree,record,args.ims_profile)
        record["status"]="PASS"
    except Exception as exc:
        record["status"]="REFUSED_OR_FAILED"
        record["error"]=str(exc)
        record["traceback"]=traceback.format_exc()
    finally:
        if fixture is not None:
            record["swap_probe_samples"]=list(fixture.probe_cache.values())
        record["elapsed_s"]=time.perf_counter()-start
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(json.dumps(record,indent=2,allow_nan=False)+"\n")
        print(args.case_id, record["status"], record.get("error",""))
    return 0 if record["status"]=="PASS" else 1

if __name__=="__main__":
    raise SystemExit(main())
