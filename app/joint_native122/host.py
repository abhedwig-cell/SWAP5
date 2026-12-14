"""Explicit original E112 native preparation and publication retry controller.

The original daily loop and SCIENCE116 recovery body are mechanically composed
with narrow hooks and complete inverses. Default runtime dispatch stays literal.
"""
import ast
import copy
import hashlib
import json
from pathlib import Path
import textwrap
from app.coupled_recovery116.host import CoupledRecoveryHost116, parent, R, PARENT_HOST_SHA
from app.soil_energy24.render_original import transform
from app.joint_native122.native import PublicationBarrier122, prepare_native122, canonical, OWNER

H = lambda body: hashlib.sha256(body).hexdigest()
CASES = frozenset([
    'experimental-7f5770cf549fd3ad2574807eb329a651d212d9b4eb34bd273af9213a1254b7bc',
    'experimental-859e573ae32d17f61a9599f6a3054a0b396454f5b0c54a38f759a72feb4d87d5',
])


def _function(path, cls, name):
    raw = (R / path).read_bytes().replace(b'\r\n', b'\n')
    text = raw.decode()
    node = next(n for n in ast.parse(text).body if isinstance(n, ast.ClassDef) and n.name == cls)
    node = next(n for n in node.body if isinstance(n, ast.FunctionDef) and n.name == name)
    return raw, (textwrap.dedent(ast.get_source_segment(text, node)) + '\n').encode()


def source_composition122():
    raw, step = _function('app/hybrid_water/daily_host.py', 'DailyHost', 'step')
    if H(raw) != PARENT_HOST_SHA:
        raise ValueError('Changed original complete daily host')
    pairs = [
        ('        send_reply(self.host, reply)\n',
         '        self._prepare_native122(column,current,day,stocks,hydraulic,solute_budget)\n        send_reply(self.host, reply)\n', 1),
        ('        if committed:\n            if extended_enabled(self.project):',
         '        if committed:\n            budget=self.barriers122[column-1].accept(budget)\n            if extended_enabled(self.project):', 1),
        ('            current.last_checkpoint = publish_checkpoint(\n                self.output, current.directory, budget, self.binding, self.publish)',
         '            current.last_checkpoint = self._publish_native122(column,current,budget)', 1),
    ]
    # ast.get_source_segment preserves indentation within the method; dedent
    # only removes its first-line indentation (which is already absent).
    body, inverse = transform(step, pairs, 'Pre-submit complete native preparation, owned accepted pair, immutable publication only')
    namespace = dict(parent.__dict__)
    exec(compile(body, 'original-daily-step-native122', 'exec'), namespace)
    native_step = namespace['step']
    raw116, step116 = _function('app/coupled_recovery116/host.py', 'CoupledRecoveryHost116', 'step')
    body116, inverse116 = transform(step116, [('row=super().step(column,checkpoint=True)',
        'row=self._native_step122(column,checkpoint=True)', 1)], 'Literal SCIENCE116 abort/recovery coordinator with explicit native-aware daily dispatch')
    namespace116 = dict(__import__('app.coupled_recovery116.host', fromlist=['x']).__dict__)
    exec(compile(body116, 'original-recovery-step-native122', 'exec'), namespace116)
    return native_step, namespace116['step'], dict(daily=inverse, recovery=inverse116,
        complete_daily_host_sha256=H(raw), complete_recovery_host_sha256=H(raw116))


class AcceptedPublicationPending122(OSError):
    """The physical interval is accepted; only its durable I/O may be retried."""


