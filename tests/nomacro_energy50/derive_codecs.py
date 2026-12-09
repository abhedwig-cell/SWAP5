"""Explicit E50 versions; unchanged typed primitive helpers remain E48."""
import hashlib,json,pathlib,re,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2];BASE='87ae2ecb690497088b19fc9ff2b67ad4a9599ed4';A=ROOT/'app/soil_energy50';T=ROOT/'tests/nomacro_energy50';records=[]
for name in ['phase_codec.f90','codec.f90']:
 path='app/soil_energy49/'+name;b=subprocess.check_output(['git','cat-file','blob',BASE+':'+path],cwd=ROOT);s=b.decode();changes=[]
 def change(a,c):
  global s
  assert a in s,a;changes.append(dict(old=a,new=c,count=s.count(a)));s=s.replace(a,c)
 if name=='phase_codec.f90':
  for a,c in [('mod_phase_cache49_codec','mod_phase_cache50_codec'),('terminal_liquid_soil49','persistent_phase_soil50'),('internal_receiver_validated','no_liquid_export_validated'),('TLS49','PS50'),('S5PC4901','S5PC5001'),('PC49','PC50')]:change(a,c)
  for a in range(4941,4943):change(str(a),str(a+100))
  change('  if(.not.empty.or.q%phase%liquid_export<=0d0)return','  if(empty.or.q%phase%candidate%water%ice<=0d0.or.q%phase%liquid_export/=0d0)return')
  change('! Complete internal-transfer cache; reuse unchanged state-free words48 helpers.','! Complete persistent positive-ice cache; unchanged state-free words48 helpers.')
 else:
  for a,c in [('phase_bare_owner49','phase_storage_owner50'),('phase_bare49','phase_storage50'),('mod_phase_cache49_codec','mod_phase_cache50_codec'),('phase_cache49','phase_cache50'),('O49','O50'),('PC49','PC50'),('C49','C50'),('S5PB4901','S5PS5001')]:change(a,c)
  for a in range(4951,4954):change(str(a),str(a+100))
 # Rename only identifier suffixes. Numeric words48 helpers and all sizes,
 # units, tolerances and phase-ledger dimensions remain literally unchanged.
 pairs=sorted(set(re.findall(r'\b[A-Za-z_]\w*49\b',s)))
 for word in pairs:change(word,word[:-2]+'50')
 (A/name).write_text(s);records.append(dict(original_path=path,original_sha256=hashlib.sha256(b).hexdigest(),result_path='app/soil_energy50/'+name,result_sha256=hashlib.sha256(s.encode()).hexdigest(),ordered_transformations=changes))
(T/'CODEC_DERIVATION_V1.json').write_text(json.dumps(dict(schema='SWAP5_ENERGY50_VERSIONED_PERSISTENT_PHASE_CODEC_DERIVATION_V1',baseline=BASE,source_before_derivation=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),derivations=records,owner_magic='S5PS5001',cache_magic='S5PC5001',reserved_bare_fields='Canonical defaults only, rejected as active by state validation',words48_helpers_literal=True,compiler_executions=0,model_executions=0),indent=2)+chr(10));print('new complete typed E50 codecs derived; zero model calls')
