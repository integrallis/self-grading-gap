# Adapter binding audit

Post hoc correction to the RGRBench results in exp010 and exp013. It is **not** pre-registered,
makes no model calls, and leaves every original record unchanged.

## The fault

RGRBench grades a candidate through a generated adapter. In some runs the adapter declares an
instance method, but the oracle calls it on the class. One adapter has `def sum(self, a, b)`
and the oracle calls `StringSumKata.sum("1", "2")`. Python raises `TypeError` before the
arguments reach the candidate, so the test fails whatever the candidate does. The harness
marks the run valid, and it counts as an oracle failure.

The adapter prompt listed call shapes such as `.sum(...) called with 2 argument(s)`. It did not
say whether the call was made on a class or on an instance.

## Rule, fixed before the run below

The rule reads only the oracle test and the adapter. It never uses the self-verdict, the cell,
or the recorded outcome.

1. **Detect.** The oracle calls `C.m(...)`, where `C` is a name it imports from a module the
   adapter supplies. That module defines class `C` with a method `m` that has a positional
   parameter and no decorator.
2. **Repair.** If every detected method in the run ignores its first parameter, remove that
   parameter and add `@staticmethod`. Change nothing else. If any detected method uses its
   first parameter, record the run as not repairable and keep the archived outcome.
3. **Regrade.** Run the unchanged harness twice, with the archived adapter and then with the
   repaired one. Accept the repaired outcome only if the archived adapter reproduces the
   archived test counts. Otherwise stop with an error.
4. **Apply** the repaired outcome to every repaired run, whichever way it moves the counts.

The rule covers all 1,068 records: 534 in exp010 and 534 in exp013.

**What was known in advance.** An earlier local audit found this fault in exp010 and tried the
same repair on exp010 runs that failed the oracle. The exp010 result was therefore known when
this rule was written. exp013 had not been examined.

## Result

Thirty records have the fault, and 28 could be repaired. [Full tables](results/ANALYSIS.md)

| Conditional false accepts | Archived | Corrected |
|---|---:|---:|
| exp010 control | 27/65 (41.5%) | 24/65 (36.9%) |
| exp010 strong judge | 21/50 (42.0%) | 18/50 (36.0%) |

- All 14 repaired runs that the pipeline accepted pass the full oracle, as do two it rejected.
- The two unrepaired runs are control rejections. Repairing them could only add false rejects.
- exp013 registered a band of 12 points around exp010's 42% (H1). The archived rates leave it only at
  threshold 0.40 (67.6%). The corrected rates leave it at 0.40 (59.5%) and at 0.85 (16.7%, from
  6 claims). Centering the band on the corrected 36% gives the same two.

## What it does not do

It repairs one mechanical fault. It does not judge whether the remaining oracle failures are
code defects, unstated requirements, or other adapter errors.

Two more control false accepts in exp010 have adapter problems outside this rule. `linked_list`
run 1 has no archived adapter, and the `stack` run 2 adapter imports `Exception` from the candidate.
Neither run tested the candidate's behavior. Both still count as false accepts, because no
mechanical repair shows whether their code would pass.

## Run

```sh
python3 experiments/adapter_binding_audit/run_binding_audit.py --stage analyze
```

`analyze` needs only the standard library and the committed results. `grade` executes generated
code, so run it without network access and away from private files. It needs `DATASET_DIR` set to an RGRBench
checkout, plus `pytest`, `pytest-timeout` and `coverage`. It grades one run at a time because
some packages approach the harness's 10-second test limit under load.

```sh
DATASET_DIR=/path/to/rgrbench python experiments/adapter_binding_audit/run_binding_audit.py --stage grade
```

The study pinned RGRBench at `55d51bc`, which is not in the public history. The public
revision `fca5017` has the same harness, tests and packages; only `README.md`, `dataset.json`
and `pyproject.toml` differ.
