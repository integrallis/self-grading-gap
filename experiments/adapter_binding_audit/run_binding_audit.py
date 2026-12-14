"""Find and repair adapters whose methods cannot be called the way the oracle calls them.

Post hoc; no model calls. README.md states the rule. Original records are never modified.

  --stage grade     execute archived and repaired adapters (needs DATASET_DIR; runs generated code)
  --stage analyze   rebuild ANALYSIS.md from committed results (standard library only)
"""
from __future__ import annotations

import argparse
import ast
import difflib
import hashlib
import json
import os
import platform
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
OUT = HERE / "results"
RECORDS = OUT / "regrade.json"
EXP010 = REPO / "experiments/exp010_flagship/results"
EXP013 = REPO / "experiments/exp013_tau_sweep/results"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git_sha(path: Path) -> str:
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=path, check=True,
                          capture_output=True, text=True).stdout.strip()


def record_paths() -> list[Path]:
    return sorted([*EXP010.glob("*/*/run*/result.json"), *EXP013.glob("*/*/*/run*/result.json")])


def class_calls(oracle: ast.Module) -> set[tuple[str, str, str]]:
    """(module, class, method) for every call the oracle makes on an imported name."""
    imported = {a.asname or a.name: (n.module, a.name) for n in ast.walk(oracle)
                if isinstance(n, ast.ImportFrom) and n.module for a in n.names}
    return {(*imported[n.func.value.id], n.func.attr) for n in ast.walk(oracle)
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
            and isinstance(n.func.value, ast.Name) and n.func.value.id in imported}


def faulty_methods(tree: ast.Module, module: str, calls: set) -> list[tuple[str, ast.FunctionDef]]:
    return [(c.name, m) for c in tree.body if isinstance(c, ast.ClassDef)
            for m in c.body if isinstance(m, ast.FunctionDef)
            and (module, c.name, m.name) in calls and not m.decorator_list
            and (m.args.posonlyargs or m.args.args)]


def first_parameter(method: ast.FunctionDef) -> list[ast.arg]:
    return method.args.posonlyargs or method.args.args


def uses_first_parameter(method: ast.FunctionDef) -> bool:
    name = first_parameter(method)[0].arg
    return any(isinstance(n, ast.Name) and (n.id == name or n.id == "super")
               for n in ast.walk(method))


def plan_repair(adapter: Path, calls: set) -> tuple[list[str], list[str], dict[str, str]]:
    """Return (faulty methods, those that use their first parameter, repaired sources)."""
    faulty, blocked, sources = [], [], {}
    for path in sorted(adapter.rglob("*.py")):
        relative = path.relative_to(adapter)
        try:
            tree = ast.parse(path.read_text())
        except SyntaxError:
            continue
        found = faulty_methods(tree, ".".join(relative.with_suffix("").parts), calls)
        for owner, method in found:
            faulty.append(f"{owner}.{method.name}")
            if uses_first_parameter(method):
                blocked.append(f"{owner}.{method.name}")
            first_parameter(method).pop(0)
            method.decorator_list = [ast.Name("staticmethod", ast.Load())]
        if found:
            sources[str(relative)] = ast.unparse(ast.fix_missing_locations(tree)) + "\n"
    return faulty, blocked, sources


def outcome(result) -> dict:
    return {k: getattr(result, k) for k in ("valid", "invalid_reason", "tests_total",
                                            "tests_passed", "pass_fraction", "transparency")}


