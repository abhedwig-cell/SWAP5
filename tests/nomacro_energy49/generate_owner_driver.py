"""Explicit next control: internal transfer, real refusal, retry and fresh cold."""
import hashlib,json,pathlib,re
ROOT=pathlib.Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def generate():
 original=(ROOT/'tests/nomacro_energy48/owner_driver.f90').read_bytes();s=original.decode().replace('\r\n','\n');mapping={
 'mod_terminal_phase_surface48':'mod_terminal_liquid_soil49','phase_surface48_receiver_t':'phase_soil49_policy_t','terminal_phase_surface48_result_t':'terminal_liquid_soil49_result_t','TPS48_EXTERIOR_LIQUID':'TLS49_SOIL_TOP_LIQUID'}
 for word in set(re.findall(r'\b\w+\b',s)):
  if word.startswith(('phase_bare48','mod_phase_bare_owner48','mod_phase_bare48_codec','mod_phase_cache48_codec','create_phase_bare48','seed_phase_bare48','trial_phase48','trial_bare48','encode_phase_bare48','decode_phase_bare48','encode_phase_cache48','decode_phase_cache48','O48_','C48_','PC48_')):mapping[word]=word.replace('48','49')
 s=re.sub(r'\b\w+\b',lambda m:mapping.get(m[0],m[0]),s);patches=[]
 def change(a,b):
  nonlocal s
  assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b);patches.append(dict(before=a,after=b))
 change('receiver=phase_soil49_policy_t(.true.,TLS49_SOIL_TOP_LIQUID)',"receiver=phase_soil49_policy_t(.true.,TLS49_SOIL_TOP_LIQUID,'LABELLED_INTERNAL_SOIL49_RECEIVER')")
 change(' q=r;q%water0=accepted%water;q%water1=accepted%water;q%temperature0=accepted%temperature',' q=r;q%water0=accepted%water;q%water1=accepted%water;q%temperature0=accepted%temperature\n q%water_face=0d0;q%gas_in=0d0;q%gas_out=0d0\n q%water_boundary_available(1)=.true.;q%water_boundary_t(1)=15d0')
 change('  q%heat_available=.true.;q%contact_available=.true.;q%contact=[0d0,.00002d0];q%contact_t=[15d0,15d0]',
 '''  q%heat_available=.true.;q%contact_available=.true.;q%contact=[0d0,.00002d0];q%contact_t=[15d0,15d0]
  q%water1(1)=q%water0(1)+.0001d0/q%dz(1);q%water_face(1)=.0001d0
  q%gas_out=max(q%dz*(q%water1-q%water0),0d0)
  q%water_boundary_available(1)=.false.;q%water_boundary_t(1)=0d0''')
 for a,b in [('CACHE48-','CACHE49-'),('CACHE48_ORIGINAL_WORDS_PASS','CACHE49_ORIGINAL_WORDS_PASS'),('OWNED48_LOCAL_COMPOSITION_PASS','OWNED49_LOCAL_COMPOSITION_PASS'),('NEW_TERMINAL_DRAIN48_NOT_HISTORICAL','NEW_INTERNAL_RECEIVER49_NOT_HISTORICAL')]:s=s.replace(a,b)
 target=ROOT/'tests/nomacro_energy49/owner_driver.f90';assert not target.exists();target.write_text(s,encoding='utf-8',newline='\n')
 (ROOT/'tests/nomacro_energy49/OWNER_DRIVER_DERIVATION_V1.json').write_text(json.dumps(dict(old_sha256=H(original),new_sha256=H(target.read_bytes()),token_mapping=mapping,anchored_patches=patches,model_calls=0,qualified=False),indent=2,sort_keys=True)+'\n')
if __name__=='__main__':generate()
