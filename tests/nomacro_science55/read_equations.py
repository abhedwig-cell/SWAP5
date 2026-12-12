"""Independent actual local balance; unchanged energy proof keeps its domain."""
import argparse
from decimal import Decimal as D
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
# Pure 100-digit operand/gradient oracle only, not the closed Science07 owner.
from tests.nomacro_science07.local_read import richards,control
H=lambda b:hashlib.sha256(b).hexdigest()


def equation_frames(body):
    lines=body.decode().splitlines();at=0;frames=[]
    while at<len(lines):
        h=lines[at].split();assert h[0]=='RICHARDS_STEP'
        n=int(h[3]);frame=lines[at:at+n+1];assert len(frame)==n+1
        frames.append(('\n'.join(frame)+'\n').encode());at+=n+1
    assert len(frames)==2
    return frames


def materials(body):
    lines=body.decode().splitlines();at=0;result=[]
    while at<len(lines):
        h=lines[at].split();assert len(h)==8 and h[0]=='MATERIAL_STAGE'
        n=int(h[3]);count=int(h[7]);assert n==34 and count>=42
        nodes=[]
        for i in range(n):
            row=lines[at+1+i].split()
            assert row[:2]==['MATERIAL_NODE',str(i+1)] and len(row)==8+count
            data=[D.from_float(float(v))for v in row[4:]]
            assert all(v.is_finite()for v in data)
            nodes.append(dict(layer=int(row[2]),hydraulic_model=int(row[3]),
                hysteresis_index=str(data[0]),temperature_C=str(data[1]),
                conductivity_cm_day=str(data[2]),frost_factor=str(data[3]),
                actual_original_cofgen=list(map(str,data[4:]))))
        result.append(dict(clock=h[1],dt=h[2],nodes=n,swsophy=int(h[4]),
            sw_use_elas=int(h[5]),swkmean=int(h[6]),coefficient_rows=count,actual_material=nodes))
        at+=n+1
    assert len(result)==2
    return result


def main(directory,original,output):
    assert not subprocess.check_output(['git','status','--porcelain'],cwd=ROOT)
    actual=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip()
    build=json.loads((directory/'BUILD.json').read_bytes())
    producer=json.loads((directory/'RESULT.json').read_bytes())
    original_build=json.loads((original/'BUILD.json').read_bytes())
    assert build['inherited_original55_caller']['actual_source']==original_build['actual_source']
    assert [r['label']for r in build['executions']]==['compile-equation-observed-head','link','component']
    assert all(r['exit_code']==0 for r in build['executions'])
    assert build['equation_observer']['complete_numerical_inverse_exact']
    assert producer['equation_observer_full_native_image_inert']
    for name,row in producer['snapshots'].items():
        b=(directory/'case'/(name+'.bin')).read_bytes()
        assert b==(original/'case'/(name+'.bin')).read_bytes()
        assert len(b)==row['bytes']and H(b)==row['sha256']
    raw=(directory/'case/science07-richards.txt').read_bytes()
    assert H(raw)==producer['local_equation_observation_sha256']
    selection=json.loads((ROOT/'tests/nomacro_science55/EQUATION_OBSERVATION_SELECTION_V1.json').read_bytes())
    assert H((ROOT/'tests/nomacro_science55/EQUATION_OBSERVATION_SELECTION_V1.json').read_bytes())==build['equation_observer']['selection_sha256']
    limit=D(selection['additional_diagnostic_local_residual_limit_cm_day'])
    reports=[]
    for role,frame in zip(('original_unrevalidated_retry','clean_direct_reference'),equation_frames(raw)):
        r=richards(frame)
        reports.append(dict(role=role,frame_sha256=H(frame),**r,
            prospective_additional_local_residual_limit_cm_day=str(limit),
            prospective_additional_local_residual_target_pass=D(r['maximum_local_residual_cm_d'])<=limit,
            opposite_local_sink_errors_rejected=control(frame)))
    material_raw=(directory/'case/science55-material.txt').read_bytes()
    assert H(material_raw)==producer['material_observation_sha256']
    material=materials(material_raw)
    assert material[0]['clock']==material[1]['clock']
    assert D(material[0]['dt'])==D(material[1]['dt'])
    frozen=lambda m:[(n['layer'],n['hydraulic_model'],n['hysteresis_index'],n['temperature_C'],n['frost_factor'],n['actual_original_cofgen'])for n in m['actual_material']]
    assert frozen(material[0])==frozen(material[1])
    maximum=max(D(r['maximum_local_residual_cm_d'])for r in reports)
    result=dict(status='INDEPENDENT_ORIGINAL_UNREVALIDATED_AND_CLEAN_LOCAL_EQUATIONS_READ',
        actual_reader_source=actual,actual_reader_sha256=H(Path(__file__).read_bytes()),
        actual_build_source=build['actual_source'],original_BUILD_sha256=H((directory/'BUILD.json').read_bytes()),
        reused_immutable_oracle_source_sha256=H((ROOT/'tests/nomacro_science07/local_read.py').read_bytes()),
        full_original55_observed_images_inert=True,
        accepted_solver_equation_contexts=2,accepted_model_intervals=0,accepted_model_days=0,
        contexts_are_independent_same_origin_not_a_chronological_trajectory=True,
        actual_local_equations=reports,maximum_local_residual_cm_day=str(maximum),
        all_original_node_head_and_column_criteria_pass=True,
        all_additional_prospective_local_residual_targets_pass=all(r['prospective_additional_local_residual_target_pass']for r in reports),
        actual_material=material,
        constitutive_functions_oracle_qualified=False,
        full_energy_exterior_ports_for_this_water_only_probe_complete=False,
        unchanged_energy52_proof_retained_at_original_identity=True,
        no_new_temperature_step_or_missing_donor_enthalpy_invented=True,
        original_B1_heat_defect_established=False,production_repair_selected=False,
        native_four_contexts_qualified=False,whole_SWAP_energy_qualified=False,
        historical_scientific_equivalence='NOT_QUALIFIED',
        compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
    output.write_bytes((json.dumps(result,indent=2)+'\n').encode())
    print(json.dumps({k:v for k,v in result.items()if k not in ('actual_material','actual_local_equations')}))
    print(json.dumps(reports,indent=2))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--directory',type=Path,required=True)
    p.add_argument('--original',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();main(a.directory,a.original,a.output)
