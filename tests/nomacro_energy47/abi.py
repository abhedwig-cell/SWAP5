"""Measured object import closure for the changed optional Fortran ABI."""
import hashlib,json,pathlib,shutil,subprocess
H=lambda b:hashlib.sha256(b).hexdigest()
def check(build,output):
 bm=json.loads((build/'BUILD.json').read_bytes())
 for n,sha in bm['objects'].items():assert H((build/n).read_bytes())==sha
 p=subprocess.run([shutil.which('nm'),'-A','--undefined-only',*bm['objects']],cwd=build,capture_output=True,timeout=60);assert p.returncode==0,p.stderr
 output.with_suffix('.stdout').write_bytes(p.stdout);rows=[s for s in p.stdout.decode().splitlines() if 'mod_bare_atmosphere_soil45_MOD_trial_bare_atmosphere45' in s];assert len(rows)==1 and rows[0].startswith('owner47.o:')
 record=dict(status='ONLY_NEW_CURRENT_OWNER_IMPORTS_CHANGED_OPTIONAL_E45_PROCEDURE_NO_OLD_BINARY_CALLER_REUSED',actual_build_source=bm['actual_source'],actual_BUILD_sha256=H((build/'BUILD.json').read_bytes()),actual_owner_compilation_source=bm['reused_objects']['owner47.o']['actual_original_compilation_source'],objects=len(bm['objects']),imports=rows,complete_nm_output_sha256=H(p.stdout),compiler_executions=0,model_executions=0);output.write_text(json.dumps(record,indent=2)+'\n');return record
