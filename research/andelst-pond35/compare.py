"""Compare complete accepted Andelst days with MOD34, in centimetres."""
import argparse
import csv
import hashlib
import json
import math
import statistics
from pathlib import Path


def stats(errors):
    count = len(errors)
    return dict(days=count, bias=sum(errors)/count,
                mae=sum(map(abs,errors))/count,
                rmse=math.sqrt(sum(v*v for v in errors)/count),
                median_abs=statistics.median(map(abs,errors)),
                p95_abs_nearest_rank=sorted(map(abs,errors))[math.ceil(.95*count)-1],
                max_abs=max(map(abs,errors)))


def compare(records, reference, output):
    assert_reference = hashlib.sha256(reference.read_bytes()).hexdigest()
    if assert_reference != 'f813b061dc295f6622a7300db32da2dee6cedebf01ad36118b4df27fbb7850ff':
        raise ValueError('MOD34 daily reference mismatch')
    with reference.open() as f:
        baseline = list(csv.DictReader(f))
    accepted = [json.loads(l) for l in records.read_text().splitlines()]
    if not 1 <= len(accepted) <= 481:
        raise ValueError('Invalid day count')
    rows = []
    previous = None
    running = 0.0
    worst = 0.0
    for i,rec in enumerate(accepted,1):
        day = baseline[i]
        if i != rec['day'] or i != int(day['day']) or (previous and previous != rec['initial']):
            raise ValueError(f'Broken day linkage at {i}')
        previous = rec['final']
        residual = rec['residual_cm']
        if not math.isfinite(residual) or abs(residual)>1e-9:
            raise ValueError('Daily residual')
        running += residual
        worst = max(worst,abs(running))
        base = float(day['b0_gwl_cm'])
        public = float(day['v5_gwl_cm'])
        gwl = rec['groundwater_cm']
        stocks = rec['stocks_cm']
        if len(stocks)!=4 or not all(math.isfinite(x) for x in [gwl,*stocks]):
            raise ValueError('Invalid record')
        rows.append(dict(day=i,date=day['date'],original=base,public=public,candidate=gwl,
                         public_difference=public-base,candidate_difference=gwl-base,
                         original_matrix=float(day['b0_matrix_cm']),public_matrix=float(day['v5_matrix_cm']),candidate_matrix=stocks[0],
                         original_macro=float(day['b0_macro_cm']),public_macro=float(day['v5_macro_cm']),candidate_macro=stocks[1],
                         original_pond=float(day['b0_pond_cm']),public_pond=float(day['v5_pond_cm']),candidate_pond=stocks[2],
                         residual=residual,subdivisions=rec['splits']))

    def group(group_rows):
        old = [x['public_difference'] for x in group_rows]
        new = [x['candidate_difference'] for x in group_rows]
        return dict(public=stats(old),candidate=stats(new),
                    closer=sum(abs(x)<abs(y) for x,y in zip(new,old)),
                    farther=sum(abs(x)>abs(y) for x,y in zip(new,old)),
                    unchanged=sum(abs(x)==abs(y) for x,y in zip(new,old)))
    result = dict(complete=len(rows)==481,units='cm',start=rows[0]['date'],end=rows[-1]['date'],
                  groundwater=group(rows),worst_day=max(rows,key=lambda x:abs(x['candidate_difference']))['day'],
                  max_abs_daily_residual=max(abs(x['residual']) for x in rows),
                  max_abs_running_residual=worst,final_residual=running,
                  splits={x['day']:x['subdivisions'] for x in rows if x['subdivisions']},
                  periods={})
    for start,end in [(1,232),(233,365),(366,481)]:
        period=rows[start-1:end]
        if period:
            result['periods'][f"{start}..{period[-1]['day']}"]=group(period)
    for k in ('matrix','macro','pond'):
        result[k]={label:stats([x[label+'_'+k]-x['original_'+k] for x in rows]) for label in ('public','candidate')}
    result['groundwater']['largest_errors']={}
    for label in ('public','candidate'):
        rank=sorted(rows,key=lambda x:abs(x[label+'_difference']),reverse=True)
        result['groundwater']['largest_errors'][label]=[dict(day=x['day'],signed_cm=x[label+'_difference']) for x in rank[:10]]
    output.mkdir(parents=True)
    with (output/'daily.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    (output/'summary.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('records',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--reference',type=Path,default=Path(__file__).resolve().parents[1]/'andelst-pond34/daily.csv')
    args=parser.parse_args()
    print(compare(args.records,args.reference,args.output)['groundwater'])
