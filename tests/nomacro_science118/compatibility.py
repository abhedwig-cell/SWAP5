"""Exact CRC-only inverse and actual original/fixed bytes; no model replay."""
import argparse,json,re
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H,RetainedArchive
from tests.nomacro_science118.cold_fixtures import crc
OLD='8ff358bf286f638b56541dbfa4efdfac81dc28fa'
PIN=dict(data='74520c4ce12f97d7a8064bf91653223df88adeaf',path='integration/nomacro-science118/RAW/SCIENCE118_ORIGINAL_PRE_FIX_INTEGRITY_FAILURE_AND_CAUSAL_DIAGNOSTIC_RAW_V1.zip',bytes=284998,sha256='9d42a4f3fdeab106e0b9be7eade354c7129e5cedec77f5853271f2d2b4697bf4')

def inspect(raw,output):
    assert not git('status','--porcelain');actor=git('rev-parse','HEAD').decode().strip();name='src/process/mod_finite_tissue_state118.f90'
    before=git('cat-file','blob',OLD+':'+name).decode();now=git('cat-file','blob',actor+':'+name).decode()
    table_start=now.index(' ! Immutable byte remainders for the exact declared polynomial;');table_end=now.index(' type,public::tissue_material118_t')
    table=now[table_start:table_end];assert [int(x,16) for x in re.findall(r"z'([0-9A-F]{16})'",table)]==[crc(bytes([i])) for i in range(256)]
    def function(text):
        a=text.index(' pure function integrity(bytes)result(crc)');b=text.index(' end function',a)+len(' end function');return a,b,text[a:b]
    inverse=now[:table_start]+now[table_end:];a,b,body=function(inverse);inverse=inverse[:a]+function(before)[2]+inverse[b:];assert inverse==before
    archive=RetainedArchive(PIN);exact_O0=[];original_O2_fields=[];unchanged_O2=[]
    for logical in sorted(archive.manifest['files']):
        if not logical.startswith(('raw/O0/','raw/O2/')):continue
        old=archive.read(logical);current=(raw/logical.removeprefix('raw/')).read_bytes()
        if logical.startswith('raw/O0/'):
            assert current==old;exact_O0.append(logical)
        elif logical.endswith('.bin') and len(old)==136:
            assert current[:128]==old[:128] and old[128:]==bytes(8)
            assert int.from_bytes(current[128:],'little')==crc(current[:128]);original_O2_fields.append(logical)
        else:assert current==old;unchanged_O2.append(logical)
    assert exact_O0 and original_O2_fields and unchanged_O2
    q=dict(status='EXACT118_CRC_ONLY_SOURCE_INVERSE_ORIGINAL_O0_ALL_BYTES_AND_ORIGINAL_O2_PHYSICAL_FIELDS_PRESERVED',
           actual_reader_source=actor,original_source=OLD,original_failure_custody=PIN,
           all256_table_entries_independently_match_original_polynomial=True,only_new_CRC_function_and_immutable_table_changed=True,
           original_O0_files_exact=len(exact_O0),original_O2_physical_state_bodies_exact=len(original_O2_fields),original_O2_other_files_exact=len(unchanged_O2),
           original_O2_corrupt_integrity_role_preserved_unqualified=True,original_default_B1_or_admitted117_changed=False,
           compiler_flags_or_physical_equations_or_energy_limits_changed=False,original_failure_source_admitted=False,
           model_executions=0,compiler_executions=0,whole_SWAP_energy_qualified=False)
    output.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q));return q

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--raw',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();inspect(a.raw,a.output)
