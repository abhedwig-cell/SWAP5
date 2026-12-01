"""Independent original/RC3 comparison, source-denominator and admission review."""
import argparse,csv,hashlib,io,json,re,subprocess,zipfile
from decimal import Decimal as D,getcontext
from pathlib import Path
getcontext().prec=60
PIN='306589fea3353cde0fe61d04d018d3bf93cef759'
SHA=lambda b:hashlib.sha256(b).hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--repo',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();a.output.mkdir(exist_ok=True,parents=True)
 g=lambda *args:subprocess.check_output(['git','-C',str(a.repo),*args]);b=lambda p:g('show',PIN+':'+p)
 def save(p,d):(a.output/p).write_text(json.dumps(d,indent=2,default=str)+'\n',encoding='utf-8')
 def table(p,rs):
  with (a.output/p).open('w',newline='',encoding='utf-8') as f:w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
 p='integration/f-ci/rc3-original431-20261117/raw-comparison.zip';bb=b(p);z=zipfile.ZipFile(io.BytesIO(bb));assert z.testzip() is None
 comparison={};identities={p:SHA(bb)}
 for project in ['grass','hupsel','saltfarm']:
  parse=lambda data:list(csv.DictReader([l for l in data.decode().splitlines() if l.strip() and not l.startswith('*')]))
  oldb=z.read(project+'/original431.csv');newb=z.read(project+'/rc3.csv');old=parse(oldb);new=parse(newb)
  assert len(old)==len(new);assert [x['DATE'] for x in old]==[x['DATE'] for x in new]
  fields={}
  for field in old[0]:
   if field=='DATE':continue
   pairs=[(i,D(x[field]),D(y[field])) for i,(x,y) in enumerate(zip(old,new)) if i>0 and x[field].strip() and y[field].strip()]
   # Exact original scalar no-data marker, never a generic negative cutoff:
   # a physically valid deeply negative head must remain a comparison datum.
   sentinel=[(i,x,y) for i,x,y in pairs if x==D('-999.999') or y==D('-999.999')]
   available=[(i,x,y) for i,x,y in pairs if x!=D('-999.999') and y!=D('-999.999')]
   if available:
    i,x,y=max(available,key=lambda t:abs(t[2]-t[1]));fields[field]=dict(max_absolute=abs(y-x),signed_sum=sum(v-u for _,u,v in available),day=i,date=old[i]['DATE'],original=x,rc3=y,records=len(available),sentinel_pairs=len(sentinel))
   else:fields[field]=dict(records=0,sentinel_pairs=len(sentinel),status='NO_AVAILABLE_PAIRS')
  comparison[project]=dict(records=len(new),original_sha256=SHA(oldb),rc3_sha256=SHA(newb),fields=fields)
 save('original431_independent_comparison.json',comparison)
 measuredpath='reference/swap-4.3.1/projects/2.grassgrowth/observed/HRVDM.csv';measured=b(measuredpath);identities[measuredpath]=SHA(measured)
 observations=list(csv.DictReader([l for l in measured.decode().splitlines() if l.strip() and not l.startswith('*')]))
 observed={r['DATE']:D(r['VALUE']) for r in observations};observation_checks={}
 for route,member in [('original431','grass/original431.csv'),('rc3','grass/rc3.csv')]:
  predictions=parse(z.read(member));aligned=[dict(date=r['DATE'],observed=observed[r['DATE']],predicted=D(r['HRVDM']),difference=D(r['HRVDM'])-observed[r['DATE']]) for r in predictions if r['DATE'] in observed]
  errors=[r['difference'] for r in aligned];observation_checks[route]=dict(pairs=aligned,n=len(aligned),bias_kg_ha=sum(errors)/len(errors),RMSE_kg_ha=(sum(e*e for e in errors)/len(errors)).sqrt(),max_error_kg_ha=max(map(abs,errors)))
 save('grass_observation_comparison.json',dict(observed_input=measuredpath,sha256=SHA(measured),metric='cumulative harvested above-ground dry matter kg/ha',routes=observation_checks,claim_limit='Descriptive date-matched comparison only; measurement uncertainty, calibration independence and harvest-day support not supplied; no scientific PASS'))
 src=zipfile.ZipFile(io.BytesIO(b('reference/swap-4.3.1/source-archives/SWAP.ZIP')))
 sources={n:src.read(n).decode('cp1252').splitlines() for n in src.namelist() if n.endswith('.f90')}
 def locate(terms):
  found=[]
  for n,lines in sources.items():
   for i,line in enumerate(lines):
    code=line.split('!')[0]
    if any(re.search(t,code,re.I) for t in terms):found.append(f'{n}:{i+1}: {code.strip()}')
  return ' || '.join(found[:24])
 # Risk units, not an enumerated count of all possible valid configurations.
 groups=[
 ('WATER','Richards matrix and trial time','headcalc|soilwater|timecontrol','Water solver dispatched without requiring SWMACRO1','implemented-and-admitted bounded; broader UNKNOWN','All three RC3 daily inventories; canonical refinement','water storage recharge head'),
 ('HYD1','Analytical hydraulic families1..11',r'ihwckmodel|iHWCKmodel|case\s*\(\s*[1-9]','Layer-specific model and original parameter validity; oxygen3 combination can fail','implemented-not-qualified for whole original family','Source dispatch inspected; named trajectories cover only selected soils','storage ET recharge'),
 ('RIA12','RIA retention/conductivity and Jacobian','SingleKcomponents|dhconduc|RIAderivative','Model12 originally falls through default MvG derivative; signed pressure context separately corrected','legacy defect; corrected bounded implementation','Actual whole-module O0/O2 and independent Decimal/FD algebra','Newton acceptance water vapor'),
 ('TABLE','Original tabular hydraulics/TSPACK','sptab|tspack|swsophy','Table source and complete ordered coefficients required','implemented-not-qualified outside bounded inputs','Literal source and patch inventory; no arbitrary table oracle','head water'),
 ('MEAN','Conductivity means1..6','swkmean|dkmean','Arithmetic/geometric/harmonic weighted/unweighted, implicit flag changes derivatives','implemented-not-qualified as universal cross-product','Original reader and dispatch source','Newton convergence recharge'),
 ('MEAN7','Szymkiewicz explicit table','sub_Kavg_Szym|Kavg_Szymkiewicz','SWKMEAN7 loads profile-specific unformatted table; implicit1 expressly invalid','data-dependent-unresolved explicit; invalid historical input if implicit','Original readswap782..786 and MOD_Kavg_Szym input filename','interface flux'),
 ('INITIAL','Initial head/water/hydrostatic/restart','swinco|sw_initype|INIFIL','Reader modes and native arrays/grid must match','implemented-not-qualified beyond tested starts','Own exact restart independently compared; general reachability UNKNOWN','initial storage groundwater'),
 ('TOP','Atmosphere evaporation/ponding/runoff','boundtop|pondrunoff','Top regime switches and flux/head changes inside HeadCalc','implemented-and-admitted bounded; broader UNKNOWN','Fresh rain/event histories; original top/Jacobian reviewed','runoff infiltration evaporation'),
 ('RUNON','External runon and pond maximum schedule','swrunon|swpondmx','Original input/file and time schedule; no universal composition proof','implemented-not-qualified beyond bounded routes','Original readers/calls; no independent arbitrary schedule benchmark','infiltration runoff'),
 ('LOWER','Lower boundaries1..9','swbotb|hbotab|qbotab|gwltab','Separate prescribed head/flux/groundwater/free/plate/gradient semantics; not all receipts interchangeable','implemented-not-qualified for complete original domain','Original readswap/boundbottom and receipt scope; named raw histories','groundwater recharge'),
 ('DRAIN','Basic drainage and vertical distribution','swdivd|dramet|swdra','Original DRAMET/SWDIVD and chemistry validity must be respected','implemented-and-admitted bounded; broader UNKNOWN','Named Hupsel/SaltFarm independent drainage inventories','drainage recharge solute'),
 ('SURFWATER','Extended drainage/surface-water feedback','surfacewater|swsec|swdra','Surface storage/calendar state and secondary-only conditions','implemented-not-qualified as original family','Source reachability locators; no new whole-family numerical oracle','surface and groundwater'),
 ('CROP','Simple crop and WOFOST/grass growth','swcrop|sw_wofost|cropdevelopment','Crop-file selectors, emerge/sow/harvest and caller ownership','implemented-and-admitted named; other crop/parameter branches UNKNOWN','Fresh1827/1096/1461 and independent original daily comparison','ET biomass water'),
 ('ROTATE','Rotations and management calendars','croprotation|fl_cropemergence|fl_cropharvest','Actual future crop file and timing validity required','implemented-not-qualified for all combinations','Hupsel actual complete raw run; selected400day event histories','ET seasonal water'),
 ('TILL','Tillage/reconsolidation physical execution','DoTillage|swtill|reconsolid','SWtill1 has original initialization/output and physical state calls; authentic management input unresolved','data-dependent-unresolved; integrated general route missing','Original live call sites located; no fabricated active tillage run','porosity conductivity storage'),
 ('NUT','Soil nutrient management/organic mineral pools','swcropsnm|Soilmanagement|Wofost_Soil','SWCROPSNM1 dispatches SoilManagement1..7; material files and original WOFOST providers needed','implemented-not-qualified components; missing in general hybrid route','Original source dispatch and frontend refusal; no integrated N audit run','nutrient uptake ET'),
 ('IRRFIX','Fixed sprinkler/surface/subsurface gifts','swirfix|swirgfil|irrigation|ssdi','Event units/chemistry inputs and explicit source corrections','implemented-and-admitted bounded; broader UNKNOWN','Actual SaltFarm periods; prospectively selected event days','water salinity AGE'),
 ('IRRAUTO','Automatic irrigation scheduling','swiraut|swirr|swirg','Crop/soil demand and management thresholds; valid inputs data-dependent','implemented-not-qualified as complete domain','Original source only; no independent all-mode run','irrigation ET'),
 ('ROOT','Feddes/root growth/compensation/oxygen','swoxygen|swroot|rootextraction|RWU_micro','Original empirical and physical oxygen and microscopic-root modes differ','implemented-not-qualified whole domain; retained reference failures','Source domain review; original reference comparator is descriptive','ET drought oxygen biomass'),
 ('WEATHER','Daily/detailed/hourly weather and rain','swmetdetail|swetr|swrain|swdivide','Detailed weather+snow original refusal; ET partition/crop restrictions','implemented-not-qualified all combinations','Original readers/dispatch, actual400day rain discontinuities','ET forcing infiltration'),
 ('THERM','Constant/analytical/numerical soil temperature','SoilTemperature|swhea|swcalt','SWHEA0 uses original12C; SWCALT1/2 differ','implemented-not-qualified whole energy; bounded numerics','Original dispatch; sensible accounting declares missing advective/gas donors','energy evaporation constitutive'),
 ('FROST','Frozen conductivity and frost history','frozencond|swfrost','Frost requires heat; latent water/storage coupling and drainage composition','implemented-not-qualified outside bounded evidence','Independent source constraints; no new frost period','infiltration storage recharge'),
 ('SNOW','Snow accumulation/liquid/melt',r'swsnow|call\s+Snow','Snow requires heat and excludes original detailed weather; native store changes once daily','implemented-not-qualified as full snow/energy domain','Source review identifies soil-only versus full snow inventory distinction','water energy recharge'),
 ('VAPOR','Per-layer vapor/RIA active temperature','VaporCond|HeatOn|CondVap','Fixed-node-temperature Jacobian; signed physical head has zero gas porosity at saturation','legacy defect corrected bounded; integrated uncertainty retained','Fresh original/current component and physical positive-head counterexample','water vapor heat'),
 ('SOL','CDE transport/degradation/sorption','swsolu|solute|sampro','SWSOLU1 includes stores/sources/sinks beyond dissolved concentration','implemented-and-admitted named; broader UNKNOWN','Independent daily original/current inventories; no local accepted CDE residual histories','salinity exported mass'),
 ('AQ','Aquifer solute storage and bottom receipt','swbr|caq|aqave','Active SWBR chemistry differs from inactive aquifer card; water-only selector must not imply solute','implemented-not-qualified all original compositions','Canonical actual merge tree checked independently; no new aquifer oracle','groundwater solute inventory'),
 ('AGE','Water age source and dry surface moment','swsolu|age|sampro','SWSOLU2; evaporation removes water differently from retained first moment; dry stock semantics explicit','valid-but-blocked bounded dry-domain; whole reachability UNKNOWN','Source ledger algebra and source recipes; no dry AGE acceptance waiver','mean age residence time'),
 ('OUTPUT','Output calendars/formats/annual resets','flprintdt|nprintday|sw_end|floutput','IO may touch original state counters; literal historical invalid S_CONC is separate','implemented-not-qualified universal IO','All physical restart suffixes and original CSV differences independently rechecked','reported balances/state'),
 ('RESTART','Native codecs and cold continuation','read_ini|write_ini|my_rws|restart','Same source/input/compiler native origins; foreign binary portability unqualified','implemented-and-admitted own named; broader UNKNOWN','Fresh clean public own restart and archived native byte comparisons','all persistent state'),
 ('COMBINE','Cross-family valid configurations','swmacro|swhea|swcropsnm|swsophy','Only SWMACRO0. Reader admission is necessary, not sufficient for executable valid reachability','data-dependent-unresolved','977 lexical call sites and2322 direct calls independently reconstructed; not a configuration denominator','all outcomes')]
 rows=[]
 for id,name,terms,condition,status,evidence,impact in groups:
  rows.append(dict(id=id,feature=name,original_source_locators=locate([terms]),validity_and_dispatch_condition=condition,
      valid_reachability='BOUNDED_NAMED_EXECUTION_PROVEN; REMAINDER_UNKNOWN' if 'named' in status or 'bounded' in status else 'UNKNOWN_EXCEPT_EXPLICIT_SOURCE_CONSTRAINTS',
      disposition=status,independent_check=evidence,whole_family_qualified='NO',scientific_risk_outcomes=impact))
 table('ORIGINAL_FUNCTIONAL_DENOMINATOR.csv',rows)
 paths=g('ls-tree','-r','--name-only',PIN).decode().splitlines();recipes=[]
 for p in paths:
  if p.startswith('reference/swap-4.3.1/patches/') and p.endswith('manifest.json'):
   raw=b(p);d=json.loads(raw);recipes.append(dict(path=p,sha256=SHA(raw),declared_authority=d,
       auditor_disposition='INDEPENDENT_RIA_CHECK_EXECUTED' if 'RIA12' in p else 'SOURCE_RECIPE_REVIEW_ONLY_INDEPENDENT_ORACLE_NOT_EXECUTED'))
 save('original_correction_recipes.json',recipes)
 receiptpath='integration/f-ci/nomacro-complete01/HYDRAULIC25_MERGE_RECEIPT_V1.json';d=json.loads(b(receiptpath));merge=d['actual_merge']
 parents=g('show','-s','--format=%P',merge).decode().strip().split();tree=g('rev-parse',merge+'^{tree}').decode().strip();candidate=g('rev-parse',d['qualified_candidate']+'^{tree}').decode().strip()
 save('admission_graph_checks.json',dict(pin=PIN,pin_parents=g('show','-s','--format=%P',PIN).decode().strip().split(),
    pin_tree=g('rev-parse',PIN+'^{tree}').decode().strip(),pin_second_parent_tree=g('rev-parse',PIN+'^2^{tree}').decode().strip(),
    receipt=receiptpath,receipt_sha256=SHA(b(receiptpath)),actual_parents=parents,expected_parents=d['ordered_parents'],parents_match=parents==d['ordered_parents'],
    actual_merge_tree=tree,qualified_candidate_tree=candidate,declared_tree=d['whole_tree'],whole_tree_match=tree==candidate==d['whole_tree'],
    latest_self_merge_receipt_present=any('INACTIVE_AQUIFER26_MERGE_RECEIPT' in p for p in paths),
    note='An actual merge exists even when an earlier status file still says pending; CI claims need original run/log custody, not graph alone.'))
 save('extended_input_identities.json',identities)
 print(json.dumps({p:{k:v['max_absolute'] for k,v in x['fields'].items() if k in ['GWL','WTOT','TACT','EACT','DRN','S_STOT']} for p,x in comparison.items()},default=str))
if __name__=='__main__':main()
