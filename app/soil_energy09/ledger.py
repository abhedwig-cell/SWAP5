"""Independent physical acceptance ledger; no temperature solve or model I/O."""
import copy
import hashlib
import json
import math
from decimal import Decimal as D, localcontext

LIMIT = D('1e-9')
MATERIAL = ('dz', 'porosity', 'solid', 'water_cp', 'gas_cp', 'reference')
SCHEMA = 'SWAP5_ENERGY09_CUMULATIVE_V1'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def number(value):
    require(type(value) in (float, int) and math.isfinite(value), 'Nonfinite energy datum')
    return D.from_float(float(value))


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()).hexdigest()


def seal(body):
    return dict(body=body, sha256=digest(body))


def restore(state):
    require(type(state) is dict and set(state) == {'body', 'sha256'}, 'Missing cumulative energy origin')
    body = state['body']
    require(state['sha256'] == digest(body) and body['schema'] == SCHEMA, 'Cumulative energy origin changed')
    require(type(body['frames']) is int and body['frames'] > 0, 'Invalid cumulative frame count')
    for key in ('initial_stock', 'external_energy', 'final_stock', 'max_prefix'):
        require(D(body[key]).is_finite(), 'Nonfinite cumulative energy origin')
    require(abs(D(body['final_stock'])-D(body['initial_stock'])-D(body['external_energy'])) <= LIMIT,
            'Accepted cumulative energy origin does not close')
    require(D(0) <= D(body['max_prefix']) <= LIMIT, 'Accepted prefix limit exceeded')
    return copy.deepcopy(body)


def advance(state, time, duration, request, result):
    """Return a new sealed ledger. A failure cannot mutate the accepted argument."""
    with localcontext() as ctx:
        ctx.prec = 100
        return _advance(state, time, duration, request, result)


