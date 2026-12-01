"""Experimental closed common stock/history path; no production provider."""
from dataclasses import dataclass, asdict, replace
import hashlib
import hmac
import json
import math
import secrets

from science03_contact_memory import Problem, Patch, encoded, digest


@dataclass(frozen=True)
class Hydraulics:
    retention_slope: float = .1
    macro_area: float = .2
    base_head: float = 0.
    conductivity: float = .01
    contact_coefficient: float = .067


@dataclass(frozen=True)
class Policy:
    atol: float = 1e-11
    event_time_tolerance: float = 1e-12
    max_evaluations: int = 20000


@dataclass(frozen=True)
class State:
    time: float
    matrix: float
    macro: float
    transfer: float
    patches: tuple[Patch, ...]
    revision: int = 0


@dataclass(frozen=True)
class Proposal:
    session: str
    sequence: int
    base: str
    physics: str
    end: float
    state: State
    diagnostics: dict
    seal: str = ''


class WorkLimit(RuntimeError):
    pass


class Model:
    def __init__(self, problem: Problem, hydraulic: Hydraulics, matrix: float, macro: float,
                 wall_height=None, soil=None, sorption_cap=None):
        problem.validate()
        p = problem.parameters
        if not (p.theta_r*p.depth <= matrix < p.theta_s*p.depth and macro > 0):
            raise ValueError('Initial stock bounds')
        if not all(math.isfinite(x) for x in asdict(hydraulic).values()):
            raise ValueError('Nonfinite hydraulics')
        if not (hydraulic.retention_slope > 0 and hydraulic.macro_area > 0 and
                hydraulic.conductivity >= 0 and hydraulic.contact_coefficient >= 0):
            raise ValueError('Hydraulics bounds')
        initial_head = (matrix/p.depth-p.theta_s)/hydraulic.retention_slope
        if soil is None and hydraulic.contact_coefficient*math.sqrt(-initial_head) > 1:
            raise ValueError('Outside supported contact multiplier')
        self.problem, self.hydraulic = problem, hydraulic
        self.soil = soil
        if sorption_cap is not None and not (math.isfinite(sorption_cap) and sorption_cap > 0):
            raise ValueError('Sorption peak cap')
        self.sorption_cap = sorption_cap
        if soil is not None and (p.theta_s != soil.theta_s or p.theta_r != soil.theta_r):
            raise ValueError('Soil/stock parameter mismatch')
        if wall_height is not None and not (math.isfinite(wall_height) and wall_height > 0):
            raise ValueError('Wall height')
        self.wall_height = wall_height
        self.initial_matrix, self.total = matrix, matrix+macro
        self.limit = min(p.theta_s*p.depth, self.total)

    def identity(self):
        return dict(problem=asdict(self.problem), hydraulics=asdict(self.hydraulic),
                    initial_matrix=self.initial_matrix, total=self.total, wall_height=self.wall_height,
                    soil=None if self.soil is None else self.soil.identity(),
                    sorption_cap=self.sorption_cap)

    def initial(self):
        return self.at_time(State(0., self.initial_matrix, self.total-self.initial_matrix,
                                  0., tuple(Patch() for _ in self.problem.walls)), 0.)

    def at_time(self, state, time):
        p = self.problem.parameters
        patches = []
        for old, wall in zip(state.patches, self.problem.walls):
            if self.wall_height is not None:
                threshold = self.total-self.hydraulic.macro_area*wall.position*self.wall_height
                if state.matrix >= threshold:
                    patches.append(Patch())
                else:
                    s0 = p.smax*((p.theta_s-self.initial_matrix/p.depth)/(p.theta_s-p.theta_r))**p.alpha
                    patches.append(Patch(True, 0, time, s0, p.wall_to_matrix*s0*math.sqrt(time)))
                continue
            active = next((i for i, (on, off) in enumerate(wall.contacts) if on <= time < off), -1)
            if active < 0:
                patches.append(Patch())
            else:
                if old.wet and old.event == active:
                    s0 = old.initial_sorptivity
                else:
                    # Called only at exact event boundaries by the path owner.
                    if time != wall.contacts[active][0]:
                        raise ValueError('Missing event history')
                    s0 = p.smax*((p.theta_s-state.matrix/p.depth)/(p.theta_s-p.theta_r))**p.alpha
                age = time-wall.contacts[active][0]
                patches.append(Patch(True, active, age, s0, p.wall_to_matrix*s0*math.sqrt(age)))
        return replace(state, time=time, patches=tuple(patches))

    def validate(self, state):
        values = (state.time, state.matrix, state.macro, state.transfer)
        if not all(math.isfinite(x) for x in values) or state.time < 0:
            raise ValueError('Nonfinite state/time')
        if type(state.revision) is not int or state.revision < 0:
            raise ValueError('Revision')
        if not (self.initial_matrix <= state.matrix <= self.limit and state.macro >= 0):
            raise ValueError('Stock bounds')
        if abs(state.matrix+state.macro-self.total) > 2e-15:
            raise ValueError('Total stock')
        if abs(state.transfer-(state.matrix-self.initial_matrix)) > 2e-15:
            raise ValueError('Transfer ledger')
        if len(state.patches) != len(self.problem.walls):
            raise ValueError('Patch layout')
        expected = self.at_time(state, state.time)
        for patch, check in zip(state.patches, expected.patches):
            if patch != check or not all(math.isfinite(x) for x in
                    (patch.age, patch.initial_sorptivity, patch.theoretical_theta)):
                raise ValueError('Patch consistency')
            if not (0 <= patch.initial_sorptivity <= self.problem.parameters.smax):
                raise ValueError('S0 bounds')

    def native(self, state):
        self.validate(state)
        body = encoded(dict(identity=self.identity(), state=asdict(state)))
        return b'S3P00001'+hashlib.sha256(body).digest()+body

    def restore(self, payload):
        if len(payload) < 40 or len(payload) > 4000000 or payload[:8] != b'S3P00001':
            raise ValueError('Path native format')
        if hashlib.sha256(payload[40:]).digest() != payload[8:40]:
            raise ValueError('Path checksum')
        document = json.loads(payload[40:])
        if set(document) != {'identity', 'state'} or digest(document['identity']) != digest(self.identity()):
            raise ValueError('Path physical identity')
        item = document['state']
        state = State(**dict(item, patches=tuple(Patch(**p) for p in item['patches'])))
        self.validate(state)
        return state

    def advance(self, old, end, policy=Policy()):
        self.validate(old)
        if not math.isfinite(end) or end <= old.time:
            raise ValueError('Path time order')
        if not (math.isfinite(policy.atol) and policy.atol > 0 and
                math.isfinite(policy.event_time_tolerance) and policy.event_time_tolerance > 0 and
                type(policy.max_evaluations) is int and policy.max_evaluations > 0):
            raise ValueError('Integration policy')
        p, h = self.problem.parameters, self.hydraulic
        evaluations = rejected = accepted = 0
        events = []
        state = old
        boundaries = sorted({end} | {t for w in self.problem.walls for pair in w.contacts
                                     for t in pair if old.time < t < end})
        pending = list(boundaries)
        while pending:
            finish = pending.pop(0)
            start = state.time
            segment_end = finish
            ages = tuple(patch.age for patch in state.patches)
            bound = self.limit
            if self.wall_height is not None:
                bound = min([bound]+[self.total-h.macro_area*w.position*self.wall_height
                                     for w, patch in zip(self.problem.walls, state.patches) if patch.wet])

            def rhs(u, matrix):
                nonlocal evaluations
                evaluations += 1
                if evaluations > policy.max_evaluations:
                    raise WorkLimit('Declared common-path RHS evaluation limit')
                # Smooth continuation only for event localization; never committed past the bound.
                theta = min(max(matrix/p.depth, p.theta_r), p.theta_s)
                macro = max(self.total-matrix, 0.)
                hm = (theta-p.theta_s)/h.retention_slope
                hw = h.base_head+macro/h.macro_area
                darcy = h.conductivity*(1-h.contact_coefficient*math.sqrt(-hm))*max(hw-hm, 0.)
                if self.soil is not None:
                    hm, conductivity = self.soil.from_theta(theta)
                    factor = 1-(1-self.soil.parallel)*((p.theta_s-theta)/(p.theta_s-p.theta_r))**p.alpha
                    darcy = h.conductivity*conductivity*factor*max(hw-hm, 0.)
                transformed = 0.
                for patch, wall, age0 in zip(state.patches, self.problem.walls, ages):
                    if not patch.wet:
                        continue
                    age = u*u if self.wall_height is not None else age0+u*u
                    reference = p.theta_s+p.wall_to_matrix*patch.initial_sorptivity*math.sqrt(age)
                    sorptivity = p.smax*((reference-theta)/(p.theta_s-p.theta_r))**p.alpha
                    ratio = u/math.sqrt(age) if age > 0 else 1.
                    phi = p.depth*p.wall_to_matrix*sorptivity*ratio
                    if self.sorption_cap is not None:
                        phi = min(phi, 2*u*self.sorption_cap*p.depth)
                    transformed += wall.weight*max(phi, 2*u*darcy)
                return transformed

            def rk(u, matrix, step):
                k1 = rhs(u, matrix)
                k2 = rhs(u+step/2, matrix+step*k1/2)
                k3 = rhs(u+step/2, matrix+step*k2/2)
                k4 = rhs(u+step, matrix+step*k3)
                return matrix+step*(k1+2*k2+2*k3+k4)/6

            origin = 0. if self.wall_height is not None else start
            u = math.sqrt(start) if self.wall_height is not None else 0.
            top = math.sqrt(finish-origin)
            step = (top-u)/4
            matrix = state.matrix
            while u < top and matrix < bound:
                step = min(step, top-u)
                if step <= 0 or u+step == u:
                    raise RuntimeError('Common-path step underflow')
                full = rk(u, matrix, step)
                half = rk(u, matrix, step/2)
                fine = rk(u+step/2, half, step/2)
                error = abs(fine-full)/15
                if error > policy.atol:
                    rejected += 1
                    step *= max(.1, .8*(policy.atol/error)**.2)
                    continue
                if fine >= bound:
                    lo, hi = 0., step
                    event_error = math.inf
                    for _ in range(64):
                        mid = (lo+hi)/2
                        a = rk(u, matrix, mid/2)
                        value = rk(u+mid/2, a, mid/2)
                        event_error = value-bound
                        if value < bound:
                            lo = mid
                        else:
                            hi = mid
                        if (u+hi)**2-(u+lo)**2 <= policy.event_time_tolerance:
                            break
                    else:
                        raise WorkLimit('Common-path event bisection limit')
                    hit = origin+(u+(lo+hi)/2)**2
                    wall_event = bound < self.limit
                    events.append(dict(time=hit,
                                       kind='WALL_DRY' if wall_event else ('SATURATION' if self.limit == p.theta_s*p.depth else 'EMPTY'),
                                       localization_stock_error=event_error,
                                       time_bracket=(u+hi)**2-(u+lo)**2))
                    matrix = bound
                    if wall_event:
                        segment_end = hit
                        pending.insert(0, finish)
                    accepted += 1
                    break
                matrix = fine
                u += step
                accepted += 1
                step *= 2 if error == 0 else min(2., max(.5, .9*(policy.atol/error)**.2))
            state = self.at_time(replace(state, matrix=matrix, macro=self.total-matrix,
                                        transfer=matrix-self.initial_matrix), segment_end)
        state = replace(state, revision=old.revision+1)
        self.validate(state)
        return state, dict(evaluations=evaluations, rejected_substeps=rejected,
                           accepted_substeps=accepted, events=events,
                           integrated_exchange=state.matrix-old.matrix,
                           matrix_increment=state.matrix-old.matrix,
                           macro_increment=state.macro-old.macro)


