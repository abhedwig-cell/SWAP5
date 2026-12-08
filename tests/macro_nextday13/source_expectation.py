import argparse,json,re
from datetime import date
from decimal import Decimal,localcontext
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('prepared',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args();src=a.prepared/'case';weather=[]
for line in(src/'andelst_meteo.998').read_text().splitlines():
 w=line.split()
 if len(w)==12 and w[0]=="'ANDE-M'"and w[1:4]==['3','1','1998']:weather=w
assert weather
def ttutil(word):
 assert re.fullmatch(r'\d*(?:\.\d*)?',word)and any(c.isdigit()for c in word)
 dot=word.index('.')if'.'in word else len(word);value=0.0
 for i,c in enumerate(word):
  if c in '.0':continue
  dist=dot-i;multiplier=float('1e'+str(dist-1 if dist>0 else dist));value=value+multiplier*int(c)
 return value
with localcontext()as ctx:
 ctx.prec=40;points=[];native_points=[]
 for name in('andelst_rain.998','andelst_rain.999'):
  for line in(src/name).read_text().splitlines():
   w=line.split()
   if len(w)==6 and w[0].startswith("'ANDE"):
    d,m,y=map(int,w[1:4]);days=(date(y,m,d)-date(1998,1,1)).days;points.append((Decimal(days)+Decimal(w[4]),Decimal(w[5])*Decimal('.1')));native_points.append((float(days)+ttutil(w[4]),ttutil(w[5])))
 rain=Decimal(0);windows=[]
 for i,((start,_),(end,amount))in enumerate(zip(points,points[1:])):
  left=max(start,Decimal(2));right=min(end,Decimal(3))
  if right>left:
   rain+=amount*(right-left)/(end-start);ns=native_points[i][0];ne,na=native_points[i+1];windows.append(dict(start=str(left),end=str(right),rate_cm_day=str(amount/(end-start)),TTUTIL_start=max(2.0,ns),TTUTIL_end=min(3.0,ne),TTUTIL_rate_cm_day=na*.1/(ne-ns)))
 lcc=int(re.search(r'(?mi)^\s*LCC\s*=\s*(\d+)',(src/'wintcer1.crp').read_text()).group(1));dvs=0.0
 for _ in range(2):dvs=min(2.0,dvs+2.0/lcc)
 report=dict(period=[2,3],date='1998-01-03',completed_crop_days=2,LCC=lcc,DVS=dvs,daily_reference_ET_mm=float(weather[10]),daily_weather_rain_mm=float(weather[9]),original_detailed_rain_cm=str(rain),detailed_source_segments=windows,no_daily_rain_substitution=True,native_executions=0)
a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items()if k!='detailed_source_segments'}))
