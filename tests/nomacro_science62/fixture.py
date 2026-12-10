"""Explicit synthetic small controls and two actual prescribed-history intervals.

No original saturated pressure or frozen thermal initial state is inferred.
"""
import argparse,hashlib,json
from pathlib import Path
def material(dz,porosity,solid,gas_cp):
 return dict(dz=dz,theta_r=0.,theta_s=porosity,alpha=2.,n=1.5,m=1/3,rho=1000.,rho_g=1.2,water_cp=4180.,ice_cp=2100.,gas_cp=gas_cp,background_capacity=solid,latent=333580.,tm=273.15,g=9.81,tmin=-20.,tmax=20.,saturated_reference_known=True,saturated_reference_psi_m=0.)
def small(n):
 materials=[material(.1,.45,10000.+3000*j,1010.)for j in range(n)];mass=[30.,25.][:n];temperature=[-.02,10.][:n];prior=mass[:];rows=[]
 for step in [1,2]:
  wf=([.125,.25]if step==1 else[-.125,-.25])if n==1 else([.125,.25,.125]if step==1 else[-.125,-.25,.25])
  wi=([.125]if n==1 else[.125,.125])if step==1 else([.125]if n==1 else[.125,.25]);wo=[.0625]if n==1 else[.0625,.125]
  gf=([.0001,.00005]if step==1 else[-.0002,.00005])if n==1 else([.0001,.00005,.000125]if step==1 else[-.0002,.00005,-.0001])
  gi=([.00005]if n==1 else[.00005,0.])if step==1 else([.00005]if n==1 else[.00005,.00035]);go=([.000025]if n==1 else[.000025,.000075])if step==1 else([.000025]if n==1 else[.000025,.00005])
  after=[prior[j]+wf[j]-wf[j+1]+wi[j]-wo[j]for j in range(n)]
  rows.append(dict(step=step,time=10.*step,water0=prior,water1=after,theta0=[prior[j]/(1000*materials[j]['dz'])for j in range(n)],theta1=[after[j]/(1000*materials[j]['dz'])for j in range(n)],water_face=wf,gas_face=gf,water_in=wi,water_out=wo,gas_in=gi,gas_out=go,water_source_T=[5.]*n,gas_source_T=[2.]*n,water_source_known=[True]*n,gas_source_known=[True]*n,water_boundary_T=[15.,0.],gas_boundary_T=[-5.,15.],water_boundary_known=[True,True],gas_boundary_known=[True,True],integrated_conductance=[20.]*(n-1),heat=([-200000.,500000.][:n]if step==1 else[300000.,-2000000.][:n]),boundary_heat=[0.,0.],boundary_contact=[0.,0.],boundary_contact_T=[0.,0.],boundary_heat_known=[True,True],boundary_contact_known=[True,True]));prior=after
 return dict(cells=n,role='Fully synthetic a priori liquid/gas port and thermal controls; no original hydraulic period',material=materials,initial=dict(time=0.,water=mass,theta=[mass[j]/(1000*materials[j]['dz'])for j in range(n)],temperature=temperature),forcing=rows)
def from_audit(audit):
 a=json.loads(audit.read_bytes());c=next(c for c in a['contexts']if c['original_HTTP_member']=='original-http/16372901104.zip');assert c['optimization']=='O0';q0=c['audit']['first_two_actual_intervals'][0]['actual_request'];n=len(q0['dz']);assert n==34
 mm=[material(q0['dz'][j]/100,q0['porosity'][j],10000*q0['dz'][j]*q0['solid'][j],q0['gas_cp']*1000000/1.2)for j in range(n)];rows=[];time=0.
 for row in c['audit']['first_two_actual_intervals']:
  q=row['actual_request'];time+=row['dt']*86400
  f=dict(step=row['step'],time=time,water0=[10*q['dz'][j]*q['water0'][j]for j in range(n)],water1=[10*q['dz'][j]*q['water1'][j]for j in range(n)],theta0=q['water0'],theta1=q['water1'],water_face=[10*x for x in q['water_face']],gas_face=[.01*1.2*x for x in q['gas_face']],water_in=[10*x for x in q['water_in']],water_out=[10*x for x in q['water_out']],gas_in=[.01*1.2*x for x in q['gas_in']],gas_out=[.01*1.2*x for x in q['gas_out']],water_source_T=q['water_source_t'],gas_source_T=q['gas_source_t'],water_source_known=q['water_source_available'],gas_source_known=q['gas_source_available'],water_boundary_T=q['water_boundary_t'],gas_boundary_T=q['gas_boundary_t'],water_boundary_known=q['water_boundary_available'],gas_boundary_known=q['gas_boundary_available'],integrated_conductance=[10000*x for x in q['conductance']],heat=[0.]*n,boundary_heat=[10000*x for x in q['heat_into']],boundary_contact=[10000*x for x in q['contact']],boundary_contact_T=q['contact_t'],boundary_heat_known=q['heat_available'],boundary_contact_known=q['contact_available'])
  rows.append(f)
 return dict(cells=n,role='Two exact original prescribed hydraulic/gas/heat/conductance histories with separately synthetic freezing properties, zero-gauge saturation reference and initial temperature; not a new original coupled-pressure or whole-application execution',original_HTTP_member=c['original_HTTP_member'],original_HTTP_sha256=c['original_HTTP_sha256'],original_request_member=c['actual_request_member'],original_request_sha256=c['actual_request_member_sha256'],material=mm,initial=dict(time=0.,water=rows[0]['water0'],theta=rows[0]['theta0'],temperature=[-.02]*n),forcing=rows)
def main(audit,output):
 cases=[small(1),small(2),from_audit(audit)];v=dict(schema='SCIENCE62_PROSPECTIVE_EXPLICIT_WATER_GAS_PHASE_FIXTURE_V2',cases=cases,original_audit_sha256=hashlib.sha256(audit.read_bytes()).hexdigest(),producer_implemented=False,qualified=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0);output.write_text(json.dumps(v,indent=2));print('PROSPECTIVE_EXPLICIT_CASES_PERSISTED',[x['cells']for x in cases])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--audit',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.audit,a.output)
