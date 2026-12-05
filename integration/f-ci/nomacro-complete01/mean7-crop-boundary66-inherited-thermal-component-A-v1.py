"""Read exact retained Windows thermal component A; zero repeated component/model runs."""
from pathlib import Path
from contextlib import ExitStack
import hashlib,json,subprocess,sys
E=Path(__file__).parent;R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from mean7_thermal62_native_law_science import module
from mean7_constituents61_chemical_state import parent,PARENT
H=lambda b:hashlib.sha256(b).hexdigest();g=lambda *a:subprocess.check_output(['git',*a],cwd=R);D=g('rev-parse','44a2e9').decode().strip();P='integration/f-ci/nomacro-complete01/';stem='SWKMEAN62_FIRST_TWO_THERMAL_PRIMARY_COLD_NATIVE_TEMPERATURE_AND_COMPONENT_A_RAW_V2';raw=g('cat-file','blob',D+':'+P+'SWKMEAN62_QUALIFICATION_RECEIPT_V1.json');receipt=json.loads(raw);pin=receipt['qualified_raw_records'][stem]
q=dict(status='RUNNING_EXACT_INHERITED_WINDOWS_ORIGINAL_THERMAL_COMPONENT_A_READ',actual_observer=g('rev-parse','HEAD').decode().strip(),original_admission_data=D,original_scientific_receipt_sha256=H(raw),inherited_component_cases=[],actual_new_production_comparisons=[],new_component_executions=0,new_compiler_executions=0,model_days=0,canonical_admission=False)
with ExitStack() as stack:
 a=Archive(GitArchiveSource(R,D),stem,stack);assert a.record['sha256']==pin['sha256'] and a.manifest_sha256==pin['manifest_sha256'];assert a.record['sha256']=='cb67adc08cd871b815d8ba2e1270906372eaf113ab399ee3db453c6b4809259a'
 for opt in ('O0','O2'):q['inherited_component_cases'].append(module(a,opt))
 original=parent(a.get('actual-component-A/O0/actual-production-solute.f90').decode('cp1252'));assert H(original.encode('cp1252'))==PARENT;begin='! ---          solute decomposition';end='! ---          solute uptake by plant roots';literal=original.split(begin,1)[1].split(end,1)[0]
 campaign=json.loads((E/'SWKMEAN66_TEN_TARGETED_B_ACTUAL_SOURCE_OBJECT_INPUT_NATIVE_SCIENCE_AND_NO_REPLAY_INDEX_V1.json').read_bytes())
 for item in campaign['actual_contexts']:
  if not ('cde-' in item['name']):continue
  build=Path(item['build']);br=(build/'BUILD.json').read_bytes();meta=json.loads(br);production=(build/'solute.f90').read_bytes();assert H(br)==item['actual_BUILD_sha256'] and H(production)==meta['identity']['donor_generated']['solute.f90'];inv=parent(production.decode('cp1252'));assert H(inv.encode('cp1252'))==PARENT;actual=production.decode('cp1252').replace('\r\n','\n').split(begin,1)[1].split(end,1)[0];assert actual==literal
  q['actual_new_production_comparisons'].append(dict(name=item['name'],actual_model_producer=item['actual_model_producer'],actual_BUILD_sha256=H(br),actual_compiled_solute_sha256=H(production),whole_original_CDE_inverse_LF_sha256=PARENT,literal_original_thermal_decay_block_sha256=H(literal.encode('cp1252')),owning_absolute_budget_unchanged='1e-10 mg/cm2'))
 assert len(q['actual_new_production_comparisons'])==4
q['status']='TWELVE_HUNDRED_RETAINED_WINDOWS_O0_O2_ORIGINAL_THERMAL_COMPONENT_A_CASES_INDEPENDENTLY_READ_EXACT_FOUR_CURRENT_CDE_PRODUCTION_BLOCKS_NO_REPLAY';(E/'SWKMEAN66_INHERITED_WINDOWS_THERMAL_COMPONENT_A_EXACT_CURRENT_B_SOURCE_V1.json').write_text(json.dumps(q,indent=2)+'\n');print(q['status'])
