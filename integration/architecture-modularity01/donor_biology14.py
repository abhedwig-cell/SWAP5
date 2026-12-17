"""Independent literal B1.11 classic donor on actual full-season accepted water."""
import argparse,hashlib,importlib.util,io,json,math,os,re,struct,subprocess,sys,time,traceback,zipfile
from datetime import date,timedelta
from pathlib import Path
R=Path(__file__).resolve().parents[2];D=R/'integration/architecture-modularity01';sys.path.insert(0,str(R/'app/hybrid_water'))
from macro_biology14 import verify_bundle
from biology_native14 import read_biology
H=lambda b:hashlib.sha256(b).hexdigest()
NUM=lambda word:float(word.replace('D','E').replace('d','e'))

def scalar(text,name):
 for line in text.splitlines():
  w=line.split('!',1)[0].split('=',1)
  if len(w)==2 and w[0].strip().upper()==name:return NUM(w[1].strip())
 raise ValueError(name)
def table(text,name):
 lines=text.splitlines();start=next(i for i,s in enumerate(lines)if s.split('=',1)[0].strip().upper()==name and '='in s);vals=[]
 for line in [lines[start].split('=',1)[1],*lines[start+1:]]:
  if line.lstrip().startswith('*'):break
  vals.extend(NUM(x)for x in line.split('!',1)[0].split())
 assert vals and len(vals)%2==0;return vals

