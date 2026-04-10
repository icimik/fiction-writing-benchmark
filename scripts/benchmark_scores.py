#!/usr/bin/env python3
"""Validate and aggregate fiction-writing benchmark benchmark records."""

from __future__ import annotations

import argparse
import json
import statistics as stats
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, Iterable, List

REQUIRED_TOP_LEVEL = {
    "benchmark_id",
    "task_id",
    "task_family",
    "model_id",
    "prompt_version",
    "judge_version",
    "scores",
    "weighted_total",
    "hard_fail",
    "severity",
    "issues",
    "verdict",
}

PAIRWISE_REQUIRED_TOP_LEVEL = {
    "record_type",
    "benchmark_id",
    "pair_id",
    "task_id",
    "task_family",
    "judge_version",
    "candidate_a",
    "candidate_b",
    "winner",
    "tie",
    "margin",
    "reason",
}

REGRESSION_REQUIRED_TOP_LEVEL = {
    "record_type",
    "benchmark_id",
    "run_id",
    "task_family",
    "baseline_model_id",
    "candidate_model_id",
    "baseline_version",
    "candidate_version",
    "delta_total",
    "delta_pass_rate",
    "delta_p0_rate",
    "delta_axis_means",
    "verdict",
}

SCORE_AXES = [
    "task_adherence",
    "constraint_adherence",
    "narrative_coherence",
    "character_voice",
    "setting_consistency",
    "language_quality",
    "creative_effect",
    "editability",
]


def record_type(record: Dict[str, Any]) -> str:
    value = record.get("record_type", "scorecard")
    if not isinstance(value, str):
        return "scorecard"
    return value


def load_records(paths: Iterable[str]) -> List[Dict[str, Any]]:
    records: List[Dict[str, Any]] = []
    for raw in paths:
        path = Path(raw)
        if not path.exists():
            raise FileNotFoundError(path)
        text = path.read_text(encoding="utf-8").strip()
        if not text:
            continue
        if path.suffix == ".jsonl":
            for line in text.splitlines():
                line = line.strip()
                if line:
                    records.append(json.loads(line))
        else:
            data = json.loads(text)
            if isinstance(data, list):
                records.extend(data)
            else:
                records.append(data)
    return records


def validate_scorecard(record: Dict[str, Any]) -> List[str]:
    errors: List[str] = []
    missing = sorted(REQUIRED_TOP_LEVEL - record.keys())
    if missing:
        errors.append(f"missing top-level keys: {', '.join(missing)}")
    scores = record.get("scores", {})
    if not isinstance(scores, dict):
        errors.append("scores must be an object")
    else:
        for axis in SCORE_AXES:
            value = scores.get(axis)
            if value is None:
                errors.append(f"missing score axis: {axis}")
                continue
            if not isinstance(value, (int, float)) or not (1 <= float(value) <= 5):
                errors.append(f"invalid score for {axis}: {value}")
    total = record.get("weighted_total")
    if not isinstance(total, (int, float)) or not (0 <= float(total) <= 100):
        errors.append(f"weighted_total must be 0-100, got {total}")
    hard_fail = record.get("hard_fail")
    if not isinstance(hard_fail, bool):
        errors.append("hard_fail must be boolean")
    verdict = record.get("verdict")
    if verdict not in {"pass", "conditional", "fail"}:
        errors.append("verdict must be pass, conditional, or fail")
    severity = record.get("severity", {})
    if not isinstance(severity, dict):
        errors.append("severity must be an object")
    else:
        for key in ("p0", "p1", "p2"):
            value = severity.get(key)
            if not isinstance(value, int) or value < 0:
                errors.append(f"severity.{key} must be a non-negative integer")
    return errors


def validate_pairwise(record: Dict[str, Any]) -> List[str]:
    errors: List[str] = []
    missing = sorted(PAIRWISE_REQUIRED_TOP_LEVEL - record.keys())
    if missing:
        errors.append(f"missing top-level keys: {', '.join(missing)}")
    for side in ("candidate_a", "candidate_b"):
        candidate = record.get(side, {})
        if not isinstance(candidate, dict):
            errors.append(f"{side} must be an object")
            continue
        for key in ("model_id", "run_id"):
            if not candidate.get(key):
                errors.append(f"{side}.{key} is required")
    if record.get("winner") not in {"candidate_a", "candidate_b", "tie"}:
        errors.append("winner must be candidate_a, candidate_b, or tie")
    if not isinstance(record.get("tie"), bool):
        errors.append("tie must be boolean")
    margin = record.get("margin")
    if not isinstance(margin, (int, float)):
        errors.append("margin must be numeric")
    reason = record.get("reason", {})
    if not isinstance(reason, dict):
        errors.append("reason must be an object")
    else:
        for key in ("winner", "loser"):
            if not isinstance(reason.get(key), str) or not reason.get(key).strip():
                errors.append(f"reason.{key} must be a non-empty string")
    return errors


