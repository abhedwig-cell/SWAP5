"""Same own retry window, production baseline plus private typed-bound candidate."""
import sys
import run_science03_retry_continue as base
base.RAW=base.cold.PREVIOUS.parent/'lower-bound-continuation';base.RAW.mkdir(exist_ok=True)
if sys.argv[2]=='build':base.build(sys.argv[1])
elif sys.argv[2]=='baseline':base.route(sys.argv[1])
else:
    import run_science03_refine_diagnostic as diagnostic
    diagnostic.RAW=base.RAW
    diagnostic.run(sys.argv[1],upper_first=True,lower_bound=True)
