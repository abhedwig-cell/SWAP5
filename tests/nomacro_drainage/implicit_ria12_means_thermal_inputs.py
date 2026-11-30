"""Original thermal and Snow inputs with exactly one original mean-selector byte."""
from contextlib import ExitStack
from pathlib import Path
import hashlib,json,re,subprocess
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
R=Path(__file__).resolve().parents[2]
BASE='574d6fa2952fde87cec6157cd7bf401f3a1e1ab8'
RAW='65ce8a454e5355c4ebeadc0f9f6376fa901092876b79dfc11f1d9e0c5aaf550b'
CASES=('water-snow0','water-snow1','cde-snow0','cde-snow1')
SHA=lambda raw:hashlib.sha256(raw).hexdigest()

def materialize(output,repository=None):
    repository=Path(repository or R).resolve()
    output.mkdir();records=[]
    with ExitStack() as stack:
        archive=Archive(GitArchiveSource(repository,BASE),'IMPLICIT_RIA12_STATE20_WINDOWS_RAW_V1',stack)
        assert archive.record['sha256']==RAW
        for original_case in CASES:
            prefix='observations/implicit-ria12-state20-inputs-v1/'+original_case+'/'
            for mean in range(2,7):
                case=original_case+'-mean'+str(mean);target=output/case;target.mkdir();files={}
                for name in sorted(n for n in archive.names if n.startswith(prefix)):
                    short=name[len(prefix):];assert short and '/' not in short;before=archive.get(name);after=before
                    if short=='swap.swp':
                        assert re.search(rb'(?mi)^\s*SWKIMPL\s*=\s*1\b',before)
                        matches=list(re.finditer(rb'(?mi)^\s*SWKMEAN\s*=\s*1\b',before));assert len(matches)==1
                        pos=matches[0].end()-1;after=before[:pos]+str(mean).encode()+before[pos+1:]
                        assert len(before)==len(after) and sum(a!=b for a,b in zip(before,after))==1
                    (target/short).write_bytes(after)
                    files[short]=dict(original_member=name,original_sha256=SHA(before),actual_sha256=SHA(after),changed=before!=after)
                assert files and sum(v['changed'] for v in files.values())==1
                records.append(dict(case=case,original_case=original_case,mean=mean,files=files))
    q=dict(status='TWENTY_ORIGINAL_THERMAL_SNOW_MEAN_INPUTS_ONE_SELECTOR_BYTE_ONLY',actual_observer=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repository,text=True).strip(),accepted_input_source=BASE,accepted_input_archive='IMPLICIT_RIA12_STATE20_WINDOWS_RAW_V1',accepted_input_archive_sha256=RAW,original_period='2002-01-01 through2002-02-04 inclusive',records=records,dates_or_other_input_bytes_changed=False,runtime_qualification=False)
    (output/'SOURCE.json').write_bytes((json.dumps(q,indent=2)+'\n').encode());return q

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--repository',type=Path);a=p.parse_args();q=materialize(a.output,a.repository);print(q['status'],flush=True)
