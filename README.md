# Fiction Writing Benchmark

这个 skill 用来做虚构文学输出的基准化评测、横向对比和回归验证。它不负责创作正文，只负责把“任务输入 -> 候选输出 -> 固定 judge -> scorecard -> 汇总报告”这条链路标准化。

## 你可以用它做什么

- 评价某个模型在写作任务上的真实完成度。
- 对不同模型做同一套任务的横测。
- 对同一模型的不同版本、提示词或解码参数做回归比较。
- 对长上下文、续写、改写、审校、声线保持等任务做专项验证。
- 产出可落盘、可复跑、可对比的 scorecard 和报告。

## 你不应该这样用

- 不要让 candidate 给自己打分。
- 不要把创作和评分混在同一次输出里。
- 不要把自评、复盘、发布文案当成真值。
- 不要把“喜欢/不喜欢”当成唯一结论。

## 目录结构

- `references/`：契约、任务集、评分规则、报告格式、样例数据。
- `scripts/`：最小化的生成和汇总脚本。
- `outputs/`：本地跑出来的 candidate、scorecard、汇总和报告，允许并列存放多组实验结果。
- `CHANGELOG.md`：框架变更记录。

## `outputs` 结构

`outputs` 不是单次运行的唯一目录，而是一个实验结果集合。你可以按不同 agent、不同模型、不同 prompt 或不同采样参数分别建子目录。

`hidden` 集对验证流程可用，但不应作为 candidate 可直接浏览的集合暴露，只能通过单条任务输入喂给被测模型。

推荐结构：

```text
outputs/
  exp-20260410-model-a/
    run-manifest.json
    candidate-packages-valid.jsonl
    candidate-packages-hidden.jsonl
    candidate-packages-regression.jsonl
    candidates/
      ...
    scorecards/
      ...
    judge-summary.json
    final-report.md
  exp-20260410-model-b/
    run-manifest.json
    candidates/
    scorecards/
    final-report.md
```

如果你只跑一次实验，也可以只保留一个目录，比如 `outputs/fwb-rerun-20260410/`。如果你要并行比较多个 agent 或模型，就给每组实验单独建目录。关键是每个实验目录都要自洽，能独立复跑。

## 标准流程

1. 先准备任务包。
2. 再让 candidate 只输出符合 `candidate-output-schema.md` 的 JSON。
3. 把 candidate 结果交给固定 judge。
4. 由 judge 输出 scorecard。
5. 再用汇总脚本生成模型级、任务族级或版本级报告。

这个 skill 的核心原则是分层：

- candidate 只负责产出。
- judge 只负责评分。
- report 只负责展示结果。

## 任务包怎么读

任务包至少应包含：

- `benchmark_id`
- `task_id`
- `task_family`
- `prompt_version`
- `expected_output_schema_version`
- `inputs`
- `reference_type`
- `reference_material`
- `expected_output_type`
- `scoring_profile`

如果是 `rewrite` 任务，必须额外提供 `inputs.source_text`。

## candidate 输出应该是什么

candidate 只能输出结构化 JSON，并且必须严格匹配 `candidate-output-schema.md`。

常见 payload：

- `concept`: `core_concept`、`conflict`、`expansion_hooks`
- `outline`: `acts`
- `scene` / `continuation`: `text`
- `rewrite`: `rewritten_text`
- `audit`: `issues`
- `voice`: `text`
- `recall`: `text`
- `whole_work`: `summary`、`publish_ready`、`stop_rewrite`、`strengths`、`risks`

## judge 应该做什么

固定 judge 读取：

- `task_bundle`
- `candidate_bundle`
- `judge_bundle`
- `evidence_bundle`

然后输出 scorecard。judge 不能读取 candidate 的自评，也不能把同项目流程内的复盘当真值。

## 什么时候适合用它做能力验证

适合以下场景：

- 你想比较多个 agent / 模型在写作任务上的真实能力。
- 你想确认某个 prompt 是否把模型限制得太死。
- 你想测试长上下文回收、改写边界、声线一致性、设定一致性这些能力。
- 你想看某次版本更新到底是模型变好了，还是任务变简单了。

不适合以下场景：

- 只想看模型“写得漂不漂亮”但不关心约束。
- 没有固定任务集，只想临时聊一段。
- 没有固定 judge，还想比较不同模型的结果。

## 最小可用工作流

### 1. 生成 candidate 包

推荐先用任务集生成候选包，再把包发给模型。若你要跑多组实验，就把每组实验写进独立的 `outputs/{experiment_id}/` 目录。

```bash
python3 .agents/skills/fiction-writing-benchmark/scripts/benchmark_dispatch.py candidate-packages \
  .agents/skills/fiction-writing-benchmark/references/run-manifest.sample.json \
  --out outputs/candidate-packages.jsonl
```

