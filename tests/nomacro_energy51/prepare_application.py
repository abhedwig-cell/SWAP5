"""Literal original-water inputs and inverse-exact caller namespace for E51."""
import argparse,hashlib,json,pathlib,re,shutil,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'app/hybrid_water'))
import experimental_project as inputs
from tests.nomacro_energy51.source import check
H=lambda b:hashlib.sha256(b).hexdigest()
def prepare(previous,output):
    scope=check();bm=json.loads((previous/'BUILD.json').read_bytes());assert len(bm['objects'])==101
    c=json.loads((ROOT/'tests/nomacro_energy51/ORIGINAL_WATER_PROSPECTIVE_V1.json').read_bytes());assert c['original_water_provider']==bm['actual_source']
    output.mkdir(exist_ok=False);case=output/'case';shutil.copytree(previous/'producer-case',case)
    actual=dict(inputs.inventory(case));assert actual==bm['input_inventory']
    text=(case/'swap.swp').read_text(encoding='cp1252');selected=inputs.switches(text)
    assert selected['SWTILL']==selected['SWMACRO']==0 and selected['SWBOTB']==6
    assert re.search(r'(?m)^\s*SNOWINCO\s*=\s*200\.0\s',text)
    forcing=output/'energy51.dat';row=[c[k]for k in ['shortwave_J_m2_day','longwave_J_m2_day','albedo','emissivity','sigma','air_contact_J_m2_K_day','soil_contact_J_cm2_K_day','air_temperature_C']]
    body='ENERGY51_ACTUAL_WATER_PARTIAL_LIQUID_DRAIN_V1\n0\n0 15 15 15 15 15\n15 15\n2\n'+' '.join(format(v,'.17g')for v in row)+'\nMANUFACTURED_CONTROL_NOT_HISTORICAL_OR_FIELD\n2000 140 0 2100 0.015625\n'
    forcing.write_bytes(body.encode('ascii'));emitted=output/'emitted';emitted.mkdir();changes={};generated={}
    mapping={'mod_primary_phase_energy50_v2':'mod_partial_drain_energy51'}
    for n in ['seed','snow','route','attempt','finish','pending_native_probe','native','precheck_native','step','contact','top_donor','solve','skin']:mapping[n+'50_v2']=n+'51'
    literal={'S5EW5002':'S5EW5101','ENERGY50_ACTUAL_WATER_PERSISTENT_PHASE_PRIMARY_MASS_V2':'ENERGY51_ACTUAL_WATER_PARTIAL_LIQUID_DRAIN_V1'}
    reverse={v:k for k,v in mapping.items()};assert len(reverse)==len(mapping)
    for name in ['swap.f90','swap_main.f90','macropore.f90','original_temperature50v2.f90']:
        b=(previous/name).read_bytes();assert H(b)==bm['generated'][name];s=b.decode()
        s=re.sub(r'\b[A-Za-z_]\w*\b',lambda m:mapping.get(m[0],m[0]),s)
        for old,new in literal.items():s=s.replace("'"+old+"'","'"+new+"'")
        inverse=s
        for old,new in literal.items():inverse=inverse.replace("'"+new+"'","'"+old+"'")
        inverse=re.sub(r'\b[A-Za-z_]\w*\b',lambda m:reverse.get(m[0],m[0]),inverse);assert inverse.encode()==b
        target=name.replace('original_temperature50v2','original_temperature51');(emitted/target).write_bytes(s.encode());generated[target]=H(s.encode());changes[name]=dict(original_sha256=H(b),new_sha256=H(s.encode()),complete_inverse=True,only_runtime_namespace_model_header_and_versioned_outer_record_changed=True)
    meta=dict(status='BEFORE_E51_ORIGINAL_WATER_COMPILE',actual_source=scope['actual_source'],retained_original_build_source=bm['actual_source'],actual_retained_BUILD_sha256=H((previous/'BUILD.json').read_bytes()),input_inventory=actual,all_original_control_input_bytes_literal=True,forcing_sha256=H(forcing.read_bytes()),generated=generated,caller_changes=changes,whole_identifier_mapping=mapping,literal_model_and_magic_mapping=literal,original_water_B1_equations_unchanged=True,manufactured_control_not_measurements=True,maximum_phase_interval_day=.015625,actual_input_SWTILL=0,actual_input_SWBOTB=6,compiler_calls=0,model_calls=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
    (output/'PREPARED51.json').write_text(json.dumps(meta,indent=2)+chr(10));print(meta['status']);return meta
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--previous',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();prepare(a.previous,a.output)
