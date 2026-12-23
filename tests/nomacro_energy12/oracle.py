"""Independent constrained solution using the unchanged E08 residual operator."""
from pathlib import Path
from decimal import Decimal as D,localcontext
import importlib.util
ROOT=Path(__file__).resolve().parents[2]
s=importlib.util.spec_from_file_location('E08_residual_reference',ROOT/'reference/soil-energy08/oracle.py');ref=importlib.util.module_from_spec(s);s.loader.exec_module(ref)
def solve(case,target):
 with localcontext() as ctx:
  ctx.prec=100;n=len(case['dz']);assert n>=2
  target=ref.exact(target);assert target.is_finite() and target>=0
  assert case['heat_into'][0]==0 and case['contact'][0]==0
  def residual(t):return list(map(D,ref.solve(case,t)['cell_residual']))
  zero=[target]+[D(0)]*(n-1);base=residual(zero)
  columns=[]
  for j in range(1,n):
   probe=zero.copy();probe[j]=D(1);columns.append([v-b for v,b in zip(residual(probe),base)])
  a=[[columns[j-1][i] for j in range(1,n)] for i in range(1,n)];b=[-v for v in base[1:]]
  # Independent dense pivoted elimination, no production tri-diagonal arrays.
  for j in range(n-1):
   pivot=max(range(j,n-1),key=lambda i:abs(a[i][j]));assert a[pivot][j]!=0
   a[j],a[pivot]=a[pivot],a[j];b[j],b[pivot]=b[pivot],b[j]
   for i in range(j+1,n-1):
    factor=a[i][j]/a[j][j]
    for k in range(j,n-1):a[i][k]-=factor*a[j][k]
    b[i]-=factor*b[j]
  x=[D(0)]*(n-1)
  for i in reversed(range(n-1)):x[i]=(b[i]-sum((a[i][j]*x[j] for j in range(i+1,n-1)),D(0)))/a[i][i]
  t=[target]+x
  if any(v<0 for v in t):raise ValueError('Constrained solution outside liquid-only domain')
  # The old observer intentionally converts observed temperatures to binary64.
  # Keep the new reference solution at100 digits by applying its independently
  # probed affine residual, rather than rounding it through that observer.
  balance=[base[i]+sum((columns[j][i]*x[j] for j in range(n-1)),D(0)) for i in range(n)]
  assert max(map(abs,balance[1:]))<D('1e-75')
  return dict(temperature=[str(v) for v in t],reaction_J_cm2=str(balance[0]),other_cell_residual_J_cm2=[str(v) for v in balance[1:]],precision_digits=100,reference='E12 constrained E08 residual operator; independent dense pivoted solve',whole_SWAP_energy_qualified=False)

