"""Inverse-exact E51 callers from accepted original E47 native compiler views."""
import argparse,hashlib,json,pathlib,re,shutil,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy51.source import check
H=lambda b:hashlib.sha256(b).hexdigest()
def prepare(previous,view,output):
    scope=check();bm=json.loads((previous/'BUILD.json').read_bytes());assert len(bm['objects'])==95
    output.mkdir(exist_ok=False);case=output/'case';shutil.copytree(previous/'producer-case',case)
    inventory=lambda:{p.relative_to(case).as_posix():H(p.read_bytes())for p in case.rglob('*')if p.is_file()}
    before=inventory();assert before==bm['input_inventory'];p=case/'swap.swp';original=p.read_bytes();s=original.decode('cp1252')
    for key,value in [('SWTILL',0),('SWMACRO',0),('SWBOTB',6)]:assert re.search(r'(?m)^\s*'+key+r'\s*=\s*'+str(value)+r'\s*(?:!|$)',s)
    pattern=rb'(?m)^([ \t]*SNOWINCO[ \t]*=[ \t]*)[^!\r\n]+';match=re.search(pattern,original);assert match and len(re.findall(pattern,original))==1
    fragment=match[1]+b'200.0 ';changed=original[:match.start()]+fragment+original[match.end():];assert changed[:match.start()]+match[0]+changed[match.start()+len(fragment):]==original
    p.write_bytes(changed);after=inventory();assert set(before)==set(after)and[n for n in before if before[n]!=after[n]]==['swap.swp']
    c=json.loads((ROOT/'tests/nomacro_energy51/ORIGINAL_WATER_PROSPECTIVE_V1.json').read_bytes());row=[c[k]for k in['shortwave_J_m2_day','longwave_J_m2_day','albedo','emissivity','sigma','air_contact_J_m2_K_day','soil_contact_J_cm2_K_day','air_temperature_C']]
    forcing=output/'energy51.dat';forcing.write_bytes(('ENERGY51_ACTUAL_WATER_PARTIAL_LIQUID_DRAIN_V1\n0\n0 15 15 15 15 15\n15 15\n2\n'+' '.join(format(v,'.17g')for v in row)+'\nMANUFACTURED_CONTROL_NOT_HISTORICAL_OR_FIELD\n2000 140 0 2100 0.015625\n').encode('ascii'))
    emitted=output/'emitted';emitted.mkdir();generated={};changes={}
    mapping={'mod_warm_bare_energy47':'mod_partial_drain_energy51','S5EW4701':'S5EW5101','ENERGY47_ACTUAL_WATER_WARM_BARE_ATMOSPHERE_V1':'ENERGY51_ACTUAL_WATER_PARTIAL_LIQUID_DRAIN_V1'}
    for n in['seed','snow','route','finish','pending_native_probe','native','precheck_native','step','contact','top_donor','solve','skin']:mapping[n+'47']=n+'51'
    reverse={v:k for k,v in mapping.items()};assert len(reverse)==len(mapping)
    for name in['swap.f90','swap_main.f90','macropore.f90','original_temperature47.f90']:
        b=(previous/name).read_bytes();pin=view['files']['application/'+name];assert H(b)==pin['sha256'];s=re.sub(r'\b[A-Za-z_]\w*\b',lambda m:mapping.get(m[0],m[0]),b.decode());edits=[]
        if name=='swap.f90':
            edits=[('only:snow51,route51,finish51,pending_native_probe51','only:snow51,route51,finish51,pending_native_probe51,attempt51'),('         if (.NOT.fldecdt) call SoilWater(2)','         if (.NOT.fldecdt) call attempt51()\n         if (.NOT.fldecdt) call SoilWater(2)'),('!     update time-integrated vars (mainly used for output)\n      call integral(3)\n\n!     calculate SoilTemperature rate/state variables\n      if (swhea > 0) call SoilTemperature(2)','!     Accept the same phase/thermal endpoint before original snow integrals.\n      if (swhea > 0) call SoilTemperature(2)\n\n!     update time-integrated vars (mainly used for output)\n      call integral(3)')]
            for a,c in edits:assert s.count(a)==1;s=s.replace(a,c,1)
        inverse=s
        for a,c in reversed(edits):assert inverse.count(c)==1;inverse=inverse.replace(c,a,1)
        inverse=re.sub(r'\b[A-Za-z_]\w*\b',lambda m:reverse.get(m[0],m[0]),inverse);assert inverse.encode()==b
        public=re.search(r'(?m)^ public::(.*)$',(ROOT/'app/soil_energy51/runtime.f90').read_text())[1].split(',')
        for use in re.findall(r'(?mi)^\s*use mod_partial_drain_energy51,only:(.*)$',s):assert set(use.split(','))<=set(public)
        target=name.replace('original_temperature47','original_temperature51');(emitted/target).write_bytes(s.encode());generated[target]=H(s.encode());changes[name]=dict(original_sha256=H(b),new_sha256=H(s.encode()),original_HTTP_id=pin['original_HTTP_id'],original_HTTP_zip_sha256=pin['original_HTTP_full_zip_sha256'],original_HTTP_member=pin['original_HTTP_member'],complete_inverse=True,anchored_edits=edits)
    meta=dict(status='BEFORE_NATIVE_E51_ORIGINAL_WATER_COMPILE',actual_source=scope['actual_source'],retained_original_build_source=bm['actual_source'],actual_retained_BUILD_sha256=H((previous/'BUILD.json').read_bytes()),input_inventory=after,original_inputs=before,forcing_sha256=H(forcing.read_bytes()),generated=generated,caller_changes=changes,case_single_fragment_inverse_exact=True,case_line_endings_preserved=True,original_water_B1_equations_unchanged=True,manufactured_control_not_measurements=True,maximum_phase_interval_day=.015625,actual_input_SWTILL=0,actual_input_SWBOTB=6,compiler_calls=0,model_calls=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
    (output/'PREPARED51.json').write_text(json.dumps(meta,indent=2)+chr(10));return meta
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--previous',type=pathlib.Path,required=True);p.add_argument('--view',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();prepare(a.previous,json.loads(a.view.read_bytes()),a.output)
