"""Extend only the explicit corrected route to positive original Rutter capture."""
from app.soil_energy22.render_interception import source as prior_source
from app.soil_energy24.render_original import transform
def source():
 body,parent=prior_source()
 result,inverse=transform(body,[
  ('(sw_inter /= 1 .AND. sw_inter /= 2)','(sw_inter /= 1 .AND. sw_inter /= 2 .AND. sw_inter /= 3)',1),
  ('merge(0.d0,small,sw_inter == 1 .OR. sw_inter == 2)','merge(0.d0,small,sw_inter == 1 .OR. sw_inter == 2 .OR. sw_inter == 3)',1)],
  'Named E24 Rutter positive interception routing; original equations and E22 profile remain literal')
 inverse.update(parent_instantaneous=parent,model='finite-rutter-no-positive-loss-floor-energy24-v1',default_original_provider_changed=False,original_Rutter_evaporation_and_stock_equations_changed=False)
 return result,inverse
