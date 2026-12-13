"""Bind actual immutable95 first/later water frames; no original model replay."""
import argparse,io,json,struct,sys,zipfile
from fractions import Fraction as F
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git,RetainedArchive
from tests.nomacro_science95.read_actual95 import frames
LOCAL=dict(data='2280586f59c59d03aa9c021cc74974d53853afa0',path='integration/nomacro-science95/RAW/SCIENCE95_LOCAL_ORIGINAL_WATER_HEAT_DISCRIMINATOR_V1.zip',sha256='abbc07079b979f895fbd989422327c6354f9794cbfc267db58bb3fd22fec0a70')
NATIVE=dict(data='1cd48beb638cd26b3dae1b7bd679ceabeb82f6d9',path='integration/nomacro-science95/RAW/SCIENCE95_FOUR_ORIGINAL_NATIVE_HTTP_AND_FRESH_WATER_HEAT_READ_V1.zip',sha256='6285804242733e5d75e1b5118a7cf58b6b9e3a21c767d55e9301e522cb591d44')
def derive(row):
 v=row['v'];t,dt,pond,qtop,qbot,tetop,tebot=row['scalar'];n=len(v['dz']);assert row['header'][3:9]==(0,0,6,0,3,1) and pond==qtop==qbot==0 and tetop==v['T1'][0]
 assert all(x==0 for k in ['root','immobile','irrigation'] for x in v[k]);solid=[float((q*2660*800+c*2650*900+o*1300*1920)/10**6) for q,c,o in zip(v['quartz'],v['clay'],v['organic'])]
 conductance=[float(dt*v['conductivity'][i]/v['distance'][i]) for i in range(1,n)];water=[0.]+[float(-dt*v['q'][i]) for i in range(1,n)]+[0.];gas=[-x for x in water];gas[0]=gas[-1]=0.
 residual=[v['dz'][i]*(v['water1'][i]-v['water0'][i])-(F(water[i])-F(water[i+1])) for i in range(n)];maximum=max(map(abs,residual))*10
 arrays=[list(map(float,v[k])) for k in ['dz','porosity']]+[solid]+[list(map(float,v[k])) for k in ['water0','water1','T0']]+[conductance,water,gas]
 return n,arrays,maximum
def make(output):
 assert output.is_dir() and not any(output.iterdir());local,native=RetainedArchive(LOCAL),RetainedArchive(NATIVE);images={};origin={}
 for opt in ['O0','O2']:
  ctx='local-'+opt;images[ctx]={str(c):local.read('results/local-'+opt+'/case'+str(c)+'-trace1/accepted-water-heat95.bin') for c in range(3)};origin[ctx]=dict(custody=LOCAL,actual_original_model_source='1567eaab15b085f030f6e27f82532ea88de0e638')
 cust=json.loads(native.read('audit/ORIGINAL_HTTP_CUSTODY95_V1.json'))
 for aid,r in cust['original_artifacts'].items():
  raw=native.read('native-http/'+aid+'.zip');assert 'sha256:'+H(raw)==r['original_artifact']['digest'];z=zipfile.ZipFile(io.BytesIO(raw));ctx=r['actual_model_context'];images[ctx]={str(c):z.read('results/case'+str(c)+'-trace1/accepted-water-heat95.bin') for c in range(3)};origin[ctx]=dict(custody=NATIVE,original_HTTP_id=int(aid),actual_original_model_source='3535c4308ddc5cb4e557b2067f6d2e0193dacfe5')
 assert len(images)==6;unique={};bindings=[]
 for ctx in sorted(images):
  for case in range(3):
   raw=images[ctx][str(case)];fs=frames(raw);worst=max(range(len(fs)),key=lambda i:derive(fs[i])[2]);assert worst>0
   for kind,index in [(0,0),(1,worst)]:
    row=fs[index];n,arrays,mass=derive(row);assert (mass<=F(1,10**12))==(kind==0);payload=struct.pack('<2q',n,kind)+struct.pack('<'+str(9*n+1)+'d',*[x for a in arrays for x in a]);sha=H(payload)
    if sha not in unique:unique[sha]=dict(n=n,kind=kind,arrays=arrays,request_payload_sha256=sha,source_bindings=[])
    size=144+136*n;frame=raw[row['offset']:row['offset']+size];binding=dict(context=ctx,case=case,kind=kind,original_step=int(row['header'][2]),original_trace_sha256=H(raw),original_frame_sha256=H(frame),original_frame_bytes=len(frame),original_frame_offset=row['offset'],mass_residual_after_packet_rounding_kg_m2=float(mass),original_reconstructed_qtop_cm_day=float(row['v']['q'][0]),request_payload_sha256=sha,**origin[ctx]);unique[sha]['source_bindings'].append(binding);bindings.append(binding)
 requests=[]
 for index,(sha,r) in enumerate(sorted(unique.items())):
  body=struct.pack('<4q',9601,r['n'],index,r['kind'])+struct.pack('<'+str(9*r['n']+1)+'d',*[x for a in r['arrays'] for x in a]);name=f'case{index:03d}.bin';(output/name).write_bytes(body);requests.append({k:v for k,v in dict(r,id=index,file=name,bytes=len(body),sha256=H(body)).items() if k!='arrays'})
 assert len(bindings)==36 and sum(b['kind']==0 for b in bindings)==sum(b['kind']==1 for b in bindings)==18
 result=dict(status='ACTUAL95_WATER_STOCK_PORT_REQUESTS_FOR_UNCHANGED_E08_PREPARED_NO_MODELS',actual_preparation_source=git('rev-parse','HEAD').decode().strip(),prospective_contract_sha256=H(git('show','HEAD:tests/nomacro_science96/PROSPECTIVE_FIRST_WATER_SENSIBLE96_V1.json')),source_bindings=bindings,requests=requests,unique_positive_requests=sum(r['kind']==0 for r in requests),unique_negative_requests=sum(r['kind']==1 for r in requests),all36_original_source_identities_and_frames_preserved=True,original_models_or_periods_reexecuted=0,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 (output/'REQUESTS96.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(dict(status=result['status'],source_bindings=36,unique_positive_requests=result['unique_positive_requests'],unique_negative_requests=result['unique_negative_requests'])));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();make(a.output)
