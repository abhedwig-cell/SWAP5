"""Reproducibility and signed SCALE decomposition; never impute a failed case."""
from __future__ import annotations
import csv
import json
import math
from pathlib import Path
import sys

DESIGN=Path(__file__).resolve().parents[3]/"research/literature/manuscript_synthesis/scale_e1p"
METRICS=("uptake_cm","head_m")

def strip_timing(value):
    if isinstance(value,dict):
        return {k:strip_timing(v) for k,v in value.items() if k not in ("elapsed_s",)}
    if isinstance(value,list):
        return [strip_timing(v) for v in value]
    return value

def mean(values):
    return math.fsum(values)/len(values)

def quantities(record,route):
    if route=="oracle":
        r=record["oracle"]
        start=mean([v["storage_start_cm"] for v in r["tile_receipts"]])
        end=mean([v["storage_end_cm"] for v in r["tile_receipts"]])
    else:
        r=record["production"]
        start=mean([v["storage_cm"] for v in record["initial_receipts"]])
        end=mean([v["storage_cm"] for v in r["tile_receipts"]])
    return {k:r[k] for k in METRICS}|{"storage_start_cm":start,"storage_end_cm":end,
        "storage_change_cm":end-start}

def subtract(a,b):
    return {k:a[k]-b[k] for k in a}

def contrasts(exp,eff):
    out={}
    for route in ("oracle","production"):
        a,b=quantities(exp,route),quantities(eff,route)
        out[route]=subtract(b,a)
        out[route+"_uptake_percent_of_explicit"]=100*out[route]["uptake_cm"]/a["uptake_cm"] if a["uptake_cm"]!=0 else None
    out["coupling_explicit"]=subtract(quantities(exp,"production"),quantities(exp,"oracle"))
    out["coupling_effective"]=subtract(quantities(eff,"production"),quantities(eff,"oracle"))
    out["coupling_contrast"]=subtract(out["production"],out["oracle"])
    if "uptake_cm" in eff.get("common_explicit_head",{}):
        common=eff["common_explicit_head"]["uptake_cm"]
        a,b=exp["oracle"]["uptake_cm"],eff["oracle"]["uptake_cm"]
        out["common_head_aggregation_uptake_cm"]=common-a
        out["feedback_uptake_cm"]=b-common
        out["common_head_identity_residual_cm"]=(b-a)-((common-a)+(b-common))
    return out

