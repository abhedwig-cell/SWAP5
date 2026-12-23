"""Materialize exact already accepted input members; never regenerate soil data."""
from pathlib import Path,PurePosixPath
import argparse,hashlib,io,json,subprocess,tarfile
R=Path(__file__).resolve().parents[2]
M='bd9b3b2e74e93fccb8bbcc8b06822efcd740f349'
ARCHIVE='integration/nomacro-coverage01/BLOCK_G_FIRST_PCHIP_ALL_RAW.tar.xz'
SHA='f135d1344975785dabf3c64875a5b501c9ef26001a3293fe8727f8ba5e67744a'


def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir();raw=subprocess.check_output(['git','show',M+':'+ARCHIVE],cwd=R)
    assert hashlib.sha256(raw).hexdigest()==SHA;cohort={}
    with tarfile.open(fileobj=io.BytesIO(raw)) as source:
        for case in ['soil-tables','water-soil-tables']:
            prefix='nomacro-hydraulic-b3421842a0a2b6142e42c5b551364de3dbb96ba9/input-'+case+'/';members={}
            for item in source.getmembers():
                if not item.isfile() or not item.name.startswith(prefix):continue
                name=item.name[len(prefix):];safe=PurePosixPath(name);assert not safe.is_absolute() and '..' not in safe.parts
                value=source.extractfile(item).read();path=a.output/case/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(value)
                members[name]=dict(member=item.name,bytes=len(value),sha256=hashlib.sha256(value).hexdigest())
            assert len(members)==8 and 'swap.swp' in members;cohort[case]=members
    (a.output/'SOURCE.json').write_text(json.dumps(dict(canonical=M,archive=ARCHIVE,archive_sha256=SHA,actual_inputs=cohort,physical_inputs_changed=False),indent=2)+'\n')
    # The existing independent API component consumes the same exact two tables.
    table=a.output/'component-inputs';table.mkdir();small={}
    for name in ['topsoil_sand_b2.csv','subsoil_sand_o2.csv']:
        value=(a.output/'soil-tables'/name).read_bytes();(table/name).write_bytes(value);small[name]=cohort['soil-tables'][name]
    (table/'SOURCE.json').write_text(json.dumps(dict(canonical=M,archive=ARCHIVE,archive_sha256=SHA,inputs=small,scientific_input_values_changed=False),indent=2)+'\n')
    print('EXACT_ACCEPTED_TABLE_PROJECT_INPUTS',sum(map(len,cohort.values())),flush=True)


if __name__=='__main__':main()
