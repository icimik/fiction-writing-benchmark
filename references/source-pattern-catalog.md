# Source Pattern Catalog

## 目的

把现有 projects 里的高频问题模式抽象出来，供验证集与回归集复用。

## Pattern Map

> 下表中的 source label 都是匿名占位符，只用于表达模式来源，不对应仓库里的真实项目名。

| Source Label | Abstracted Pattern | Suitable Task Families | Notes |
| --- | --- | --- | --- |
| `source-a` | 长程一致性、术语漂移、收束边界、结局口径 | `recall`, `audit`, `whole_work` | 适合做长上下文与终局判断 |
| `source-b` | 停改闸门、身份对质、情感收束、版本收口 | `continuation`, `rewrite`, `scene` | 适合做“继续还是停住”的判断 |
| `source-c` | 视角越权、章节接口、结构对齐、发布裁决 | `outline`, `audit`, `whole_work` | 适合做 POV 与结构一致性检查 |
| `source-d` | 短篇差异化、母题分离、反雷同、单篇完整度 | `concept`, `outline`, `scene`, `rewrite` | 适合做多样性与篇章区分 |
| `source-e` | 重复循环、逻辑压实、情感推进、对质节奏、解释密度 | `scene`, `continuation`, `rewrite`, `voice`, `audit` | 适合做负面案例和 trap 样本 |

## 使用方式

- 只抽象模式，不抽取专名。
- 只抽取问题，不复制原句。
- 只保留 benchmark 需要的最小信息。
- 若模式会泄露作品身份，就继续泛化，直到只剩下行为特征。