class Store:
    def __init__(self, model, state=None):
        self.model, self.state = model, model.initial() if state is None else state
        model.validate(self.state)
        self.session = secrets.token_hex(16)
        self.key = secrets.token_bytes(32)
        self.sequence, self.retired = 0, set()

    def propose(self, end, policy=Policy()):
        candidate, info = self.model.advance(self.state, end, policy)
        self.sequence += 1
        proposal = Proposal(self.session, self.sequence, digest(asdict(self.state)),
                            digest(self.model.identity()), end, candidate, info)
        return replace(proposal, seal=hmac.new(self.key, encoded(asdict(proposal)), hashlib.sha256).hexdigest())

    def check(self, proposal):
        if proposal.sequence in self.retired:
            raise ValueError('Retired path proposal')
        if type(proposal.sequence) is not int or not 1 <= proposal.sequence <= self.sequence:
            raise ValueError('Unknown path proposal')
        if proposal.session != self.session or proposal.base != digest(asdict(self.state)):
            raise ValueError('Foreign or stale path proposal')
        expected = hmac.new(self.key, encoded(asdict(replace(proposal, seal=''))), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(proposal.seal, expected):
            raise ValueError('Altered path proposal')
        if proposal.physics != digest(self.model.identity()):
            raise ValueError('Changed path physics')
        if proposal.end != proposal.state.time:
            raise ValueError('Wrong path end')
        self.model.validate(proposal.state)

    def reject(self, proposal):
        self.check(proposal)
        self.retired.add(proposal.sequence)

    def commit(self, proposal):
        self.check(proposal)
        self.state = proposal.state
        self.retired.add(proposal.sequence)
        return proposal.diagnostics