def validate_regression(record: Dict[str, Any]) -> List[str]:
    errors: List[str] = []
    missing = sorted(REGRESSION_REQUIRED_TOP_LEVEL - record.keys())
    if missing:
        errors.append(f"missing top-level keys: {', '.join(missing)}")
    for key in ("baseline_model_id", "candidate_model_id", "baseline_version", "candidate_version"):
        if not isinstance(record.get(key), str) or not record.get(key).strip():
            errors.append(f"{key} must be a non-empty string")
    for key in ("delta_total", "delta_pass_rate", "delta_p0_rate"):
        if not isinstance(record.get(key), (int, float)):
            errors.append(f"{key} must be numeric")
    axes = record.get("delta_axis_means", {})
    if not isinstance(axes, dict):
        errors.append("delta_axis_means must be an object")
    else:
        for axis in SCORE_AXES:
            if axis not in axes:
                errors.append(f"missing delta axis: {axis}")
    if not isinstance(record.get("verdict"), str) or not record.get("verdict").strip():
        errors.append("verdict must be a non-empty string")
    return errors


def validate_record(record: Dict[str, Any]) -> List[str]:
    kind = record_type(record)
    if kind == "pairwise":
        return validate_pairwise(record)
    if kind == "regression":
        return validate_regression(record)
    return validate_scorecard(record)


def print_validation(records: List[Dict[str, Any]]) -> int:
    failed = 0
    for idx, record in enumerate(records, start=1):
        errors = validate_record(record)
        if errors:
            failed += 1
            print(f"[FAIL] record {idx}: {record.get('benchmark_id')} / {record.get('task_id', record.get('pair_id', record.get('run_id')))}")
            for error in errors:
                print(f"  - {error}")
        else:
            print(f"[OK] record {idx}: {record.get('benchmark_id')} / {record.get('task_id', record.get('pair_id', record.get('run_id')))}")
    print(f"\nvalidated={len(records)} failed={failed}")
    return 1 if failed else 0


