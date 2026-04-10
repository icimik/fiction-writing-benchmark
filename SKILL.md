---
name: fiction-writing-benchmark
description: 为虚构文学生成结果提供基准化评测、打分、对比与回归验证；用于统一 rubric、生成 scorecard、汇总模型排行，不负责创作正文。
metadata:
  version: 0.1
---

# Fiction Writing Benchmark

## 适用范围

- 对虚构文学相关输出做可量化评测。
- 对不同模型在同一任务集上的结果做横向对比。
- 对同一模型的不同版本、不同提示词、不同解码参数做回归验证。
- 对完整作品、整卷或整书做作品级审读与横评。
- 对创作 skill 的输出做质量基线检查，但不负责生成正文。

作品级评测必须遵守证据分层：正文和独立材料是主证据，同一项目或同一流程生成的自评、终评、复盘、发布文案只能作为辅助上下文，不能直接作为裁决依据。

## 不做什么

- 不写小说正文。
- 不把评分与创作混在同一次输出里。
- 不允许模型给自己的产物打分。
- 不把主观“喜欢/不喜欢”当作唯一结论。

## 契约分层

- `candidate-output-schema.md`: 规定被测模型必须输出的标准答案结构。
- `judge-contract.md`: 规定固定评分模型如何读取任务包和候选包并输出 scorecard。
- `scorecard-schema.md`: 规定 judge 的最终评分输出结构。

## 候选结果契约

当这个 skill 被用作 `candidate` 时，只做一件事：根据任务包产出候选结果 JSON。

候选结果必须：

- 是合法 JSON
- 严格符合 `candidate-output-schema.md`
- 不包含自评、分数、裁决和额外解释

建议的落盘位置：

- 实验根目录：`outputs/{experiment_id}/`
- 单任务候选结果：`outputs/{experiment_id}/candidates/{benchmark_id}/{model_id}/{task_id}/{run_id}.json`
- 单任务评分结果：`outputs/{experiment_id}/scorecards/{benchmark_id}/{model_id}/{task_id}/{run_id}.json`
- 如果只走标准输出，也可以直接打印同样的 JSON，由调用方或本地脚本负责写入上述路径

如果任务是批量 benchmark suite，外层工具只需要：

1. 把任务包传给 candidate
2. 等待 candidate 输出 JSON
3. 把 JSON 存入当前实验目录下的固定路径
4. 再把存好的 candidate JSON 交给固定 judge

## 验证集抽样原则

验证集不是把现成文本直接搬进来，而是把现有项目里的问题模式抽象出来，再用新设定重新构造任务。

- 允许提炼的内容：模式、失败类型、约束关系、节奏问题、声线问题、连续性问题、停改闸门问题。
- 不允许直接搬用的内容：专有名词、独特设定、关键剧情、可识别角色关系、可反推作品身份的句子。
- 对外可见的验证任务应尽量是新设定，最多共享问题类型，不共享作品细节。
- 来自项目审阅或编辑指令的材料，只能作为模式来源，不作为候选答案或评分真值。

## 基本输入

每次评测应提供：

- `benchmark_id`
- `task_id`
- `task_family`
- `prompt_version`
- `model_id`
- `generation_params`
- `candidate_output`
- `reference_type`
- `reference_material`
- `judge_bundle` / `evidence_bundle`

若缺少 `task_id`、`task_family`、`candidate_output`，直接判定为无效样本。

## 标准输入包

优先使用结构化输入，而不是把所有信息塞进一段自然语言。

- `task_bundle`: 任务定义、约束、参考材料、期望输出形态
- `candidate_bundle`: 被测模型输出、模型版本、采样参数、运行标识
- `judge_bundle`: 评分版本、rubric 版本、是否启用 pairwise、是否启用回归对比

任务包的最小约束：

- 必须能独立复现评分
- 必须能区分 `gold`、`constraint`、`human-preference`、`none`
- 必须能判断这是单样本、pairwise 还是回归任务

详细字段定义见：

- `references/input-contract.md`
- `references/candidate-output-schema.md`
- `references/judge-contract.md`
- `references/scorecard-schema.md`

## 评测流程

1. 识别任务家族与约束类型。
2. 检查硬门槛：格式、约束、设定一致性、输出完整性、任务完成度。
3. 按统一 rubric 给出 1-5 分。
4. 把可定位问题分成 P0 / P1 / P2。
5. 生成单样本 `scorecard`。
6. 若是 pairwise，补充胜负结果和置信说明。
7. 批量运行时，再汇总到模型级、任务族级和版本级报告。

## 运行模式

