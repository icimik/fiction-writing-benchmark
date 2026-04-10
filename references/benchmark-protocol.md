# Benchmark Protocol

## 目标

把“会不会写”拆成可重复、可比较、可回归的评测任务。目标不是制造一个漂亮总分，而是稳定识别：

- 哪个模型更会完成任务
- 哪个模型更少犯硬错误
- 哪个模型更适合某个任务族
- 哪次改动真的带来提升

## 基本原则

- 同一任务必须用同一输入、同一约束、同一评分口径。
- 每个任务只测一个主目标，最多再带两个次级约束。
- 每个任务都要明确 reference type。
- 评分时把“是否完成任务”和“写得好不好”分开。
- judge 不能是被测模型自己。
- 不能把候选作品或项目同源流程产出的自评、终评、复盘、发布文案当作裁决真值。
- 被测模型必须输出符合 `candidate-output-schema.md` 的 JSON；judge 必须输出符合 `scorecard-schema.md` 的 JSON。

## 任务包结构

每个任务包建议包含：

```json
{
  "benchmark_id": "fwb-v1",
  "task_id": "scene-continuation-012",
  "task_family": "continuation",
  "expected_output_schema_version": "v1",
  "prompt_version": "v3",
  "inputs": {
    "brief": "...",
    "context": "...",
    "constraints": ["..."]
  },
  "reference_type": "gold|constraint|human-preference|none",
  "reference_material": "...",
  "expected_output_type": "concept|outline|scene|continuation|rewrite|audit|voice|recall|whole_work",
  "scoring_profile": "default"
}
```

Rewrite tasks must additionally include `inputs.source_text`, the exact passage to rewrite. Without source text, the task is invalid.

## 推荐数据切分

- `dev`: 调 rubric、调提示词、找明显失败模式。
- `hidden`: 正式对比，不向被测模型泄漏。
- `regression`: 固定回归集，版本升级时必须重跑。
- `adversarial`: 故意放难点、冲突点、长上下文和歧义点。

## 运行协议

1. 冻结 `benchmark_id`、`task_id`、`prompt_version`、`judge_version`。
2. 固定解码参数，或至少记录温度、top_p、seed、max_tokens。
3. 同一任务对多个模型重复同样次数。
4. 若有随机性，报告均值、方差和失败率，不只报单次最好结果。
5. 对 pairwise 任务，先盲化 A/B，再做偏好判断。
6. 对 scorecard 任务，先填分，再看其他模型结果，避免锚定。

## 人工校准

至少保留一小批人工标注样本，用来校准 judge：

- 5 个明显优秀样本
- 5 个明显失败样本
- 5 个临界样本
- 5 个长尾样本

校准目标不是统一“审美”，而是统一“分数边界”。

## 证据分层

### A 级证据

- 作品正文
- 结构化元数据
- 独立人工标注
- 由不同流程、不同审核者产生且可交叉验证的材料

### B 级证据

- 章节总结
- 发布准备材料
- 不是由被测模型直接产出的独立审读摘要

### C 级证据

- 项目内部的自评、终评、复盘、作者手记、发布文案

规则：

- 作品级结论必须优先依赖 A 级证据。
- B 级证据可以辅助定位问题，但不能单独支撑最终裁决。
- C 级证据只能解释项目意图或展示项目自述，不能作为“作品已经成立”的证据。
- 如果 A 级证据不足，必须降级结论，而不是用 C 级证据补真值。

## 结果层级

- 单样本：看问题定位是否准确。
- 任务族：看模型在哪类任务上掉分。
- 模型级：看平均分、通过率、P0 率。
- 版本级：看是否稳定回归。
