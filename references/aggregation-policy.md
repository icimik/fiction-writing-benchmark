# Aggregation Policy

## 目标

把单样本评分汇总成模型级和任务族级结论，并且能用于版本回归。

## 单样本

单样本只输出：

- `weighted_total`
- `verdict`
- `hard_fail`
- `severity`
- `issues`

## 模型级汇总

默认输出以下指标：

- `mean_total`
- `median_total`
- `stdev_total`
- `pass_rate`
- `conditional_rate`
- `fail_rate`
- `hard_fail_rate`
- `p0_rate`
- 各轴均值

## 任务族级汇总

任务族汇总用于找模型能力边界，不只看总分。

建议额外输出：

- 该任务族的最高分模型
- 最低分模型
- 最常见失败类型
- 该族中最敏感的评分轴

## Pairwise

pairwise 默认汇总：

- `win_rate`
- `loss_rate`
- `tie_rate`
- `mean_margin`

pairwise 判定优先级：

1. `P0` 更少者优先
2. `constraint_adherence` 更高者优先
3. `task_adherence` 更高者优先
4. 总分更高者优先
5. 仍无法区分则 `tie`

## Regression

回归对比必须输出 delta：

- `delta_total`
- `delta_pass_rate`
- `delta_p0_rate`
- `delta_axis_means`

默认解释规则：

- 总分提升但 `P0` 上升，不能判为纯提升
- 总分小幅下降但 `P0` 下降，可能是净收益
- 版本差异必须按同一任务集对齐比较

## 排行榜

排行榜只做参考，不替代原始 scorecard。

排序优先级：

1. `P0` 更少
2. `pass_rate` 更高
3. `mean_total` 更高
4. `stdev_total` 更低

