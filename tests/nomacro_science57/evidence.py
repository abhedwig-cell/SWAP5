"""Current immutable physical native evidence; no original model re-execution."""
import hashlib,io,json,subprocess,zipfile
from decimal import Decimal as D
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
DATA='3bc8c65cc91c213374a9a0853259baba3b11323b';PATH='integration/nomacro-science57/RAW/SCIENCE57_NATIVE_INDEPENDENT_QUALIFICATION_V1.zip';SHA='3a2bf8feeb7f72d75607ae121c290963cc7bff83c281c4535d86434291d56d62'
SCI='bc721bc4adc4bef70208f40f19e44bb08a5e9272';READER='2b2577aa217d6ccd42f2e25bc98bbe2e461d631f'
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
def archive(data,path,sha):
    body=git('show',data+':'+path);assert H(body)==sha
    z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip()is None;mf=json.loads(z.read('MANIFEST.json'))
    for name,pin in mf['files'].items():
        b=z.read(pin.get('member',name));assert len(b)==pin['bytes']and H(b)==pin['sha256']
    return z,mf

def native_science():
    z,mf=archive(DATA,PATH,SHA);r=json.loads(z.read('INDEPENDENT_NATIVE_V1.json'))
    assert mf['original_scientific_actor']==r['original_scientific_actor']==SCI and mf['actual_independent_reader']==r['actual_reader_source']==READER
    assert mf['native_four_contexts_qualified']and r['status']=='INDEPENDENT_NATIVE_FOUR_CLOSED_PHYSICAL_SOIL_PHASE_MASS_FULL_ENERGY_REFUSAL_AND_COLD_PASS'
    assert r['original_run_id']==48577236753 and r['actual_component_processes']==8 and r['actual_accepted_closed_thermal_intervals']==32 and r['actual_trial_calls']==136 and r['actual_compile_link_commands']==4
    assert r['all_four_native_physical_continuation_words_exact']and r['all_original_HTTP_members_crc_and_sha_read']and not r['whole_SWAP_energy_qualified']
    for name in('read_native.py','native_variant.py','NATIVE_READER_DERIVATION_V1.json','read.py','packet.py'):
        assert z.read('actual-reader-source/'+name)==git('show',READER+':tests/nomacro_science57/'+name)==git('show','HEAD:tests/nomacro_science57/'+name)
    for role,actor in(('actual_reader.commit',READER),('actual_scientific_actor.commit',SCI)):assert z.read(role)==git('cat-file','commit',actor)
    metadata={'integration/nomacro-science57/STATUS.json','integration/nomacro-science57/RECOVERY.json'};deps=r['source_dependency_sha256']
    for name,pin in deps.items():
        assert H(git('show',SCI+':'+name))==pin
        if name not in metadata:assert git('show','HEAD:'+name)==git('show',SCI+':'+name),('Changed qualified physical/native dependency',name)
    raw,m=archive(r['raw_data'],r['raw_path'],r['raw_sha256']);apis=json.loads(raw.read('ORIGINAL_ARTIFACTS_API.json'));assert len(apis)==4
    compilers=set();reports=[]
    for v in r['variants']:
        a=next(a for a in apis if a['id']==v['original_HTTP_id']);body=raw.read('original-http/'+str(a['id'])+'.zip')
        assert len(body)==a['size_in_bytes']==v['original_HTTP_bytes']and H(body)==a['digest'][7:]==v['original_HTTP_sha256']
        zz=zipfile.ZipFile(io.BytesIO(body));assert zz.testzip()is None and set(zz.namelist())==set(v['original_members'])
        for name,pin in v['original_members'].items():
            b=zz.read(name);assert len(b)==pin['bytes']and H(b)==pin['sha256']
        assert v['accepted_closed_thermal_intervals']==8 and v['actual_trial_calls']==34 and len(v['contexts'])==8 and len(v['phase_curve'])==24
        assert v['actual_factory_refusals']==22 and v['actual_native_refusals']==24 and v['actual_thermal_refusals']==18
        assert v['all_raw_native_refusal_targets_exact']and v['all_raw_thermal_refusal_targets_and_unpublished_ledgers_exact']and v['all_own_cold_state_and_actual_parent_bytes_exact']
        assert D(v['maximum_constitutive_phase_mass_error_kg_m2'])<=D.from_float(1e-12)and D(v['maximum_local_mass_residual_kg_m2'])<=D.from_float(1e-12)
        assert D(v['maximum_local_energy_residual_J_m2'])<=D.from_float(1e-5)and D(v['maximum_independent_physical_fixed_origin_residual_J_m2'])<=D.from_float(1e-5)
        assert D(v['maximum_independent_scalar_temperature_error_C'])<=D('1e-10')
        compilers.add((v['compiler_sha256'],v['optimization']));reports.append(dict(original_HTTP_id=a['id'],original_HTTP_sha256=v['original_HTTP_sha256'],compiler_sha256=v['compiler_sha256'],optimization=v['optimization'],maximum_local_mass_residual_kg_m2=v['maximum_local_mass_residual_kg_m2'],maximum_independent_physical_fixed_origin_residual_J_m2=v['maximum_independent_physical_fixed_origin_residual_J_m2']))
    assert compilers=={(c,o)for c in('863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6','3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e')for o in('O0','O2')}
    return dict(status='ORIGINAL_NATIVE4_CLOSED_PHYSICAL_PHASE_LAW_FULL_CALORIC_AND_FIXED_ORIGIN_ENERGY_OPAQUE_REFUSAL_AND_COLD_QUALIFIED',actual_scientific_actor=SCI,original_run_id=48577236753,actual_independent_reader=READER,compact_data=DATA,compact_sha256=SHA,original_HTTP_data=r['raw_data'],original_reports=reports,semantic_dependencies=len(deps)-len(metadata),old_closed_owner_executed=False,new_models=0,all_four_native_physical_continuation_words_exact=True,general_coupled_soil_freezing_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED')
