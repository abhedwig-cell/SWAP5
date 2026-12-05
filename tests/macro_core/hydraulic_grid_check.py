"""Read the existing predeclared v5 2/4/8-cell members; no model replay."""
import json
from preserve_representative import RAW
from run import sha

def main():
 out=RAW/'hydraulic-wall-grid-comparison-302';out.mkdir(exist_ok=False)
 result=dict(scope='Predeclared .001day .1cmpulse in the same10cmcolumn; four time pieces,2/4/8cells. Integrated-stock comparison only, no universal order or field-equivalence claim.',operator='hydraulic-potential-wall-v5',criterion_cm=.001,variants={},complete=False)
 for opt in ('O0','O2'):
  base=RAW/('hydraulic-wall-representative-'+opt+'-292')/'result.json';d=json.loads(base.read_text())
  assert d['complete']and d['hydraulic_potential_wall']
  stocks={2:d['integrated_endpoint_stocks']['refine-4-2']};receipts={'2':sha(base)}
  for nodes in (4,8):
   p=RAW/('hydraulic-wall-grid'+str(nodes)+'-'+opt+'-301')/'result.json';d=json.loads(p.read_text());assert d['complete']and d['hydraulic_potential_wall']
   run=d['runs']['grid-'+str(nodes)];assert run['returncode']==0 and run['seconds']<=20
   line=next(x for x in run['stdout'].splitlines()if x.strip().startswith('PRIORITY04_REFINED_STATE '));v=line.split();assert [int(x)for x in v[1:3]]==[4,nodes]
   stocks[nodes]=[float(x)for x in v[3:5]];receipts[str(nodes)]=sha(p)
   body=p.parent/'grid-final.bin';assert sha(body)==d['files'][body.name]['sha256']
   if opt=='O2':
    old=json.loads((RAW/('hydraulic-wall-grid'+str(nodes)+'-O0-301')/'result.json').read_text());assert d['files']==old['files']
  differences={nodes:max(abs(x-y)for x,y in zip(stock,stocks[8]))for nodes,stock in stocks.items()};assert max(differences.values())<=.001
  result['variants'][opt]=dict(integrated_matrix_macro_stocks_cm=stocks,differences_from_eight_cells_cm=differences,receipt_sha256=receipts)
 assert result['variants']['O0']['integrated_matrix_macro_stocks_cm']==result['variants']['O2']['integrated_matrix_macro_stocks_cm']
 result.update(complete=True,all_native_O0_O2_exact=True,canonical_admitted=False,full_macro_goal_achieved=False)
 (out/'result.json').write_text(json.dumps(result,indent=2)+'\n');print('HYDRAULIC_WALL_PREDECLARED_GRID_PASS',result['variants']['O0']['differences_from_eight_cells_cm'])

if __name__=='__main__':main()