def main():
    directory=Path(sys.argv[1])
    diagnostic="--diagnostic" in sys.argv[2:]
    require_replay="--require-o0-replay" in sys.argv[2:]
    if diagnostic:
        from run_matrix import DIAGNOSTIC_CASES
    rows=list(csv.DictReader((DESIGN/"SCALE_E1P_EXPERIMENT_MATRIX.csv").open()))
    if diagnostic:
        rows=[r for r in rows if r["case_id"] in DIAGNOSTIC_CASES]
    evidence={}
    report={"scope":"research-only targeted stopping diagnostic, not full pilot" if diagnostic else "research-only contrast; no change to canonical acceptance",
            "reproducibility":{},"independent_oracle_contrasts":{},"contrasts":{},"decomposition":{},"controls":{},"refusals":[]}
    fail=False
    independent={}
    for row in rows:
        key,level=row["case_id"],row["level"]
        if not (directory/"O0"/level/"summary.json").exists() and level!="D1":
            continue
        records=[]
        for opt in ("O0","O2"):
            f=directory/opt/level/(key+".json")
            record=json.loads(f.read_text()) if f.is_file() else {"status":"MISSING_RECEIPT"}
            records.append(record)
            if record["status"]!="PASS":
                report["refusals"].append({"case":key,"optimization":opt,"status":record["status"],"error":record.get("error")})
                fail=True
        # Completed independent calculations are valid observations even when
        # the later production service refuses. Keep them distinct from accepted
        # production contrasts and never impute a missing production result.
        if all("oracle" in r for r in records):
            a,b=records
            oracle_exact=(a["oracle"]==b["oracle"] and
                          a.get("common_explicit_head")==b.get("common_explicit_head"))
            independent[key]=(a,oracle_exact)
        if require_replay:
            p=directory/"replay"/"O0"/level/(key+".json")
            replay=json.loads(p.read_text()) if p.is_file() else {"status":"MISSING_RECEIPT"}
            exact=(records[0]["status"]==replay["status"]=="PASS" and
                   strip_timing(records[0])==strip_timing(replay))
            report.setdefault("fresh_O0_replay",{})[key]={"status":replay["status"],"exact_except_elapsed":exact}
            if not exact:
                fail=True
        if all(r["status"]=="PASS" for r in records):
            same=strip_timing(records[0])==strip_timing(records[1])
            report["reproducibility"][key]={"exact_except_elapsed":same,
                "O2_minus_O0":subtract(quantities(records[1],"production"),quantities(records[0],"production"))}
            if not same:
                # Not a physical tolerance modification; hold refinement for review.
                fail=True
            evidence[key]=records[0]
    for row in rows:
        if row["purpose"]!="primary" or row["representation"]!="explicit":
            continue
        key=row["case_id"]
        other=key.removesuffix("_explicit")+"_effective"
        if key in independent and other in independent:
            a,ax=independent[key]; b,bx=independent[other]
            u,v=a["oracle"]["uptake_cm"],b["oracle"]["uptake_cm"]
            common=b.get("common_explicit_head",{}).get("uptake_cm")
            observed={"explicit_uptake_cm":u,"effective_uptake_cm":v,
                "coupled_difference_cm":v-u,"coupled_difference_percent":100*(v-u)/u if u else None,
                "oracle_exact_O0_O2":ax and bx,
                "production_pair_accepted":key in evidence and other in evidence}
            if common is not None:
                observed.update(common_head_aggregation_cm=common-u,feedback_cm=v-common)
            report["independent_oracle_contrasts"][key.removesuffix("_explicit")]=observed
        if key in evidence and other in evidence:
            c=contrasts(evidence[key],evidence[other])
            report["contrasts"][key.removesuffix("_explicit")]=c
            if "common_head_aggregation_uptake_cm" not in c:
                fail=True
    for key in list(report["contrasts"]):
        if not key.startswith("D1_"):
            continue
        suffix=key[3:]
        c=report["contrasts"]
        if f"D0_{suffix}" not in c or f"D2_{suffix}" not in c:
            continue
        d0,d1,d2=(c[f"{lev}_{suffix}"] for lev in ("D0","D1","D2"))
        spatial=subtract(d1["oracle"],d2["oracle"])
        temporal=subtract(d0["oracle"],d1["oracle"])
        coupling=d0["coupling_contrast"]
        base=d2["oracle"]
        total={k:math.fsum([base[k],spatial[k],temporal[k],coupling[k]]) for k in base}
        entry={"D2_oracle_contrast":base,"space_D1_minus_D2":spatial,"time_D0_minus_D1":temporal,
               "coupling_D0_production_minus_oracle":coupling,"D0_production_contrast":d0["production"],
               "identity_residual":subtract(d0["production"],total),
               "representation_refinement":{}}
        for rep in ("explicit","effective"):
            a,b,z=(quantities(evidence[f"{lev}_{suffix}_{rep}"],"oracle") for lev in ("D0","D1","D2"))
            entry["representation_refinement"][rep]={"time_D0_minus_D1":subtract(a,b),"space_D1_minus_D2":subtract(b,z)}
        report["decomposition"][suffix]=entry
    for key,rec in evidence.items():
        if rec["case"]["purpose"]=="zero_exchange":
            report["controls"][key]=quantities(rec,"production")|{"q_swap_m_per_s":rec["production"]["q_swap_m_per_s"]}
    a,b="D1_dry_identity_homogeneous_n1","D1_dry_identity_homogeneous_11"
    if a in evidence and b in evidence:
        report["controls"]["homogeneous_N1_minus_11"]={route:subtract(quantities(evidence[a],route),quantities(evidence[b],route)) for route in ("oracle","production")}
    report["status"]="HOLD_FOR_REVIEW" if fail else "EXECUTED_SELECTED_MATRIX_PENDING_SCIENTIFIC_REVIEW"
    (directory/"comparison.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    print(report["status"],len(evidence),"paired cases;",len(report["refusals"]),"refusals")
    return int(fail)

if __name__=="__main__":
    raise SystemExit(main())