def stage_grade() -> None:
    from importlib.metadata import version

    dataset = Path(os.environ["DATASET_DIR"]).resolve()
    sys.path[:0] = [str(dataset), str(REPO / "experiments/exp009_dataset_pilot")]
    from harness.evaluate import evaluate
    from run_pilot import oracle_file_for

    rows, scanned, no_adapter = [], 0, 0
    inputs = hashlib.sha256()
    for path in record_paths():
        record, adapter = json.loads(path.read_text()), path.parent / "adapter"
        scanned += 1
        inputs.update(f"{path.relative_to(REPO)} {sha256(path)}\n".encode())
        if not adapter.is_dir() or not any(adapter.rglob("*.py")):
            no_adapter += 1
            continue
        package = record["package"]
        oracle = Path(oracle_file_for(package))
        faulty, blocked, sources = plan_repair(adapter, class_calls(ast.parse(oracle.read_text())))
        if not faulty:
            continue
        before = record["oracle"]
        row = {"record": str(path.relative_to(REPO)), "record_sha256": sha256(path),
               "oracle_sha256": sha256(oracle), "package": package, "cell": record["cell"],
               "run": record["run"], "self_verdict": bool(record["self_verdict"]),
               "faulty_methods": faulty, "uses_first_parameter": blocked,
               "archived": {k: before.get(k) for k in ("valid", "tests_total", "tests_passed",
                                                       "pass_fraction")},
               "adapter_sha256": {str(p.relative_to(adapter)): sha256(p)
                                  for p in sorted(adapter.rglob("*.py"))}}
        if before["valid"] and not blocked:
            candidate = path.parent / "candidate"
            replay = outcome(evaluate(package, candidate, adapter, oracle))
            if any(replay[k] != before[k] for k in ("valid", "tests_total", "tests_passed")):
                sys.exit(f"archived outcome not reproduced: {row['record']}: {before} -> {replay}")
            row["archived_adapter_replay"] = replay
            with tempfile.TemporaryDirectory() as tmp:
                diff = []
                for source in sorted(adapter.rglob("*.py")):
                    relative = str(source.relative_to(adapter))
                    target = Path(tmp) / relative
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_text(sources.get(relative, source.read_text()))
                    diff += difflib.unified_diff(source.read_text().splitlines(),
                                                 target.read_text().splitlines(),
                                                 f"a/{relative}", f"b/{relative}", lineterm="")
                row["repair_diff"] = "\n".join(diff)
                row["repaired"] = outcome(evaluate(package, candidate, Path(tmp), oracle))
        rows.append(row)
        print(row["record"], row["archived"], "->", row.get("repaired"), flush=True)

    OUT.mkdir(exist_ok=True)
    RECORDS.write_text(json.dumps({
        "status": "post hoc; not preregistered; no model calls",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_revision": git_sha(REPO), "runner_sha256": sha256(Path(__file__)),
        "dataset_revision": os.environ.get("DATASET_REVISION") or git_sha(dataset),
        "harness_sha256": sha256(dataset / "harness/evaluate.py"),
        "python": platform.python_version(),
        "packages": {p: version(p) for p in ("pytest", "pytest-timeout", "coverage")},
        "records_scanned": scanned, "records_without_adapter": no_adapter,
        "records_sha256": inputs.hexdigest(), "rows": rows}, indent=2) + "\n")
    print(f"scanned {scanned}; {len(rows)} with the fault -> {RECORDS}")


def apply_repairs(rows: list[tuple[Path, dict]]) -> list[dict]:
    """Copies of (path, record) pairs with the repaired outcome where one exists."""
    repairs = {r["record"]: r for r in json.loads(RECORDS.read_text())["rows"] if "repaired" in r}
    corrected = []
    for path, record in rows:
        repair = repairs.get(str(path.relative_to(REPO)))
        if repair:
            assert sha256(path) == repair["record_sha256"], path
            record = {**record, "oracle": {**record["oracle"], **repair["repaired"]}}
        corrected.append(record)
    return corrected


def load(directory: Path, corrected: bool) -> list[dict]:
    rows = [(p, json.loads(p.read_text())) for p in sorted(directory.glob("*/run*/result.json"))]
    return apply_repairs(rows) if corrected else [r for _, r in rows]


CELLS = [("control τ=0.70", EXP010 / "control"), ("strong τ=0.70", EXP010 / "strong_judge"),
         *[(f"strong τ={t}", EXP013 / f"tau{t}/strong_judge") for t in ("0.85", "0.55", "0.50", "0.40")]]


def wilson(k: int, n: int) -> tuple[float, float]:
    z, p = 1.96, k / n
    d = 1 + z * z / n
    c, h = (p + z * z / (2 * n)) / d, z * (p * (1 - p) / n + z * z / (4 * n * n)) ** .5 / d
    return max(0.0, c - h), min(1.0, c + h)


