# Leaderboard Format

## 目标

排行榜只展示可比较结果，不替代原始记录。

## 默认展示字段

- `rank`
- `model_id`
- `suite_version`
- `task_family`
- `mean_total`
- `pass_rate`
- `hard_fail_rate`
- `p0_rate`
- `stdev_total`

## 排序规则

1. `p0_rate` 更低
2. `pass_rate` 更高
3. `mean_total` 更高
4. `hard_fail_rate` 更低
5. `stdev_total` 更低

## 建议显示方式

- 模型总榜
- 任务族分榜
- 版本回归榜

## 备注

- 如果任务族太少，不要用总分制造过度结论。
- 如果样本数不足，必须标注 `n`。
- pairwise 和 regression 不要混成一个总榜。

