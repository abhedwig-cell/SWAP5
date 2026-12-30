PR #2156, source head 673ae50fd83ec4e0e4af5c0bea2a0c6a722a3f7a,
F-CI run 52602737220, modular-feedback job 162774309440.
Selection preflight succeeded, the modular-feedback stage failed in
integration/architecture-modularity01/verify_scope.py line 610:
AssertionError: Changed drainage or control inventory.
All subsequent preservation jobs were skipped. The guard checks the entire
literal file inventory against the previously reviewed snapshot, plus exact
blob identities. This is not a native solver failure. No guard was changed.
The candidate modifies exactly the two wall source modules and component
test, with 15 research files. Keep the candidate draft until the owner
authorizes and qualifies a successor of the literal preservation contract.
The targeted local existing release06 tests here are not a replacement for
F-CI admission or the other failed integrated workflows.
