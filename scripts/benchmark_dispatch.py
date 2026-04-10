#!/usr/bin/env python3
"""Build candidate-side benchmark packages.

This script keeps the dispatch layer intentionally small:
- read a run manifest
- read the task manifest it points to
- expand tasks into candidate packages
- attach the fixed output path for each candidate result

It does not score anything and does not build judge input.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any, Dict, Iterable, List


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def load_jsonl(path: Path) -> List[Dict[str, Any]]:
    records: List[Dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            records.append(json.loads(line))
    return records


def write_jsonl(path: Path, records: Iterable[Dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        for record in records:
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")


def normalize_id(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", value).strip("_")


def resolve_path(raw: str, *bases: Path) -> Path:
    candidate = Path(raw)
    if candidate.is_absolute() and candidate.exists():
        return candidate
    for base in bases:
        resolved = (base / candidate).resolve()
        if resolved.exists():
            return resolved
    return (bases[0] / candidate).resolve()


def load_run_manifest(path: Path) -> Dict[str, Any]:
    data = load_json(path)
    required = [
        "benchmark_id",
        "suite_version",
        "task_manifest",
        "models",
        "run_policy",
        "output_policy",
    ]
    missing = [key for key in required if key not in data]
    if missing:
        raise ValueError(f"run manifest missing keys: {', '.join(missing)}")
    if not isinstance(data["models"], list) or not data["models"]:
        raise ValueError("run manifest models must be a non-empty array")
    return data


def load_task_manifest(path: Path) -> List[Dict[str, Any]]:
    if path.suffix == ".jsonl":
        return load_jsonl(path)
    data = load_json(path)
    if isinstance(data, list):
        return data
    raise ValueError("task manifest must be a JSONL file or an array of tasks")


def index_tasks(tasks: Iterable[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    indexed: Dict[str, Dict[str, Any]] = {}
    for task in tasks:
        task_id = task.get("task_id")
        if not isinstance(task_id, str) or not task_id.strip():
            raise ValueError("every task must have a non-empty task_id")
        indexed[task_id] = task
    return indexed


def candidate_output_path(run_manifest: Dict[str, Any], model_id: str, task_id: str, run_id: str) -> str:
    root = str(run_manifest["output_policy"].get("candidate_outputs", "outputs/candidates/")).rstrip("/")
    return f"{root}/{normalize_id(str(run_manifest['benchmark_id']))}/{normalize_id(model_id)}/{normalize_id(task_id)}/{normalize_id(run_id)}.json"


def build_candidate_packages(run_manifest: Dict[str, Any], tasks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    n_repeats = int(run_manifest["run_policy"].get("n_repeats", 1))
    packages: List[Dict[str, Any]] = []
    for task in tasks:
        for model in run_manifest["models"]:
            model_id = normalize_id(str(model["model_id"]))
            model_label = str(model.get("label", ""))
            for repeat_index in range(n_repeats):
                run_id = "__".join(
                    [
                        normalize_id(str(run_manifest["benchmark_id"])),
                        model_id,
                        normalize_id(str(task["task_id"])),
                        f"r{repeat_index + 1:02d}",
                    ]
                )
                packages.append(
                    {
                        "record_type": "candidate_package",
                        "benchmark_id": run_manifest["benchmark_id"],
                        "suite_version": run_manifest["suite_version"],
                        "task_id": task["task_id"],
                        "task_family": task["task_family"],
                        "prompt_version": task.get("prompt_version"),
                        "expected_output_schema_version": task.get("expected_output_schema_version"),
                        "model_id": model_id,
                        "model_label": model_label,
                        "run_id": run_id,
                        "repeat_index": repeat_index + 1,
                        "n_repeats": n_repeats,
                        "sampling_mode": run_manifest["run_policy"].get("sampling_mode", "single"),
                        "generation_params": model.get("generation_params", {}),
                        "output_path": candidate_output_path(run_manifest, model_id, task["task_id"], run_id),
                        "candidate_instruction": (
                            "Use the fiction-writing-framework skill as candidate. "
                            "Read task_bundle, then output only valid JSON matching "
                            "candidate-output-schema.md."
                        ),
                        "task_bundle": task,
                    }
                )
    return packages


def print_preview(package: Dict[str, Any]) -> None:
    print(json.dumps(package, ensure_ascii=False, indent=2))


def main() -> int:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)

    packages_parser = subparsers.add_parser("candidate-packages")
    packages_parser.add_argument("run_manifest")
    packages_parser.add_argument("--out", help="write JSONL to this path")
    packages_parser.add_argument("--task-id", action="append", dest="task_ids")
    packages_parser.add_argument("--task-family", action="append", dest="task_families")

    preview_parser = subparsers.add_parser("preview")
    preview_parser.add_argument("run_manifest")
    preview_parser.add_argument("--task-id", required=True)

    args = parser.parse_args()

    run_manifest_path = Path(args.run_manifest).expanduser().resolve()
    run_manifest = load_run_manifest(run_manifest_path)
    task_manifest_path = resolve_path(
        str(run_manifest["task_manifest"]),
        run_manifest_path.parent,
        run_manifest_path.parent.parent,
        Path.cwd(),
    )
    tasks = load_task_manifest(task_manifest_path)
    tasks_by_id = index_tasks(tasks)

    if args.command == "candidate-packages":
        filtered = tasks
        if args.task_ids:
            wanted = set(args.task_ids)
            filtered = [task for task in filtered if task["task_id"] in wanted]
        if args.task_families:
            wanted = set(args.task_families)
            filtered = [task for task in filtered if task["task_family"] in wanted]
        packages = build_candidate_packages(run_manifest, filtered)
        if args.out:
            write_jsonl(Path(args.out), packages)
        else:
            print_preview({"record_type": "candidate_package_summary", "records": len(packages)})
            for package in packages:
                print_preview(package)
        return 0

    if args.command == "preview":
        task_id = args.task_id
        if task_id not in tasks_by_id:
            raise SystemExit(f"unknown task_id: {task_id}")
        package = build_candidate_packages(run_manifest, [tasks_by_id[task_id]])[0]
        print_preview(package)
        return 0

    raise SystemExit(f"unsupported command: {args.command}")


if __name__ == "__main__":
    raise SystemExit(main())
