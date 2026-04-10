# Report Format

## 单样本 Markdown 报告

```markdown
# Benchmark Report

- benchmark_id:
- task_id:
- task_family:
- model_id:
- prompt_version:
- judge_version:
- run_id:

## 结果摘要
- verdict:
- hard_fail:
- weighted_total:
- severity_p0:
- severity_p1:
- severity_p2:

## 评分
- task_adherence:
- constraint_adherence:
- narrative_coherence:
- character_voice:
- setting_consistency:
- language_quality:
- creative_effect:
- editability:

## 问题清单
### P0
1. 

### P1
1. 

### P2
1. 

## 备注
- inference:
- judge_notes:
```

## Scorecard JSON

```json
{
  "benchmark_id": "fwb-v1",
  "task_id": "scene-continuation-012",
  "task_family": "continuation",
  "model_id": "model-a",
  "prompt_version": "v3",
  "judge_version": "v1",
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
      "evidence": "..."
    }
  ],
  "verdict": "pass"
}
```

## 汇总报告字段

- `records`
- `model_id`
- `task_family`
- `mean_total`
- `median_total`
- `stdev_total`
- `pass_rate`
- `conditional_rate`
- `fail_rate`
- `hard_fail_rate`
- `p0_rate`
- `axis_means`

## Pairwise 报告字段

- `pair_id`
- `candidate_a`
- `candidate_b`
- `winner`
- `tie`
- `win_reason`
- `loss_reason`
- `margin`

## Regression 报告字段

- `baseline_model_id`
- `candidate_model_id`
- `baseline_version`
- `candidate_version`
- `delta_total`
- `delta_pass_rate`
- `delta_p0_rate`
- `delta_axis_means`

## Whole Work 报告字段

- `work_id`
- `scope`
- `evidence_policy`
- `evidence_tiers`
- `publish_ready`
- `stop_rewrite`
- `overall_unity`
- `reader_payoff`
- `major_strengths`
- `major_risks`
- `final_judgment`