def main():
 global NUM
 p=argparse.ArgumentParser();p.add_argument('--bundle',type=Path,required=True);p.add_argument('--prefix',type=Path,required=True);p.add_argument('--run',type=Path,required=True);p.add_argument('--source-cache',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--prefix-only',action='store_true');p.add_argument('--coherent-equivalent',type=Path);a=p.parse_args();a.output.mkdir();authority=None
 if a.coherent_equivalent:
  from coherent_actor14 import verify_equivalent
  meta,authority=verify_equivalent(a.bundle,a.coherent_equivalent)
 else:meta,_=verify_bundle(a.bundle)
 assert meta['project']['mode']==1;opt=meta['build']['optimization'];rows=[json.loads(s)for s in(a.run/'daily.jsonl').read_text().splitlines()]
 if not a.prefix_only:assert len(rows)==481 and json.loads((a.run/'RESULT.json').read_bytes())['status']=='FULL_ORIGINAL_PERIOD_COMPLETED'
 j=dict(status='RUNNING',retained_actor_authority=authority,binding=meta['binding'],opt=opt,events=[],scope='Literal independently compiled authenticated B1.11 initialize/assimilation/AFGEN/astronomy/phenology/growth/death/cohort routines on original crop parameters, immutable actual weather and independently summed actual accepted root/potential integrals. No SWAP5 crop kernels linked, no historical whole soil-field equivalence claimed.')
 def save():(a.output/'DONOR14.json').write_text(json.dumps(j,indent=2)+'\n')
 def run(label,argv):
  tick=time.monotonic();q=subprocess.Popen(list(map(str,argv)),cwd=a.output,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env={**os.environ,'PATH':str(Path(argv[0]).parent)+os.pathsep+os.environ.get('PATH','')})
  try:so,se=q.communicate(timeout=max(0,20-(time.monotonic()-tick)));censored=False
  except subprocess.TimeoutExpired:q.kill();so,se=q.communicate();censored=True
  v=dict(label=label,argv=list(map(str,argv)),returncode=q.returncode,censored=censored,seconds=time.monotonic()-tick,limit_seconds=20,deadline_includes_process_creation=True);j['events'].append(v);(a.output/(label+'.stdout')).write_bytes(so);(a.output/(label+'.stderr')).write_bytes(se);save();assert q.returncode==0 and not censored and v['seconds']<=20,label
 save()
 try:
  provenance=json.loads((a.source_cache/'MATERIALIZATION14.json').read_bytes());source=(a.source_cache/'wofost.f90').read_bytes();functions=(a.source_cache/'functions.f90').read_bytes();meteo=(a.source_cache/'MOD_meteo.f90').read_bytes();assert H(source)=='3f7daf222835c9b4b395feaa665614e8aef88a03125cdec9e0776ca793c6271b'and H(functions)=='b32dee127747e619cb92965d0473173ec7fd93c56128a0dbd5ebf5942c300527'and H(meteo)=='99fbf7ad4d90f71cc86012e8e1c9970ef4ca40ea879f0f0622a02a0c33be4c9f'
  spec=importlib.util.spec_from_file_location('classic_source_boundary14',R/'tests/fmig431/annual/run_classic_source.py');boundary=importlib.util.module_from_spec(spec);spec.loader.exec_module(boundary)
  stubs=boundary.STUBS.replace('macroptb=6,mahrv=1','macroptb=128,mahrv=1').replace('end module\nmodule atmosphere_interface',' real(8),parameter::radial=pi/180d0\nend module\nmodule atmosphere_interface',1).replace(' integer::swrd=1,swwrtnonox=0',' integer::swrd=1,swwrtnonox=0,sw_oxygen=0\n logical::fl_start_cropemergence=.true.\n real(8)::fco2eff=1d0,fco2amax=1d0,max_resp_factor=1d0,q10_root=0d0,c_mroot=0d0,f_senes=1d0').replace(' real(8)::nni=1,nsla=0,rdrns=0,nlai=0\nend module',' real(8)::nni=1,nsla=0,rdrns=0,nlai=0\ncontains\n subroutine nutrie()\n error stop "unselected nitrogen"\n end subroutine\nend module')
  s=source.decode().replace('\r\n','\n');head=s[:s.index('   contains')].replace('module MOD_wofost','module b111_oracle',1);head='\n'.join(l for l in head.splitlines()if not re.match(r'\s*(private|public)\b',l));names=['initialize_wofost','assimilation','update_dvs_rate','update_wofost','totass','assim','chckprt','chckcbl','relgrwt','deaths','deatha','glai','lvdth','lvshft','lvwgli'];pieces=[]
  for name in names:
   match=re.search(r'^ +subroutine '+name+r'\s*(?:\(.*?\)|\s*\n).*?^\s*end(?:\s+subroutine(?:\s+'+name+r')?)?\s*$',s,re.I|re.M|re.S);assert match,name;pieces.append(match.group())
  f=functions.decode().replace('\r\n','\n');start=f.index('   real(8) function afgen (');afgen=f[start:f.index('   end function afgen',start)+len('   end function afgen')];mt=meteo.decode().replace('\r\n','\n');start=mt.index('   subroutine astro(');astro=mt[start:mt.index('   end subroutine astro',start)+len('   end subroutine astro')]
  meteo_module='module variables\n integer::daynr\nend module\nmodule MOD_meteo\n use atmosphere_interface,only:rad\n real(8)::tmn,tavd,lat\ncontains\n'+astro+'\nend module\n'
  oracle=stubs+meteo_module+head+'\ncontains\n'+'\n'.join(pieces)+boundary.SUPPORT+'\nend module\n'+boundary.EXTERNAL+'\n'+afgen+'\n';oracle_path=a.output/'authenticated_oracle14.f90';oracle_path.write_text(oracle);j.update(source_authority=provenance,source_routines={n:H(b.encode())for n,b in zip(names,pieces)},literal_astro_sha256=H(astro.encode()),literal_afgen_sha256=H(afgen.encode()),generated_boundary_sha256=H(oracle_path.read_bytes()),compiled_source_donor_links_no_SWAP5_crop_kernels=True);save()
  manifest=json.loads((a.bundle/'source'/meta['manifest_name']).read_bytes());crop=(a.bundle/'source'/manifest['biology_source']['path']).read_text(encoding='cp1252');water=json.loads((a.bundle/'source'/manifest['water_season']['path']).read_bytes());watercrop=json.loads((a.bundle/'source'/water['crop_projects'][0]['path']).read_bytes());watertext=(a.bundle/'source'/watercrop['inputs']['crop']['path']).read_text(encoding='cp1252');soiltext=(a.bundle/'source'/watercrop['inputs']['soil_controls']['path']).read_text(encoding='cp1252')
  # Independent source parser: execute literal authenticated TTUTIL RDDECD,
  # whose decimal-place summation differs from Python nearest conversion by
  # an ULP for several authentic words. No production Python parser is reused.
  compiler=meta['build']['compile'][0]['command']['argv'][0];ttref='5b31ca689948cc5be3031ffbfa65a0e8104785c3';ttpath='reference/swap-4.3.1/source-archives/TTUTIL.ZIP';ttbody=subprocess.check_output(['git','cat-file','blob',ttref+':'+ttpath],cwd=R);tz=zipfile.ZipFile(io.BytesIO(ttbody));lex=tz.read('TTUTIL/rdlex.for').decode().replace('\r','');start=lex.index('      SUBROUTINE RDDECD (');stop=lex.index('      SUBROUTINE RDDECI (',start);rdd=lex[start:stop];(a.output/'literal_rddecd14.for').write_text(rdd)
  for name in('rdrecinf.inc','rddecinf.inc'):(a.output/name).write_text(tz.read('TTUTIL/'+name).decode().replace('\r',''))
  parser_driver='''      PROGRAM PARSER14
      IMPLICIT NONE
      INCLUDE 'rdrecinf.inc'
      INCLUDE 'rddecinf.inc'
      INTEGER U14,V14,I14,S14
      CHARACTER*2048 PATH14
      CALL GET_COMMAND_ARGUMENT(1,PATH14)
      OPEN(NEWUNIT=U14,FILE=TRIM(PATH14),STATUS='OLD')
      CALL GET_COMMAND_ARGUMENT(2,PATH14)
      OPEN(NEWUNIT=V14,FILE=TRIM(PATH14),STATUS='NEW',
     & ACCESS='STREAM',FORM='UNFORMATTED')
      DO
         READ(U14,'(A)',IOSTAT=S14)STBUF
         IF(S14.NE.0)EXIT
         STBLEN=LEN_TRIM(STBUF)
         DO I14=1,STBLEN
            ASCII(I14)=ICHAR(STBUF2(I14))
         END DO
         CALL RDDECD(1,STBLEN)
         WRITE(V14)VFLOAT
      END DO
      CLOSE(U14)
      CLOSE(V14)
      END
      SUBROUTINE FATALERR(A,B)
      CHARACTER*(*) A,B
      PRINT *,A,B
      STOP 14
      END
      SUBROUTINE RDERR(I,A)
      INTEGER I
      CHARACTER*(*) A
      PRINT *,I,A
      STOP 14
      END
''';(a.output/'parser_driver14.for').write_text(parser_driver);words=sorted({word for text in(crop,watertext,soiltext)for line in text.splitlines()if not line.lstrip().startswith('*')for word in line.split('!',1)[0].replace('=',' ').split()if re.fullmatch(r'[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eEdD][+-]?\d{1,2})?',word)});tokens=a.output/'original_numeric_words14.txt';tokens.write_text('\n'.join(word if any(c in word for c in'.eEdD')else word+'.0'for word in words)+'\n');parser=a.output/('parser14.exe'if os.name=='nt'else'parser14');run('compile-link-independent-TTUTIL',[compiler,'-'+opt,'-ffp-contract=off','-ffixed-line-length-none','-I'+str(a.output),a.output/'literal_rddecd14.for',a.output/'parser_driver14.for','-o',parser]);run('independent-TTUTIL-source-decoding',[parser,tokens,a.output/'decoded14.bin']);decoded=struct.unpack('<'+str(len(words))+'d',(a.output/'decoded14.bin').read_bytes());numbers=dict(zip(words,decoded));NUM=lambda word:numbers[word];j['independent_TTUTIL']=dict(retained_ref=ttref,path=ttpath,archive_sha256=H(ttbody),member='TTUTIL/rdlex.for',literal_routine_sha256=H(rdd.encode()),numeric_words=len(words),integer_boundary='Integer tokens rendered as exact integer.0 for the real decoder; original numeric value preserved.',scope='Original RDDECD independently compiled; no shared production Python number routine. Initial nearest-float source-packet mismatch retained, no tolerance widened.');save()
  scalar_names=['IDSL','DLO','DLC','TSUMEA','TSUMAM','KDIF','EFF','CFRDM','RELMF','CVR','CVS','CVL','CVO','Q10','RMR','RML','RMS','TBASE','RMO','PERDL','RGRLAI'];v=[0. if n in('DLO','DLC')and scalar(crop,'IDSL')==0 else scalar(crop,n)for n in scalar_names];storage=scalar(crop,'SSPA')if re.search(r'(?mi)^\s*SSPA\s*=',crop)else 0.;assert storage==0 and(not re.search(r'(?mi)^\s*SSPATB\s*=',crop)or not any(table(crop,'SSPATB')[1::2]));v +=[scalar(crop,'TDWI'),scalar(crop,'SPAN'),scalar(crop,'SSA'),storage,scalar(watertext,'SICCAPLAI'),scalar(crop,'KDIR'),scalar(crop,'KDIF'),scalar(soiltext,'LAT')]
  parameter=struct.pack('<4q29d',51401,meta['project']['material_id'],1,12,*v)
  for name in['DTSMTB','AMAXTB','TMPFTB','TMNFTB','RFSETB','FRTB','FLTB','FSTB','FOTB','RDRRTB','RDRSTB','SLATB']:
   tab=table(crop,name);parameter+=struct.pack('<q',len(tab)//2)+struct.pack('<'+str(len(tab))+'d',*tab[::2],*tab[1::2])
  parameters=a.output/'independent_source_parameters14.bin';parameters.write_bytes(parameter)
  assert (a.bundle/'input/native-input/biology14.bin').read_bytes().startswith(parameter);j['independent_named_source_parameters_exact_to_native_packet']=True
  calendar=meta['project']['calendar'];origin=date.fromisoformat(calendar[0][0]);endfirst=(date.fromisoformat(calendar[0][1])-origin).days+1;rotation=(date.fromisoformat(calendar[1][0])-origin).days;endlast=(date.fromisoformat(calendar[1][1])-origin).days+1;weather={}
  for path in(a.bundle/'input/native-input/sources').glob('andelst_meteo.*'):
   for line in path.read_text().splitlines():
    w=line.split()
    if w and w[0].startswith("'ANDE"):weather[date(int(w[3]),int(w[2]),int(w[1]))]=(float(w[5]),float(w[6]),float(w[4])*1000.)
  inputs=[f'{len(rows)} {endfirst} {rotation} {endlast}'];accepted=[]
  for day in range(1,len(rows)+1):
   from trajectory14 import folder as actual_folder
   folder=actual_folder(a.prefix,a.run,day);roots=[list(map(float,l.split()[1:]))for l in(folder/'stdout').read_text().splitlines()if l.strip().startswith('NORMALIZED13_ROOT')];actual=math.fsum(r[2]for r in roots);potential=math.fsum(r[3]for r in roots);current=origin+timedelta(days=day-1);tmin,tmax,rad=weather[current];inputs.append(' '.join(map(str,[current.timetuple().tm_yday,tmin,tmax,rad,v[28],actual,potential])));accepted.append(dict(day=day,actual_root_cm=actual,potential_root_cm=potential))
  forcing=a.output/'independent_weather_accepted_water14.txt';forcing.write_text('\n'.join(inputs)+'\n');compiler=meta['build']['compile'][0]['command']['argv'][0];flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-ffpe-trap=invalid,zero,overflow','-J'+str(a.output),'-I'+str(a.output)];driver=D/'donor_biology14.f90';run('compile-oracle',[compiler,*flags,'-c',oracle_path,'-o',a.output/'oracle.o']);run('compile-driver',[compiler,*flags,'-c',driver,'-o',a.output/'driver.o']);exe=a.output/('donor14.exe'if os.name=='nt'else'donor14');run('link',[compiler,*flags,a.output/'oracle.o',a.output/'driver.o','-o',exe]);run('independent-full-crop-donor',[exe,parameters,forcing,a.output/'donor14.bin'])
  raw=(a.output/'donor14.bin').read_bytes();pos=0;maximum=0.;comparisons=0
  def take(fmt):
   nonlocal pos
   size=struct.calcsize('<'+fmt);values=struct.unpack_from('<'+fmt,raw,pos);pos+=size;return values
  def check(left,right):
   nonlocal maximum,comparisons
   assert math.isfinite(left)and math.isfinite(right);error=abs(left-right)/max(1.,abs(left),abs(right));maximum=max(maximum,error);comparisons+=1;assert error<=1e-10,(day,left,right,error)
  for day in range(0,len(rows)+1):
   d,ci,active=take('3q');values=take('11d');n,count,anthesis=take('3q');leaf=take(str(n)+'d');sla=take(str(n)+'d');age=take(str(n)+'d');history=take('7d');assert d==day and 1<=n<=366
   folder=actual_folder(a.prefix,a.run,max(day,1));payload=(folder/('native.bin-crop-initial.bin'if day==0 else'native.bin-crop.bin')).read_bytes();state=read_biology(payload,meta,day);biomass=struct.unpack_from('<7d',payload,92)
   assert ci==state['crop']and bool(active)==state['active']and n==state['cohorts']and count==state['minimum_temperature_history'][0]and bool(anthesis)==state['anthesis']
   expected=[state['dvs'],state['tsum'],*biomass,math.fsum(x*y for x,y in zip(state['leaf_biomass'],state['specific_leaf_area']))+v[23]*state['stem']+v[24]*state['storage'],math.fsum(state['leaf_biomass'])]
   assert len(values)==len(expected)
   for left,right in zip(values,expected):check(left,right)
   for left,right in zip([*leaf,*sla,*age,*history],[*state['leaf_biomass'],*state['specific_leaf_area'],*state['leaf_age'],*state['minimum_temperature_history'][1:]]):check(left,right)
  assert pos==len(raw)
  # Genuine inverse control: perturb only first source Tmin, execute the same
  # independent donor, and require the very same comparison gate to reject.
  changed=list(inputs);fields=changed[1].split();fields[1]=str(float(fields[1])+.2);changed[1]=' '.join(fields);negative=a.output/'negative_weather14.txt';negative.write_text('\n'.join(changed)+'\n');run('negative-source-weather',[exe,parameters,negative,a.output/'negative_donor14.bin']);negative_raw=(a.output/'negative_donor14.bin').read_bytes();initial_n=struct.unpack_from('<q',raw,112)[0];first_offset=136+(3*initial_n+7)*8+24;reference=struct.unpack_from('<d',raw,first_offset)[0];altered=struct.unpack_from('<d',negative_raw,first_offset)[0];positive_maximum=maximum;positive_comparisons=comparisons;detected=False
  try:check(altered,reference)
  except AssertionError:detected=True
  assert detected,'Independent donor source perturbation was not discriminated';maximum=positive_maximum;comparisons=positive_comparisons
  j.update(status='ACTUAL_FULL_CLASSIC_SOURCE_DONOR_ALL_OWNER_FIELDS_PASS'if not a.prefix_only else'ACTUAL_CLASSIC_SOURCE_DONOR_PREFIX_PASS',days=len(rows),owner_comparisons=comparisons,maximum_relative_source_error=maximum,unchanged_classic_source_tolerance=1e-10,accepted_water=accepted,full_source_parameter_packet_sha256=H(parameter),driver_sha256=H(driver.read_bytes()),actual_negative_source_control=dict(first_Tmin_increment_c=.2,first_donor_DVS=reference,altered_donor_DVS=altered,same_owner_comparison_gate_refused=True,physical_trajectory_replayed=False))
 except Exception as e:j.update(status='ACTUAL_FAILURE_RETAINED',error=repr(e),traceback=traceback.format_exc());raise
 finally:save()
 print(j['status'])
if __name__=='__main__':main()
