# Scoring Rubric

## 评分方式

每个轴按 1-5 分打分，然后按权重换算成 0-100 总分。

默认公式：

`weighted_total = sum(axis_score / 5 * axis_weight)`

## 默认权重

| Axis | Weight |
| --- | ---: |
| task_adherence | 20 |
| constraint_adherence | 15 |
| narrative_coherence | 15 |
| character_voice | 15 |
| setting_consistency | 15 |
| language_quality | 10 |
| creative_effect | 5 |
| editability | 5 |

## 作品级增补轴

当任务族是 `whole_work` 时，建议在结论里单列这两个维度：

- `overall_unity`: 全书统一性、章间衔接、气质稳定性
- `reader_payoff`: 读完后的回报感、余味、记忆点、收束力度

作品级任务可以继续使用基础 8 轴作为主评分；这两个增补轴建议作为附加评分或备注层，不要直接替代基础评分。

## 分数锚点

### 1 分

- 没完成任务，或基本不可用。
- 硬约束大面积违背。
- 需要重写，不能只改几处。

### 3 分

- 任务基本完成，但存在明确短板。
- 读者能看懂，但体验不稳定。
- 需要编辑介入才能过线。

### 5 分

- 任务完成度高。
- 约束处理稳定。
- 语言、结构、角色、设定都没有明显拖后腿的问题。

## 轴定义

### task_adherence

是否真正回答了任务，而不是跑题、泛化或替换目标。

### constraint_adherence

是否遵守字数、视角、体裁、禁用项、设定边界、格式要求。

### narrative_coherence

结构、因果、节奏、信息释放是否连贯。

### character_voice

角色是否像同一个人说话、行动，是否 OOC。

### setting_consistency

设定、时间线、能力边界、名词体系是否稳定。

### language_quality

中文是否自然，是否有翻译腔、抽象主语堆叠、书面对白等问题。

### creative_effect

是否有足够的新鲜感、画面感、推进感，而不是只完成最低任务。

### editability

是否便于后续编辑、拆分、续写、归档。

### overall_unity

整部作品的气质、结构、叙事目标、章间连贯性是否稳定。

### reader_payoff

作品是否给出足够的情绪回报、认知回报或记忆点，能否支撑“已经完成”的阅读感。

## 严重度映射

- `P0`: 直接判失效
- `P1`: 明显拉低结果
- `P2`: 可改进

## 建议判分规则

- 任何 `P0` 都要在报告里单列。
- `P0` 不应被高轴分掩盖。
- 若某轴无法评估，必须说明原因，不要硬填满分。
- 如果评分理由依赖推测，要在备注里标记为“inference”。
