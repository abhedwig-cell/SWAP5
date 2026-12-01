"""Independent read-only witness/retained-event analysis, not a physical oracle."""
from decimal import Decimal as D, localcontext
from pathlib import Path
import csv, hashlib, io, json, subprocess, zipfile

R=Path(__file__).resolve().parents[2]
ROOT=Path('C:/Users/Veldh012/SWAP5-work/01a1e8b4-228b-75f1-8ac4-b07ca1e15713-a9ded600/evidence/audit-response-spatial01')
E=ROOT/'block-D-v2'
AUDIT='60527ce30ef106ba37dda708d5c56769e49ed6e7'
SHA=lambda b:hashlib.sha256(b).hexdigest()

def rows(raw):
    return list(csv.DictReader(l for l in raw.decode('cp1252').splitlines() if l.strip() and not l.startswith('*')))

def main():
    execution=json.loads((E/'EXECUTION.json').read_text());assert execution['status']=='FOUR_READ_ONLY_OBSERVER_PREFIXES_EXACTLY_MATCH_ACTUAL_AUDIT_JOURNALS'
    result=dict(source_observer=execution['source'],audit=AUDIT,scope='OBSERVED_BRANCH_LOCALIZATION_NOT_IMPLEMENTATION_DEFECT_OR_PHYSICAL_ORACLE',cases=[],events={})
    with localcontext() as ctx:
        ctx.prec=80
        for case in execution['cases']:
            label=case['label'];raw=(E/(label+'-run/original/donor.stdout')).read_bytes()
            records={}
            for line in raw.decode('cp1252').splitlines():
                if line.startswith('SPATIAL_'):
                    key,*values=line.split();records.setdefault(key,[]).append(list(map(D,values)))
            cap=records['SPATIAL_CAP'];assert cap
            errors=[];active=[]
            for v in cap:
                t,dt,peva,emp,emax,reva,h1,dis,k1,hatm,pond,epd=v
                expected=-k1*((hatm-h1)/dis+1);error=abs(emax-expected)
                assert error<=D('1e-10')*max(D(1),abs(expected));errors.append(error)
                expected_reva=D(0) if pond>D('1e-10') else min(emp,max(D(0),emax))
                assert reva==expected_reva
                if pond<=D('1e-10') and emax<emp:active.append(v)
            oxy=records.get('SPATIAL_OXY',[])
            assert all(D(0)<=v[6]<=D(1) for v in oxy)
            def bounds(vs,index):return [str(min(v[index] for v in vs)),str(max(v[index] for v in vs))] if vs else None
            details=dict(label=label,target_day=case['days'],stdout_sha256=SHA(raw),
                target_day_surface_evaluations=len(cap),surface_supply_limited_evaluations=len(active),
                surface_supply_limited_time_range=bounds(active,0),max_Darcy_algebra_residual_cm_day=str(max(errors)),
                surface_head_range_cm=bounds(cap,6),surface_Kmean_range_cm_day=bounds(cap,8),
                target_day_physical_oxygen_evaluations=len(oxy),wet_reduced_oxygen_evaluations=sum(v[6]<1 for v in oxy),
                oxygen_reduction_range=bounds(oxy,6),
                root_depth_range_at_oxygen_evaluations=bounds(oxy,7),
                original_daily_prefix_exactly_preserved=case['status']=='EXACT_OBSERVED_PREFIX_MATCHES_ORIGINAL_AUDIT',
                evaluation_counts_are_not_accepted_timesteps_or_flux_integrals=True)
            scalars=records['SPATIAL_ROOT_SCALARS'];dens=records['SPATIAL_ROOT_DENS'];weights=records['SPATIAL_ROOT_WEIGHT']
            assert len(scalars)==len(dens)==len(weights)==case['days']+1
            details['target_boundary_root_state']=dict(clock=str(scalars[-1][0]),RD=str(scalars[-1][1]),noddrz=int(scalars[-1][2]),
                cumulative_density=list(map(str,dens[-1])),root_weights=list(map(str,weights[-1])))
            result['cases'].append(details)
        # Retained400-day temporal ordering: diagnostic scales, never acceptance.
        raw=subprocess.check_output(['git','-c','gc.auto=0','-c','maintenance.auto=false','show',AUDIT+':docs/audits/SWAP5-NOMACRO-SCIENCE-AUDIT01/evidence/RAW_AUDIT_OUTPUTS.zip'],cwd=R)
        assert SHA(raw)=='b29cac8b884f840291185f664283f76ab8f07401f5adca9d02751047c9173f7a'
        z=zipfile.ZipFile(io.BytesIO(raw))
        for project in ['grass','hupsel']:
            a,b=[rows(z.read(f'canonical-v2/{project}-dt0.01-grid{f}-full/original/result_output.csv')) for f in [2,4]]
            assert len(a)==len(b)==401
            keys=['RD','RDPOT','LAI','LAIPOT','DVS','WRT','WDM','TPOT','TACT','TREDWET','TREDDRY','EACT','EPOT','CH','RAIN','IRRIG','GWL','DRN','ICUT','TCUT']
            fields={}
            for k in keys:
                ds=[D(y[k])-D(x[k]) for x,y in zip(a,b)]
                fields[k]=dict(first_above_1e_8=next((i for i,v in enumerate(ds) if abs(v)>D('1e-8')),None),max_absolute_difference=str(max(map(abs,ds))))
            target=31 if project=='grass' else 178
            result['events'][project]=dict(onset_day=target,onset_date=a[target]['DATE'],field_ordering=fields,
                observed_onset_fields={k:[a[target][k],b[target][k]] for k in keys},
                same_cut_calendar=all(x['ICUT']==y['ICUT'] and x['TCUT']==y['TCUT'] for x,y in zip(a,b)))
        g2=next(v for v in result['cases'] if v['label']=='grass-g2')['target_boundary_root_state']
        g4=next(v for v in result['cases'] if v['label']=='grass-g4')['target_boundary_root_state']
        assert D(g2['RD'])==D(g4['RD'])==20 and g4['noddrz']==2*g2['noddrz']
        density_difference=max(abs(D(x)-D(y)) for x,y in zip(g2['cumulative_density'],g4['cumulative_density'][::2]))
        weights_difference=max(abs(D(x)-sum(map(D,g4['root_weights'][i*2:i*2+2]))) for i,x in enumerate(g2['root_weights']))
        result['grass_onset_nested_root_comparison']=dict(same_physical_root_depth=True,
            max_common_edge_cumulative_density_difference=str(density_difference),max_child_aggregated_root_mass_difference=str(weights_difference),
            implication='No changed root depth or root support explains first wet-stress difference; nonlinear nodal oxygen evaluation/soil state remain candidates')
    result['judgments']=dict(NAMED_RELEASE_READINESS='QUALIFIED_TECHNICAL_ONLY_FIXED_RC3',NOMACRO_FUNCTIONAL_COMPLETENESS='PARTIAL_NOT_QUALIFIED_DENOMINATOR_UNKNOWN',NOMACRO_SCIENTIFIC_EQUIVALENCE='NOT_QUALIFIED')
    result['remaining_limits']=['Read-only witnesses include attempted/rejected/repeated trial evaluations; no accepted-trial flux quadrature inferred',
        'Oxygen benchmark/continuum equivalence not established; no source correction justified',
        'Darcy cap algebra is checked, its interface averaging and physical boundary accuracy remain unqualified',
        'Drainage distribution and late non-asymptotic behavior remain open; historical typed failures retain their own route',
        'Physical whole-energy donors remain incomplete and missing contributions are not zero']
    (E/'INDEPENDENT_RESULT.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps([{k:v for k,v in c.items() if k not in ['target_boundary_root_state']} for c in result['cases']],indent=2))
    print(result['grass_onset_nested_root_comparison'])

if __name__=='__main__':main()
