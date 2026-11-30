"""Read-only active-selection observations before actual Jacobian evaluations."""
from donor_sources import replace
def render_head(s):
 return replace(s.replace('\r\n','\n'),'         call solve_stock_gradient()',
                '         call macro_replay_active45()\n         call solve_stock_gradient()')
