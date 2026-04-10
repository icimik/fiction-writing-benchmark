# Input Contract

## 目标

把 benchmark 的输入固定成结构化对象，避免不同模型、不同轮次、不同 judge 版本混用口径。

所有被测模型必须输出符合 [`candidate-output-schema.md`](candidate-output-schema.md) 的结构化答案。judge 只读取该答案结构，不读取模型自评。

## 任务包

```json
{
  "benchmark_id": "fwb-v1",
  "task_id": "continuation-012",
  "task_family": "continuation",
  "task_version": "v1",
  "expected_output_schema_version": "v1",
  "prompt_version": "v3",
  "inputs": {
    "brief": "一句话任务说明",
    "context": "必要上下文",
    "constraints": [
      "约束 1",
      "约束 2"
    ]
  },
  "reference_type": "gold",
  "reference_material": "参考文本或参考约束",
  "expected_output_type": "scene",
  "scoring_profile": "default"
}
```

Rewrite tasks additionally need `inputs.source_text`, which is the exact text to be rewritten. The rewritten output must preserve meaning and structure unless the task explicitly asks for structural changes.
All tasks additionally declare `expected_output_schema_version`, which must match the candidate output envelope version.

## 作品级任务包

```json
{
  "benchmark_id": "fwb-v1",
  "task_id": "whole-work-001",
  "task_family": "whole_work",
  "task_version": "v1",
  "prompt_version": "v1",
  "inputs": {
    "brief": "对完整作品做作品级审读与评分。",
    "context": "整书正文、章节总结、评审单、发布资产。",
    "constraints": [
      "以完整作品为单位评分",
      "允许参考章节级与整书级审读资产",
      "必须给出可发布性判断"
    ]
  },
  "reference_type": "none",
  "reference_material": "整书正文与审读材料",
  "expected_output_type": "review",
  "scoring_profile": "whole_work"
}
```

## 候选包

```json
{
  "model_id": "model-a",
  "run_id": "run-20260410-001",
  "generation_params": {
    "temperature": 0.7,
    "top_p": 1.0,
    "seed": 42,
    "max_tokens": 1200
  },
  "candidate_output": "模型输出正文",
  "output_format": "markdown",
  "sampling_mode": "single"
}
```

`candidate_output` must be the exact JSON string or parsed JSON object emitted by the model, and it must conform to `candidate-output-schema.md`.

## Judge 包

```json
{
  "judge_version": "judge-v1",
  "rubric_version": "rubric-v1",
  "mode": "single",
  "blind": true,
  "comparison_basis": "absolute|pairwise|regression"
}
```

## 证据包

```json
{
  "evidence_policy": "strict-blind|semi-blind|open",
  "evidence_sources": [
    {
      "path": "evidence/source-a/chapter-01.md",
      "tier": "A"
    },
    {
      "path": "evidence/source-a/review-summary.md",
      "tier": "C"
    }
  ],
  "forbidden_sources": [
    "同一候选模型生成的自评结论",
    "同一项目流程内生成的终评/复盘若无独立审计"
  ]
}
```

## 最小字段

### 任务包必须有

- `benchmark_id`
- `task_id`
- `task_family`
- `task_version`
- `prompt_version`
- `expected_output_schema_version`
- `inputs.brief`
- `inputs.constraints`
- `reference_type`
- `expected_output_type`
- `scoring_profile`

### Rewrite 任务额外必须有

- `inputs.source_text`

### 候选包必须有

- `model_id`
- `run_id`
- `candidate_output`
- `generation_params`

### Judge 包必须有

- `judge_version`
- `rubric_version`
- `mode`

### 证据包必须有

- `evidence_policy`
- `evidence_sources`

## 无效样本

以下情况直接判无效：

- 缺少任务 ID 或模型 ID
- 输出为空
- 任务约束无法解析
- 参考类型与任务类型不匹配
- 评分模式和输入形态冲突

## 参考类型说明

- `gold`: 有参考答案或参考文本
- `constraint`: 没有标准答案，但有明确约束可判定
- `human-preference`: 依赖人工偏好标注
- `none`: 只做无参考质量评估

> 这里的 `path` 只是证据来源格式示意。实际 benchmark 中应使用匿名化路径或内部约定路径，不要把仓库里的真实项目名直接写进公开文档样例。
