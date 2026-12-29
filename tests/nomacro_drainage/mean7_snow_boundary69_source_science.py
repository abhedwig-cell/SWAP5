"""Read exact emitted native/CDE/crop parents; this is source A, never runtime B."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys
R=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'app/hybrid_water'))
H=lambda b:hashlib.sha256(b).hexdigest()


def main():
    p=argparse.ArgumentParser();p.add_argument('--evidence',type=Path,required=True);p.add_argument('--report',type=Path,required=True);a=p.parse_args();E=a.evidence
    g=lambda *v:subprocess.check_output(['git',*v],cwd=R)
    head=g('rev-parse','HEAD').decode().strip();assert not g('status','--porcelain=v1','--untracked-files=all','--ignored')
    before=json.loads((E/'SWKMEAN69_MEAN2_SOURCE_PREIMAGE_V1.json').read_bytes())
    after=json.loads((E/'SWKMEAN69_MEAN7_SOURCE_POSTIMAGE_V2.json').read_bytes())
    assert before['emitted']==after['emitted']==12 and not before['refused'] and not after['refused']
    assert before['compiler_executions']==after['compiler_executions']==before['model_executions']==after['model_executions']==0
    old=Path(json.loads((E/'SWKMEAN69_SOURCE_PREIMAGE_ALLOCATION_V1.json').read_bytes())['path'])/'mean2'
    new=Path(json.loads((E/'SWKMEAN69_SOURCE_POSTIMAGE_ALLOCATION_V2.json').read_bytes())['path'])
    inputs=E/'mean7-snow-boundary69-source-inputs-v1';manifest=json.loads((inputs/'INPUTS.json').read_bytes())
    reference=Path('C:/Users/Veldh012/swap5-coverage-evidence/J_windows_provider')
    from experimental_project import load
    from mean7_table60_native import inverse_macro as water_parent
    from mean7_constituents61_native import inverse_macro as cde_native_parent
    from mean7_snow_boundary69 import cde_parent
    from mean7_crop63 import expected_crop_source
    from mean7_crop63_native_guard import parent as crop_main_parent
    from mean7_thermal62_native_guard import parent as thermal_main_parent
    from snow_undrained_source_guard import validate_source
    from groundwater_water_output import metadata as source_output_metadata
    rows=[]
    for i,item in enumerate(manifest['cases']):
        prior=old/('c'+str(i));actual=new/('c'+str(i))
        for observed,folder in [(before['contexts'][i],prior),(after['contexts'][i],actual)]:
            assert observed['name']==item['name']
            assert all(H((folder/n).read_bytes())==pin for n,pin in observed['emission']['generated'].items())
        source=inputs/'mean7'/item['name']
        assert all(H((source/n).read_bytes())==pin for n,pin in item['input_inventory'].items())
        project=load(source,original_output=True,soil_table_policy='original-tspack-v1',water_polish_policy='strict-water-always-polish-v1')
        read=lambda d,n:(d/n).read_text(encoding='cp1252')
        macro=read(actual,'macropore.f90');parent=read(prior,'macropore.f90')
        assert (water_parent if item['kind']=='water' else cde_native_parent)(macro,project)==parent
        crop=read(actual,'MOD_cropdevelopment.f90');original_crop=read(prior,'MOD_cropdevelopment.f90')
        assert crop==expected_crop_source(reference,project)
        expected=original_crop
        if item['crop_type']==2:
            for old_text,new_text in [('wroot_node(1) / dz(1) - wroot_node_top(2) / dz(2)','wroot_node(1) / dz(1) - wroot_node_top(2)'),('wroot_node_top(1:noddrz) * 1.0d-4 / (1.0d-2 * dz(1:noddrz))','wroot_node_top(1:noddrz) * 1.0d-4 / 1.0d-2')]:
                assert expected.count(old_text)==1;expected=expected.replace(old_text,new_text,1)
        assert crop==expected
        assert thermal_main_parent(crop_main_parent(read(actual,'swap.f90')))==read(prior,'swap.f90')
        if project.solute:assert cde_parent(read(actual,'solute.f90'))==read(prior,'solute.f90')
        # This is actual current source-derived metadata, explicitly not a BUILD.
        current_source_metadata=source_output_metadata(project)
        validate_source(actual,project,{'original_output':current_source_metadata},reference)
        rows.append(dict(name=item['name'],bottom=item['bottom'],kind=item['kind'],crop_type=item['crop_type'],
                         whole_existing_Snow_native_parent_inverse=True,whole_main_inverse=True,
                         exact_simple_or_separate_corrected_WOFOST_source=True,
                         exact_complete_CDE_parent_and_same_readonly_witness=bool(project.solute),
                         complete_original_Snow_source_guard_pass=True,
                         native_parent_LF_sha256=H(parent.encode('cp1252')),
                         actual_native_source_LF_sha256=H(macro.encode('cp1252'))))
    assert g('rev-parse','HEAD').decode().strip()==head and not g('status','--porcelain=v1','--untracked-files=all','--ignored')
    report=dict(status='TWELVE_COMPLETE_ORIGINAL_SNOW_NATIVE_CROP_CDE_MAIN_AND_SOURCE_GUARD_INVERSES_PASS_SOURCE_A_ONLY',
                actual_reader=head,actual_parent_emitter=before['actual_source'],actual_postimage_emitter=after['actual_source'],
                contexts=rows,compiler_executions=0,model_executions=0,metadata_role='ACTUAL_CURRENT_SOURCE_DERIVED_NOT_BUILD',
                scientific_runtime_qualification=False,canonical_admission=False)
    with a.report.open('xb') as f:f.write(json.dumps(report,indent=2).encode()+b'\n')
    print(report['status'],len(rows),flush=True)


if __name__=='__main__':main()
