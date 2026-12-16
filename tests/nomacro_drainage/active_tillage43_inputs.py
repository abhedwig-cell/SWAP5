"""Materialize exact retained synthetic inputs; add declared process/phase vectors."""
from pathlib import Path
from contextlib import ExitStack
import argparse,copy,hashlib,json,re
from frost_boundary_git_archive import GitArchiveSource
from optional_selector33_archives import Archive
R=Path(__file__).resolve().parents[2]
PROOF='846a5473e896181e38ec8da245894c6fc236771d'
SHA=lambda b:hashlib.sha256(b).hexdigest()

def materialize(root):
    root=Path(root);assert root.is_dir() and not list(root.iterdir());records=[]
    proof=GitArchiveSource(R,PROOF)
    with ExitStack() as stack:
        for stem,digest,prefix in [
            ('TILLAGE43_WINDOWS_SYNTHETIC_EVENT_COMPONENTS_AND_SETUP_FAILURES_RAW_V1','8b53fa43d641b20ff356d615907f545f581bee4e845dfc58650d55d3d16383c3','actual-inputs-and-builds/tillage43-synthetic-inputs-v4/'),
            ('TILLAGE43_REMAINING_MODEL_REDISTRIBUTION_COMPONENTS_RAW_V1','dbcd97a0cfc498936d6001f3742dfc8ea44bb64d79f22f144093e2c808d362a6','actual-inputs-and-native/tillage43-synthetic-inputs-v5/')]:
            archive=Archive(proof,stem,stack);assert archive.record['sha256']==digest
            manifest=json.loads(archive.get(prefix+'SYNTHETIC_SOURCE.json'))
            for record in manifest['contexts']:
                name=record['case'];target=root/name;target.mkdir()
                for rel,d in record['inventory'].items():
                    b=archive.get(prefix+name+'/'+rel);assert SHA(b)==d;p=target/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
                records.append(dict(record,accepted_input_archive=stem,accepted_archive_sha256=digest,accepted_git_source=PROOF,additional_host_selection_changes=[]))
    for source,name,kind in [
        ('mild-single','mild-future-event','future-event'),
        ('model2-redist2-repeat','model2-redist2-uniform-repeat','uniform-rain'),
        ('model3-redist1-repeat','model3-redist1-uniform-repeat','uniform-rain')]:
        previous=next(v for v in records if v['case']==source);record=copy.deepcopy(previous);record.update(case=name,parent_synthetic_case=source)
        target=root/name;target.mkdir()
        for rel,d in previous['inventory'].items():
            b=(root/source/rel).read_bytes();assert SHA(b)==d;p=target/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
        path=target/'swap.swp';raw=path.read_bytes()
        if kind=='future-event':
            new,n=re.subn(br'(?m)^([ \t]*)1980-01-01([ \t]+15\.0[ \t]+0\.500[ \t]+1[ \t]*\r?$)',br'\g<1>1980-01-06\2',raw);assert n==1
            record['synthetic_events'][0][0]='1980-01-06';change='Move only the synthetic first tillage event to day6; original initialization/crop/forcing unchanged'
        else:
            new,n=re.subn(br'(?m)^([ \t]*SWRAIN[ \t]*=[ \t]*)2(?=[ \t!\r\n])',br'\g<1>0',raw);assert n==1
            change='Select original uniform SWRAIN0 instead of SWRAIN2; all original meteorological values remain literal'
        path.write_bytes(new);record['additional_host_selection_changes']=[change]
        record['inventory']={p.relative_to(target).as_posix():SHA(p.read_bytes()) for p in target.rglob('*') if p.is_file()};records.append(record)
    assert len(records)==11
    result=dict(status='EXPLICIT_SYNTHETIC_ACTIVE_TILLAGE_HOST_INPUTS_NOT_SCIENTIFIC_FIELD_DATA',accepted_parent_git=PROOF,authorization='User explicitly authorized synthetic test parameters',records=records,original_records_rewritten=False,model_executions=0,compiler_executions=0)
    (root/'SOURCE.json').write_text(json.dumps(result,indent=2)+'\n');return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();print(len(materialize(a.output)['records']))
