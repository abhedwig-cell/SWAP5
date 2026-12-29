"""Current immutable evidence composition, with no sealed-owner execution."""
import json,sys
from contextlib import ExitStack
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H,RetainedArchive
from tests.nomacro_science115.inspect_matrix import inspect_bytes
from tests.nomacro_science115.retained_current import read as strict

R=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'tests/nomacro_drainage'))
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource


def causal(pins):
    a=RetainedArchive(pins['original_causal_diagnostics_and_unqualified_candidates115'])
    assert len(a.manifest['files'])==159
    for name in a.manifest['files']:a.read(name)
    q=json.loads(a.read('matrix/raw/MATRIX_OBSERVATION115.json'))
    raw=a.read('matrix/raw/original-case/tridag-entries115.bin')
    text=a.read('matrix/raw/original-case/swap.swp').decode('cp1252')
    sdk=a.manifest['original_SDK_custody']
    with ExitStack() as stack:
        z=Archive(GitArchiveSource(R,sdk['git_source']),sdk['archive_name'],stack)
        assert z.record['sha256']==sdk['archive_sha256']
        prepared=json.loads(z.get('original-PREPARED.json'))
        sources={}
        for n in ['build/swap-selected/MOD_MvG_functions.f90','build/swap-selected/headcalc.f90','build/swap-selected/tridag.f90']:
            sources[n]=z.get('original-provider-build/'+n[6:])
            assert H(sources[n])==prepared['provider_files'][n]
    actor=git('rev-parse','HEAD').decode().strip()
    now=inspect_bytes(q,raw,text,sources,actor)
    before=json.loads(a.read('audit/INDEPENDENT_ORIGINAL_CAUSAL_CHAIN115_V1.json'))
    normalize=lambda r:{k:v for k,v in r.items() if k!='actual_reader_source'}
    assert normalize(now)==normalize(before)
    candidates={}
    for label in ['finite-only','residual-seed']:
        report=json.loads(a.read(label+'/raw/CANDIDATE115.json'))
        assert report['original_normal_completion_observed'] and not report['actual_SIGFPE_observed']
        assert report['commands'][-1]['returncode']==100 and not report['commands'][-1]['censored']
        ledger=a.read(label+'/raw/original-case/result.blc').decode('cp1252')
        balance=next(line for line in ledger.splitlines() if line.startswith('Balance Deviation'))
        assert balance.split()[-4:]==['0.00','0.00','-0.50','0.00']
        candidates[label]=dict(original_rounded_pond_deviation_cm='-0.50',science_qualified=False)
    return dict(status='ACTUAL_ORIGINAL115_CAUSAL_CHAIN_RECONSTRUCTED_FROM_RETAINED_GIT_BYTES',
      original_logical_members_read=159,actual_cause=now,unqualified_candidates=candidates,
      original_failure_and_unqualified_roles_preserved=True,model_executions=0,compiler_executions=0)


def selected(pins):
    return dict(original=causal(pins),current_strict=strict())
