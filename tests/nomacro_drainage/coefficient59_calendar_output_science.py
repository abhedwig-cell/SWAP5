"""Read actual original CSV timestamps; initialization is not a month event."""
from pathlib import Path
from datetime import datetime,timedelta
import csv,hashlib,json,math,re


def observe(profile,inputs):
 profile,inputs=Path(profile),Path(inputs);q=json.loads((profile/'RESULT.json').read_bytes())
 assert q['status']=='BOUNDED_EXTERNAL_CALENDAR59_MODEL_BALANCE_EXACT_OWN_COLD_USER_OUTPUT_PASS_NOT_ADMITTED' and q['days']==4 and len(q['own_cold'])==1
 text=(inputs/'swap.swp').read_text(encoding='cp1252')
 def token(key):
  found=re.findall(r'(?mi)^\s*'+key+r'\s*=\s*([^!\r\n]+)',text);assert len(found)==1,key;return found[0].strip()
 assert token('SWMONTH')=='1' and token('SWCSV')=='1' and token('TSTART')=='1980-03-29'
 perstep=token('FLPRINTDT').upper() in ('.TRUE.','TRUE','.T.','T');npd=int(token('NPRINTDAY'));assert (perstep and npd==1) or (not perstep and npd==4)
 path=profile/'trajectory/original/result_output.csv';raw=path.read_bytes()
 lines=[line for line in raw.decode('cp1252').splitlines() if line.strip() and not line.lstrip().startswith('*')]
 records=list(csv.DictReader(lines));dates=[datetime.strptime(row['DATETIME'],'%Y-%m-%d %H:%M:%S') for row in records];start=datetime(1980,3,29);boundary=datetime(1980,4,1)
 expected=[start,boundary] if perstep else [start+timedelta(hours=6*i) for i in range(17)]
 assert dates==expected,('Missing/extra original clock/month output',dates)
 for row in records:
  assert None not in row and all(math.isfinite(float(value.replace('D','e').replace('d','e'))) for name,value in row.items() if name!='DATETIME')
 assert boundary in dates and sum(day!=start for day in dates)==(1 if perstep else 16)
 return dict(status='ACTUAL59_ORIGINAL_CLOCK_MONTH_EVENT_AND_EXACT_ENABLED_CSV_TIMESTAMPS_PASS',actual_BUILD_sha256=q['actual_BUILD_sha256'],actual_csv_sha256=hashlib.sha256(raw).hexdigest(),actual_csv_bytes=len(raw),actual_records=len(records),initialization_records=1,actual_noninitial_records=len(records)-1,actual_month_boundary_record=boundary.isoformat(' '),expected_original_timestamps=[v.isoformat(' ') for v in expected],flprintdt=perstep,nprintday=npd,initial_biomass_not_classified_as_active_growth=True,compiler_executions=0,model_executions=0,canonical_admission=False)
