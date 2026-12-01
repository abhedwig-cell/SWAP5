"""Independent inverse of every declared authentic original input-card edit."""
import hashlib,io,json,re,zipfile
SHA=lambda raw:hashlib.sha256(raw).hexdigest()
MATERIAL='RIA_AQUIFER28_ACCEPTED_ORIGINAL_INPUT_MATERIAL_RAW_V1'
EXPECTED='27df90c37437017cbc5dc2fc71960eedd9c206f8698d6c69868a767bccb0c132'

def material(proof):
 raw=(proof/(MATERIAL+'.zip')).read_bytes();assert SHA(raw)==EXPECTED
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  assert z.testzip() is None and len(z.namelist())==22 and len(set(z.namelist()))==22
  values={name:z.read(name) for name in z.namelist()}
 return values

def inputs(store,prefix,original):
 source_raw=store.get(prefix+'/SOURCE.json');source=json.loads(source_raw)
 assert source['status']=='TWO_EXACT_ORIGINAL_AQUIFER_RIA_COMPOSITIONS_MATERIALIZED_NOT_EXECUTED'
 assert source['material_sha256']==EXPECTED and source['compiler_executions']==source['model_executions']==0
 assert source['scientific_role']=='CONTROLLED_ORIGINAL_PARAMETER_COMPOSITION_NOT_NEW_FIELD_DATA'
 assert [v['case'] for v in source['records']]==['soil-transfer','box-release']
 manifest=json.loads(original['MANIFEST.json']);ria=original['original-ria/swap.swp'];cards={}
 for item in manifest['original_RIA_assignment_lines']:
  raw=bytes.fromhex(item['whole_literal_line_hex']);offset=item['original_offset']
  assert ria[offset:offset+len(raw)]==raw and SHA(raw)==item['whole_literal_line_sha256'];cards[item['key']]=raw
 assert len(cards)==15
 for key in ['SWRES','PERIOD','CASE']:
  matches=list(re.finditer(rb'(?mi)^[ \t]*'+key.encode()+rb'[ \t]*=[^\r\n]*(?:\r\n|\n|$)',ria));assert len(matches)==1;cards[key]=matches[0][0]
 records={}
 for item in source['records']:
  case=item['case'];assert len(item['files'])==10;inventory={}
  edits=item['literal_original_RIA_card_and_reporting_edits'];assert len(edits)==18 and {v['key'] for v in edits}==set(cards)
  for name,record in item['files'].items():
   assert '/' not in name and record['original_member']=='original-aquifer/'+case+'/'+name
   before=original[record['original_member']];after=store.get(prefix+'/'+case+'/'+name);origin=manifest['origins'][record['original_member']]
   assert origin==record['original_member_identity'] and origin['actual_accepted_Git_source']=='306589fea3353cde0fe61d04d018d3bf93cef759'
   assert origin['original_archive_sha256']=='b5b26790ea2c20545bf4c772da45d43eaa1f9c84c833b2102f72a69e4fae6bb6'
   assert SHA(before)==record['original_sha256']==origin['original_member_sha256'] and SHA(after)==record['actual_sha256']
   if name=='swap.swp':
    inverted=after
    for edit in reversed(edits):
     key=edit['key'];card=cards[key];offset=edit['offset'];old=bytes.fromhex(edit['before_hex']);new=bytes.fromhex(edit['after_hex'])
     assert SHA(card)==edit['original_RIA_card_sha256'] and new in [card,b'\n'+card]
     assert edit['role']==('REPORTING_COUNTER_POLICY' if key in ['SWRES','PERIOD','CASE'] else 'ORIGINAL_CONSTITUTIVE_INPUT')
     assert inverted[offset:offset+len(new)]==new;inverted=inverted[:offset]+old+inverted[offset+len(new):]
    assert inverted==before
   else:assert after==before
   inventory[name]=SHA(after)
  actual={name[len(prefix+'/'+case+'/'):] for name in store.names if name.startswith(prefix+'/'+case+'/')};assert actual==set(inventory)
  records[case]=dict(actual_original_input_inventory=inventory,all18_literal_original_RIA_and_reporting_cards_and_whole_original_inverse_exact=True,all_other_original_geometry_soil_crop_aquifer_weather_dates_and_drainage_bytes_literal=True)
 return dict(status='TWO_AUTHENTIC_ORIGINAL_INPUT_DECKS18_CARD_INVERSES_AND_ALL_OTHER_BYTES_EXACT',material_sha256=EXPECTED,actual_SOURCE_sha256=SHA(source_raw),contexts=records,new_coefficients_or_forcing_invented=False)
