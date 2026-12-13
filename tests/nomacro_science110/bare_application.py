"""Selected bare public full/cold; unchanged literal104 is read, never rerun."""
import argparse,io,json,pathlib,time,zipfile
from tests.nomacro_science104.current_application import main as selected_public
from tests.nomacro_science71.git_bytes import RetainedArchive,H,git
PIN=dict(data='630405e46cb25e3f336b53375c2ab93ffaf43a81',path='integration/nomacro-science104/RAW/SCIENCE104_LOCAL_CURRENT_SOIL_SURFACE_ENERGY_NATIVE_AND_ORIGINAL_REFUSALS_V1.zip',sha256='5c2897f152d155013a1972bbcd7158f763bcf112185e44db60aea7176df08c8f')

def main(bundle,case,forcing,out,read_only=False,*,literal_reader=None,literal_prefix=None,literal_custody=None):
 actor=git('rev-parse','HEAD').decode().strip();start=time.monotonic()
 if not read_only:selected_public(bundle,case,forcing,out)
 actual=json.loads((out/'CURRENT104.json').read_bytes());meta=json.loads((bundle/'BUILD.json').read_bytes());opt=meta['optimization'];original=RetainedArchive(PIN) if literal_reader is None else literal_reader;prefix='local-'+opt+'/observation/' if literal_prefix is None else literal_prefix;old=json.loads(original.read(prefix+'CURRENT104.json'))
 assert actual['binding']['inputs']==old['binding']['inputs']
 assert meta['legacy_B1_sources_changed'] and actual['binding']['energy_model']==old['binding']['energy_model']
 traces={};native={}
 for kind in ['full','cold']:
  for name in ['energy08-trace.txt','energy16-surface.txt']:
   logical=prefix+kind+'/original/'+name;b=original.read(logical);assert (out/kind/'original'/name).read_bytes()==b
   traces[kind+'/'+name]=dict(bytes=len(b),sha256=H(b),old_producer=old['actual_execution_source'],locator=original.read_rows[logical])
  logical=prefix+kind+'/accepted-column-1-day-2.zip';z=zipfile.ZipFile(io.BytesIO(original.read(logical)));assert z.testzip() is None
  with zipfile.ZipFile(out/kind/'accepted-column-1-day-2.zip') as current:
   for name in ['result.end','macro.bin']:
    b=z.read(name);assert current.read(name)==b;native[kind+'/'+name]=dict(bytes=len(b),sha256=H(b),old_checkpoint_locator=original.read_rows[logical])
 report=dict(status='CURRENT_SELECTED_BARE_PRIVATE110_FULL_DECLARED_ENERGY_OWN_NATIVE_COLD_AND_LITERAL104_RAW_EXACT_PASS',actual_reader_source=actor,selected_BUILD_sha256=H((bundle/'BUILD.json').read_bytes()),selected_build_source=meta['actual_source'],original_literal_custody=PIN if literal_custody is None else literal_custody,original_literal_producer=old['actual_execution_source'],literal_traces=traces,literal_native=native,independent_full=actual['independent_full'],independent_cold=actual['independent_cold'],new_original_literal_periods=0,new_selected_public_child_processes=0 if read_only else actual['actual_model_child_processes'],original_selected_execution_child_processes=actual['actual_model_child_processes'],read_only_current_call=read_only,compiler_executions=0,seconds=time.monotonic()-start,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical110_admitted=False,excluded_pair_actual_selections=0)
 (out/'CURRENT_BARE110.json').write_text(json.dumps(report,indent=2)+'\n');print(report['status']);return report

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--bundle',type=pathlib.Path,required=True);p.add_argument('--case',type=pathlib.Path,required=True);p.add_argument('--forcing',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--read-only',action='store_true');a=p.parse_args();main(a.bundle.resolve(),a.case.resolve(),a.forcing.resolve(),a.output.resolve(),a.read_only)
