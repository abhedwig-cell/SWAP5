"""Pre-execution manufactured controls; no historical/field parameters."""
import copy,json,pathlib
ROOT=pathlib.Path(__file__).resolve().parents[2]
def matrix():
    base=dict(cp=2100.,tmin=-50.,tmax=50.,phase_known=1,phase_owner=1,liquid=.7,ice=9.3,t=0.,phase_temperature_known=1,k=.001,shortwave=4e6,longwave=0.,seconds=86.4,albedo=0.,emissivity=0.,sigma=5.67e-8,air_contact=0.,air_t=15.,snow=0.,rain=0.,snow_t=0.,rain_t=10.,heat=0.,sublimation=0.,retention=7/93,open_known=1,open_owner=1,snow_t_known=1,rain_t_known=1)
    names=['positive_complete_terminal_export','positive_warmer_terminal_export','positive_known_rain_and_sublimation','positive_bottom_water_and_displaced_gas','missing_atmosphere','missing_optical_properties','prior_coexistence_below_zero','no_positive_ice','second_phase_heat_owner','actual_receiver_mass_mismatch','second_soil_heat_owner','second_soil_liquid_donor_owner','cold_soil','unknown_bottom_liquid_donor','outside_caloric_energy_range','actual_prior_soil_temperature_mismatch','nonfinite_contact','unknown_active_gas_donor','nonterminal_positive_ice_output']
    status=[0,0,0,0,5201,5201,5202,5202,5201,5204,5204,5204,5204,5205,5203,5204,5201,5205,5202]
    cases=[]
    for mode,name in enumerate(names):
        c=copy.deepcopy(base)
        if mode==1:c.update(shortwave=4.2e6,k=.005)
        if mode==2:c.update(rain=.01,sublimation=.001)
        if mode==6:c['t']=-1.
        if mode==7:c['ice']=0.
        if mode==8:c['heat']=1.
        if mode==14:c['shortwave']=1e9
        if mode==18:c['shortwave']=5000.
        cases.append(dict(mode=mode,name=name,input=c,expected_status=status[mode],expected_phase_calls=int(mode not in [4,5,6,7,8,16]),expected_produced=status[mode]==0))
    return dict(schema='E52_MANUFACTURED_TERMINAL_EXPLICIT_PROSPECTIVE_COMPONENT_CASES_V1',positive=4,negative=15,not_historical_or_field_parameters=True,old_period_selections=0,excluded_pair_actual_selections=0,cases=cases)
if __name__=='__main__':
    p=ROOT/'tests/nomacro_energy52/CASES_PROSPECTIVE_V1.json';p.write_text(json.dumps(matrix(),indent=2)+chr(10),encoding='utf8',newline='\n')