def _advance(state, time, duration, c, r):
    require(math.isfinite(time) and math.isfinite(duration) and duration > 0, 'Invalid energy clock')
    require(r.get('status') == 0 and r.get('produced') is True, 'No accepted thermal candidate')
    require(not any(c.get(k, False) for k in ('phase_change_active', 'vapor_active', 'snow_active', 'macro_active', 'mechanical_active')), 'Unsupported energy domain')
    n = len(c['dz'])
    require(n > 0 and len(r['temperature']) == n, 'Invalid thermal extent')
    def vector(key, size):
        require(len(c[key]) == size, 'Invalid energy vector: '+key)
        return [number(v) for v in c[key]]
    v = {k: vector(k, n) for k in ('dz','porosity','solid','water0','water1','temperature0','water_in','water_out','gas_in','gas_out','water_source_t','gas_source_t')}
    v.update({k: vector(k, n+1) for k in ('water_face','gas_face')})
    v['conductance'] = vector('conductance', n-1)
    v.update({k: vector(k, 2) for k in ('water_boundary_t','gas_boundary_t','heat_into','contact','contact_t')})
    for k in ('water_source_available','gas_source_available','water_boundary_available','gas_boundary_available','heat_available','contact_available'):
        require(len(c[k]) == (n if 'source' in k else 2) and all(type(x) is bool for x in c[k]), 'Invalid availability: '+k)
    reference=number(c['reference']);cw=number(c['water_cp']);cg=number(c['gas_cp'])
    require(cw > 0 and cg > 0, 'Invalid phase capacities')
    new=[number(x) for x in r['temperature']];old=v['temperature0']
    require(all(x >= 0 for x in new+old), 'Outside liquid-only temperature domain')
    require(all(c['heat_available']), 'Unknown boundary energy')
    require(all(x >= 0 for x in v['contact']+v['conductance']), 'Negative thermal contact')
    for side in range(2):
        require(v['contact'][side] == 0 or c['contact_available'][side], 'Unknown reservoir')
    material={k:copy.deepcopy(c[k]) for k in MATERIAL}
    previous=restore(state) if state is not None else None
    if previous:
        require(abs(time-previous['end']) <= 1e-8, 'Discontinuous cumulative clock')
        require(c['temperature0'] == previous['temperature'] and c['water0'] == previous['water'], 'Discontinuous cumulative physical state')
        require(material == previous['material'], 'Cumulative control volume changed')
    def stock(water, temperature):
        return [v['dz'][i]*(v['solid'][i]+cw*water[i]+cg*(v['porosity'][i]-water[i]))*(temperature[i]-reference) for i in range(n)]
    u0=stock(v['water0'],old);u1=stock(v['water1'],new)
    for i in range(n):
        require(v['dz'][i] > 0 and v['solid'][i] >= 0 and 0 <= v['water0'][i] <= v['porosity'][i] <= 1 and 0 <= v['water1'][i] <= v['porosity'][i], 'Invalid soil inventory')
        change=v['dz'][i]*(v['water1'][i]-v['water0'][i])
        for phase in ('water','gas'):
            incoming=v[phase+'_in'][i];outgoing=v[phase+'_out'][i];face=v[phase+'_face']
            require(incoming >= 0 and outgoing >= 0, 'Negative gross phase transfer')
            require(incoming == 0 or c[phase+'_source_available'][i], 'Unknown external donor')
            expected=change if phase == 'water' else -change
            scale=max(D('1e-300'),v['dz'][i]*(v['water0'][i]+v['water1'][i]),abs(face[i])+abs(face[i+1])+incoming+outgoing)
            require(abs(expected-(face[i]-face[i+1]+incoming-outgoing)) <= min(D('1e-10'),D(128)*(D(2)**-52)*scale), 'Phase volume imbalance')
    conductive=[v['heat_into'][0]+v['contact'][0]*(v['contact_t'][0]-new[0]),
                *[k*(new[i]-new[i+1]) for i,k in enumerate(v['conductance'])],
                -v['heat_into'][1]-v['contact'][1]*(v['contact_t'][1]-new[-1])]
    external=[D(0)]*n;faces={}
    for phase,cp in (('water',cw),('gas',cg)):
        energy=[]
        for j,amount in enumerate(v[phase+'_face']):
            if amount == 0: energy.append(D(0));continue
            if j == 0 and amount > 0:
                require(c[phase+'_boundary_available'][0], 'Unknown top donor');donor=v[phase+'_boundary_t'][0]
            elif j == n and amount < 0:
                require(c[phase+'_boundary_available'][1], 'Unknown bottom donor');donor=v[phase+'_boundary_t'][1]
            else: donor=new[max(0,min(n-1,j-1 if amount > 0 else j))]
            energy.append(cp*amount*(donor-reference))
        faces[phase]=energy
        for i in range(n):
            external[i]+=energy[i]-energy[i+1]+cp*(v[phase+'_in'][i]*(v[phase+'_source_t'][i]-reference)-v[phase+'_out'][i]*(new[i]-reference))
    for i in range(n):external[i]+=conductive[i]-conductive[i+1]
    storage=[b-a for a,b in zip(u0,u1)];residual=[a-b for a,b in zip(storage,external)]
    require(max(map(abs,residual)) <= LIMIT and abs(sum(residual,D(0))) <= LIMIT, 'Physical local or column energy imbalance')
    for key,expected in dict(storage=storage,external=external,residual=residual,conductive=conductive,**faces).items():
        require(len(r[key]) == len(expected) and all(abs(number(a)-b) <= LIMIT for a,b in zip(r[key],expected)), 'Reported energy ledger differs: '+key)
    initial=D(previous['initial_stock']) if previous else sum(u0,D(0))
    accumulated=(D(previous['external_energy']) if previous else D(0))+sum(external,D(0))
    final=sum(u1,D(0));prefix=abs(final-initial-accumulated)
    require(prefix <= LIMIT, 'Cumulative energy imbalance')
    if previous:require(sum(u0,D(0)) == D(previous['final_stock']), 'Cumulative stock discontinuity')
    return seal(dict(schema=SCHEMA,initial_stock=str(initial),external_energy=str(accumulated),final_stock=str(final),
                     max_prefix=str(max(prefix,D(previous['max_prefix']) if previous else D(0))),
                     start=previous['start'] if previous else time,end=time+duration,frames=(previous['frames'] if previous else 0)+1,
                     material=material,temperature=copy.deepcopy(r['temperature']),water=copy.deepcopy(c['water1'])))
