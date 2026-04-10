# Validation Split

## 目标

把 benchmark 数据分成可调参、可冻结、可泄题控制的几层。

## 分层定义

### `dev`

- 用于调 prompt、调 rubric、试题型。
- 可以频繁改。
- 允许包含更明显的提示性信息。

### `valid`

- 用于验证模型差异与 judge 稳定性。
- 任务列表应冻结。
- 不向候选模型展示来源信息。
- 只保留匿名化的新设定或强脱敏版本。

### `hidden`

- 用于正式 benchmark 与排行榜。
- 不向候选模型公开任务列表。
- 对验证流程可用，但对 candidate 不可见，只能通过单条任务输入使用。
- 最好与 `valid` 保持相同结构，不保持相同文本。

### `regression`

- 用于版本升级、rubric 变更、prompt 变更后的回归比较。
- 任务应长期冻结。
- 允许少量人工校准样本混入。

## 当前建议

- `tasks.sample.jsonl` 作为 `dev` 种子集。
- `tasks.valid.jsonl` 作为第一版验证集。
- `tasks.hidden.jsonl` 作为正式榜单前的隐藏验证集。
- `tasks.regression.jsonl` 作为固定回归集。
- 后续稳定后，再从 `valid` 中冻结一部分进入 `hidden` 和 `regression`。

## whole_work 说明

- `whole_work` 不建议和普通生成任务混在同一份初版验证集中。
- 它需要独立的证据包，至少要有正文、章节级审读材料和可交叉验证的独立摘要。
- 如果没有独立证据包，就不要把 whole_work 任务写成正式 benchmark 结论。