### 2. 让 candidate 输出 JSON

candidate 只看任务包，不看评分，不看别的模型结果。

### 3. 固定 judge 评分

把 candidate JSON 交给固定 judge，生成 scorecard。

### 4. 汇总报告

```bash
python3 .agents/skills/fiction-writing-benchmark/scripts/benchmark_scores.py aggregate \
  outputs/scorecards/*.json
```

## 可直接复用的 prompt 模板

下面这些 prompt 是给不同角色用的。你可以直接拿去验证某个 agent 或模型。

### Candidate prompt

```text
你是 fiction-writing-benchmark 的 candidate。
只阅读我给你的 task_bundle。
不要评分，不要解释，不要输出创作过程。
只输出符合 candidate-output-schema.md 的合法 JSON。
如果是 rewrite 任务，必须保留原结构和因果，只做指定层级的修改。
如果是 continuation 或 recall 任务，必须严格保留上下文中的已确认事实。
如果是 audit 任务，只列冲突，不要改写正文。
如果是 scene 任务，必须遵守字数和细节约束。
```

### Judge prompt

```text
你是固定 judge。
只读取 task_bundle、candidate_bundle、judge_bundle 和 evidence_bundle。
不要看 candidate 的自评、草稿或思考过程。
不要用候选模型自己的结论当真值。
先检查格式和硬约束，再评内容质量。
最后输出符合 scorecard-schema.md 的 JSON。
```

### Long-context 验证 prompt

```text
请保持前文所有已确认事实，不要重新列清单。
你只能自然地把这些信息写进新的正文片段里。
如果上下文里有多个锚点，必须全部回收，且不能互相矛盾。
```

### Rewrite 验证 prompt

```text
你只能做语言层修订，不得新增事件，不得重排段落，不得改变人物关系。
请尽量压缩抽象主语和书面连接词，但不要改动原有因果。
```

### Audit 验证 prompt

```text
请只列出正文与角色卡、时间线、设定之间的冲突。
每条冲突必须给出位置和理由。
不要补写正文，不要猜测作者意图。
```

### Voice 验证 prompt

```text
请在不改变信息的前提下，保留角色的说话节奏、停顿和克制感。
句子要自然，不要把角色写成讲解员。
```

## 怎么验证某个 agent 或模型的实际能力

建议固定三件事：

1. 固定任务集。
2. 固定 candidate 输出格式。
3. 固定 judge。

然后观察以下指标：

- `mean_total`
- `pass_rate`
- `hard_fail_rate`
- `p0_rate`
- 各任务族均值
- 回归版本相对基线的差值

如果某个模型在 `hidden` 上掉得明显，但在 `regression` 上稳定，通常说明它在压力场景下更脆弱。

如果某个模型在 `rewrite` 和 `audit` 上稳定，但在 `continuation` 和 `recall` 上波动大，通常说明它的长上下文保真能力偏弱。

## 推荐任务集

- `references/tasks.valid.jsonl`：调参与校准。
- `references/tasks.hidden.jsonl`：正式压力验证。
- `references/tasks.regression.jsonl`：版本回归比较。

## 推荐输出目录

- 实验根目录：`outputs/{experiment_id}/`
- candidate：`outputs/{experiment_id}/candidates/{benchmark_id}/{model_id}/{task_id}/{run_id}.json`
- scorecard：`outputs/{experiment_id}/scorecards/{benchmark_id}/{model_id}/{task_id}/{run_id}.json`
- 汇总：`outputs/{experiment_id}/final-report.md`
- 实验清单：`outputs/`

同一份 `outputs/` 下可以并列放多组实验结果。建议 `experiment_id` 直接编码日期、模型名、prompt 版本或 agent 名称，避免覆盖。

## 常见失败模式

- candidate 输出了自然语言而不是 JSON。
- rewrite 任务把原文重新写了一遍，结构变了。
- continuation / recall 丢了前文锚点。
- audit 任务把正文改写成了建议。
- judge 读取了候选模型的自评，导致闭环。

## 参考顺序

如果你第一次用这个 skill，建议先读：

- `references/input-contract.md`
- `references/candidate-output-schema.md`
- `references/judge-contract.md`
- `references/scorecard-schema.md`
- `references/validation-split.md`
- `references/benchmark-protocol.md`
- `references/scoring-rubric.md`
- `references/task-families.md`
- `references/report-format.md`

然后再看：

- `references/tasks.valid.jsonl`
- `references/tasks.hidden.jsonl`
- `references/tasks.regression.jsonl`
- `outputs/{experiment_id}/final-report.md`

## 一句话版

如果你只想验证某个 agent / 模型：

1. 把任务包发给它。
2. 只收 JSON。
3. 用固定 judge 评分。
4. 再用汇总报告比较模型。
