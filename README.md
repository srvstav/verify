# verify

Small tools and environments that check software is correct by trying every case, not a sample.

| Path | What it shows |
|---|---|
| `check.py` | A tiny model checker. It tries every ordering of two concurrent bank transfers. Without a lock it finds a double spend in 6 steps (100 units become 160). With a lock, the rule "money is never created" holds in all 21 reachable states. |
| `env/grade.py` | A small RL environment for training AI agents: one task, five submissions, two verifiers. The naive verifier, which checks only the visible examples, passes 4 of 4 wrong submissions, including one that hard-codes the answers. The strong verifier (hidden edge cases, 500 seeded random cases checked against a brute-force oracle, and a check that the input was not modified) passes only the correct one. |

Run either with `python3 <file>`. No dependencies.

More drills and environments are added as they are built.
