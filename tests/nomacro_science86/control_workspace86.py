"""Pure coherent in-memory physical/rollback corruptions; original files never changed."""
import argparse,contextlib,copy,io,json,struct
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git
from tests.nomacro_science86 import read_workspace86 as reader

def main(directory,output):
 actor=git('rev-parse','HEAD').decode().strip()
 with contextlib.redirect_stdout(io.StringIO()):reader.main(directory,output.with_name(output.stem+'-BASELINE.json'))
 layout=json.loads(git('show',actor+':tests/nomacro_science86/WITNESS_LAYOUT_V1.json'))
 names=['baseline.bin','retry.bin','fresh.bin','base-before.bin','base-after.bin','failed-B.bin'];images={n:(directory/n).read_bytes() for n in names};original={n:H(b) for n,b in images.items()}
 valid=reader.validate_images(images,layout);cases=[]
 def offsets(rows,start):
  out={}
  for row in rows:out[row['name']]=start;start+=row['count']
  return out
 w64=offsets(layout['witness_binary64_fields'],9);base64=offsets(layout['base_binary64_fields'],4)
 def word64(v):return struct.unpack('<Q',struct.pack('<d',v))[0]
 def mutate(label,targets,at,values):
  altered=dict(images)
  for name in targets:
   w=reader.words(altered[name]);w[at:at+len(values)]=values;altered[name]=struct.pack('<'+'Q'*len(w),*w)
  cases.append((label,altered))
 same=['baseline.bin','retry.bin','fresh.bin']
 physical=[('native_root_rate',0,0.),('root_mass',0,0.),('total_sink',0,0.),('gross_source',0,.00001),('candidate_theta',0,.5),('binding_head',0,-101.),('theta_start',0,.2),('face_mass',1,0.),('native_ordinary_sink',0,.001),('root_mass',0,.00002),('head_end',0,-99.),('dt',0,.002)]
 for k,(field,at,value) in enumerate(physical):mutate('coherent_witness64_'+str(k)+':'+field,same,w64[field]+at,[word64(value)])
 for field,at in [('local_mass',55),('native_local_mass',59)]:mutate('coherent_binary128:'+field,same,at,[0,0x3fff000000000000])
 mutate('coherent_accepted_packet_unavailable',same,6,[0]);mutate('coherent_unselected_surface_available',same,7,[1])
 failfields=layout['failure_integer_fields']
 for field,value in [('packet_ready',1),('observer_status',0),('nonlinear_iterations',2),('headcalc_calls',0),('solve_status',1)]:mutate('actual_failed_B:'+field,['failed-B.bin'],4+failfields.index(field),[value])
 mutate('failed_B_did_not_consume_changed_root',['failed-B.bin'],12,[word64(.001)])
 for field,value in [('root_A',.002),('cofgen',.1),('ice',0.)]:mutate('coherent_original_input:'+field,['base-before.bin','base-after.bin'],base64[field],[word64(value)])
 mutate('different_retry_image',['retry.bin'],0,[0]);mutate('changed_base_after',['base-after.bin'],4,[word64(-99.)])
 assert len(cases)==27 and len({k for k,v in cases})==27
 refused=[]
 for label,altered in cases:
  try:reader.validate_images(altered,layout)
  except AssertionError:refused.append(label)
  else:raise AssertionError(('accepted coherent physical or root rollback corruption',label))
 assert reader.validate_images(images,layout)==valid
 assert {n:H((directory/n).read_bytes()) for n in names}==original and git('rev-parse','HEAD').decode().strip()==actor and not git('status','--porcelain')
 r=dict(status='TWENTY_SEVEN_COHERENT_ACTIVE_ROOT_FORCING_PACKET_MASS_ENDPOINT_AND_SAME_WORKSPACE_CORRUPTIONS_REFUSED',actual_reader=actor,refused=refused,original_image_sha256=original,all_original_source_and_raw_bytes_unchanged=True,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,universal_private_rollback_qualified=False,excluded_pair_actual_selections=0)
 output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.directory.resolve(),a.output.resolve())
