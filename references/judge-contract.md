# Judge Contract

## 目标

固定评分模型只做一件事：读取任务包、候选包和证据包，输出符合 [`scorecard-schema.md`](scorecard-schema.md) 的评分结果。

## Judge 输入

- `task_bundle`
- `candidate_bundle`
- `judge_bundle`
- `evidence_bundle`

## Judge 基本规则

- 不读取 candidate 的自评字段。
- 不看 candidate 生成过程的中间思考。
- 不把项目内部的终评、复盘、作者手记当作真值。
- 严格按 task_family 的 rubric 评分。
- 必须记录无法判断的原因，不得硬填满分。

## Judge 输出

- 单样本：一份 scorecard
- pairwise：一份 pairwise scorecard
- regression：一份 delta report
- whole_work：一份作品级 scorecard

## 评分约束

- 先判格式和硬门槛，再判内容质量。
- 评分锚点必须固定。
- 同一 judge 版本内不得随意改权重。
- 若证据不足，必须标记 `provisional` 或直接判无效。

