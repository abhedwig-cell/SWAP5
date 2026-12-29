"""Three inverse-exact E51 owner hooks; original E50/69/macro bodies stay literal."""
import hashlib,json,pathlib,re,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2];BASE='91a05dcf47b9b12301f066f0843cd722056e4cb1';SCI='5a6cca5101a367dc150415be4cdf028b88e595eb'
g=lambda *a:subprocess.check_output(['git',*a],cwd=ROOT)
original=g('cat-file','blob',BASE+':tests/nomacro_energy51/current_scope.py');s=original.decode()
for a,b in [('nomacro_energy51','nomacro_energy52'),('nomacro-energy51','nomacro-energy52'),('app/soil_energy51/','app/soil_energy52/'),('mod_partial_phase_soil51.f90','mod_terminal_explicit_soil52.f90'),('energy51_actual_current_scope','energy52_actual_current_scope'),('Current composed E51 source boundary','Current composed E52 source boundary')]:s=s.replace(a,b)
s,n=re.subn(r"(?m)^BASE='[0-9a-f]{40}';SCI='[0-9a-f]{40}'$",f"BASE='{BASE}';SCI='{SCI}'",s);assert n==1
s=s.replace('ACTUAL_CLOSED_E50_LITERAL_NEW_PARTIAL_DRAIN_FULL_ENERGY_CAPABILITY_AND_THREE_REVERSIBLE_OWNER_ROUTES','ACTUAL_CLOSED_E51_LITERAL_NEW_PARTIAL_TERMINAL_BARE_TRUE_FULL_EXTERIOR_FIFTEEN_PRIMARY_CAPABILITY_AND_THREE_REVERSIBLE_OWNER_ROUTES')
pins=[BASE,SCI,'c43c91ab311001d7acbc28550a9b06fd2e19e017','7e6b5b98666988e9001a7de839e2fc16b6ceec3a','0780aef07e753c6e8842e704bc211f3ea39bf921','bbad2b6a9faa629100659407421f292c31e3dadb','b488b39acf365a54e43f3fe1764042235a83919c','6dd2bd710172d4166fdbb22cdc13d31d02a06ccb','86a32800548082f0a815d072ce83fcea112724d5']
anchor='\n\ndef git';assert s.count(anchor)==1;s=s.replace(anchor,'\nPINS += '+repr(pins)+anchor,1)
(ROOT/'tests/nomacro_energy52/current_scope.py').write_text(s,encoding='utf8',newline='\n')
ns={};exec(compile(s,'actual-new-E52-current-scope-definition','exec'),{'__file__':str(ROOT/'tests/nomacro_energy52/current_scope.py')},ns)
records=[]
for path,hook in[(ns['FCI'],ns['HOOK']),(ns['PUB'],ns['PUBHOOK']),(ns['RC1'],ns['RC1HOOK'])]:
    b=g('cat-file','blob',BASE+':'+path);text=b.decode()
    if path==ns['FCI']:
        a='if [[ -f tests/nomacro_energy51/verify.py ]]';assert text.count(a)==1;text=text.replace(a,hook+a,1)
        a='            ${{ runner.temp }}/modular-feedback/nomacro-energy51.json\n';assert text.count(a)==1;text=text.replace(a,ns['ARTIFACT']+a,1)
        inverse=text.replace(hook,'',1).replace(ns['ARTIFACT'],'',1)
    elif path==ns['PUB']:
        a="    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy51/verify.py').exists():";assert text.count(a)==1;text=text.replace(a,hook+a,1);inverse=text.replace(hook,'',1)
    else:
        a="if Path('tests/nomacro_energy51/verify.py').is_file():";assert text.count(a)==1;text=text.replace(a,hook+a,1);inverse=text.replace(hook,'',1)
    assert inverse.encode()==b;(ROOT/path).write_text(text,encoding='utf8',newline='\n');records.append(dict(path=path,original_sha256=hashlib.sha256(b).hexdigest(),result_sha256=hashlib.sha256(text.encode()).hexdigest(),single_new_hook_inverse_exact=True))
record=dict(schema='E52_SOURCE_OWNER_DISPATCH_DERIVATION_V1',baseline=BASE,scientific_actor=SCI,original_current_scope_path='tests/nomacro_energy51/current_scope.py',original_current_scope_sha256=hashlib.sha256(original).hexdigest(),new_current_scope_sha256=hashlib.sha256(s.encode()).hexdigest(),three_only_shared_edits=records,all_old_owner_bodies_literal=True,no_old_owner_executed_or_HEAD_projected=True,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
(ROOT/'tests/nomacro_energy52/SOURCE_DISPATCH_DERIVATION_V1.json').write_text(json.dumps(record,indent=2)+chr(10));print('Three current E52 hooks derived; no old owner or model executed')