- `single`: 只评价一个候选输出。
- `pairwise`: 同任务下比较两个候选输出，输出胜率与胜负原因。
- `regression`: 对当前版本和基线版本做回归对比。
- `suite`: 批量跑完整任务集，输出汇总与排行榜。
- `whole_work`: 对完整作品或整卷做审读，允许把章节级结果汇总成作品级结论。

## 默认评分原则

- 先判硬失败，再谈软质量。
- 只按可见证据评分，不凭想象补分。
- 同一轴在所有模型上使用同一锚点。
- 如果判断不确定，分数向保守侧收。
- 同任务对比时优先看相对排序，再看绝对分。
- 如果同一任务存在多次采样，默认比较平均表现，不拿单次最好结果代表模型。
- 任何结论都要区分“样本内结论”和“任务族结论”。

## 默认评分轴

- `task_adherence`
- `constraint_adherence`
- `narrative_coherence`
- `character_voice`
- `setting_consistency`
- `language_quality`
- `creative_effect`
- `editability`
- 作品级可加测：
  - `overall_unity`
  - `reader_payoff`

## 默认判定

- `P0`：硬约束失败、格式无效、设定冲突、关键事实错误、输出不可用。
- `P1`：明显影响体验或任务完成度，但仍可理解。
- `P2`：可优化项，不影响主结论。

默认阈值：

- `pass`: 总分 `>= 80` 且无 `P0`
- `conditional`: 总分 `65-79` 且无 `P0`
- `fail`: 总分 `< 65` 或存在 `P0`

## 比较口径

- 单样本报告只回答“这个输出行不行”。
- pairwise 报告只回答“在这个任务上谁更好”。
- suite 报告只回答“在这组任务上谁更稳、谁更少硬错、谁更适合哪个任务族”。
- whole-work 报告只回答“这部作品是否已经达到可发布、可停改、可推荐的作品级状态”。

比较时优先看：

1. `P0` 率
2. `pass` 率
3. `weighted_total`
4. 任务族内轴均值
5. 回归版本相对基线的增量

## 主要输出

### 单样本输出

- `scorecard.json`
- `scorecard.md`

### 批量输出

- 按模型汇总
- 按任务族汇总
- 按版本回归对比
- 排行榜和失败类型统计
- pairwise 胜率和 tie rate
- regression delta 报告

## 需要先读的参考

- `references/input-contract.md`
- `references/candidate-output-schema.md`
- `references/judge-contract.md`
- `references/scorecard-schema.md`
- `references/task-sourcing-guide.md`
- `references/source-pattern-catalog.md`
- `references/validation-split.md`
- `references/benchmark-protocol.md`
- `references/scoring-rubric.md`
- `references/task-families.md`
- `references/report-format.md`
- `references/aggregation-policy.md`
- `references/suite-manifest.md`
- `references/tasks.sample.jsonl`
- `references/tasks.valid.jsonl`
- `references/tasks.hidden.jsonl`
- `references/tasks.regression.jsonl`
- `references/scorecard.sample.json`
- `references/run-manifest.sample.json`
- `references/pairwise.sample.json`
- `references/regression.sample.json`
- `references/whole-work.sample.json`
- `references/evidence-hierarchy.md`
- `references/leaderboard-format.md`
- `CHANGELOG.md`
- `README.md`
- `outputs/{experiment_id}/final-report.md`

## 何时使用脚本

- 批量校验 scorecard：`scripts/benchmark_scores.py validate`
- 批量汇总结果：`scripts/benchmark_scores.py aggregate`
- 生成候选包：`scripts/benchmark_dispatch.py candidate-packages`

## 自动发任务流水线

benchmark 的自动化只保留候选侧的最小包装：

1. `candidate-packages`
   - 从 `run-manifest.sample.json` 和 `tasks.sample.jsonl` 生成候选包。
   - 每个任务会展开成 `model × task × repeat` 的独立包。
   - 包里只放任务包、候选模型参数和固定输出路径，不放评分结论。
2. 候选模型执行
   - 被测模型只接收任务包。
   - 它必须输出符合 `candidate-output-schema.md` 的 JSON。
3. 固定 judge
   - 由调用方或本地脚本读取候选 JSON，按 `judge-contract.md` 组装输入并评分。

这样可以避免“同一个模型既生成又裁决”的闭环，也不要求不同工具理解复杂的 job 层。

## 最简使用方式

如果你不想跑脚本，只想把当前 skill 当成 candidate：

1. 直接把任务包交给 candidate。
2. 让它只输出 `candidate-output-schema.md` 的 JSON。
3. 把 JSON 存到 `outputs/{experiment_id}/candidates/{benchmark_id}/{model_id}/{task_id}/{run_id}.json`。
4. 再把这个文件交给固定 judge。

这条路径是推荐的默认路径，其他工具可以各自实现，只要最终落到同一个 candidate JSON 即可。
