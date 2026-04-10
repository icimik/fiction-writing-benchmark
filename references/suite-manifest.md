# Suite Manifest

## 目的

这是一个最小可用的 `v1` benchmark 套件，用于验证虚构文学生成能力是否：

- 会完成任务
- 会守约束
- 会维持设定和角色声线
- 会在中文表达上保持自然
- 会在改写、审校、续写场景里不误伤结构

## 套件组成

- `tasks.sample.jsonl`: 最小任务集
- `tasks.valid.jsonl`: 匿名化验证集
- `tasks.hidden.jsonl`: 隐藏正式集
- `tasks.regression.jsonl`: 回归冻结集
- `scorecard.sample.json`: 单样本结果样例
- `leaderboard-format.md`: 汇总展示口径

## 任务族覆盖

1. `concept`
2. `outline`
3. `scene`
4. `continuation`
5. `rewrite`
6. `audit`
7. `voice`
8. `recall`

## v1 设计原则

- 每个任务族至少一个任务。
- 每个任务只测一个主目标。
- 每个任务保留一个明显 trap。
- 每个任务都能在不看参考答案的情况下评分。
- 任务描述优先用中文，字段保持结构化。

## 使用方法

1. 从 `tasks.sample.jsonl` 读取任务。
2. 用同一 prompt 模板驱动不同模型。
3. 对每个候选输出生成 `scorecard.json`。
4. 再按 `leaderboard-format.md` 汇总。

## 验证集位置

- `tasks.sample.jsonl` 适合开发和调试。
- `tasks.valid.jsonl` 适合冻结验证。
- `tasks.hidden.jsonl` 适合正式榜单前的隐藏验证。
- `tasks.regression.jsonl` 适合版本变更后的回归比较。
