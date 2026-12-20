# verify

Machine-checked correctness, one small tool at a time.

- `check.py`: explores every ordering of two concurrent bank transfers. Without a lock it finds a 6-step double-spend; with a lock the invariant holds in all 21 reachable states. Run it with `python3 check.py`.

Plan and notes: `~/Documents/change/projects/verify/`.
