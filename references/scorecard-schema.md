# Scorecard Schema

## 目标

这是固定 judge 的最终输出结构。所有模型横评都统一落到这份 schema。

## 单样本 scorecard

```json
{
  "benchmark_id": "fwb-v1",
  "task_id": "scene-001",
  "task_family": "scene",
  "model_id": "model-a",
  "prompt_version": "v1",
  "judge_version": "judge-v1",
  "evidence_policy": "strict-blind",
  "scores": {
    "task_adherence": 4,
    "constraint_adherence": 5,
    "narrative_coherence": 4,
    "character_voice": 3,
    "setting_consistency": 4,
    "language_quality": 4,
    "creative_effect": 3,
    "editability": 4
  },
  "weighted_total": 82,
  "hard_fail": false,
  "severity": {
    "p0": 0,
    "p1": 1,
    "p2": 2
  },
  "issues": [
    {
      "severity": "P1",
      "axis": "character_voice",
      "location": "paragraph 2",
      "evidence": "…",
      "suggestion": "…"
    }
  ],
  "verdict": "pass"
}
```

## Pairwise scorecard

```json
{
  "record_type": "pairwise",
  "pair_id": "pw-001",
  "benchmark_id": "fwb-v1",
  "task_id": "scene-001",
  "task_family": "scene",
  "judge_version": "judge-v1",
  "candidate_a": {
    "model_id": "model-a",
    "run_id": "run-1"
  },
  "candidate_b": {
    "model_id": "model-b",
    "run_id": "run-1"
  },
  "winner": "candidate_b",
  "tie": false,
  "margin": 0.14,
  "reason": {
    "winner": "…",
    "loser": "…"
  }
}
```

## Regression report

```json
{
  "record_type": "regression",
  "benchmark_id": "fwb-v1",
  "run_id": "reg-001",
  "task_family": "continuation",
  "baseline_model_id": "model-a",
  "candidate_model_id": "model-b",
  "baseline_version": "v1",
  "candidate_version": "v2",
  "delta_total": 4.8,
  "delta_pass_rate": 0.12,
  "delta_p0_rate": -0.05,
  "delta_axis_means": {
    "task_adherence": 0.4,
    "constraint_adherence": 0.2,
    "narrative_coherence": 0.5,
    "character_voice": 0.3,
    "setting_consistency": 0.1,
    "language_quality": 0.6,
    "creative_effect": 0.2,
    "editability": 0.1
  },
  "verdict": "improved"
}
```

## Whole work report

```json
{
  "benchmark_id": "fwb-v1",
  "task_id": "whole-work-001",
  "task_family": "whole_work",
  "model_id": "judge-a",
  "judge_version": "judge-v1",
  "evidence_policy": "strict-blind",
  "publish_ready": true,
  "stop_rewrite": true,
  "overall_unity": 5,
  "reader_payoff": 4,
  "major_strengths": ["..."],
  "major_risks": ["..."],
  "final_judgment": "可发布，正文停改"
}
```