class JointNativeHost122(CoupledRecoveryHost116):
    def __init__(self, stack, donor, kernel, case, output, project, base_binding,
                 origins, kernel_record, forcing, *, max_recoveries=1):
        # A deliberately bounded original profile; unsupported physical options
        # are rejected before launching workers or selecting excluded options.
        if project is None or project.case not in CASES or project.macro or project.age or not project.solute or project.water_tolerance != 1e-10:
            raise ValueError('Unsupported original native122 profile')
        step, recovery, inverses = source_composition122()
        super().__init__(stack, donor, kernel, case, output, project, base_binding,
                         origins, kernel_record, forcing, max_recoveries=max_recoveries)
        self._native_step122 = step.__get__(self)
        self._recovery_step122 = recovery.__get__(self)
        self.barriers122 = [PublicationBarrier122() for _ in self.columns]
        self.binding = copy.deepcopy(self.binding)
        self.binding['build']['joint_native122'] = dict(owner=OWNER,
            source_inverses=inverses,
            sources={p.relative_to(R).as_posix(): H(p.read_bytes().replace(b'\r\n', b'\n'))
                     for p in sorted(Path(__file__).parent.glob('*.py'))})
        self.last_preparation_failure122 = None
        (self.output / 'BINDING122.json').write_bytes(canonical(self.binding) + b'\n')

    def _prepare_native122(self, column, current, day, stocks, hydraulic, solute_budget):
        barrier = self.barriers122[column-1]
        try:
            pair = prepare_native122(current.directory, column=column, day=day,
                parent_revision=current.revision, clock=self.project.start_clock+day,
                stocks=stocks[:6], pressure=hydraulic[2:],
                solute=solute_budget['solute_end_mg_cm2'], binding=self.binding)
            barrier.prepare(pair)
        except Exception as error:
            # The worker is tentative and has advanced its private heap. Retire
            # it; the literal116 coordinator aborts the still-pending kernel and
            # proves the accepted snapshot/old durable checkpoint unchanged.
            self.last_preparation_failure122 = dict(kind=type(error).__name__, detail=str(error),
                column=column, day=day, before_kernel_submission=True)
            parent.stop_process(current.worker)
            raise RuntimeError('Native preparation refused before water submission') from error

    def _publish_native122(self, column, current, budget):
        return self.barriers122[column-1].publish(self.output, self.publish)

    def step(self, column, *, checkpoint=True):
        if type(column) is not int or not 1 <= column <= len(self.columns):
            raise ValueError('Invalid native column')
        barrier = self.barriers122[column-1]
        if any(b.phase != 'IDLE' for b in self.barriers122):
            raise ValueError('Outstanding native publication blocks physical advancement')
        try:
            row = self._recovery_step122(column, checkpoint=checkpoint)
        except OSError as error:
            if barrier.phase != 'PENDING_PUBLICATION':
                raise
            # Do not expose the original controller as available for another
            # step after an accepted-but-unpublished interval.
            self.usable = False
            raise AcceptedPublicationPending122('Physical interval accepted; retry native publication only') from error
        if not row['committed'] and barrier.phase == 'PREPARED':
            barrier.abort()
        return row

    def retry_publication(self, column):
        if type(column) is not int or not 1 <= column <= len(self.columns):
            raise ValueError('Invalid native column')
        barrier = self.barriers122[column-1]
        if barrier.phase != 'PENDING_PUBLICATION' or self.host.phase != 'IDLE':
            raise ValueError('No confirmed accepted native publication to retry')
        current = self.columns[column-1]
        # Validate actual current kernel projection; no model/kernel advance.
        self._assert_kernel(column)
        target = barrier.publish(self.output, self.publish)
        current.last_checkpoint = target
        self.records[column-1].update(checkpoint=target, checkpoint_sha256=H(target.read_bytes()),
            checkpoint_binding=copy.deepcopy(self.binding))
        self.usable = True
        return dict(column=column, day=current.day, revision=current.revision,
            physical_interval_already_accepted=True, model_reexecuted=False,
            accepted_pair_sha256=barrier.accepted.identity, checkpoint=str(target))

    def close(self):
        if any(b.phase != 'IDLE' for b in self.barriers122):
            raise ValueError('Pending or uncertain native state cannot close as successfully published')
        return super().close()
