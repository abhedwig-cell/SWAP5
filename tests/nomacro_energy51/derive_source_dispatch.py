"""Three inverse-exact E51 owner hooks; original E50/69/macro bodies stay literal."""
import hashlib,json,pathlib,re,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2];BASE='5476bb991ea392778a8204a0bfd1eeba378b5076';SCI='bce38ccbc1e49a6ef771f0fb1e7afea2981d3c60'
g=lambda *a:subprocess.check_output(['git',*a],cwd=ROOT)
original=g('cat-file','blob',BASE+':tests/nomacro_energy50/current_scope.py');s=original.decode()
for a,b in [('nomacro_energy50','nomacro_energy51'),('nomacro-energy50','nomacro-energy51'),('app/soil_energy50/','app/soil_energy51/'),('mod_persistent_phase_soil50.f90','mod_partial_phase_soil51.f90'),('energy50_actual_current_scope','energy51_actual_current_scope'),('Current composed E50 source boundary','Current composed E51 source boundary')]:s=s.replace(a,b)
s,n=re.subn(r"(?m)^BASE='[0-9a-f]{40}';SCI='[0-9a-f]{40}'$",f"BASE='{BASE}';SCI='{SCI}'",s);assert n==1
s=s.replace('ACTUAL_CLOSED_E49_LITERAL_NEW_CONSERVATIVE_PRIMARY_PHASE_MASS_FULL_ENERGY_CAPABILITY_AND_THREE_REVERSIBLE_OWNER_ROUTES','ACTUAL_CLOSED_E50_LITERAL_NEW_PARTIAL_DRAIN_FULL_ENERGY_CAPABILITY_AND_THREE_REVERSIBLE_OWNER_ROUTES')
pins=[BASE,SCI,'6d58a45b46af450bd6f0d909f95c1ecd4ac69333','21a7c25b1f117c11925cdd8ff9aa7dfc5cd9c0a7','1ef2b02d858ce2ed85b25734ca9e887911348c94','d276533e1decdcaad8975eda73dcc387429e4d6a','5d80af6ba3ab4a03bed2dcb488832d11e2af7caf','27d33a5e79f97e610aff2f7981db362eef005421','0294a6b33c5383ef7c468563202226dd8516fb03','df616698fb75ad8a514ae7a34c3907f1b661d12c','165598b1011ac76fa9b62b5630e43cd83e4c8668','dbd0916f683a1307139cc1d6d1008d18aff80a3c','381f68f6b1e528cf54e3e9f49ecfbfeaf99aaef5','53e0f6b2f871a3cdbf2961ebefab2ea743e64009']
anchor='\n\ndef git';assert s.count(anchor)==1;s=s.replace(anchor,'\nPINS += '+repr(pins)+anchor,1)
(ROOT/'tests/nomacro_energy51/current_scope.py').write_text(s,encoding='utf8',newline='\n')
ns={};exec(compile(s,'actual-new-E51-current-scope-definition','exec'),{'__file__':str(ROOT/'tests/nomacro_energy51/current_scope.py')},ns)
records=[]
for path,hook in[(ns['FCI'],ns['HOOK']),(ns['PUB'],ns['PUBHOOK']),(ns['RC1'],ns['RC1HOOK'])]:
    b=g('cat-file','blob',BASE+':'+path);text=b.decode()
    if path==ns['FCI']:
        a='if [[ -f tests/nomacro_energy50/verify.py ]]';assert text.count(a)==1;text=text.replace(a,hook+a,1)
        a='            ${{ runner.temp }}/modular-feedback/nomacro-energy50.json\n';assert text.count(a)==1;text=text.replace(a,ns['ARTIFACT']+a,1)
        inverse=text.replace(hook,'',1).replace(ns['ARTIFACT'],'',1)
    elif path==ns['PUB']:
        a="    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy50/verify.py').exists():";assert text.count(a)==1;text=text.replace(a,hook+a,1);inverse=text.replace(hook,'',1)
    else:
        a="if Path('tests/nomacro_energy50/verify.py').is_file():";assert text.count(a)==1;text=text.replace(a,hook+a,1);inverse=text.replace(hook,'',1)
    assert inverse.encode()==b;(ROOT/path).write_text(text,encoding='utf8',newline='\n');records.append(dict(path=path,original_sha256=hashlib.sha256(b).hexdigest(),result_sha256=hashlib.sha256(text.encode()).hexdigest(),single_new_hook_inverse_exact=True))
record=dict(schema='E51_SOURCE_OWNER_DISPATCH_DERIVATION_V1',baseline=BASE,scientific_actor=SCI,original_current_scope_path='tests/nomacro_energy50/current_scope.py',original_current_scope_sha256=hashlib.sha256(original).hexdigest(),new_current_scope_sha256=hashlib.sha256(s.encode()).hexdigest(),three_only_shared_edits=records,all_old_owner_bodies_literal=True,no_old_owner_executed_or_HEAD_projected=True,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
(ROOT/'tests/nomacro_energy51/SOURCE_DISPATCH_DERIVATION_V1.json').write_text(json.dumps(record,indent=2)+chr(10));print('Three current E51 hooks derived; no old owner or model executed')
