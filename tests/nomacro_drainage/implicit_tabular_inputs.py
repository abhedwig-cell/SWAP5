"""Exact historical accepted table decks with only the declared implicit selector."""
import argparse,hashlib,json,re,subprocess
from contextlib import ExitStack
from pathlib import Path
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource

R=Path(__file__).resolve().parents[2]
PARENT='443be49a250a0c80f7a2b38220267d2ac4429cf7'
RAW='3318af531df5564c6437e6bc3b1ed9dcff8c781a31d9d417e64d052baa41bab7'
SHA=lambda raw:hashlib.sha256(raw).hexdigest()


def materialize(output):
    output.mkdir()
    records=[]
    with ExitStack() as stack:
        store=Archive(GitArchiveSource(R,PARENT),'HISTORICAL_TSPACK_STATE18_WINDOWS_RAW_V1',stack)
        assert store.record['sha256']==RAW
        base='observations/historical-tspack18-actual-projects-v1/'
        source=json.loads(store.get(base+'SOURCE.json'))
        for case,files in sorted(source['actual_inputs'].items()):
            assert case in ('soil-tables','water-soil-tables') and len(files)==8
            target=output/case;target.mkdir();entries={}
            for name,entry in sorted(files.items()):
                raw=store.get(base+case+'/'+name);assert SHA(raw)==entry['sha256']
                new=raw
                if name=='swap.swp':
                    matches=list(re.finditer(rb'(?m)^  SWKIMPL = 0 ',raw));assert len(matches)==1
                    pos=matches[0].start()+len(b'  SWKIMPL = ')
                    new=raw[:pos]+b'1'+raw[pos+1:]
                    assert len(new)==len(raw) and sum(a!=b for a,b in zip(raw,new))==1
                (target/name).write_bytes(new)
                entries[name]=dict(original_sha256=SHA(raw),actual_proposed_sha256=SHA(new),changed=raw!=new)
            records.append(dict(case=case,declared_only_selector_change='SWKIMPL0 to1',actual_byte_changes=1,
                                other_input_bytes_exact=True,files=entries))
    result=dict(status='EXACT_HISTORICAL_TABLE_INPUTS_DECLARED_IMPLICIT_SELECTOR_ONLY',
                actual_observer=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),
                accepted_input_archive_commit=PARENT,source_raw_archive_sha256=RAW,
                parent_actual_scientific_input_producer='35df9496e03dd99f334d416b99e7cf976e64dafb',records=records)
    (output/'SOURCE.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True)
    q=materialize(p.parse_args().output);print(q['status'],flush=True)
