"""Exact original AQ decks plus literal two-layer RIA cards; no new parameters."""
from pathlib import Path
import argparse,hashlib,io,json,re,subprocess,zipfile
from frost_boundary_git_archive import GitArchiveSource
R=Path(__file__).resolve().parents[2]
STEM='RIA_AQUIFER28_ACCEPTED_ORIGINAL_INPUT_MATERIAL_RAW_V1'
EXPECTED='27df90c37437017cbc5dc2fc71960eedd9c206f8698d6c69868a767bccb0c132'
SHA=lambda b:hashlib.sha256(b).hexdigest()


def materialize(output):
    git=lambda *a:subprocess.check_output(['git',*a],cwd=R)
    head=git('rev-parse','HEAD').decode().strip()
    assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
    proof=GitArchiveSource(R,head);raw=(proof/(STEM+'.zip')).read_bytes();assert SHA(raw)==EXPECTED
    output=Path(output);output.mkdir();records=[]
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None and len(z.namelist())==22
        manifest=json.loads(z.read('MANIFEST.json'));ria=z.read('original-ria/swap.swp')
        lines=manifest['original_RIA_assignment_lines']
        assert len(lines)==15 and len({v['key'] for v in lines})==15
        cards=[]
        for item in lines:
            card=bytes.fromhex(item['whole_literal_line_hex']);offset=item['original_offset']
            assert ria[offset:offset+len(card)]==card and SHA(card)==item['whole_literal_line_sha256']
            cards.append((item['key'],card))
        # Compose original daily reporting; keep the existing state guard strict.
        for key in ['SWRES','PERIOD','CASE']:
            matches=list(re.finditer(rb'(?mi)^[ \t]*'+key.encode()+rb'[ \t]*=[^\r\n]*(?:\r\n|\n|$)',ria))
            assert len(matches)==1
            cards.append((key,matches[0][0]))
        for case in ['soil-transfer','box-release']:
            prefix='original-aquifer/'+case+'/'
            target=output/case;target.mkdir();files={};edits=[]
            for name in z.namelist():
                if not name.startswith(prefix):continue
                filename=name[len(prefix):];assert '/' not in filename
                original=z.read(name);origin=manifest['origins'][name];assert SHA(original)==origin['original_member_sha256']
                changed=original
                if filename=='swap.swp':
                    for key,card in cards:
                        matches=list(re.finditer(rb'(?mi)^[ \t]*'+re.escape(key.encode())+rb'[ \t]*=[^\r\n]*(?:\r\n|\n|$)',changed))
                        assert len(matches)<=1
                        if matches:
                            m=matches[0];offset=m.start();before=m[0];after=card
                            changed=changed[:offset]+after+changed[m.end():]
                        else:
                            offset=len(changed);before=b'';after=b'\n'+card;changed+=after
                        edits.append(dict(key=key,offset=offset,before_hex=before.hex(),after_hex=after.hex(),original_RIA_card_sha256=SHA(card),role='REPORTING_COUNTER_POLICY' if key in ['SWRES','PERIOD','CASE'] else 'ORIGINAL_CONSTITUTIVE_INPUT'))
                    inverse=changed
                    for edit in reversed(edits):
                        offset=edit['offset'];before=bytes.fromhex(edit['before_hex']);after=bytes.fromhex(edit['after_hex'])
                        assert inverse[offset:offset+len(after)]==after
                        inverse=inverse[:offset]+before+inverse[offset+len(after):]
                    assert inverse==original
                (target/filename).write_bytes(changed)
                files[filename]=dict(original_member=name,original_member_identity=origin,original_sha256=SHA(original),actual_sha256=SHA(changed))
            assert len(files)==10
            records.append(dict(case=case,literal_original_RIA_card_and_reporting_edits=edits,files=files,all_other_original_input_bytes_exact=True,original_geometry_aquifer_drainage_crop_weather_dates_and_numerical_values_unchanged=True,active_exchange='NOT_MEASURED'))
    q=dict(status='TWO_EXACT_ORIGINAL_AQUIFER_RIA_COMPOSITIONS_MATERIALIZED_NOT_EXECUTED',actual_source=head,material_sha256=EXPECTED,actual_controller_sha256=SHA(Path(__file__).read_bytes()),records=records,scientific_role='CONTROLLED_ORIGINAL_PARAMETER_COMPOSITION_NOT_NEW_FIELD_DATA',compiler_executions=0,model_executions=0,canonical_admission=False)
    (output/'SOURCE.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8')
    assert git('rev-parse','HEAD').decode().strip()==head
    return q


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    print(materialize(a.output)['status'])
