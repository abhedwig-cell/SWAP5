"""Bind configured Richards convergence to actual compiled sources and complete logs.

This verifies the original convergence control flow, not independently recomputed
node residuals or an unimplemented complete heat-energy equation.
"""
from pathlib import Path
import hashlib,json,re,sys
R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');W=Path(__file__).parent.parent;E=W/'evidence';sys.path.insert(0,str(R/'app/hybrid_water'));from donor_sources import sha
rows=[]
cases=[('grass','O2',W/'release06-generic-grass-O2-v2/bundle',E/'release06-generic-grass-full-v2',W/'release06-clean-provider-O2-v1/provider',1827),('hupsel','O2',W/'release06-generic-hupsel-O2-v1/bundle',E/'release06-generic-hupsel-full-v1',W/'release06-clean-provider-O2-v1/provider',1096),('saltfarm','O2',W/'release06-clean-saltfarm-O2-v1/bundle',E/'release06-saltfarm-full-v1',W/'release06-clean-provider-O2-v1/provider',1461)]
for name,last in [('grass',1827),('hupsel',1096)]:
 root=W/'release06-clean-matrix-Windows-O0-v1/proof';cases.append((name,'O0',root/(name+'-build'),root/(name+'-full'),root/'provider',last))
root=W/'release06-saltfarm-Windows-O0-v2/proof';cases.append(('saltfarm','O0',root/'saltfarm-build',root/'saltfarm-full',W/'release06-clean-matrix-Windows-O0-v1/proof/provider',1461))
for name,opt,build,full,provider,last in cases:
 meta=json.loads((build/'BUILD.json').read_text());prepared=json.loads((provider/'PREPARED.json').read_text());selected=provider/'build/swap-selected';original=(selected/'headcalc.f90').read_text(encoding='cp1252')
 assert sha(selected/'headcalc.f90')==prepared['provider_files']['build/swap-selected/headcalc.f90']
 actual=build/'headcalc.f90' if 'headcalc.f90' in meta['identity']['donor_generated'] else selected/'headcalc.f90'
 if actual.parent==build:assert sha(actual)==meta['identity']['donor_generated']['headcalc.f90']
 else:assert sha(provider/'build/swap-obj/headcalc.o')==meta['identity']['donor_objects']['headcalc.o']
 source=actual.read_text(encoding='cp1252')
 first='!     main flag for testing the convergence';end='!     save sump voor next iteration';criteria=original[original.index(first):original.index(end)]
 assert criteria in source
 for token in ['do i = 1, NN','dabs(F(i)) >  CritDevBalCp','CritDevh2Cp','CritDevh1Cp','CritDevPondDt','dabs(sum1) > CritDevBalTot']:assert token in criteria
 assert 'if (.NOT.flnonconv) then      ! convergence has been reached' in source
 assert 'flwarn = .TRUE.' in source and 'if (iwarn > 3) flwarn = .FALSE.' in source
 assert "call swap_warning ('headcalc', message)" in source and 'No convergence was reached of Richards equation' in source
 warning=build/'swapoutput.f90' if (build/'swapoutput.f90').exists() else selected/'swapoutput.f90'
 text=warning.read_text(encoding='cp1252');start=text.index('subroutine swap_warning');section=text[start:text.index('! ----------------------------------------------------------------------',start)]
 assert 'call messini (toscr, .TRUE., unit_wrn)' in section and 'call warning (routine, message)' in section
 raw=(full/'original/donor.stdout').read_bytes();returns=re.findall(rb'^HYBRID_DAY_RETURN\s+(\d+)\s+',raw,re.M);assert list(map(int,returns))==list(range(1,last+1)) and b'Swap normal completion!' in raw
 diagnostics=[]
 for path in full.rglob('*'):
  if path.is_file() and path.suffix.lower() in ('.wrn','.war','.log','.err','.stdout'):
   body=path.read_bytes();assert b'No convergence was reached' not in body,path;diagnostics.append(dict(path=str(path),sha256=hashlib.sha256(body).hexdigest()))
 assert list(full.rglob('*.wrn')),'Actual warning files must be retained, not omitted'
 rows.append(dict(project=name,optimization=opt,days=last,actual_BUILD_sha256=sha(build/'BUILD.json'),actual_headcalc=str(actual),actual_headcalc_sha256=sha(actual),unchanged_original_discrete_criteria_sha256=hashlib.sha256(criteria.encode('cp1252')).hexdigest(),criteria=['Every active soil compartment residual','Absolute/relative head update','Applicable pond equation','Whole-column residual'],first_unconverged_minimum_step_warning_cannot_be_hidden_by_four_warning_cap=True,complete_daily_return_stream=True,actual_original_diagnostics=diagnostics,configured_original_Richards_criteria_and_no_unconverged_fallback=True))
q=dict(status='CONFIGURED_RICHARDS_DISCRETE_CRITERIA_SOURCE_AND_COMPLETE_FULL_PERIOD_DIAGNOSTICS_CONFIRMED',cases=rows,compiler_executions=0,model_executions=0,independently_recomputed_every_node_residual=False,whole_heat_energy_PDE_equivalence=False,whole_scientific_equivalence='NOT_QUALIFIED',general_release_qualified=False)
(E/'RELEASE06_DISCRETE_CONVERGENCE_SOURCE_AUDIT_V1.json').write_text(json.dumps(q,indent=2)+'\n');print(q['status'],len(rows))
