"""Declared original-reader flag/mean/implicit inputs; preserve every other byte."""
from contextlib import ExitStack
from pathlib import Path
import hashlib,json,re,subprocess
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource

R=Path(__file__).resolve().parents[2]
BASE='574d6fa2952fde87cec6157cd7bf401f3a1e1ab8'
NOHEAT_SHA='4a1ffad231cf2421ba13d57bbc3b99110f84af31cb166414d8636e537726db57'
THERMAL_SHA='65ce8a454e5355c4ebeadc0f9f6376fa901092876b79dfc11f1d9e0c5aaf550b'
NOHEAT=(('water-d0-b5',2),('cde-d1-b5',6),('water-d1-b6',2),('cde-d0-b6',6),('water-d0-b8',6),('cde-wet8-d1',2))
THERMAL=('water-snow0','water-snow1','cde-snow0','cde-snow1')
SHA=lambda b:hashlib.sha256(b).hexdigest()


def transform(raw,values):
    result=raw;edits=[]
    for key,value in values:
        rows=list(re.finditer(rb'(?mi)^[ \t]*'+key.encode()+rb'[ \t]*=[ \t]*([^\s!]+)',result))
        if len(rows)!=1:raise ValueError('Missing/ambiguous original selector '+key)
        m=rows[0];before=m[1];after=value.encode()
        if key in ('HeatOn','VaporCond'):
            assert before.upper() in (b'.FALSE.',b'FALSE',b'.F.',b'F')
            if after==b'.FALSE.':continue
        else:assert re.fullmatch(rb'[01]',before) if key=='SWKIMPL' else before==b'1'
        if before==after:continue
        result=result[:m.start(1)]+after+result[m.end(1):]
        edits.append(dict(key=key,offset=m.start(1),before_hex=before.hex(),after_hex=after.hex()))
    inverse=result
    for edit in reversed(edits):
        pos=edit['offset'];old=bytes.fromhex(edit['before_hex']);new=bytes.fromhex(edit['after_hex'])
        assert inverse[pos:pos+len(new)]==new
        inverse=inverse[:pos]+old+inverse[pos+len(new):]
    assert inverse==raw
    return result,edits


def materialize(output):
    output=Path(output);output.mkdir();records=[]
    with ExitStack() as stack:
        source=GitArchiveSource(R,BASE)
        noheat=Archive(source,'RIA12_CORRECTED_KSAT_INPUTS_V1',stack);assert noheat.record['sha256']==NOHEAT_SHA
        thermal=Archive(source,'IMPLICIT_RIA12_STATE20_WINDOWS_RAW_V1',stack);assert thermal.record['sha256']==THERMAL_SHA
        plan=[]
        for case,mean in NOHEAT:
            for implicit in [0,1]:plan.append(('noheat',case,mean,implicit,False,True,noheat,case+'/'))
        for case in THERMAL:
            for mean in [2,6]:
                for implicit in [0,1]:
                    for heat,vapor in [(True,False),(False,True),(True,True)]:
                        plan.append(('thermal',case,mean,implicit,heat,vapor,thermal,'observations/implicit-ria12-state20-inputs-v1/'+case+'/'))
        assert len(plan)==60
        for family,original_case,mean,implicit,heat,vapor,archive,prefix in plan:
            case=f'{family}-{original_case}-mean{mean}-i{implicit}-h{int(heat)}-v{int(vapor)}'
            target=output/case;target.mkdir();files={};changes=[]
            for member in sorted(n for n in archive.names if n.startswith(prefix)):
                short=member[len(prefix):];assert short and '/' not in short
                before=archive.get(member);after=before
                if short=='swap.swp':
                    after,changes=transform(before,[('SWKIMPL',str(implicit)),('SWKMEAN',str(mean)),('HeatOn','.TRUE.' if heat else '.FALSE.'),('VaporCond','.TRUE.' if vapor else '.FALSE.')])
                (target/short).write_bytes(after)
                files[short]=dict(original_member=member,original_sha256=SHA(before),actual_sha256=SHA(after),changed=before!=after)
            assert files and sum(v['changed'] for v in files.values())==1
            records.append(dict(case=case,family=family,original_case=original_case,mean=mean,implicit=implicit,HeatOn=heat,VaporCond=vapor,declared_time_policy='original-adaptive-event-closure-v1' if implicit and original_case=='cde-snow1' else 'original-adaptive-day-seed-v1',accepted_original_archive_sha256=archive.record['sha256'],literal_selector_edits=changes,files=files))
    q=dict(status='SIXTY_DECLARED_ORIGINAL_ACTIVE_RIA_INPUTS_LITERAL_SELECTOR_INVERSES_COMPLETE_RUNTIME_PENDING',actual_observer=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),accepted_input_source=BASE,accepted_original_NoHeat_archive_sha256=NOHEAT_SHA,accepted_original_thermal_archive_sha256=THERMAL_SHA,original_period='2002-01-01 through2002-02-04 inclusive',records=records,dates_or_other_input_bytes_changed=False,original_default_failures_preserved=True,automatic_fallback=False,runtime_qualification=False)
    (output/'SOURCE.json').write_bytes((json.dumps(q,indent=2)+'\n').encode());return q


if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();print(materialize(a.output)['status'],flush=True)
