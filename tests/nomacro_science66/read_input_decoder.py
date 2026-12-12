"""Read actual original decoder bytes and compare retained native material bits."""
import argparse,hashlib,io,json,math,struct,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def bits(v):return struct.pack('>d',v).hex().upper()
def read(folder,tokens):
 build=json.loads((folder/'BUILD.json').read_bytes());actor=build['actual_source']
 assert build['status']=='LITERAL_ORIGINAL_INPUT_DECODER_EXECUTED' and build['model_executions']==0 and build['parser_executions']==1
 assert build['measured_original_procedure_files']==39 and len(build['events'])==42
 assert all(e['returncode']==0 and e['seconds']<20 for e in build['events'])
 assert H(Path(build['compiler']).read_bytes())==build['compiler_sha256']
 assert H((folder/'decode66.exe').read_bytes())==build['executable_sha256']
 raw=git('show',build['original_archive']['source']+':'+build['original_archive']['path'])
 assert H(raw)==build['original_archive']['sha256'] and raw==git('show','HEAD:'+build['original_archive']['path'])
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  assert z.testzip() is None
  for member,sha in build['literal_source_members'].items():assert H(z.read(member))==sha and (folder/Path(member).name).read_bytes()==z.read(member)
 assert H(git('show',actor+':tests/nomacro_science66/input_driver66.f90'))==build['driver_sha256']
 assert git('show',actor+':tests/nomacro_science66/input_driver66.f90')==git('show','HEAD:tests/nomacro_science66/input_driver66.f90')
 token_bytes=git('show',actor+':integration/nomacro-science66/INPUTS/original_mvg_tokens.txt')
 assert b'\r' not in token_bytes and token_bytes==git('show','HEAD:integration/nomacro-science66/INPUTS/original_mvg_tokens.txt')
 token_variants={H(token_bytes):'Git LF',H(token_bytes.replace(b'\n',b'\r\n')):'Windows CRLF'}
 assert build['input_token_sha256'] in token_variants
 body=(folder/'decoded.txt').read_bytes();assert H(body)==build['decoded_sha256']
 rows=[]
 for i,line in enumerate(body.decode().splitlines()):
  index,token,hexadecimal,decimal=line.split();assert int(index)==i+1 and token==tokens[i]
  v=struct.unpack('>d',bytes.fromhex(hexadecimal))[0];assert math.isfinite(v) and bits(float(decimal))==hexadecimal
  rows.append(dict(token=token,actual_value=v,actual_binary64=hexadecimal,standard_parser_binary64=bits(float(token)),same_as_standard_parser=bits(float(token))==hexadecimal))
 assert len(rows)==len(tokens)==20
 build['validated_input_line_endings']=token_variants[build['input_token_sha256']]
 return build,rows
def main(o0,o2,output):
 actual=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
 seed=json.loads(git('show','HEAD:integration/nomacro-science66/INPUTS/original_warm_day1_seed.json'))
 tokens=[v for row in seed['table_tokens'] for v in row];b0,r0=read(o0,tokens);b2,r2=read(o2,tokens);assert r0==r2
 assert b0['actual_source']==b2['actual_source'] and b0['compiler_sha256']==b2['compiler_sha256']
 headers=seed['table_headers'];materials=[{k:r0[10*j+i] for i,k in enumerate(headers)} for j in range(2)]
 assert headers[1]=='OSAT'
 matches=0
 for receipt in seed['all_original_porosity_receipts']:
  assert len(receipt['theta_sat'])==34
  for i,phi in enumerate(receipt['theta_sat']):
   assert bits(phi)==materials[0 if i<14 else 1]['OSAT']['actual_binary64'];matches+=1
 assert matches==408
 assert any(not row['same_as_standard_parser'] for row in r0)
 report=dict(status='LITERAL_ORIGINAL_INPUT_DECODER_O0_O2_AND_408_RETAINED_POROSITY_VALUES_EXACT',actual_reader=actual,
  actual_producer=b0['actual_source'],compiler_sha256=b0['compiler_sha256'],original_archive=b0['original_archive'],literal_original_procedure_files=39,
  materials=materials,actual_input_line_endings={o:b['validated_input_line_endings'] for o,b in [('O0',b0),('O2',b2)]},actual_variants=['O0','O2'],actual_parser_processes=2,actual_input_tokens_per_variant=20,all_twenty_decoded_binary64_values_cross_option_exact=True,
  retained_original_porosity_values_compared=matches,retained_original_boundaries=12,retained_original_native_contexts=4,all_actual_original_porosity_bits_preserved=True,
  differs_from_standard_parser_tokens=sum(not row['same_as_standard_parser'] for row in r0),original_input_semantics_preserved_not_a_B1_defect=True,
  actual_costs={o:dict(compilation=sum(e['seconds'] for e in b['events'] if 'compile' in e['kind']),link=sum(e['seconds'] for e in b['events'] if e['kind']=='parser_link'),parser=sum(e['seconds'] for e in b['events'] if e['kind']=='input_decoder')) for o,b in [('O0',b0),('O2',b2)]},
  local_input_decoder_qualified=True,new_physical_coupling_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',
  compiler_executions_by_reader=0,model_executions=0,original_periods_reexecuted=0,old_closed_owner_executed=False,excluded_pair_actual_selections=0)
 assert actual==git('rev-parse','HEAD').decode().strip();output.write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps({k:v for k,v in report.items() if k not in ['materials','actual_costs']}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--O0',type=Path,required=True);p.add_argument('--O2',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.O0,a.O2,a.output)
