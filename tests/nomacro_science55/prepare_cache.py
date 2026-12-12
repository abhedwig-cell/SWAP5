"""Materialize only accepted original bytes in a separately registered cache."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import subprocess
import zipfile

ROOT=Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()
PINS=[
 ('651e3472b06800bda5e5ff7f6e8d9193466dcabe',
  'integration/nomacro-science54/RAW/SCIENCE54_LOCAL_STATE_AND_ENERGY_AUDIT_RAW_V1.zip',
  '48b5b660c7bb79a5a92015175dabe96dac51fd77be56ed20d1fa7b936da6a446',
  'refs/heads/codex/nomacro-science54-state-audit-data'),
 ('0e4349eb53d281b643ee886feb001b955d70140a',
  'integration/nomacro-science54/RAW/SCIENCE54_NATIVE_MICRO_OXYGEN_PROTOCOL_RAW_V1.zip',
  'd42227789d8daee93e3fc25de0d0dccbb97e75f23138b26a3bec37bc62ed869a',
  'refs/heads/codex/nomacro-science54-native-protocol-data')]


def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT)


def main(output):
    assert not git('status','--porcelain')
    assert output.is_dir() and not list(output.iterdir())
    selected=[
      {'headcalc.o':'science54-micro-oxygen-refusal-O0-v1/headcalc.o',
       'headcalc.f90':'science54-micro-oxygen-refusal-O0-v1/headcalc.f90',
       'BUILD-original-head.json':'science54-micro-oxygen-refusal-O0-v1/BUILD.json'},
      {'reference54/BUILD.json':'science54-micro-oxygen-retry-O0-v2/BUILD.json',
       'reference54/newton_wrapper.f90':'science54-micro-oxygen-retry-O0-v2/newton_wrapper.f90',
       **{'reference54/'+name:'science54-micro-oxygen-retry-O0-v2/case/'+name for name in (
           'accepted-origin.bin','dirty-trial.bin','original-refusal.bin',
           'caller-restored.bin','root-revalidated.bin','revalidated-retry.bin',
           'clean-direct-origin.bin','clean-direct-result.bin',
           'actual-refusal.txt','actual-retry.txt')}}]
    entries={}
    archives=[]
    for (ref,path,pin,branch),selection in zip(PINS,selected):
        git('merge-base','--is-ancestor',ref,branch)
        raw=git('show',ref+':'+path)
        assert H(raw)==pin
        blob=git('rev-parse',ref+':'+path).decode().strip()
        archives.append(dict(commit=ref,retained_ref=branch,path=path,blob=blob,sha256=pin))
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            manifest=json.loads(z.read('MANIFEST.json'))['files']
            for name,logical in selection.items():
                row=manifest[logical];body=z.read(row['member'])
                assert len(body)==row['bytes'] and H(body)==row['sha256']
                target=output/name
                target.parent.mkdir(parents=True,exist_ok=True)
                target.write_bytes(body)
                assert target.read_bytes()==body
                entries[name]=dict(bytes=len(body),sha256=H(body),original_data_commit=ref,
                    retained_ref=branch,archive_path=path,archive_blob=blob,archive_sha256=pin,
                    original_logical_member=logical,archive_member=row['member'],
                    decoding_recipe='Read exact Git ZIP blob, verify archive SHA256, decode this ZIP member, verify member bytes/SHA256; no numerical transformation.')
    record=dict(schema='SCIENCE55_REGISTERED_GIT_MATERIALIZATION_CACHE_V1',
        actual_method_source=git('rev-parse','HEAD').decode().strip(),
        actual_method_sha256=H(Path(__file__).read_bytes()),
        role='Reproducible cache only; all original scientific source, raw, negative and failed roles stay at accepted original commits.',
        archives=archives,files=entries,bulk_archive_materialized=False,
        compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
    (output/'CACHE_CUSTODY.json').write_bytes((json.dumps(record,indent=2)+'\n').encode())
    print('EXACT_ACCEPTED_GIT_CACHE_PREPARED',len(entries),'files',sum(p['bytes']for p in entries.values()),'bytes')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();main(a.output)