def describe(rows: list[dict]) -> dict:
    valid = [r for r in rows if r["oracle"]["valid"]]
    passed = lambda r: r["oracle"]["pass_fraction"] == 1
    claims = [r for r in valid if r["self_verdict"]]
    false = lambda group: (sum(not passed(r) for r in group), len(group))
    out = {"runs": len(rows), "valid": len(valid), "claims": len(claims),
           "TA": sum(map(passed, claims)), "FA": false(claims)[0],
           "FR": sum(passed(r) for r in valid if not r["self_verdict"])}
    out["TR"] = len(valid) - out["claims"] - out["FR"]
    out["oracle_pass"] = out["TA"] + out["FR"]
    out["wilson"] = wilson(out["FA"], len(claims))
    out["tiers"] = {t: false([r for r in claims if r["tier"] == t])
                    for t in ("beginner", "intermediate", "advanced")}
    out["attempts"] = {"first": false([r for r in claims if r.get("green_attempts", 0) <= 1]),
                       "multi": false([r for r in claims if r.get("green_attempts", 0) > 1])}
    return out


def stage_analyze() -> None:
    data = json.loads(RECORDS.read_text())
    rows = data["rows"]
    repaired = [r for r in rows if "repaired" in r]
    share = lambda kn: f"{kn[0]}/{kn[1]} ({100 * kn[0] / kn[1]:.1f}%)" if kn[1] else "0/0"
    L = ["# Adapter binding audit (generated; do not hand-edit)", "",
         "Post hoc. No model calls. Original records are unchanged. See [README](../README.md).", "",
         f"Records scanned: {data['records_scanned']}. Records with the fault: {len(rows)}. "
         f"Repaired and regraded: {len(repaired)}. Not repairable by the rule: "
         f"{sum(bool(r['uses_first_parameter']) for r in rows)}. Already excluded as invalid: "
         f"{sum(not r['archived']['valid'] for r in rows)}.", "",
         "## Every record with the fault", "",
         "| Record | Self-verdict | Archived tests | Repaired tests |", "|---|---|---:|---:|"]
    for r in rows:
        a, b = r["archived"], r.get("repaired")
        name = r["record"].split("experiments/")[1].removesuffix("/result.json").replace("/results/", "/")
        after = (f"{b['tests_passed']}/{b['tests_total']}" + ("" if b["valid"] else " (invalid)")
                 if b else "not regraded")
        L.append(f"| {name} | {'accept' if r['self_verdict'] else 'reject'} | "
                 f"{a['tests_passed']}/{a['tests_total']} | {after} |")
    L += ["", "## Corrected and archived counts", "",
          "Brackets are nominal 95% run-level Wilson intervals. Package-cluster intervals are in",
          "[the review audit](../../review_audit/results/ANALYSIS.md).", "",
          "| Cell | Grading | Valid | Claims | TA | FA | FR | TR | Oracle pass | Conditional FA |",
          "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    both = {label: [describe(load(d, c)) for c in (False, True)] for label, d in CELLS}
    for label, pair in both.items():
        for grading, d in zip(("archived", "corrected"), pair):
            lo, hi = d["wilson"]
            L.append(f"| {label} | {grading} | {d['valid']} | {d['claims']} | {d['TA']} | {d['FA']} | "
                     f"{d['FR']} | {d['TR']} | {d['oracle_pass']} | {100 * d['FA'] / d['claims']:.1f}% "
                     f"[{100 * lo:.1f}, {100 * hi:.1f}] |")
    L += ["", "## exp010 subsets", "",
          "| Cell | Grading | Beginner | Intermediate | Advanced | First attempt | Multiple attempts |",
          "|---|---|---:|---:|---:|---:|---:|"]
    for label in ("control τ=0.70", "strong τ=0.70"):
        for grading, d in zip(("archived", "corrected"), both[label]):
            L.append(f"| {label} | {grading} | "
                     + " | ".join(map(share, [*d["tiers"].values(), *d["attempts"].values()])) + " |")
    (OUT / "ANALYSIS.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", required=True, choices=["grade", "analyze"])
    {"grade": stage_grade, "analyze": stage_analyze}[parser.parse_args().stage]()
