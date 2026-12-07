"""Separate bounded mapping owner; preserve all predecessor bodies literally."""
import argparse,hashlib,io,json,math,os,re,struct,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='1eea023439958f565400395c7822d38f7d01eb3b'
SEALED='8b5f76e4dc7f339f032815321ecb7586ed580897'
PREFIX='integration/macro-mapping07/'
SELF='tests/macro_mapping07/verify.py'
FCI='.github/workflows/fci-canonical.yml'
HOOK='''          if [[ -f tests/macro_mapping07/verify.py ]]; then
            mkdir -p "$RUNNER_TEMP/modular-feedback"
            python3 -B tests/macro_mapping07/verify.py --output "$RUNNER_TEMP/modular-feedback/macro-mapping07.json"
          el'''
ARTIFACT='            ${{ runner.temp }}/modular-feedback/macro-mapping07.json\n'
METADATA={PREFIX+n for n in ('STATUS.json','LOCAL_GATES.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
H=lambda b:hashlib.sha256(b).hexdigest()

def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def blob(ref,p):return git('show',ref+':'+p)
def tree(ref):return {p.decode():h.decode()for r in git('ls-tree','-r','-z',ref).split(b'\0')if r for h,p in [r.split(b'\t',1)]}

def validate_tree(current,sealed,parent):
 assert set(current)-METADATA==set(sealed)-METADATA,'Unreviewed source/evidence path'
 for p in set(current)-METADATA-{SELF}:assert current[p]==sealed[p],p
 allowed={'app/hybrid_water/macro_v5_mapping.py','app/hybrid_water/macro_v5_envelope07.json',
          'src/adapter/mod_fmr_macropore_v5_input_mapping.f90','src/adapter/mod_fmr_macropore_v5_forcing_mapping.f90',
          '.github/workflows/macro-mapping07.yml','docs/science/MACRO_V5_SOURCE_MAPPING07.md'}
 for p in set(current)-set(parent):assert p in allowed or p.startswith((PREFIX,'tests/macro_mapping07/')),p
 for p in parent:
  if p in (FCI,'mkdocs.yml'):continue
  assert current.get(p)==parent[p],'Changed prior dependency: '+p

def source():
 assert SEALED!='0'*40
 assert not git('status','--porcelain=v1','--untracked-files=all'),'Dirty source'
 assert not git('for-each-ref','--format=%(refname)','refs/replace')
 git('merge-base','--is-ancestor',BASE,'HEAD');git('merge-base','--is-ancestor',SEALED,'HEAD')
 current,sealed,parent=tree('HEAD'),tree(SEALED),tree(BASE);validate_tree(current,sealed,parent)
 pattern=br"(?m)^SEALED='[0-9a-f]{40}'$"
 assert re.sub(pattern,b"SEALED='ANCHOR'",blob('HEAD',SELF))==re.sub(pattern,b"SEALED='ANCHOR'",blob(SEALED,SELF))
 f=blob('HEAD',FCI).decode();assert f.count(HOOK)==1 and f.count(ARTIFACT)==1
 assert f.replace(HOOK,'          ',1).replace(ARTIFACT,'',1)==blob(BASE,FCI).decode(),'FCI whole inverse'
 nav='  - Macro v5 source mapping: science/MACRO_V5_SOURCE_MAPPING07.md\n'
 config=blob('HEAD','mkdocs.yml').decode();assert config.count(nav)==1 and config.replace(nav,'')==blob(BASE,'mkdocs.yml').decode()
 old_src={k:v for k,v in parent.items()if k.startswith('src/')}
 assert all(current[k]==v for k,v in old_src.items())
 return dict(actual_head=git('rev-parse','HEAD').decode().strip(),baseline=BASE,source_anchor=SEALED,
             actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),existing_production_src_files_exact=len(old_src),
             old_app_tests_inputs_workflows_and_admission_bodies_exact=True,source_or_HEAD_projected=False)

def evidence():
 receipt=json.loads(blob('HEAD',PREFIX+'LOCAL_GATES.json'));raw=blob('HEAD',PREFIX+receipt['archive']);assert H(raw)==receipt['sha256']
 frozen=json.loads(blob(SEALED,PREFIX+'LOCAL_GATES.json'))
 assert receipt['archive']==frozen['archive']=='MAPPING_RAW.zip'and receipt['sha256']==frozen['sha256']
 z=zipfile.ZipFile(io.BytesIO(raw));manifest=json.loads(z.read('manifest.json'));bodies={}
 for row in manifest['files']:
  b=z.read(row['member']);assert H(b)==row['sha256']and len(b)==row['bytes'];bodies[row['path']]=b
 outputs=[];maximum=0
 for opt in ('O0','O2'):
  label='raw/'+opt+'-010/';r=json.loads(bodies[label+'result.json']);assert r['complete']and r['dynamic_steps']==0
  assert len(r['runs'])==10 and len(r['preflight_refusals'])==5
  for call in r['runs'].values():assert call['returncode']==0 and math.isfinite(call['seconds'])and 0<=call['seconds']<=20 and call['limit_seconds']==20
  for unit in r['compile']:
   code=blob('HEAD',unit['source']);assert unit['source_sha256']in {H(code),H(code.replace(b'\n',b'\r\n'))},unit['source']
   assert unit['command']['returncode']==0 and unit['command']['limit_seconds']==20
  output=bodies[label+'mapped.bin'];assert output==bodies[label+'repeat.bin']and H(output)==r['output_sha256'];outputs.append(output)
  assert max(r['initial_mapping_errors'].values())<=1e-13 and r['inventory_difference_cm']==0
  assert all(v==0 for k,v in r['initial_mapping_errors'].items()if k.startswith('material_'))
  # Independent paired inventory from the actual mapped binary, not a result flag.
  assert struct.unpack_from('<3q',output)==(112,5,8)
  arrays=struct.unpack_from('<'+str(10*112)+'d',output,32)
  theta=arrays[3*112:4*112];dz=arrays[112:224];area=arrays[4*112:5*112]
  water_start=32+(10*112+42*112+3*560)*8
  water=struct.unpack_from('<560d',output,water_start)
  stock=math.fsum(t*d*a for t,d,a in zip(theta,dz,area))+math.fsum(water)
  assert abs(stock-r['independent_initial_inventory_cm'])<=1e-9
  maximum=max(maximum,r['maximum_native_seconds'])
 assert outputs[0]==outputs[1]
 return dict(archive_sha256=H(raw),all_members_verified=len(manifest['files']),actual_mapping_output_O0_O2_exact=True,
             maximum_native_seconds=maximum,all_declared_material_coefficients_exact=True,independent_inventory_read=True,
             zero_dynamic_steps=True,public_v5_command_ready=False)

def controls():
 current,sealed,parent=tree('HEAD'),tree(SEALED),tree(BASE);refused=[]
 for p in ('src/legacy/b1_10_port/headcalc.f90','app/hybrid_water/experimental_project.py',
           'tests/macro_integration05/verify.py','tests/nomacro_release06/verify.py','reference/swap-4.3.1/source-archives/SWAP.ZIP'):
  bad=dict(current);bad[p]='100644 blob '+'0'*40
  try:validate_tree(bad,sealed,parent)
  except AssertionError:refused.append(p)
  else:raise AssertionError('Guard escaped '+p)
 return refused

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 result=dict(status='BOUNDED_MAPPING_SOURCE_AND_PRESERVED_LOCAL_EVIDENCE_PASS',source=source(),evidence=evidence(),source_guard_refusals=controls(),
             inherited_scope='Prior actual macro core/integration and nonmacro release retain exact predecessor dependencies. No old sealed owner is invoked on a fabricated HEAD.',
             native_executions=0,compiler_executions=0,MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,MACRO_SCIENTIFIC_EQUIVALENCE='NOT_QUALIFIED')
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
