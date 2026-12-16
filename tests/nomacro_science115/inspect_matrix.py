"""Independent matrix/IEEE/source reconstruction; no compiled model is called."""
import argparse,json,math,re,struct,sys
from decimal import Decimal as D,localcontext
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import git,H
from tests.nomacro_science115.prepare import J

def inspect_bytes(q,raw,text,sdk_sources,actor):
 assert q['actual_SIGFPE_observed'] and q['after_original_task1_marker_observed'] and q['neutral_observer_compiles']==q['actual_links']==q['diagnostic_model_children']==1;assert len(raw)==q['matrix_stream']['bytes'] and H(raw)==q['matrix_stream']['sha256'];offset=0;rows=[]
 while offset<len(raw):
  start=offset;magic,n,call,nodes,t,dt=struct.unpack_from('<8sqqqdd',raw,offset);assert magic==b'S5G11501' and call==len(rows)+1 and 0<n<=nodes<=5000;offset+=48;groups={};bits={}
  for name,count in [('A',n),('B',n),('C',n),('R',n),('h',nodes),('theta',nodes),('thetm1',nodes),('k',nodes),('dimoca',nodes),('kmean',nodes+1),('ports',8)]:
   body=raw[offset:offset+8*count];groups[name]=struct.unpack('<'+str(count)+'d',body);bits[name]=struct.unpack('<'+str(count)+'Q',body);offset+=8*count
  bad={k:[dict(index=i+1,word_hex=hex(bits[k][i]),classification='NaN' if math.isnan(v) else '+Inf' if v>0 else '-Inf') for i,v in enumerate(values) if not math.isfinite(v)] for k,values in groups.items() if any(not math.isfinite(v) for v in values)};rows.append(dict(call=call,n=n,nodes=nodes,t=t,dt=dt,bad=bad,groups=groups,offset=start,bytes=offset-start))
 assert offset==len(raw) and len(rows)==316;assert all(not r['bad'] for r in rows[:-1]);a,b=rows[-2:];assert (a['n'],b['n'],a['nodes'],b['nodes'])==(33,33,34,34) and a['t']==b['t']==37262 and a['dt']==b['dt']==0.04
 assert set(b['bad'])=={'B','R','theta','dimoca'} and all([x['index'] for x in b['bad'][k]]==list(range(1,14)) for k in b['bad']);assert math.isinf(b['groups']['B'][0]) and math.isinf(b['groups']['R'][0])
 # Reconstruct the literal scalar Thomas algorithm independently from recorded
 # inputs. Python binary64 separate operations are not a Fortran model replay.
 g=a['groups'];n=a['n'];u=[0.0]*n;gam=[0.0]*n;bet=g['B'][0];assert abs(bet)>=0.3e-37;u[0]=g['R'][0]/bet
 for i in range(1,n):gam[i]=g['C'][i-1]/bet;bet=g['B'][i]-g['A'][i]*gam[i];assert abs(bet)>=0.3e-37;u[i]=(g['R'][i]-g['A'][i]*u[i-1])/bet
 for i in range(n-2,-1,-1):u[i]=u[i]-gam[i+1]*u[i+1]
 match=re.search(r'(?mi)^\s*MAXBACKTR\s*=\s*(\d+)',text);assert match and int(match[1])==10;factor=1.0
 for _ in range(9):factor=factor/3.0
 heads=[g['h'][i]-factor*u[i] for i in range(n)];exact=[struct.pack('<d',x)==struct.pack('<d',y) for x,y in zip(heads,b['groups']['h'])];assert all(exact),'Actual final trial differs from independent original10-backtrack reconstruction'
 source=sdk_sources['build/swap-selected/MOD_MvG_functions.f90'].decode('cp1252');assert 'wcr(node) + wcsMINwcr(node)*dexp(alfamg(node)*head)' in source and 'moiscap = alfamg(node)*wcsMINwcr(node)*dexp(alfamg(node)*head)' in source
 matrix_source=sdk_sources['build/swap-selected/tridag.f90'].decode('cp1252');assert 'u(1) = r(1) / bet' in matrix_source and 'bet  = b(1)' in matrix_source
 start=re.search(r'(?mi)^\s*ORES\s+OSAT\s+ALFA\s+ALFAW[^\n]*\n',text);assert start;fields=text[start.end():].splitlines()[0].split();wcr,wcs,alpha=map(float,fields[:3]);assert wcr==0.02 and wcs==0.433878 and alpha==0.021645
 with localcontext() as ctx:
  ctx.prec=100;argument=D.from_float(alpha)*D.from_float(heads[0]);water=D.from_float(wcr)+(D.from_float(wcs)-D.from_float(wcr))*argument.exp();capacity=D.from_float(alpha)*(D.from_float(wcs)-D.from_float(wcr))*argument.exp();limit=D.from_float(sys.float_info.max);assert water>limit and capacity>limit
  formula=dict(actual_first_head_cm=heads[0],source_bound_alpha_per_cm=alpha,exponent=str(argument),independent_Gardner_water=str(water),independent_Gardner_capacity=str(capacity),binary64_maximum=str(limit),both_exceed_binary64_range=True)
 result=dict(status='ACTUAL_ORIGINAL_GARDNER_NEWTON_BACKTRACK_EXHAUSTION_EXPONENTIAL_OVERFLOW_AND_INF_OVER_INF_CHAIN_RECONSTRUCTED',actual_reader_source=actor,actual_observer_source=q['actual_source'],actual_matrix_stream_sha256=H(raw),matrix_entries=316,all_prior315_matrix_and_recorded_public_context_entries_finite=True,first_nonfinite_entry=dict(call=b['call'],time=b['t'],dt=b['dt'],unknowns=b['n'],bad_fields=b['bad']),actual_last_ten_backtrack_Newton_heads_exact_reconstructed=33,first_head_before_cm=g['h'][0],first_original_Newton_correction_cm=u[0],actual_last_factor=factor,independent_formula=formula,first_invalid_arithmetic_consistent_with_recorded_original_TRIDAG_R1_over_B1=True,upstream_overflow_before_invalid_division=True,numerical_failure='Original backtracking budget exhausts with a nonfinite trial and proceeds into the next Newton matrix; original exponential water/capacity then feed Inf/Inf',proposed_correction='Reject nonfinite trials through existing rollback and timestep reduction; never clip pressure, replace Gardner law or increase budgets',new_B1_thermal_defect_established=False,new_physical_qualification=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',source_files={p:H(sdk_sources[p]) for p in ['build/swap-selected/MOD_MvG_functions.f90','build/swap-selected/headcalc.f90','build/swap-selected/tridag.f90']},original_failure_role_preserved=True,model_executions=0,compiler_executions=0,excluded_pair_actual_selections=0)
 return result

def inspect(rawdir,cache,out):
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
 q=json.loads((rawdir/'MATRIX_OBSERVATION115.json').read_bytes());raw=(rawdir/'original-case/tridag-entries115.bin').read_bytes()
 m=json.loads((cache/'MATERIALIZATION115.json').read_bytes());sources={}
 for name in ['build/swap-selected/MOD_MvG_functions.f90','build/swap-selected/headcalc.f90','build/swap-selected/tridag.f90']:
  sources[name]=(J/name).read_bytes();assert H(sources[name])==m['sdk_provider_files'][name]
 r=inspect_bytes(q,raw,(cache/'case/swap.swp').read_text(encoding='cp1252'),sources,actor)
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 out.write_text(json.dumps(r,indent=2,allow_nan=False)+'\n');print(json.dumps(dict(status=r['status'],entries=316,exact_reconstructed_heads=33,first_nonfinite_call=316)));return r

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--raw',type=Path,required=True);p.add_argument('--cache',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();inspect(a.raw,a.cache,a.output)
