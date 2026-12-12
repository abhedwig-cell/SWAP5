"""Independent retained-vs-corrected spatial norms; preserve every sign/role."""
from decimal import Decimal as D, localcontext
from pathlib import Path
import hashlib, io, json, subprocess, zipfile
from retained_spatial_diagnosis import series

R=Path(__file__).resolve().parents[2]
ROOT=Path('C:/Users/Veldh012/SWAP5-work/01a1e8b4-228b-75f1-8ac4-b07ca1e15713-a9ded600/evidence/audit-response-spatial01')
F=ROOT/'block-F-v2';G=ROOT/'block-G-v1';AUDIT='60527ce30ef106ba37dda708d5c56769e49ed6e7'
SHA=lambda b:hashlib.sha256(b).hexdigest()

def main():
    execution=json.loads((G/'EXECUTION.json').read_text());assert execution['status']=='SIX_CORRECTED_CONTINUATIONS_OBSERVED_WITH_ORIGINAL_FAILURE_ROLES'
    f=json.loads((F/'EXECUTION.json').read_text());assert len(f['cases'])==6
    raw=subprocess.check_output(['git','-c','gc.auto=0','-c','maintenance.auto=false','show',AUDIT+':docs/audits/SWAP5-NOMACRO-SCIENCE-AUDIT01/evidence/RAW_AUDIT_OUTPUTS.zip'],cwd=R)
    assert SHA(raw)=='b29cac8b884f840291185f664283f76ab8f07401f5adca9d02751047c9173f7a'
    z=zipfile.ZipFile(io.BytesIO(raw));originals={};result=dict(audit=AUDIT,scope='CORRECTED_PHYSICAL_REFERENCE_NOT_ORIGINAL_NOT_ADMISSION',cases=[],profiles={},cold_contracts=[])
    def norms(seqs):
        out={}
        for key in seqs[0][0]:
            a=max(abs(x[key]-y[key]) for x,y in zip(seqs[0],seqs[1]));b=max(abs(x[key]-y[key]) for x,y in zip(seqs[1],seqs[2]))
            out[key]=dict(coarse_medium_max=a,medium_fine_max=b,ratio=b/a if a else None,
                original_audit_diagnostic_contraction_screen_only=(b<=D('.8')*a))
        return out
    with localcontext() as ctx:
        ctx.prec=80
        for factor in [1,2,4]:originals[factor]=series(z.read(f'canonical-v2/grass-dt0.01-grid{factor}-full/daily.jsonl'),False)
        result['literal_original_O2_spatial_norms']=norms([originals[f][1] for f in [1,2,4]])
        sequences={};records={}
        for case in execution['cases']:
            label=case['label'];req=json.loads((G/(label+'-REQUEST.json')).read_text());prior=Path(req['actual_prior_directory'])
            primary=(prior/'primary/daily.jsonl').read_bytes().splitlines();cold=(prior/'cold/daily.jsonl').read_bytes().splitlines()
            assert len(primary)==31 and len(cold)==1
            a=json.loads(primary[-1]);b=json.loads(cold[0]);assert a==dict(b,revision=b['revision']+30)
            result['cold_contracts'].append(dict(label=label,all_physical_day31_values_exact=True,
                original_process_revision=a['revision'],fresh_process_revision=b['revision'],existing_source_contract_offset=30,
                first_controller_failure_retained=label=='grass-g1-O0'))
            gresult=json.loads((G/label/'RESULT.json').read_text())
            prefix=(G/label/'daily.jsonl').read_bytes().splitlines()
            item=dict(label=label,actual_status=gresult['status'],actual_producer_source=req['source'],
                actual_primary_journal_sha256=SHA((prior/'primary/daily.jsonl').read_bytes()),actual_continuation_sha256=SHA((G/label/'daily.jsonl').read_bytes()),
                advancing_days_recorded=len(prefix),original_result_status=json.loads((prior/'RESULT.json').read_text())['status'])
            if gresult['status']=='EXECUTED_370_CORRECTED_REFERENCE_DAYS':
                assert len(prefix)==370
                combined=b'\n'.join(primary[:30]+prefix)+b'\n'
                rows,seq,details,inventory=series(combined,False)
                assert json.loads(prefix[0])==dict(a,revision=1)
                sequences[label]=seq;records[label]=rows
                item.update(initial_inventory=inventory,derived_400_day_combination_sha256=SHA(combined),
                    accepted_day400_package_sha256=gresult['accepted_day400_package_sha256'],day31_cold_prefix_consistent=True)
                (G/(label+'-derived-sequence.json')).write_text(json.dumps(seq,default=str)+'\n')
            result['cases'].append(item)
        for opt in ['O0','O2']:
            labels=[f'grass-g{f}-{opt}' for f in [1,2,4]]
            if all(l in sequences for l in labels):
                result['profiles'][opt]=dict(status='ALL_THREE_CORRECTED_REFERENCE_400_DAY_RECORDS_AVAILABLE',
                    spatial_norms=norms([sequences[l] for l in labels]),
                    day31_corrected_ET_medium_fine=abs(sequences[labels[1]][30]['ET']-sequences[labels[2]][30]['ET']),
                    day31_original_ET_medium_fine=abs(originals[2][1][30]['ET']-originals[4][1][30]['ET']))
            else:result['profiles'][opt]=dict(status='INCOMPLETE_OR_CENSORED_NO_WHOLE_LADDER_CLAIM')
        if all(f'grass-g{f}-{opt}' in sequences for f in [1,2,4] for opt in ['O0','O2']):
            result['O0_O2_observed_metric_differences']={str(f):{key:max(abs(a[key]-b[key]) for a,b in zip(sequences[f'grass-g{f}-O0'],sequences[f'grass-g{f}-O2'])) for key in sequences[f'grass-g{f}-O0'][0]} for f in [1,2,4]}
    result['judgments']=dict(NAMED_RELEASE_READINESS='QUALIFIED_TECHNICAL_ONLY_FIXED_RC3',NOMACRO_FUNCTIONAL_COMPLETENESS='PARTIAL_NOT_QUALIFIED_DENOMINATOR_UNKNOWN',NOMACRO_SCIENTIFIC_EQUIVALENCE='NOT_QUALIFIED')
    result['limits']=['Units correction is not proof of whole oxygen physics/continuum equivalence',
        'Corrected research reference remains separate from original literal execution and canonical admission',
        'Public external caller discard/rollback not qualified here; Hupsel Darcy limitation remains separate',
        'Whole-energy advective/latent/atmospheric donor completeness remains unqualified']
    (G/'INDEPENDENT_RESULT.json').write_text(json.dumps(result,indent=2,default=str)+'\n')
    print(json.dumps({opt:{key:value for key,value in p.items() if key!='spatial_norms'}|{'ET':p.get('spatial_norms',{}).get('ET'),'bottom':p.get('spatial_norms',{}).get('bottom')} for opt,p in result['profiles'].items()},indent=2,default=str))

if __name__=='__main__':main()