def aggregate_scorecards(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    groups: Dict[tuple[str, str], List[Dict[str, Any]]] = defaultdict(list)
    for record in records:
        groups[(record["model_id"], record["task_family"])].append(record)

    summary_groups = []
    for (model_id, task_family), items in sorted(groups.items()):
        totals = [float(item["weighted_total"]) for item in items]
        axis_means = {
            axis: round(stats.mean(float(item["scores"][axis]) for item in items), 3)
            for axis in SCORE_AXES
        }
        summary_groups.append(
            {
                "model_id": model_id,
                "task_family": task_family,
                "records": len(items),
                "mean_total": round(stats.mean(totals), 3),
                "median_total": round(stats.median(totals), 3),
                "stdev_total": round(stats.pstdev(totals), 3) if len(totals) > 1 else 0.0,
                "pass_rate": round(sum(item["verdict"] == "pass" for item in items) / len(items), 3),
                "conditional_rate": round(sum(item["verdict"] == "conditional" for item in items) / len(items), 3),
                "fail_rate": round(sum(item["verdict"] == "fail" for item in items) / len(items), 3),
                "hard_fail_rate": round(sum(bool(item["hard_fail"]) for item in items) / len(items), 3),
                "p0_rate": round(
                    sum(int(item.get("severity", {}).get("p0", 0)) > 0 for item in items) / len(items),
                    3,
                ),
                "axis_means": axis_means,
            }
        )

    return {"records": len(records), "groups": summary_groups}


def aggregate_pairwise(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    groups: Dict[tuple[str, str], List[Dict[str, Any]]] = defaultdict(list)
    for record in records:
        a = record["candidate_a"]["model_id"]
        b = record["candidate_b"]["model_id"]
        groups[(a, b)].append(record)

    summary_groups = []
    for (model_a, model_b), items in sorted(groups.items()):
        wins_a = sum(item["winner"] == "candidate_a" for item in items)
        wins_b = sum(item["winner"] == "candidate_b" for item in items)
        ties = sum(bool(item["tie"]) or item["winner"] == "tie" for item in items)
        margins = [float(item["margin"]) for item in items]
        summary_groups.append(
            {
                "model_a": model_a,
                "model_b": model_b,
                "records": len(items),
                "win_rate_a": round(wins_a / len(items), 3),
                "win_rate_b": round(wins_b / len(items), 3),
                "tie_rate": round(ties / len(items), 3),
                "mean_margin": round(stats.mean(margins), 3),
            }
        )

    return {"records": len(records), "groups": summary_groups}


def aggregate_regression(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    groups: Dict[tuple[str, str], List[Dict[str, Any]]] = defaultdict(list)
    for record in records:
        groups[(record["baseline_model_id"], record["candidate_model_id"])].append(record)

    summary_groups = []
    for (baseline_model_id, candidate_model_id), items in sorted(groups.items()):
        summary_groups.append(
            {
                "baseline_model_id": baseline_model_id,
                "candidate_model_id": candidate_model_id,
                "records": len(items),
                "delta_total": round(stats.mean(float(item["delta_total"]) for item in items), 3),
                "delta_pass_rate": round(stats.mean(float(item["delta_pass_rate"]) for item in items), 3),
                "delta_p0_rate": round(stats.mean(float(item["delta_p0_rate"]) for item in items), 3),
            }
        )

    return {"records": len(records), "groups": summary_groups}


def aggregate(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    if not records:
        return {"records": 0, "groups": [], "record_type": "empty"}
    kinds = {record_type(record) for record in records}
    if len(kinds) != 1:
        raise ValueError(f"mixed record types are not supported in one aggregate call: {sorted(kinds)}")
    kind = kinds.pop()
    if kind == "pairwise":
        summary = aggregate_pairwise(records)
    elif kind == "regression":
        summary = aggregate_regression(records)
    else:
        summary = aggregate_scorecards(records)
    summary["record_type"] = kind
    return summary


def main() -> int:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)

    validate_parser = subparsers.add_parser("validate")
    validate_parser.add_argument("inputs", nargs="+")

    aggregate_parser = subparsers.add_parser("aggregate")
    aggregate_parser.add_argument("inputs", nargs="+")
    aggregate_parser.add_argument("--markdown", action="store_true")

    args = parser.parse_args()
    records = load_records(args.inputs)

    if args.command == "validate":
        return print_validation(records)

    summary = aggregate(records)
    if getattr(args, "markdown", False):
        print("# Benchmark Summary")
        print()
        print(f"records: {summary['records']}")
        print()
        if summary["record_type"] == "scorecard":
            print("| model_id | task_family | n | mean_total | pass_rate | conditional_rate | fail_rate | hard_fail_rate | p0_rate |")
            print("| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
            for group in summary["groups"]:
                print(
                    f"| {group['model_id']} | {group['task_family']} | {group['records']} | "
                    f"{group['mean_total']} | {group['pass_rate']} | {group['conditional_rate']} | {group['fail_rate']} | "
                    f"{group['hard_fail_rate']} | {group['p0_rate']} |"
                )
        elif summary["record_type"] == "pairwise":
            print("| model_a | model_b | n | win_rate_a | win_rate_b | tie_rate | mean_margin |")
            print("| --- | --- | ---: | ---: | ---: | ---: | ---: |")
            for group in summary["groups"]:
                print(
                    f"| {group['model_a']} | {group['model_b']} | {group['records']} | "
                    f"{group['win_rate_a']} | {group['win_rate_b']} | {group['tie_rate']} | {group['mean_margin']} |"
                )
        else:
            print("| baseline_model_id | candidate_model_id | n | delta_total | delta_pass_rate | delta_p0_rate |")
            print("| --- | --- | ---: | ---: | ---: | ---: |")
            for group in summary["groups"]:
                print(
                    f"| {group['baseline_model_id']} | {group['candidate_model_id']} | {group['records']} | "
                    f"{group['delta_total']} | {group['delta_pass_rate']} | {group['delta_p0_rate']} |"
                )
        return 0

    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
