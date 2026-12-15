# DataSkill for product analytics
MDS5110, Fall 2026, CUHK-Shenzhen. A9. This repository contains the frozen instructions in v1/csv-audit and v2/csv-audit, synthetic inputs and evaluation harness. See examples/README.md for installation and a demo. The harness injects the entire skill directly. It does not measure discovery by a native agent.

## Reproduce without a key
Use Python 3.10+ with SQLite 3.30+ (standard library only). Offline replay tested on Python 3.12. The exact original client patch version and provider snapshot were not recorded. Run from this folder in a clean environment.
    
    python3 verify.py
    python3 audit.py
    python3 summarize.py
    python3 examples/check.py

verify.py checks all 30 reference answers and runs a mock scoring test. audit.py checks frozen file hashes and test traces, replays SQL and runs paired analyses. test18 V2 returned invalid JSON once and recovered. summarize.py reproduces the table from the saved scores. No network required. Inputs are in data/, dev.json and test.json. The gold field is for scoring only. build.py regenerates data and overwrites inputs, so run in a copy. REVISION.md explains the changes. Trace exports omit request IDs, provider fingerprints and timestamps.

## Fresh inference (paid)
In a separate working copy move results outside this directory before starting. Archived jobs are skipped. Use an isolated local environment, synthetic data only. The command prompts for a key without echo. Do not commit credentials. Model alias deepseek-flash, thinking disabled, temperature 0, four calls at most, max_tokens 800 per call. A fresh run may differ. Do not edit frozen versions.
    
    python3 local.py check
    python3 local.py dev
    python3 local.py v2
    python3 local.py test
    python3 summarize.py

## Held-out numerical results
Condition / correct / mean total tokens / seconds / incremental first prompt tokens

    Bare   10/20   628.65   1.016     0
    V1     10/20   827.75   1.029    95
    V2     17/20  1261.15   1.193   235

Tolerance 0.005 absolute. These are numerical scores only. Keep anonymous reviewers away from the key and repository until independent scoring is complete.

## When not to use it
V2 confused absolute date ranges with time since registration. Check dates explicitly before acting on business results. Do not use for causal claims, unverified schemas, private production records or automated business decisions. SELECT DISTINCT * handles identical replays only. Resolve conflicting records for the same event upstream. SQLite authorizer limits are not a sandbox.
