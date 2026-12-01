"""Constitutive wall-memory experiment, separate from the production runtime.

Fixed reference volume, continuously wet material patch born at b:
  B(t) = S0 integral_b^t Gamma(s) d sqrt(s-b).
Piecewise affine geometry epochs integrate exactly. This module owns only the
geometry history; water, contact topology and coupled solves remain external.
No fixed-geometry monotonicity/root certificate is inherited.
"""
from dataclasses import dataclass
import hashlib
import json
import math


@dataclass(frozen=True)
class Geometry:
    # Gamma is the full wall/reference-volume coefficient, not actual water.
    nodes: tuple[tuple[float,float],...]

    def validate(self):
        if not self.nodes or len(self.nodes)>20001:raise ValueError('Geometry history length')
        previous=-1.0
        for t,g in self.nodes:
            if not(math.isfinite(t) and math.isfinite(g) and t>=0 and g>=0 and t>previous):
                raise ValueError('Geometry history bounds/order')
            previous=t
        if self.nodes[0][0]!=0:raise ValueError('Missing geometry origin')

    def extend(self,end,gamma,*,max_epochs=20000):
        self.validate()
        if len(self.nodes)>max_epochs:raise ValueError('Geometry work budget exhausted')
        result=Geometry(self.nodes+((end,gamma),))
        result.validate()
        return result

    def reference(self,birth,s0,end,*,max_epochs=20000):
        self.validate()
        if not all(math.isfinite(x) for x in (birth,s0,end)) or not(0<=birth<=end<=self.nodes[-1][0] and s0>=0):
            raise ValueError('Reference interval/initial sorptivity')
        terms=[];work=0
        for (t0,g0),(t1,g1) in zip(self.nodes,self.nodes[1:]):
            if t0>=end:break
            if t1<=birth:continue
            work+=1
            if work>max_epochs:raise ValueError('Geometry work budget exhausted')
            left=max(t0,birth);right=min(t1,end)
            u0=math.sqrt(left-birth);u1=math.sqrt(right-birth)
            slope=(g1-g0)/(t1-t0)
            # Stable increment, including age zero. Integrate in u=sqrt(age).
            du=(right-left)/(u1+u0) if right>left else 0.0
            # Gamma(left) + slope*(u^2-u0^2), integrated du.
            # Avoid cancellation of large birth-relative intercepts.
            gl=g0+slope*(left-t0)
            part=du*(gl+slope*du*(u1+2*u0)/3)
            if part < -1e-14:raise ValueError('Negative geometry integral')
            terms.append(max(0.0,part))
        return s0*math.fsum(terms),work

    def native(self):
        self.validate()
        body=json.dumps({'nodes':self.nodes},sort_keys=True,separators=(',',':'),allow_nan=False).encode()
        return b'S3G00001'+hashlib.sha256(body).digest()+body

    @classmethod
    def restore(cls,data):
        if len(data)<40 or len(data)>2000000 or data[:8]!=b'S3G00001':raise ValueError('Geometry native header/length')
        body=data[40:]
        if hashlib.sha256(body).digest()!=data[8:40]:raise ValueError('Geometry native checksum')
        document=json.loads(body)
        if set(document)!={'nodes'}:raise ValueError('Geometry native fields')
        result=cls(tuple(tuple(x) for x in document['nodes']))
        result.validate()
        if result.native()!=data:raise ValueError('Noncanonical geometry native')
        return result
