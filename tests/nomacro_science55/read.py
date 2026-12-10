"""Independent accepted-state discriminator; no inference of a heat defect."""
import argparse
import copy
import hashlib
import json
import math
from pathlib import Path
import struct
import subprocess

ROOT=Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()


def assess(images,reference,claimed):
    n=34;values={}
    for name,b in images.items():
        assert len(b)==3928 and struct.unpack_from('<q',b)[0]==n,name
        row=struct.unpack_from('<490d',b,8)
        assert all(map(math.isfinite,row)),name
        values[name]=row
    for name in ('accepted-origin','dirty-trial','original-refusal','caller-restored'):
        assert images[name]==reference[name],('Changed observed original prefix',name)
    assert images['dirty-root-entering-retry']==images['caller-restored']
    assert images['clean-direct-origin']==images['accepted-origin']
    assert images['clean-direct-result']==reference['clean-direct-result']==reference['revalidated-retry']
    physical=2*n+2
    assert values['original-refusal'][:physical]==values['accepted-origin'][:physical]
    assert values['dirty-trial'][:2*n]!=values['accepted-origin'][:2*n]
    assert values['dirty-root-entering-retry'][physical:]!=values['accepted-origin'][physical:]
    assert claimed['original_B1_heat_defect_established'] is False
    assert claimed['whole_SWAP_energy_qualified'] is False
    assert claimed['production_repair_selected'] is False
    assert claimed['historical_scientific_equivalence']=='NOT_QUALIFIED'
    assert claimed['accepted_model_intervals']==claimed['accepted_model_days']==0
    assert claimed['excluded_pair_actual_selections']==0
    a=values['original-unrevalidated-retry'];b=values['clean-direct-result']
    fields=[('h','cm',n),('theta','cm3/cm3',n),('gwl','cm',1),('pond','cm',1),
            ('qrot','cm/day',n),('qpotrot','cm/day',n),('qredrwu','cm/day',n),
            ('hroot','cm',n),('mroot','cm2/day',n),('mflux','cm2/day',n),
            ('alpwet','1',n),('alpdry','1',n),('alpsol','1',n),('alpfrs','1',n),
            ('alptot','1',n),('UpwPot','cm/day',n),
            ('qrosum','cm/day',1),('qredwetsum','cm/day',1),('qreddrysum','cm/day',1),
            ('qredsolsum','cm/day',1),('qredfrssum','cm/day',1),
            ('alpwetnoddrz','1',1),('alpdrynodrtz','1',1),('PP','cm',1),('PL','cm',1),
            ('c_top_active','kg/m3',3)]
    at=0;changes={}
    for name,unit,length in fields:
        x,y=a[at:at+length],b[at:at+length]
        changes[name]=dict(unit=unit,maximum_absolute_difference=max(abs(v-w)for v,w in zip(x,y)),
                           unequal_words=sum(v!=w for v,w in zip(x,y)))
        at+=length
    assert at==490
    return changes


def main(directory,cache,output):
    assert not subprocess.check_output(['git','status','--porcelain'],cwd=ROOT)
    actual=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip()
    build=json.loads((directory/'BUILD.json').read_bytes())
    result=json.loads((directory/'RESULT.json').read_bytes())
    custody=json.loads((cache/'CACHE_CUSTODY.json').read_bytes())
    assert H((cache/'CACHE_CUSTODY.json').read_bytes())==build['cache_custody_sha256']
    for name,row in custody['files'].items():
        b=(cache/name).read_bytes();assert len(b)==row['bytes']and H(b)==row['sha256']
    assert build['inherited_original_O2_objects']==62
    assert [r['label']for r in build['executions']]==['compile-observer-caller','link','component']
    assert all(r['exit_code']==0 for r in build['executions'])
    assert H((directory/'original-retry55.exe').read_bytes())==result['executable_sha256']
    images={n:(directory/'case'/(n+'.bin')).read_bytes()for n in result['snapshots']}
    for n,b in images.items():assert result['snapshots'][n]==dict(bytes=len(b),sha256=H(b))
    names=('accepted-origin','dirty-trial','original-refusal','caller-restored','clean-direct-result','revalidated-retry')
    reference={n:(cache/'reference54'/(n+'.bin')).read_bytes()for n in names}
    changes=assess(images,reference,result)
    controls=[]
    bad=dict(reference);bad['clean-direct-result']=images['original-unrevalidated-retry']
    try:assess(images,bad,result)
    except AssertionError:controls.append('Changed accepted original reference rejected')
    else:raise AssertionError('Changed original reference accepted')
    for flag in ('original_B1_heat_defect_established','whole_SWAP_energy_qualified','production_repair_selected'):
        bad=dict(result,**{flag:True})
        try:assess(images,reference,bad)
        except AssertionError:controls.append('Unsupported '+flag+' rejected')
        else:raise AssertionError('Unjustified numerical/qualification promotion')
    markers={}
    for name in ('actual-refusal.txt','original-unrevalidated-retry.txt','actual-retry.txt'):
        row=(directory/'case'/name).read_text().split();markers[name]=row
        if name=='actual-refusal.txt':assert row[0]=='T'and int(row[1])==2 and int(row[3])==1
        else:assert row[0]=='F'and 1<=int(row[1])<=30 and float(row[2])==.01/3 and int(row[3])==30
    unequal=sum(v['unequal_words']for v in changes.values())
    assert unequal>0
    report=dict(status='INDEPENDENT_ORIGINAL_UNREVALIDATED_RETRY_ACCEPTED_NATIVE_IMAGE_DIFFERENCE_OBSERVED',
        actual_reader_source=actual,actual_reader_sha256=H(Path(__file__).read_bytes()),
        original_actual_build_source=build['actual_source'],original_BUILD_sha256=H((directory/'BUILD.json').read_bytes()),
        full_observed_original54_prefix_exact=True,fresh_clean_direct_and_original54_revalidated_reference_exact=True,
        original_unrevalidated_and_clean_direct_not_bitwise_equal=True,
        unequal_observed_native_words=unequal,observed_words=490,observed_bytes=3928,
        accepted_solver_image_differences=changes,actual_markers=markers,
        original_inputs_and_all_accepted_object_identities_matched_by_actual_build=True,
        false_claim_controls=controls,
        interpretation='Original caller retry path changes observed accepted solver words in this manufactured context. Size is reported per physical unit. This alone establishes neither a residual/heat-balance failure nor an authentic field/period defect.',
        independent_local_equations_for_this_implicit_micro_context_checked=False,
        independent_energy_ports_for_this_context_checked=False,
        original_B1_heat_defect_established=False,production_repair_selected=False,
        native_four_contexts_qualified=False,whole_SWAP_energy_qualified=False,
        historical_scientific_equivalence='NOT_QUALIFIED',
        compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
    output.write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print(json.dumps({k:v for k,v in report.items()if k not in ('accepted_solver_image_differences','actual_markers')}))
    print(json.dumps({k:v for k,v in changes.items()if v['unequal_words']},indent=2))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--directory',type=Path,required=True)
    p.add_argument('--cache',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();main(a.directory,a.cache,a.output)
