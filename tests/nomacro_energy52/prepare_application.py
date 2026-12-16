"""Three declared, inverse-exact input edits; literal old caller framework."""
import argparse,hashlib,json,pathlib,re,shutil,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'app/hybrid_water'))
import experimental_project as inputs
from tests.nomacro_energy52.source import check
H=lambda b:hashlib.sha256(b).hexdigest()
def prepare(previous,output):
 scope=check();bm=json.loads((previous/'BUILD.json').read_bytes());c=json.loads((ROOT/'tests/nomacro_energy52/ORIGINAL_WATER_PROSPECTIVE_V1.json').read_bytes())
 assert len(bm['objects'])==100 and bm['actual_source']==c['original_water_provider']
 output.mkdir(exist_ok=False);case=output/'case';shutil.copytree(previous/'producer-case',case)
 before=dict(inputs.inventory(case));assert before==bm['input_inventory'];fragments=[]
 p=case/'swap.swp';original=p.read_bytes();m=re.search(rb'(?m)^([ \t]*SNOWINCO[ \t]*=[ \t]*)200\.0([ \t]*)(?=!|\r?$)',original)
 assert m;changed=original[:m.start()]+m[1]+b'0.2'+m[2]+original[m.end():];assert changed.replace(m[1]+b'0.2'+m[2],m[0],1)==original;p.write_bytes(changed)
 fragments.append(dict(path=p.name,old=m[0].decode(),new=(m[1]+b'0.2'+m[2]).decode(),inverse_exact=True))
 p=case/'283.met';original=p.read_bytes();changed=original
 for day in [b'10',b'11']:
  lines=changed.splitlines(keepends=True);selected=[v for v in lines if len(v.split(b','))==12 and v.split(b',')[1:4]==[day,b'05',b'2002']];assert len(selected)==1
  old=selected[0];fields=old.split(b',');assert float(fields[4])==18000.;fields[4]=b'1000.0';new=b','.join(fields);assert changed.count(old)==1;changed=changed.replace(old,new,1);fragments.append(dict(path=p.name,old=old.decode(),new=new.decode(),inverse_exact=True))
 inverse=changed
 for d in reversed(fragments[1:]):inverse=inverse.replace(d['new'].encode(),d['old'].encode(),1)
 assert inverse==original;p.write_bytes(changed)
 after=dict(inputs.inventory(case));assert set(before)==set(after) and sorted(n for n in before if before[n]!=after[n])==['283.met','swap.swp']
 text=(case/'swap.swp').read_text(encoding='cp1252');selected=inputs.switches(text);assert selected['SWTILL']==selected['SWMACRO']==0 and selected['SWBOTB']==6
 row=[c[k]for k in ['shortwave_J_m2_day','longwave_J_m2_day','albedo','emissivity','sigma','air_contact_J_m2_K_day','soil_contact_J_cm2_K_day','air_temperature_C']]
 forcing=output/'energy52.dat';forcing.write_bytes(('ENERGY52_ACTUAL_WATER_PARTIAL_TERMINAL_BARE_V1\n0\n0 15 15 15 15 15\n15 15\n2\n'+' '.join(format(v,'.17g')for v in row)+'\nMANUFACTURED_CONTROL_NOT_HISTORICAL_OR_FIELD\n2 1 0 2100 0.015625\n').encode())
 mapping={'mod_partial_drain_energy51':'mod_transition_energy52'}
 for n in ['seed','snow','route','attempt','finish','pending_native_probe','native','precheck_native','step','contact','top_donor','solve','skin']:mapping[n+'51']=n+'52'
 literal={'S5EW5101':'S5EW5201','ENERGY51_ACTUAL_WATER_PARTIAL_LIQUID_DRAIN_V1':'ENERGY52_ACTUAL_WATER_PARTIAL_TERMINAL_BARE_V1'}
 reverse={v:k for k,v in mapping.items()};emitted=output/'emitted';emitted.mkdir();generated={};changes={}
 for name in ['swap.f90','swap_main.f90','macropore.f90','original_temperature51.f90']:
  b=(previous/name).read_bytes();assert H(b)==bm['generated'][name];s=re.sub(r'\b[A-Za-z_]\w*\b',lambda m:mapping.get(m[0],m[0]),b.decode())
  for old,new in literal.items():s=s.replace("'"+old+"'","'"+new+"'")
  inverse=s
  for old,new in literal.items():inverse=inverse.replace("'"+new+"'","'"+old+"'")
  inverse=re.sub(r'\b[A-Za-z_]\w*\b',lambda m:reverse.get(m[0],m[0]),inverse);assert inverse.encode()==b
  target=name.replace('original_temperature51','original_temperature52');(emitted/target).write_bytes(s.encode());generated[target]=H(s.encode());changes[name]=dict(original_sha256=H(b),new_sha256=H(s.encode()),complete_inverse=True)
 meta=dict(status='BEFORE_E52_ACTUAL_WATER_COMPILE',actual_source=scope['actual_source'],retained_original_build_source=bm['actual_source'],actual_retained_BUILD_sha256=H((previous/'BUILD.json').read_bytes()),input_inventory=after,original_inputs=before,input_fragments=fragments,all_other_input_bytes_literal=True,forcing_sha256=H(forcing.read_bytes()),generated=generated,caller_changes=changes,whole_identifier_mapping=mapping,literal_model_and_magic_mapping=literal,original_water_B1_equations_unchanged=True,manufactured_control_not_measurements=True,maximum_phase_interval_day=.015625,actual_input_SWTILL=0,actual_input_SWBOTB=6,compiler_calls=0,model_calls=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 (output/'PREPARED52.json').write_bytes((json.dumps(meta,indent=2,ensure_ascii=True)+'\n').encode());return meta
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--previous',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();print(prepare(a.previous,a.output)['status'])
