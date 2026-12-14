"""Read retained current-strict bytes without physical run/build dependencies."""
import argparse,json
from decimal import Decimal as D, localcontext
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H,RetainedArchive
from tests.nomacro_science115.inspect_current import rows,refusal,decomposition

SNAPSHOT='7e9be03930d9c87843a9f485c1dac30c0edfe70f'


def read():
    pin=json.loads(git('cat-file','blob',SNAPSHOT+':integration/nomacro-science115/CURRENT_STRICT_CUSTODY_V1.json'))
    assert pin['data']=='fd8a02e34f6560ae6974c5cf5fb38b18796dfb7d'
    assert pin['sha256']=='7e1525ea152367cdd3c235a2d298390e70b6124d5260ce2fa17e8cccfefbb45f'
    a=RetainedArchive(pin);m=a.manifest
    assert len(m['files'])==269
    for name,row in m['files'].items():
        b=a.read(name);assert len(b)==row['bytes'] and H(b)==row['sha256']
    reports={};texts={};commands=[]
    for label,filename in [('current-strict','CURRENT_OBSERVATION115.json'),('day9','DAY9_OBSERVATION115.json'),('bottom','DAY9_OBSERVATION115.json')]:
        prefix=label+'/raw/';q=json.loads(a.read(prefix+filename));reports[label]=q
        for cmd in q['commands']:
            for key in ['stdout','stderr']:
                b=a.read(prefix+cmd[key]['path']);assert len(b)==cmd[key]['bytes'] and H(b)==cmd[key]['sha256']
        texts[label]=a.read(prefix+q['commands'][-1]['stdout']['path']).decode('cp1252')
        commands+=q['commands']
    refusal(reports['current-strict'])
    assert reports['bottom']['commands'][-1]['returncode']==1
    assert not reports['bottom']['commands'][-1]['censored']
    for prefix in ['CURRENT115_ENTRY','CURRENT115_REJECT']:
        assert rows(texts['day9'],prefix)==rows(texts['bottom'],prefix)
    with localcontext() as c:
        c.prec=80
        facts=decomposition(rows(texts['bottom'],'CURRENT115_BOTTOM'),rows(texts['bottom'],'CURRENT115_REJECT'))
    previous=m['independent_current_finding']
    assert facts==previous['independent_decimal_bottom_decompositions']
    for x in rows(texts['current-strict'],'HYBRID_SNOW_SOIL_RECEIPT'):
        assert abs(D(x[-1]))<=D('1e-10')
    assert len(rows(texts['current-strict'],'HYBRID_SNOW_SOIL_RECEIPT'))==8
    q=reports['current-strict'];source=a.read('current-strict/products/headcalc.f90');inverse=q['complete_numerical_inverse']
    assert H(source)==inverse['generated_sha256']
    for edit in reversed(inverse['edits']):
        old,new=[edit[k].encode('cp1252') for k in ['before','after']]
        assert source.count(new)==1;source=source.replace(new,old,1)
    assert H(source)==inverse['strict_parent_sha256']
    assert source==a.read('actual-current-source-emission/headcalc.f90')
    for n,sha in q['parent_source_preflight']['generated'].items():
        assert H(a.read('actual-current-source-emission/'+n))==sha
    for label in ['day9','bottom']:
        z=reports[label];source=a.read(label+'/products/headcalc.f90');inv=z['observer_inverse']
        assert H(source)==inv['generated_sha256']
        for edit in reversed(inv['insertions']):
            anchor,extra=[edit[k].encode() for k in ['anchor','addition']]
            assert source.count(anchor+extra)==1;source=source.replace(anchor+extra,anchor,1)
        assert source==a.read('current-strict/products/headcalc.f90') and H(source)==inv['parent_sha256']
    counts=dict(compiler_calls=sum('-c' in c['argv'] for c in commands),links=sum('-o' in c['argv'] for c in commands),model_children=sum(not('-c' in c['argv'] or '-o' in c['argv']) for c in commands))
    assert counts==dict(compiler_calls=28,links=4,model_children=3)
    assert m['current_compiler_calls']==29 and pin['manifest_count_erratum']['actual_compiler_calls']==28
    return dict(status='ACTUAL_CENTRAL_CURRENT115_BYTES_AND_INDEPENDENT_PAIRED_BOUNDARY_IDENTITY_READ',
      actual_reader_source=git('rev-parse','HEAD').decode().strip(),central_data=pin['data'],all_actual_Git_logical_members_read=269,
      source_inverse_exact=True,neutral_observer_inverses_exact=True,complete_current_strict_guards_preserved=True,
      independently_read_boundary_decompositions=len(facts),strict_completed_day_prefix=8,full_period_censored=True,
      actual_original_command_counts=counts,original_manifest_count_erratum_preserved=True,
      original_negative_and_censor_roles_preserved=True,physical_run_or_build_directory_dependencies=0,
      compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,
      historical_scientific_equivalence='NOT_QUALIFIED',default_production_selected=False,excluded_pair_actual_selections=0)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);args=p.parse_args()
    q=read();args.output.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q))
