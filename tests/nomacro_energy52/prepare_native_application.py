"""Inverse-exact E51 callers from accepted original E47 native compiler views."""
import argparse,hashlib,json,pathlib,re,shutil,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy52.source import check
H=lambda b:hashlib.sha256(b).hexdigest()
def prepare(previous,view,output):
    scope=check();bm=json.loads((previous/'BUILD.json').read_bytes());assert len(bm['objects'])==95
    output.mkdir(exist_ok=False);case=output/'case';shutil.copytree(previous/'producer-case',case)
    inventory=lambda:{p.relative_to(case).as_posix():H(p.read_bytes())for p in case.rglob('*')if p.is_file()}
    before=inventory();assert before==bm['input_inventory'];p=case/'swap.swp';original=p.read_bytes();s=original.decode('cp1252')
    for key,value in [('SWTILL',0),('SWMACRO',0),('SWBOTB',6)]:assert re.search(r'(?m)^\s*'+key+r'\s*=\s*'+str(value)+r'\s*(?:!|$)',s)
    pattern=rb'(?m)^([ \t]*SNOWINCO[ \t]*=[ \t]*)[^!\r\n]+';match=re.search(pattern,original);assert match and len(re.findall(pattern,original))==1
    fragment=match[1]+b'0.2 ';changed=original[:match.start()]+fragment+original[match.end():];assert changed[:match.start()]+match[0]+changed[match.start()+len(fragment):]==original
    p.write_bytes(changed);met=case/'283.met';original_met=met.read_bytes();changed_met=original_met;met_fragments=[]
    for day in [b'10',b'11']:
        lines=changed_met.splitlines(keepends=True);selected=[v for v in lines if len(v.split(b','))==12 and v.split(b',')[1:4]==[day,b'05',b'2002']];assert len(selected)==1
        old=selected[0];fields=old.split(b',');assert float(fields[4])==18000.;fields[4]=b'1000.0';new=b','.join(fields);assert changed_met.count(old)==1;changed_met=changed_met.replace(old,new,1);met_fragments.append(dict(old=old.decode(),new=new.decode()))
    inverse=changed_met
    for d in reversed(met_fragments):inverse=inverse.replace(d['new'].encode(),d['old'].encode(),1)
    assert inverse==original_met;met.write_bytes(changed_met)
    after=inventory();assert set(before)==set(after)and sorted(n for n in before if before[n]!=after[n])==['283.met','swap.swp']
    c=json.loads((ROOT/'tests/nomacro_energy52/ORIGINAL_WATER_PROSPECTIVE_V1.json').read_bytes());row=[c[k]for k in['shortwave_J_m2_day','longwave_J_m2_day','albedo','emissivity','sigma','air_contact_J_m2_K_day','soil_contact_J_cm2_K_day','air_temperature_C']]
    forcing=output/'energy52.dat';forcing.write_bytes(('ENERGY52_ACTUAL_WATER_PARTIAL_TERMINAL_BARE_V1\n0\n0 15 15 15 15 15\n15 15\n2\n'+' '.join(format(v,'.17g')for v in row)+'\nMANUFACTURED_CONTROL_NOT_HISTORICAL_OR_FIELD\n2 1 0 2100 0.015625\n').encode('ascii'))
    emitted=output/'emitted';emitted.mkdir();generated={};changes={}
    mapping={'mod_warm_bare_energy47':'mod_transition_energy52','S5EW4701':'S5EW5201','ENERGY47_ACTUAL_WATER_WARM_BARE_ATMOSPHERE_V1':'ENERGY52_ACTUAL_WATER_PARTIAL_TERMINAL_BARE_V1'}
    for n in['seed','snow','route','finish','pending_native_probe','native','precheck_native','step','contact','top_donor','solve','skin']:mapping[n+'47']=n+'51'
    reverse={v:k for k,v in mapping.items()};assert len(reverse)==len(mapping)
    for name in['swap.f90','swap_main.f90','macropore.f90','original_temperature47.f90']:
        b=(previous/name).read_bytes();pin=view['files']['application/'+name];assert H(b)==pin['sha256'];s=re.sub(r'\b[A-Za-z_]\w*\b',lambda m:mapping.get(m[0],m[0]),b.decode());edits=[]
        if name=='swap.f90':
            edits=[('only:snow52,route52,finish52,pending_native_probe52','only:snow52,route52,finish52,pending_native_probe52,attempt52'),('         if (.NOT.fldecdt) call SoilWater(2)','         if (.NOT.fldecdt) call attempt52()\n         if (.NOT.fldecdt) call SoilWater(2)'),('!     update time-integrated vars (mainly used for output)\n      call integral(3)\n\n!     calculate SoilTemperature rate/state variables\n      if (swhea > 0) call SoilTemperature(2)','!     Accept the same phase/thermal endpoint before original snow integrals.\n      if (swhea > 0) call SoilTemperature(2)\n\n!     update time-integrated vars (mainly used for output)\n      call integral(3)')]
            for a,c in edits:assert s.count(a)==1;s=s.replace(a,c,1)
        inverse=s
        for a,c in reversed(edits):assert inverse.count(c)==1;inverse=inverse.replace(c,a,1)
        inverse=re.sub(r'\b[A-Za-z_]\w*\b',lambda m:reverse.get(m[0],m[0]),inverse);assert inverse.encode()==b
        public=re.search(r'(?m)^ public::(.*)$',(ROOT/'app/soil_energy52/runtime.f90').read_text())[1].split(',')
        for use in re.findall(r'(?mi)^\s*use mod_transition_energy52,only:(.*)$',s):assert set(use.split(','))<=set(public)
        target=name.replace('original_temperature47','original_temperature52');(emitted/target).write_bytes(s.encode());generated[target]=H(s.encode());changes[name]=dict(original_sha256=H(b),new_sha256=H(s.encode()),original_HTTP_id=pin['original_HTTP_id'],original_HTTP_zip_sha256=pin['original_HTTP_full_zip_sha256'],original_HTTP_member=pin['original_HTTP_member'],complete_inverse=True,anchored_edits=edits)
    meta=dict(status='BEFORE_NATIVE_E52_ORIGINAL_WATER_COMPILE',actual_source=scope['actual_source'],retained_original_build_source=bm['actual_source'],actual_retained_BUILD_sha256=H((previous/'BUILD.json').read_bytes()),input_inventory=after,original_inputs=before,forcing_sha256=H(forcing.read_bytes()),generated=generated,caller_changes=changes,case_three_fragments_inverse_exact=True,met_fragments=met_fragments,case_line_endings_preserved=True,original_water_B1_equations_unchanged=True,manufactured_control_not_measurements=True,maximum_phase_interval_day=.015625,actual_input_SWTILL=0,actual_input_SWBOTB=6,compiler_calls=0,model_calls=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
    (output/'PREPARED52.json').write_text(json.dumps(meta,indent=2)+chr(10));return meta
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--previous',type=pathlib.Path,required=True);p.add_argument('--view',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();prepare(a.previous,json.loads(a.view.read_bytes()),a.output)
