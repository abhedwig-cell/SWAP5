"""Exact original inputs for five original numerical means across eight surfaces."""
from contextlib import ExitStack
from pathlib import Path
import hashlib,json,re,subprocess
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
R=Path(__file__).resolve().parents[2]
BASE='574d6fa2952fde87cec6157cd7bf401f3a1e1ab8'
RAW='4a1ffad231cf2421ba13d57bbc3b99110f84af31cb166414d8636e537726db57'
CASES=('water-d0-b5','cde-d1-b5','water-d1-b6','cde-d0-b6','water-d0-b8','cde-wet8-d1','water-wet-primary-top','cde-wet-primary-top')
SHA=lambda raw:hashlib.sha256(raw).hexdigest()


def materialize(output):
    output.mkdir();records=[]
    with ExitStack() as stack:
        archive=Archive(GitArchiveSource(R,BASE),'RIA12_CORRECTED_KSAT_INPUTS_V1',stack);assert archive.record['sha256']==RAW
        for original_case in CASES:
            for mean in range(2,7):
                case=original_case+'-mean'+str(mean);target=output/case;target.mkdir();files={}
                for name in sorted(n for n in archive.names if n.startswith(original_case+'/')):
                    short=name.split('/',1)[1];assert '/' not in short;raw=archive.get(name);actual=raw
                    if short=='swap.swp':
                        for key,before,after in [('SWKIMPL',b'0',b'1'),('SWKMEAN',b'1',str(mean).encode())]:
                            matches=list(re.finditer(rb'(?mi)^\s*'+key.encode()+rb'\s*=\s*'+before+rb'\b',actual));assert len(matches)==1;pos=matches[0].end()-1;actual=actual[:pos]+after+actual[pos+1:]
                        assert len(raw)==len(actual) and sum(a!=b for a,b in zip(raw,actual))==2
                    (target/short).write_bytes(actual);files[short]=dict(original_member=name,original_sha256=SHA(raw),actual_sha256=SHA(actual),changed=actual!=raw)
                assert sum(v['changed'] for v in files.values())==1
                records.append(dict(case=case,original_case=original_case,mean=mean,explicit_precision=original_case.endswith('wet-primary-top'),files=files))
        original=archive.get('DERIVATION.json');(output/'ORIGINAL_DERIVATION.json').write_bytes(original)
    result=dict(status='FORTY_ORIGINAL_MEAN2_TO6_INPUTS_TWO_SELECTOR_BYTES_ONLY',actual_observer=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),accepted_input_commit=BASE,accepted_input_archive_sha256=RAW,original_derivation_sha256=SHA(original),records=records,dates_or_other_input_bytes_changed=False,original_period='2002-01-01 through2002-02-04 inclusive',runtime_qualification=False)
    (output/'SOURCE.json').write_bytes((json.dumps(result,indent=2)+'\n').encode());return result
