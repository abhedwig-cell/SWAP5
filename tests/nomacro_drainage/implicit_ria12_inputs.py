"""Exact accepted RIA12 thermal/Snow inputs; only SWKIMPL0 to1 changes."""
import argparse,hashlib,json,re,subprocess
from contextlib import ExitStack
from pathlib import Path
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource

R=Path(__file__).resolve().parents[2]
PARENT='ca03da410b291a4b278d545cf84b73873b9dbcd3'
RAW='92072540423ee7142ba1f360761987771b8f34d869c252875bca533c324a1004'
SHA=lambda b:hashlib.sha256(b).hexdigest()


def materialize(output):
    output.mkdir();records=[]
    with ExitStack() as stack:
        store=Archive(GitArchiveSource(R,PARENT),'RIA12_THERMAL_WINDOWS_RAW_V1',stack)
        assert store.record['sha256']==RAW
        base='evidence/ria12-thermal-snow-inputs-v1/'
        for case in ['water-snow0','water-snow1','cde-snow0','cde-snow1']:
            target=output/case;target.mkdir();entries={}
            names=sorted(n for n in store.names if n.startswith(base+case+'/'))
            assert names and all('/' not in n[len(base+case+'/'):] for n in names)
            for name in names:
                short=name[len(base+case+'/'):];raw=store.get(name);new=raw
                if short=='swap.swp':
                    matches=list(re.finditer(rb'(?m)^\s*SWKIMPL\s*=\s*0\b',raw));assert len(matches)==1
                    pos=matches[0].end()-1;new=raw[:pos]+b'1'+raw[pos+1:]
                    assert len(raw)==len(new) and sum(a!=b for a,b in zip(raw,new))==1
                (target/short).write_bytes(new)
                entries[short]=dict(original_member=name,original_sha256=SHA(raw),proposed_sha256=SHA(new),changed=raw!=new)
            assert entries['swap.swp']['changed'] and sum(v['changed'] for v in entries.values())==1
            records.append(dict(case=case,files=entries,only_selector_change='SWKIMPL0 to1',actual_byte_changes=1))
    q=dict(status='EXACT_ACCEPTED_RIA12_INPUTS_DECLARED_IMPLICIT_SELECTOR_ONLY',actual_observer=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),accepted_archive_commit=PARENT,accepted_raw_archive_sha256=RAW,records=records)
    (output/'SOURCE.json').write_text(json.dumps(q,indent=2)+'\n');return q


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True)
    print(materialize(p.parse_args().output)['status'])
