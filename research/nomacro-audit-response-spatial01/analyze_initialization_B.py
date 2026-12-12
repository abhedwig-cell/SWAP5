"""Independent initialization geometry/analytical MvG and retained-route reader."""
from decimal import Decimal as D
from fractions import Fraction
from pathlib import Path
import csv, hashlib, io, json, math, re, subprocess
import zipfile
from retained_spatial_diagnosis import grid_and_tokens

R=Path(__file__).resolve().parents[2]
OUT=Path('C:/Users/Veldh012/SWAP5-work/01a1e8b4-228b-75f1-8ac4-b07ca1e15713-a9ded600/evidence/audit-response-spatial01/block-B-v2')
AUDIT='60527ce30ef106ba37dda708d5c56769e49ed6e7'
SHA=lambda b:hashlib.sha256(b).hexdigest()

def initial(raw):
    text=raw.decode('cp1252').split('HYBRID_READY',1)[0]
    def row(prefix):
        rows=[l.split()[1:] for l in text.splitlines() if l.startswith(prefix+' ')]
        assert len(rows)==1,(prefix,len(rows));return [D(x) for x in rows[0]]
    return dict(hydraulic=row('HYBRID_HYDRAULIC'),stocks=row('HYBRID_STOCK_FLUX')[:6])

def soil_table(raw):
    ls=raw.decode('cp1252').splitlines()
    idx=[i for i,l in enumerate(ls) if re.match(r'^\s*ORES\s+OSAT\s+ALFA\b',l)]
    assert len(idx)==1
    keys=ls[idx[0]].split();out=[]
    for l in ls[idx[0]+1:]:
        if l.lstrip().startswith('*') or not l.strip():break
        vals=l.split('!',1)[0].split();assert len(vals)==len(keys)
        out.append(dict(zip(keys,map(float,vals))))
    assert out;return out

def csv_rows(raw):
    return list(csv.DictReader(l for l in raw.decode('cp1252').splitlines() if l.strip() and not l.startswith('*')))

def main():
    execution=json.loads((OUT/'EXECUTION.json').read_text())
    # Preserve the controller's terminal HEAD-guard refusal. All12 actual
    # invocations completed before it; a research-only reader commit changed
    # HEAD. Independently bind unchanged production bytes, never rewrite status.
    assert len(execution['cases'])==6 and all(c['status']=='EXECUTED' for c in execution['cases'])
    assert len(execution['events'])==12 and all(e['returncode']==0 for e in execution['events'])
    changed=subprocess.check_output(['git','-c','gc.auto=0','-c','maintenance.auto=false','diff','--name-only',execution['source'],'HEAD'],cwd=R).decode().splitlines()
    assert all(p.startswith('research/nomacro-audit-response-spatial01/') for p in changed),changed
    raw=subprocess.check_output(['git','-c','gc.auto=0','-c','maintenance.auto=false','show',AUDIT+':docs/audits/SWAP5-NOMACRO-SCIENCE-AUDIT01/evidence/RAW_AUDIT_OUTPUTS.zip'],cwd=R)
    assert SHA(raw)=='b29cac8b884f840291185f664283f76ab8f07401f5adca9d02751047c9173f7a'
    z=zipfile.ZipFile(io.BytesIO(raw));result=dict(audit=AUDIT,production_source=execution['source'],cases=[],status='READING',
        original_controller_status=execution['status'],original_controller_error=execution.get('error'),
        independent_unchanged_production_content_check=True,research_only_changed_paths=changed,
        original_controller_failure_retained_not_promoted=True)
    for case in execution['cases']:
        label=case['label'];project,factor=label.split('-g');root=f'canonical-v2/{project}-dt0.01-grid{factor}'
        swp=(OUT/(label+'-input/swap.swp')).read_bytes()
        _,cells,_,_,assign=grid_and_tokens(swp)
        fresh=initial((Path(case['output'])/'original/donor.stdout').read_bytes())
        old=initial(z.read(root+'-full/original/donor.stdout'))
        initial_equal=fresh==old
        gwl=D('-88' if project=='grass' else '-75')
        expected=[Fraction(gwl)+(a+b)/2 for a,b,soil in cells]
        observed=fresh['hydraulic'][2:];assert len(observed)==len(cells)
        head_residual=max(abs(Fraction(v)-h) for v,h in zip(observed,expected))
        assert fresh['hydraulic'][0]==gwl
        # Bound actual analytical branch before using the independent formula.
        assert assign['SWSOPHY']==['0'] and assign['SWHYST']==['0']
        assert 'IHWCKMODEL' not in assign and 'ELAS' not in assign and 'SWAP_SOILS_DB' not in assign
        soil=soil_table(swp);terms=[];near_saturation=[]
        for i,((a,b,lay),h) in enumerate(zip(cells,expected)):
            p=soil[lay-1];hf=float(h)
            assert p['H_ENPR']==0
            if -.01<hf<0:near_saturation.append(i+1)
            theta=p['OSAT'] if hf>=0 else p['ORES']+(p['OSAT']-p['ORES'])/(1+(p['ALFA']*abs(hf))**p['NPAR'])**(1-1/p['NPAR'])
            terms.append(float(b-a)*theta)
        assert not near_saturation,'Original near-saturation linearization requires a separately bound oracle'
        water=math.fsum(terms);water_error=water-float(fresh['stocks'][0])
        actualday=(Path(case['output'])/'daily.jsonl').read_bytes()
        current=json.loads(actualday.splitlines()[0],parse_float=D)
        historic=json.loads(z.read(root+'-full/daily.jsonl').splitlines()[0],parse_float=D)
        journal_equal=current==historic
        changed_keys=[k for k in set(current)|set(historic) if current.get(k)!=historic.get(k)]
        item=dict(label=label,nodes=len(cells),initial_gwl_cm=str(gwl),
            initial_decoded_state_exactly_matches_audit=initial_equal,
            initial_max_head_residual_cm=str(float(head_residual)),
            independently_calculated_MvG_midpoint_water_cm=water,
            observed_initial_water_cm=str(fresh['stocks'][0]),initial_water_oracle_residual_cm=water_error,
            exact_day1_decoded_journal_matches_audit=journal_equal,changed_day1_keys=changed_keys,
            day1_journal_sha256=SHA(actualday),audit_day1_line_sha256=SHA(z.read(root+'-full/daily.jsonl').splitlines()[0]),
            initial_stdout_sha256=SHA((Path(case['output'])/'original/donor.stdout').read_bytes()))
        result['cases'].append(item)
        assert initial_equal and head_residual<=Fraction(D('1e-10')) and abs(water_error)<=1e-10 and journal_equal,item
    result['status']='SIX_CURRENT_INITIALIZATIONS_AND_DAY1_MATCH_AUDIT_AND_INDEPENDENT_HYDROSTATIC_MVG_QUADRATURE'
    result['limits']=['Only initialization and day1 source-route reproducibility tested, not400-day scientific equivalence',
        'Initial inventories differ by genuine discretization quadrature; no causal explanation of late ET differences established',
        'Not a qualified correction, not a feature denominator, missing physical energy terms remain unknown']
    (OUT/'INDEPENDENT_RESULT.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['status'])
    print(json.dumps([{k:v for k,v in c.items() if k in ['label','initial_max_head_residual_cm','initial_water_oracle_residual_cm','exact_day1_decoded_journal_matches_audit']} for c in result['cases']],indent=2))

if __name__=='__main__':main()
